#!/usr/bin/env bash
# compression-preview.sh — run each compression mode over a real captured payload and
# tabulate savings_pct side by side, so you choose an engine from your own measurement
# instead of the vendor's published ranges.
# Merged from: omni-compression (curated "Preview compression before enabling" section).
#
# Usage:
#   ./compression-preview.sh <file>                    # all modes
#   ./compression-preview.sh <file> rtk stacked       # specific modes
#   ./compression-preview.sh <(npm test 2>&1) rtk     # capture live output, no temp file
#   ./compression-preview.sh <file> rtk --show        # also print the compressed text
#
# Previewing on synthetic text proves nothing — always pass real output from the workload.
# The documented savings ranges (RTK 60-90%, Caveman 46% input, stacked 78-95%) are vendor
# figures and are payload-dependent. This script replaces them with your own numbers.
#
# Requires: curl, jq. Requires OMNIROUTE_BASE_URL and OMNIROUTE_API_KEY exported.

set -euo pipefail

if [ "$#" -lt 1 ]; then
  echo "usage: $(basename "$0") <file> [mode ...] [--show]" >&2
  echo "modes: off lite standard aggressive ultra rtk stacked" >&2
  exit 1
fi

SAMPLE="$1"; shift
if [ ! -r "$SAMPLE" ]; then
  echo "error: cannot read sample file: $SAMPLE" >&2
  exit 1
fi

SHOW=0
MODES=()
for ARG in "$@"; do
  case "$ARG" in
    --show) SHOW=1 ;;
    *)      MODES+=("$ARG") ;;
  esac
done

if [ "${#MODES[@]}" -eq 0 ]; then
  # 'off' is included deliberately: it is the control every other mode has to beat.
  MODES=(off lite standard aggressive ultra rtk stacked)
fi

BASE="${OMNIROUTE_BASE_URL:-http://localhost:20128}"
AUTH=()
if [ -n "${OMNIROUTE_API_KEY:-}" ]; then
  AUTH=(-H "Authorization: Bearer $OMNIROUTE_API_KEY")
fi

TEXT="$(cat "$SAMPLE")"

printf '%-11s %10s %11s %9s   %s\n' MODE ORIGINAL COMPRESSED SAVINGS NOTE
printf '%-11s %10s %11s %9s   %s\n' "-----------" "----------" "-----------" "---------" "----"

for MODE in "${MODES[@]}"; do
  RESP=$(jq -nc --arg mode "$MODE" --arg text "$TEXT" '{mode: $mode, text: $text}' \
    | curl -sS -X POST "$BASE/api/compression/preview" \
        "${AUTH[@]+"${AUTH[@]}"}" -H "Content-Type: application/json" --data-binary @-)

  # savings_pct is documented without a unit. Detect the scale rather than assume it:
  # a numeric value above 1.5 is already a percentage, anything below is a 0-1 fraction.
  # A missing/non-numeric field reports as 0 rather than crashing the loop.
  ORIG=$(jq -re '.original_length // empty' <<<"$RESP" 2>/dev/null || echo "?")
  COMP=$(jq -re '.compressed_length // empty' <<<"$RESP" 2>/dev/null || echo "?")
  PCT=$(jq -r '
    .savings_pct as $s
    | if ($s | type) == "number" and $s > 1.5 then $s
      elif ($s | type) == "number" then $s * 100
      else 0 end | round' <<<"$RESP")

  # Only flag the obvious fidelity failure: a substantial input compressed to near-nothing.
  NOTE=""
  if [ "$ORIG" != "?" ] && [ "$ORIG" -gt 100 ] && [ "$COMP" != "?" ] && [ "$COMP" -lt 10 ]; then
    NOTE="EMPTY?"
  fi

  printf '%-11s %10s %11s %8s%%   %s\n' "$MODE" "$ORIG" "$COMP" "$PCT" "$NOTE"

  if [ "$SHOW" -eq 1 ]; then
    echo "--- compressed text for '$MODE' ---"
    jq -r '.compressed // "(none)"' <<<"$RESP"
    echo "-------------------------------------------------"
  fi
done

echo
echo "Token count is half the decision. If --show was not passed, re-run with it and read the"
echo "compressed text for your top candidate — savings that a human cannot follow is not savings."
