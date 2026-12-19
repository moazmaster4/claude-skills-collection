#!/usr/bin/env bash
# memory-curation — MODE: review
#
# Analyzes Claude Code auto-memory and produces a curation report:
#   * capacity verdict on the unified ladder
#   * entries whose referenced topic files are missing
#   * file paths in MEMORY.md that no longer exist on disk (stale refs)
#   * entries already enforced in CLAUDE.md or .claude/rules/ (archive candidates)
#   * near-duplicate entry titles (consolidation candidates)
#
# Capacity ladder (shared with /root/skills_merged/claude-memory-rules):
#   MEMORY.md  healthy <120 | watch 120-149 | yellow 150-179 | red 180-199 | critical >=200
#   CLAUDE.md  healthy <150 | watch 150-200 | critical >200
#
# Memory-directory resolution DELEGATES to the sibling script when present.
# Never hand-roll the encoded path here — that is how the original %2F bug
# silently made every grep return nothing.
#
# Usage:  bash scripts/review.sh [--project /path] [--json]
#         CLAUDE_PROJECT_DIR=/path bash scripts/review.sh
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

PROJECT_DIR="${CLAUDE_PROJECT_DIR:-$PWD}"
SIBLING_RESOLVER="$HERE/../../claude-memory-rules/scripts/memory_dir.sh"

JSON=0
WAITING_FOR_PROJECT=0
for a in "$@"; do
  if [ "$WAITING_FOR_PROJECT" = 1 ]; then PROJECT_DIR="$a"; WAITING_FOR_PROJECT=0
  elif [ "$a" = "--json" ]; then JSON=1
  elif [ "$a" = "--project" ]; then WAITING_FOR_PROJECT=1
  fi
done

# ---- resolve the auto-memory directory -------------------------------------
MEMORY_DIR=""
if [ -f "$SIBLING_RESOLVER" ]; then
  MEMORY_DIR=$(CLAUDE_PROJECT_DIR="$PROJECT_DIR" bash "$SIBLING_RESOLVER" 2>/dev/null) || MEMORY_DIR=""
fi
if [ -z "$MEMORY_DIR" ]; then
  # Fallback: dash-encoded project path (the encoding observed in practice).
  BASE="$HOME/.claude/projects"
  ENC_LEAD=$(printf '%s' "$PROJECT_DIR" | sed 's|/|-|g')
  ENC_DASH=$(printf '%s' "$PROJECT_DIR" | sed 's|^/||; s|/|-|g')
  for ENC in "$ENC_LEAD" "$ENC_DASH"; do
    if [ -f "$BASE/$ENC/memory/MEMORY.md" ]; then MEMORY_DIR="$BASE/$ENC/memory"; break; fi
  done
fi
# Last resort: a single auto-memory dir anywhere.
if [ -z "$MEMORY_DIR" ]; then
  shopt -s nullglob; DIRS=("$HOME/.claude/projects"/*/memory); shopt -u nullglob
  [ "${#DIRS[@]}" -eq 1 ] && MEMORY_DIR="${DIRS[0]}"
fi

MEM="$MEMORY_DIR/MEMORY.md"
if [ -z "$MEMORY_DIR" ] || [ ! -f "$MEM" ]; then
  {
    echo "memory-review: no auto-memory MEMORY.md found for project '$PROJECT_DIR'."
    echo "  Export CLAUDE_PROJECT_DIR=/path/to/project, or check that auto-memory is on"
    echo "  (Claude Code: /memory toggle)."
  } >&2
  exit 1
fi

lines() { [ -f "$1" ] && wc -l < "$1" 2>/dev/null | tr -d ' ' || printf '0'; }

MEM_LINES=$(lines "$MEM")
shopt -s nullglob; TOPICS=("$MEMORY_DIR"/*.md); shopt -u nullglob
TOPIC_COUNT=$(( ${#TOPICS[@]} > 0 ? ${#TOPICS[@]} - 1 : 0 ))   # exclude MEMORY.md itself

PROJ_CLAUDE=$(lines "$PROJECT_DIR/CLAUDE.md")
USR_CLAUDE=$(lines "$HOME/.claude/CLAUDE.md")

shopt -s nullglob
RULES=("$PROJECT_DIR/.claude/rules"/*.md)
shopt -u nullglob
RULE_COUNT=${#RULES[@]}

mem_state() {
  if   [ "$1" -ge 200 ]; then printf 'CRITICAL'
  elif [ "$1" -ge 180 ]; then printf 'RED'
  elif [ "$1" -ge 150 ]; then printf 'YELLOW'
  elif [ "$1" -ge 120 ]; then printf 'WATCH'
  else printf 'HEALTHY'; fi
}
claude_state() {
  if   [ "$1" -ge 200 ]; then printf 'CRITICAL'
  elif [ "$1" -ge 150 ]; then printf 'WATCH'
  else printf 'HEALTHY'; fi
}
MEM_STATE=$(mem_state "$MEM_LINES")
CLAUDE_STATE=$(claude_state "$PROJ_CLAUDE")

# ---- build the enforcement corpus (what the rules already say) -------------
ENFORCED_FILE=$(mktemp)
trap 'rm -f "$ENFORCED_FILE" "$ENFORCED_FILE.lower"' EXIT
for f in "$PROJECT_DIR/CLAUDE.md" "$HOME/.claude/CLAUDE.md" \
         "$PROJECT_DIR/.claude/rules"/*.md; do
  [ -f "$f" ] && cat "$f" >> "$ENFORCED_FILE"
done
# Lowercase once, so the match below is case-insensitive and quote-free.
tr '[:upper:]' '[:lower:]' < "$ENFORCED_FILE" > "$ENFORCED_FILE.lower"

# Generic words that appear in almost every rule file, so they prove nothing
# about whether a specific learning is already enforced.
STOPWORDS='project projects user users system systems preference preferences
note notes notesfile always file files use using used this that these those
with from when need needs needed make sure must should every never
full fully complete entire whole also plus only just then than
config configuration setup settings overview summary details doc docs
read reading write writing run running build building test testing
code claude agent agents skill skills memory work working here
first second next last new old current latest version v1 v2
must should would could can may might will shall'
# Collapse to one space-delimited line with sentinel spaces at both ends, so the
# " word " membership test below is reliable (a newline before a word would make
# the test miss it, which is how 'config' and 'full' were wrongly counted as hits).
STOPWORDS=$(printf '%s' "$STOPWORDS" | tr -s '[:space:]' ' ' | sed 's/^ //; s/ $//')
STOPWORDS=" $STOPWORDS "

# ---- entries: `- [Title](file.md) — note` -----------------------------------
TITLES=(); TARGETS=(); NOTES=()
while IFS= read -r LINE; do
  TITLE=$(printf '%s' "$LINE" \
          | sed -n 's/^[[:space:]]*[-*][[:space:]]*\[\(.*\)\](.*/\1/p')
  if [ -n "$TITLE" ]; then
    TARGET=$(printf '%s' "$LINE" | sed -n 's/.*](\([^)]*\).*/\1/p')
    NOTE=$(printf '%s' "$LINE" \
           | sed -n 's/.*(\([^)]*\))[[:space:]]*[-—:][[:space:]]*\(.*\)/\2/p')
    TITLES+=("$TITLE")
    TARGETS+=("$TARGET")
    NOTES+=("$NOTE")
  fi
done < "$MEM"
ENTRY_COUNT=${#TITLES[@]}

# ---- findings ---------------------------------------------------------------
MISSING=()       # "title -> missing-file"
ALREADY=()       # "title"
DUPES=()         # "titleA  ||  titleB"
MISSING_REFS=" " # topic files already reported as broken links; not re-listed as stale

i=0
while [ "$i" -lt "$ENTRY_COUNT" ]; do
  T="${TITLES[$i]}"
  TG="${TARGETS[$i]}"

  # missing topic file
  if [ -n "$TG" ] && [ "$TG" != "MEMORY.md" ] && [ ! -f "$MEMORY_DIR/$TG" ] && [ ! -f "$TG" ]; then
    MISSING+=("$T -> $TG")
    MISSING_REFS="$MISSING_REFS $TG "
  fi

  # already enforced? >=2 distinctive content words from title+note also appear
  # in CLAUDE.md or .claude/rules/. Title alone is not enough: a memory entry
  # titled "Always Run Tests" and a rule reading "run pytest before committing"
  # are the same learning with no shared title vocabulary.
  HITS=0
  for W in $(printf '%s' "$T ${NOTES[$i]}" | tr '[:upper:]' '[:lower:]' \
            | tr -d '[:punct:]' | tr -s '[:space:]' ' '); do
    [ "${#W}" -ge 4 ] || continue
    case "$STOPWORDS" in *" $W "*) continue ;; esac
    grep -qiw -- "$W" "$ENFORCED_FILE.lower" 2>/dev/null && HITS=$((HITS+1))
  done
  [ "$HITS" -ge 2 ] && ALREADY+=("$T")

  # near-duplicate titles: >=2 shared words with a LATER entry
  KEY=$(printf '%s' "$T" | tr -s '[:space:]' ' ' | cut -d' ' -f1,2)
  j=$((i+1))
  while [ "$j" -lt "$ENTRY_COUNT" ]; do
    SHARED=0
    for W in $KEY; do
      case " ${TITLES[$j]} " in *" $W "*) SHARED=$((SHARED+1));; esac
    done
    [ "$SHARED" -ge 2 ] && DUPES+=("$T  ||  ${TITLES[$j]}")
    j=$((j+1))
  done
  i=$((i+1))
done

# stale file references (excluding links already reported as broken)
STALE=()
while IFS= read -r REF; do
  case " $MISSING_REFS " in *" $REF "*) continue ;; esac
  case "$REF" in
    /*) [ ! -e "$REF" ] && STALE+=("$REF") ;;
    *)  if [ ! -e "$PROJECT_DIR/$REF" ] && [ ! -e "./$REF" ] && [ ! -e "$MEMORY_DIR/$REF" ]; then
          STALE+=("$REF")
        fi ;;
  esac
done < <(grep -oE '[a-zA-Z0-9_/.-]+\.(ts|js|tsx|jsx|py|md|json|ya?ml|sh|go|rs)' "$MEM" 2>/dev/null | sort -u)

MISSING_COUNT=${#MISSING[@]}
ALREADY_COUNT=${#ALREADY[@]}
DUPES_COUNT=${#DUPES[@]}
STALE_COUNT=${#STALE[@]}

# ---- output ----------------------------------------------------------------
if [ "$JSON" = 1 ]; then
  printf '{\n'
  printf '  "memory_dir": "%s",\n' "$MEMORY_DIR"
  printf '  "memory_lines": %s, "memory_state": "%s", "topic_files": %s,\n' \
         "$MEM_LINES" "$MEM_STATE" "$TOPIC_COUNT"
  printf '  "claude_md_lines": %s, "claude_md_state": "%s", "rules": %s,\n' \
         "$PROJ_CLAUDE" "$CLAUDE_STATE" "$RULE_COUNT"
  printf '  "entries": %s, "missing_topic_files": %s, "stale_refs": %s,\n' \
         "$ENTRY_COUNT" "$MISSING_COUNT" "$STALE_COUNT"
  printf '  "already_enforced": %s, "duplicate_pairs": %s\n' "$ALREADY_COUNT" "$DUPES_COUNT"
  printf '}\n'
  exit 0
fi

printf 'Memory Curation Review\n'
printf '  project:      %s\n' "$PROJECT_DIR"
printf '  auto-memory:  %s\n' "$MEMORY_DIR"
printf '\n'
printf 'Capacity\n'
printf '  MEMORY.md:    %s lines [%s]   topic files: %s\n' "$MEM_LINES" "$MEM_STATE" "$TOPIC_COUNT"
printf '  CLAUDE.md:    %s lines [%s]   rules/: %s   user global: %s lines\n' \
       "$PROJ_CLAUDE" "$CLAUDE_STATE" "$RULE_COUNT" "$USR_CLAUDE"
printf '\n'

if [ "$ALREADY_COUNT" -gt 0 ]; then
  printf 'Already enforced — archive candidates (%s)\n' "$ALREADY_COUNT"
  for E in "${ALREADY[@]}"; do printf '  %s\n' "$E"; done
  printf '\n'
fi

if [ "$MISSING_COUNT" -gt 0 ]; then
  printf 'Broken topic links (%s)\n' "$MISSING_COUNT"
  for E in "${MISSING[@]}"; do printf '  %s (topic file absent)\n' "$E"; done
  printf '\n'
fi

if [ "$STALE_COUNT" -gt 0 ]; then
  printf 'Stale file references (%s)\n' "$STALE_COUNT"
  for E in "${STALE[@]}"; do printf '  %s\n' "$E"; done
  printf '\n'
fi

if [ "$DUPES_COUNT" -gt 0 ]; then
  printf 'Duplicate pairs — consolidate (%s)\n' "$DUPES_COUNT"
  for E in "${DUPES[@]}"; do printf '  %s\n' "$E"; done
  printf '\n'
fi

if [ "$MISSING_COUNT" -eq 0 ] && [ "$STALE_COUNT" -eq 0 ] \
   && [ "$ALREADY_COUNT" -eq 0 ] && [ "$DUPES_COUNT" -eq 0 ]; then
  printf 'Findings: none. Memory is consistent with the enforced rule set.\n\n'
fi

printf 'Recommended next step\n'
case "$MEM_STATE" in
  CRITICAL|RED) printf '  Promote now — entries past line 200 are treated as not loaded at startup.\n' ;;
  YELLOW)       printf '  Promote proven patterns and prune stale entries at the next break.\n' ;;
  WATCH)        printf '  Run again at the next natural break; no urgent action.\n' ;;
  *)            printf '  No capacity pressure. Review on the next milestone, not on the clock.\n' ;;
esac
[ "$CLAUDE_STATE" = CRITICAL ] && \
  printf '  CLAUDE.md is past 200 lines — move scoped patterns into .claude/rules/.\n'
[ "$ALREADY_COUNT" -gt 0 ] && \
  printf '  Archive (do not delete) the %s already-enforced entries after verifying each rule loads.\n' \
         "$ALREADY_COUNT"
exit 0
