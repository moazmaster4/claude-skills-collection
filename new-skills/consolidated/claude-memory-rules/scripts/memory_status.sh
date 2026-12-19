#!/usr/bin/env bash
# claude-memory-rules — memory health dashboard (MODE: status).
#
# Implements the unified capacity ladder agreed across the source skills:
#   MEMORY.md  healthy <120 | watch 120-149 | yellow 150-179 | red 180-199 | critical >=200
#   CLAUDE.md  healthy <150 | watch 150-200 | critical >200  (overflow to .claude/rules/)
#
# Usage:  bash scripts/memory_status.sh [--brief] [--project /path]
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="${CLAUDE_PROJECT_DIR:-$PWD}"

BRIEF=0
for a in "$@"; do
  case "$a" in
    --brief) BRIEF=1 ;;
    --project) shift_past=1 ;;
    *) [ "${shift_past:-0}" = "1" ] && { PROJECT_DIR="$a"; shift_past=0; } ;;
  esac
done
# --project <path> handled by the loop above; also accept CLAUDE_PROJECT_DIR.

CLAUDE_PLUGIN_ROOT="$HERE/.."
MEMORY_DIR=$(CLAUDE_PROJECT_DIR="$PROJECT_DIR" bash "$HERE/memory_dir.sh" 2>/dev/null) || MEMORY_DIR=""

lines() { [ -f "$1" ] && wc -l < "$1" | tr -d ' ' || echo 0; }

mem_lines=0; topic_count=0
if [ -n "$MEMORY_DIR" ]; then
  mem_lines=$(lines "$MEMORY_DIR/MEMORY.md")
  shopt -s nullglob
  topics=("$MEMORY_DIR"/*.md); shopt -u nullglob
  topic_count=$(( ${#topics[@]} > 0 ? ${#topics[@]} - 1 : 0 ))   # exclude MEMORY.md itself
fi

proj_claude=$(lines "./CLAUDE.md")
usr_claude=$(lines "$HOME/.claude/CLAUDE.md")
shopt -s nullglob; rules=("./.claude/rules"/*.md); shopt -u nullglob
rule_count=${#rules[@]}

# Stale-reference check: MEMORY.md paths that no longer exist on disk.
stale=""
if [ -n "$MEMORY_DIR" ] && [ -f "$MEMORY_DIR/MEMORY.md" ]; then
  while read -r f; do
    case "$f" in
      /*) [ ! -e "$f" ] && stale="$stale$f\n" ;;
      *)  # Relative paths may be project files, or memory-dir topic files.
          if [ -e "$PROJECT_DIR/$f" ] || [ -e "./$f" ] || [ -e "$MEMORY_DIR/$f" ]; then
            :  # exists somewhere legitimate — not stale
          else
            stale="$stale$f\n"
          fi
          ;;
    esac
  done < <(grep -oE '[a-zA-Z0-9_/.-]+\.(ts|js|tsx|jsx|py|md|json|ya?ml|sh|go|rs)' "$MEMORY_DIR/MEMORY.md" 2>/dev/null | sort -u)
fi
stale_count=$(printf '%b' "$stale" | grep -c . 2>/dev/null || echo 0)

# Capacity verdict
verdict() {  # $1=lines
  local n=$1
  if   [ "$n" -ge 200 ]; then printf 'CRITICAL'
  elif [ "$n" -ge "180" ]; then printf 'RED'
  elif [ "$n" -ge "150" ]; then printf 'YELLOW'
  elif [ "$n" -ge "120" ]; then printf 'WATCH'
  else printf 'HEALTHY'; fi
}

mem_state=$(verdict "$mem_lines")
claude_state=$([ "$proj_claude" -ge 200 ] && echo CRITICAL || { [ "$proj_claude" -ge 150 ] && echo WATCH || echo HEALTHY; })

if [ "$BRIEF" -eq 1 ]; then
  printf 'Memory: %s/200 lines | %s rules | %s\n' "$mem_lines" "$rule_count" "$mem_state"
  exit 0
fi

bar_len=$(( mem_lines / 4 ))
bar=$(printf '#%.0s' $(seq 1 "$bar_len" 2>/dev/null) 2>/dev/null)
printf 'Memory Status\n\n'
printf '  Auto-memory:  %s\n' "${MEMORY_DIR:-<not found>}"
printf '    MEMORY.md:  %s/200 lines [%s] %s\n' "$mem_lines" "$bar" "$mem_state"
printf '    Topic files: %s\n' "$topic_count"
printf '  Project rules:\n'
printf '    CLAUDE.md:   %s lines [%s]\n' "$proj_claude" "$claude_state"
printf '    rules/:      %s file(s)\n' "$rule_count"
printf '    user global: %s lines (~/.claude/CLAUDE.md)\n' "$usr_claude"
printf '  Health:\n'
printf '    Capacity:    %s\n' "$mem_state"
printf '    Stale refs:  %s\n' "$stale_count"
[ "$stale_count" -gt 0 ] && printf '%b' "$stale" | sed 's|^|      |'
printf '\n'
if [ "$mem_state" = "CRITICAL" ] || [ "$mem_state" = "RED" ]; then
  printf '  -> Run review mode now: entries past line 200 are not loaded at startup.\n'
elif [ "$mem_state" = "YELLOW" ]; then
  printf '  -> Run review mode: promote proven patterns and drop stale entries.\n'
elif [ "$mem_state" = "WATCH" ]; then
  printf '  -> Run review --quick at the next natural break.\n'
fi
[ "$claude_state" = "CRITICAL" ] && printf '  -> CLAUDE.md is past 200 lines: move scoped patterns into .claude/rules/.\n'
[ "$stale_count" -gt 0 ] && printf '  -> %s stale file reference(s) — verify then delete those entries.\n' "$stale_count"
exit 0
