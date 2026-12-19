#!/usr/bin/env bash
# Scaffolds a board prep cycle: a dated dossier copy plus the loop file the cycle depends on.
# The loop file is structural — without it, "the next board prep starts now" routes nowhere.
#
# Usage:
#   prep_scaffold.sh [meeting_date YYYY-MM-DD] [notes_dir]
# Defaults: meeting_date = today + 7 days; notes_dir = $NOTES_DIR or ./board-notes

set -euo pipefail

MEETING_DATE="${1:-$(date -d '+7 days' +%Y-%m-%d 2>/dev/null || date +%Y-%m-%d)}"
NOTES_DIR="${2:-${NOTES_DIR:-./board-notes}}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

mkdir -p "$NOTES_DIR"

DOSSIER="$NOTES_DIR/dossier-${MEETING_DATE}.md"
LOOP="$NOTES_DIR/board-prep-loop.md"

# Dossier: copy the template, only if one does not already exist for this meeting.
if [[ ! -e "$DOSSIER" ]]; then
  cp "$HERE/../templates/board-prep-dossier.md" "$DOSSIER"
  echo "Created dossier: $DOSSIER"
else
  echo "Dossier already exists, left untouched: $DOSSIER"
fi

# Loop file: seeded once. Section 8 of each dossier appends to it after the meeting.
if [[ ! -e "$LOOP" ]]; then
  cat > "$LOOP" <<'EOF'
# Board Prep Loop

Questions you were not ready for, data you promised, follow-ups you owe.
This file is the FIRST input to the next prep cycle — Phase 2 reads it before the
generic question bank. A question that stumped you once should never stump you twice.

Append after every meeting, in this format:

## [MEETING DATE]
- Could not answer cold: ...
- Data promised, not sent: ...
- Follow-up owed (director, date): ...
- Director behavior worth re-deriving the map from: ...
EOF
  echo "Created loop file: $LOOP"
else
  echo "Loop file already exists, left untouched: $LOOP"
fi

echo
echo "Next steps:"
echo "  1. Fill the dossier (start at Section 0 — confirm or flag the agenda as ASSUMED)."
echo "  2. Before Phase 2, read $LOOP and seed hard questions from it."
echo "  3. After the meeting, append Section 8 to $LOOP."
