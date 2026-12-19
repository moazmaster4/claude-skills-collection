#!/usr/bin/env bash
# memory-capture — resolve the Claude Code auto-memory directory.
#
# Adapted from the validated resolver shipped with the sibling skill
# claude-memory-rules (scripts/memory_dir.sh). Kept here so memory-capture is
# self-contained; behaviour is deliberately identical so the two skills can
# never disagree about where memory lives.
#
# Why this exists: the source member used the heuristic
#   $HOME/.claude/projects/$(pwd | sed 's|/|%2F|g; s|%2F|/|; s|^/||')/memory
# which URL-encodes the project path. Real installs encode it with DASHES:
# /root/r -> -root-r. The %2F form resolves to a directory that does not exist,
# so every duplicate check silently returns nothing and the skill wrongly
# concludes "nothing like this is recorded yet" — then writes a duplicate.
#
# Usage:  MEMORY_DIR=$(bash scripts/memory_dir.sh)
#         bash scripts/memory_dir.sh --print
#         bash scripts/memory_dir.sh --all    # list candidates + divergence check
#
# Exit 0 + dir on stdout when found; exit 1 + reason on stderr otherwise.
# Divergence warnings go to stderr and do NOT change the exit status.
set -uo pipefail

PROJECT_DIR="${CLAUDE_PROJECT_DIR:-$PWD}"
BASE="$HOME/.claude/projects"

err() { printf 'memory-dir: %s\n' "$*" >&2; }

list_candidates() {
  shopt -s nullglob; local d; local dirs=("$BASE"/*/memory); shopt -u nullglob
  [ "${#dirs[@]}" -eq 0 ] && { err "no auto-memory directories under $BASE"; return 1; }
  for d in "${dirs[@]}"; do
    local n=0 m='?'
    [ -f "$d/MEMORY.md" ] && n=$(wc -l < "$d/MEMORY.md" | tr -d ' ')
    m=$(date -r "$d/MEMORY.md" '+%Y-%m-%d %H:%M' 2>/dev/null || printf '?')
    printf '  %-46s %4s lines  %s\n' "$d" "$n" "$m"
  done
  return 0
}

warn_divergence() {
  shopt -s nullglob; local all=("$BASE"/*/memory); shopt -u nullglob
  [ "${#all[@]}" -gt 1 ] || return 0
  [ -f "${all[0]}/MEMORY.md" ] || return 0
  local ref="${all[0]}/MEMORY.md" div="" d
  for d in "${all[@]:1}"; do
    [ -f "$d/MEMORY.md" ] && ! cmp -s "$ref" "$d/MEMORY.md" && div="$div $d"
  done
  [ -z "$div" ] && return 0
  err "WARNING: multiple auto-memory dirs exist with DIVERGENT contents."
  err "Claude Code may load a different MEMORY.md than the one resolved below."
  err "Divergent:$div"
  err "Run with --all to list candidates; confirm which one the session loaded before writing."
}

if [ "${1:-}" = "--all" ]; then
  printf 'Candidates:\n'
  list_candidates || exit 1
  warn_divergence
  exit 0
fi

warn_divergence

# Strategy 1 — explicit project root carrying its own memory/ dir.
if [ -n "${CLAUDE_PROJECT_DIR:-}" ] && [ -f "$CLAUDE_PROJECT_DIR/memory/MEMORY.md" ]; then
  printf '%s\n' "$CLAUDE_PROJECT_DIR/memory"; exit 0
fi

# Strategy 2 — encoded project paths. Dashes with the leading slash kept is the
# encoding observed in practice; the other two are fallbacks for other layouts.
enc_lead=$(printf '%s' "$PROJECT_DIR" | sed 's|/|-|g')            # /root/r -> -root-r
enc_dash=$(printf '%s' "$PROJECT_DIR" | sed 's|^/||; s|/|-|g')    # /root/r -> root-r
enc_url=$(printf  '%s' "$PROJECT_DIR" | sed 's|^/||; s|/|%2F|g')  # legacy %2F form
for enc in "$enc_lead" "$enc_dash" "$enc_url"; do
  if [ -f "$BASE/$enc/memory/MEMORY.md" ]; then
    printf '%s\n' "$BASE/$enc/memory"; exit 0
  fi
done

# Strategy 3 — how many auto-memory dirs exist at all?
shopt -s nullglob; dirs=("$BASE"/*/memory); shopt -u nullglob

if [ "${#dirs[@]}" -eq 0 ]; then
  err "no auto-memory directory under $BASE — auto-memory may be disabled"
  err "(toggle with /memory, or set CLAUDE_CODE_DISABLE_AUTO_MEMORY=0)"
  exit 1
fi

# Strategy 4 — exactly one project: it must be the one.
if [ "${#dirs[@]}" -eq 1 ]; then printf '%s\n' "${dirs[0]}"; exit 0; fi

# Strategy 5 — multiple projects: prefer an exact encoded match.
for d in "${dirs[@]}"; do
  key=$(basename "$(dirname "$d")")
  if [ "$key" = "$enc_lead" ] || [ "$key" = "$enc_dash" ]; then
    printf '%s\n' "$d"; exit 0
  fi
done

# Strategy 6 — multiple projects: longest encoded substring overlap wins.
best=""; best_len=0
for d in "${dirs[@]}"; do
  key=$(basename "$(dirname "$d")")
  case "$key" in
    *"$enc_dash"*)
      if [ "${#enc_dash}" -gt "$best_len" ]; then best="$d"; best_len="${#enc_dash}"; fi ;;
  esac
done
if [ -n "$best" ]; then
  err "ambiguous: matched '$best' by substring; set CLAUDE_PROJECT_DIR to be explicit"
  printf '%s\n' "$best"; exit 0
fi

# Strategy 7 — fall back to the most recently written MEMORY.md.
latest=$(ls -t "${dirs[@]}" 2>/dev/null | head -1)
if [ -n "${latest:-}" ] && [ -f "$latest/MEMORY.md" ]; then
  err "ambiguous: using most recently modified '$latest'; set CLAUDE_PROJECT_DIR to be explicit"
  printf '%s\n' "$latest"; exit 0
fi

err "cannot resolve auto-memory directory. Candidates found:"
for d in "${dirs[@]}"; do err "  $d"; done
err "Export CLAUDE_PROJECT_DIR=/path/to/project to disambiguate."
exit 1
