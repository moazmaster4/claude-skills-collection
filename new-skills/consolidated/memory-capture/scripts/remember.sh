#!/usr/bin/env bash
# memory-capture — capture one entry into Claude Code auto-memory.
#
# Implements the validated parts of the source member's workflow as code:
#   Step 2 duplicate check   (with a resolver that actually finds the dir)
#   Step 3 write             (append a one-line bullet, no IDs, no timestamps)
#   capacity report          (shared five-band ladder, so all siblings agree)
#   security gate            (secret scan BEFORE the write, not after)
#
# Usage:
#   bash scripts/remember.sh "the entry text, already distilled to one line"
#   bash scripts/remember.sh "entry" --dry-run        # checks only, writes nothing
#   bash scripts/remember.sh "entry" --global         # tag the entry as cross-project
#   printf 'long entry\nsecond line' | bash scripts/remember.sh --stdin
#   MEMORY_DIR=/explicit/path bash scripts/remember.sh "entry"
#
# Exit codes: 0 saved | 1 usage/no memory dir | 2 secret-gate block | 3 duplicate found
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

ENTRY=""
STDIN=0
DRYRUN=0
GLOBAL=0
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRYRUN=1 ;;
    --global)  GLOBAL=1 ;;
    --stdin)   STDIN=1 ;;
    -h|--help) sed -n '3,20p' "$0"; exit 0 ;;
    *) [ -z "$ENTRY" ] && ENTRY="$1" || ENTRY="$ENTRY $1" ;;
  esac
  shift
done
if [ "$STDIN" = 1 ]; then ENTRY=$(cat); fi
if [ -z "$ENTRY" ]; then
  printf 'usage: remember.sh "one-line entry" [--dry-run] [--global] [--stdin]\n' >&2
  exit 1
fi

# ---- resolve the memory directory (never hand-roll the encoded path) ----
MEMORY_DIR="${MEMORY_DIR:-$(bash "$HERE/memory_dir.sh" 2>/dev/null)}" || {
  printf 'cannot resolve the auto-memory directory; nothing was written\n' >&2; exit 1; }
[ -f "$MEMORY_DIR/MEMORY.md" ] || {
  printf 'no MEMORY.md in %s; auto-memory may be disabled for this project\n' "$MEMORY_DIR" >&2; exit 1; }
# Divergence is a write hazard — surface it, do not paper over it.
if bash "$HERE/memory_dir.sh" --all 2>&1 | grep -q DIVERGENT; then
  printf 'memory-dir: DIVERGENT candidates — confirm which MEMORY.md this session loaded\n' >&2
  printf '             before trusting this write. See memory_dir.sh --all\n' >&2
fi

# ---- security gate (Rule E): block credentials before they are written ----
# Credential shapes fire anywhere; credential assignments fire only when a key
# word is followed by a value. Same patterns the promote sibling uses, because a
# secret in memory is one edit away from a secret in a committed rules file.
if printf '%s\n' "$ENTRY" | grep -qiE \
  '(sk[-_][A-Za-z0-9_-]{16,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|'\
'gho_[A-Za-z0-9]{36}|xox[baprs]-[A-Za-z0-9-]{10,}|'\
'-----BEGIN [A-Z ]*PRIVATE KEY-----|'\
'(password|passwd|secret|token|api[_-]?key)[[:space:]]*[:=][[:space:]]*[^[:space:]])'; then
  printf 'BLOCKED: the entry looks like it contains a credential or secret.\n' >&2
  printf 'Never store credentials, tokens or keys in memory files.\n' >&2
  printf 'Genericise the value ($API_KEY, $TOKEN) and retry.\n' >&2
  exit 2
fi

# ---- duplicate check (Rule B): extend, do not silently double-record ----
# Distinctive words only: >=4 chars, lowercase, no stopwords, no punctuation.
keywords=$(printf '%s' "$ENTRY" \
  | tr '[:upper:]' '[:lower:]' \
  | grep -oE '[a-z0-9][a-z0-9_-]{3,}' \
  | grep -vxE '(this|that|with|from|have|been|will|into|your|their|when|then|than|'\
'not|and|for|the|are|was|were|use|uses|using|used|project|always|never|should|'\
'would|could|make|makes|sure|build|test|tests|need|needs|want|dont|cant|dont)' \
  | sort -u | head -8)
dups=""
if [ -n "$keywords" ]; then
  pattern=$(printf '%s\n' "$keywords" | paste -sd'|' -)
  dups=$(grep -niE "$pattern" "$MEMORY_DIR/MEMORY.md" 2>/dev/null | head -5)
fi

# ---- capacity, on the shared ladder so every sibling reports the same band ----
lines=$(wc -l < "$MEMORY_DIR/MEMORY.md" | tr -d ' ')
band() {
  if   [ "$1" -ge 200 ]; then printf 'CRITICAL'
  elif [ "$1" -ge 180 ]; then printf 'RED'
  elif [ "$1" -ge 150 ]; then printf 'YELLOW'
  elif [ "$1" -ge 120 ]; then printf 'WATCH'
  else printf 'HEALTHY'; fi
}
STATE=$(band "$lines")

if [ "$DRYRUN" = 1 ]; then
  printf 'DRY RUN — nothing written.\n'
  [ -n "$dups" ] && { printf 'Possible existing matches:\n%s\n' "$dups"; exit 3; }
  printf 'No close match found; entry is new.\nTarget: %s (%s/200 [%s])\n' \
    "$MEMORY_DIR" "$lines" "$STATE"
  exit 0
fi

if [ -n "$dups" ]; then
  printf 'Possible existing matches already recorded:\n%s\n' "$dups" >&2
  printf 'Extend or sharpen one of those lines instead of appending a duplicate.\n' >&2
  printf 'Re-run with MEMORY_DIR set explicitly, or pass the entry again after merging.\n' >&2
  exit 3
fi

# ---- write ----
marker=""
[ "$GLOBAL" = 1 ] && marker="#global "
printf -- '- %s%s\n' "$marker" "$ENTRY" >> "$MEMORY_DIR/MEMORY.md" || {
  printf 'failed to append to %s\n' "$MEMORY_DIR" >&2; exit 1; }

after=$(wc -l < "$MEMORY_DIR/MEMORY.md" | tr -d ' ')
AFTER=$(band "$after")

printf 'Saved to auto-memory\n\n  "%s"\n\n  %s/MEMORY.md: %s/200 lines [%s]\n' \
  "$ENTRY" "$MEMORY_DIR" "$after" "$AFTER"
if [ "$AFTER" = "RED" ] || [ "$AFTER" = "CRITICAL" ]; then
  printf '\n  Past line 200 nothing loads at startup — run a memory review now.\n'
  printf '  See the memory-curation skill (review mode) or claude-memory-rules (status).\n'
elif [ "$AFTER" = "YELLOW" ]; then
  printf '\n  Memory is filling up — promote proven patterns at the next natural break.\n'
fi
# Rule D: a second capture of the same knowledge is the promotion signal.
printf '\n  Claude sees this at the start of every session in this project.\n'
exit 0
