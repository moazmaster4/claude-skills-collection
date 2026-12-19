#!/usr/bin/env bash
# claude-memory-rules — resolve the Claude Code auto-memory directory.
#
# Replaces the fragile heuristic used by every source skill:
#   $HOME/.claude/projects/$(pwd | sed 's|/|%2F|g; s|%2F|/|; s|^/||')/memory
# That formula URL-encodes the project path. Real Claude Code installs encode
# the project path with DASHES: /root/r -> -root-r. The %2F form resolves to a
# directory that does not exist, so every grep silently returns nothing and the
# skill wrongly concludes "no prior knowledge in memory".
#
# Usage:  MEMORY_DIR=$(bash scripts/memory_dir.sh)
#         bash scripts/memory_dir.sh --print
#         bash scripts/memory_dir.sh --all          # list every candidate + divergence check
#
# Exit 0 + dir path on stdout when found; exit 1 + reason on stderr otherwise.
# Divergence warnings go to stderr and DO NOT change the exit status, so
# existing callers keep working. Always check stderr when correctness matters.
set -uo pipefail

PROJECT_DIR="${CLAUDE_PROJECT_DIR:-$PWD}"
BASE="$HOME/.claude/projects"

err() { printf 'memory-dir: %s\n' "$*" >&2; }

# --all: list every auto-memory candidate with size/mtime, and warn when the
# candidates have DIVERGENT contents. Divergence matters because promote edits
# (and deletes) memory entries — editing the wrong file is silent data loss.
if [ "${1:-}" = "--all" ]; then
  shopt -s nullglob; dirs=("$BASE"/*/memory); shopt -u nullglob
  if [ "${#dirs[@]}" -eq 0 ]; then err "no auto-memory directories under $BASE"; exit 1; fi
  printf 'Candidates (%d):\n' "${#dirs[@]}"
  for d in "${dirs[@]}"; do
    n=0; [ -f "$d/MEMORY.md" ] && n=$(wc -l < "$d/MEMORY.md" | tr -d ' ')
    m=$(date -r "$d/MEMORY.md" '+%Y-%m-%d %H:%M' 2>/dev/null || echo '?')
    printf '  %-46s %4s lines  %s\n' "$d" "$n" "$m"
  done
  if [ "${#dirs[@]}" -gt 1 ]; then
    ref="${dirs[0]}/MEMORY.md"
    divergent=""
    for d in "${dirs[@]:1}"; do
      if [ -f "$ref" ] && [ -f "$d/MEMORY.md" ] && ! cmp -s "$ref" "$d/MEMORY.md"; then
        divergent="$divergent $d"
      fi
    done
    if [ -n "$divergent" ]; then
      err "WARNING: memory contents DIVERGE between candidates."
      err "Claude Code may load a different file than this script resolves."
      err "Affected:$divergent"
      err "Set CLAUDE_PROJECT_DIR, or confirm which MEMORY.md the session actually loaded, before promoting."
    fi
  fi
  exit 0
fi

# Divergence pre-check (stderr only, does not affect exit status or stdout).
# Runs once, before any strategy, so every resolution path is covered.
shopt -s nullglob; all_dirs=("$BASE"/*/memory); shopt -u nullglob
if [ "${#all_dirs[@]}" -gt 1 ] && [ -f "${all_dirs[0]}/MEMORY.md" ]; then
  ref="${all_dirs[0]}/MEMORY.md"; div=""
  for _d in "${all_dirs[@]:1}"; do
    [ -f "$_d/MEMORY.md" ] && ! cmp -s "$ref" "$_d/MEMORY.md" && div="$div $_d"
  done
  if [ -n "$div" ]; then
    err "WARNING: multiple auto-memory dirs exist with DIVERGENT contents."
    err "Claude Code may load a different MEMORY.md than the one resolved below."
    err "Divergent:$div"
    err "Run with --all to list candidates; confirm the loaded one before promoting or deleting."
  fi
fi

# Strategy 1 — a memory/ subdir of an explicitly provided project root.
if [ -n "${CLAUDE_PROJECT_DIR:-}" ] && [ -f "$CLAUDE_PROJECT_DIR/memory/MEMORY.md" ]; then
  printf '%s\n' "$CLAUDE_PROJECT_DIR/memory"; exit 0
fi

# Strategy 2 — encoded project paths under ~/.claude/projects/.
# Dashes with the leading slash preserved is the encoding observed in practice.
enc_lead=$(printf '%s' "$PROJECT_DIR" | sed 's|/|-|g')          # /root/r -> -root-r
enc_dash=$(printf '%s' "$PROJECT_DIR" | sed 's|^/||; s|/|-|g')  # /root/r -> root-r
enc_url=$(printf '%s'  "$PROJECT_DIR" | sed 's|^/||; s|/|%2F|g')  # legacy %2F form
for enc in "$enc_lead" "$enc_dash" "$enc_url"; do
  if [ -f "$BASE/$enc/memory/MEMORY.md" ]; then
    printf '%s\n' "$BASE/$enc/memory"; exit 0
  fi
done

# Strategy 3 — how many auto-memory directories exist at all?
shopt -s nullglob
dirs=("$BASE"/*/memory)
shopt -u nullglob

if [ "${#dirs[@]}" -eq 0 ]; then
  err "no auto-memory directory under $BASE — auto-memory may be disabled"
  err "(toggle with /memory, or set CLAUDE_CODE_DISABLE_AUTO_MEMORY=0)"
  exit 1
fi

# Strategy 4 — exactly one project: it must be the one.
if [ "${#dirs[@]}" -eq 1 ]; then
  printf '%s\n' "${dirs[0]}"; exit 0
fi

# Strategy 5 — multiple projects: prefer an exact encoded match.
for d in "${dirs[@]}"; do
  key=$(basename "$(dirname "$d")")
  if [ "$key" = "$enc_lead" ] || [ "$key" = "$enc_dash" ]; then
    printf '%s\n' "$d"; exit 0
  fi
done

# Strategy 6 — multiple projects: longest encoded substring overlap wins.
best=""
best_len=0
for d in "${dirs[@]}"; do
  key=$(basename "$(dirname "$d")")
  case "$key" in
    *"$enc_dash"*)
      if [ "${#enc_dash}" -gt "$best_len" ]; then best="$d"; best_len="${#enc_dash}"; fi
      ;;
  esac
done
if [ -n "$best" ]; then
  err "ambiguous: matched '$best' by substring; set CLAUDE_PROJECT_DIR to be explicit"
  printf '%s\n' "$best"; exit 0
fi

# Strategy 7 — fall back to the most recently written MEMORY.md.
latest=$(ls -t "${dirs[@]/%\/\//\/}" 2>/dev/null | head -1)
if [ -n "${latest:-}" ] && [ -f "$latest/MEMORY.md" ]; then
  err "ambiguous: using most recently modified '$latest'; set CLAUDE_PROJECT_DIR to be explicit"
  printf '%s\n' "$latest"; exit 0
fi

err "cannot resolve auto-memory directory. Candidates found:"
for d in "${dirs[@]}"; do err "  $d"; done
err "Export CLAUDE_PROJECT_DIR=/path/to/project to disambiguate."
exit 1
