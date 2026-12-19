#!/usr/bin/env bash
# eval-ci-gate.sh — run an eval suite and fail CI if the score drops below a threshold.
# Merged from: cli-eval (curated "CI integration" section).
#
# Usage:
#   SUITE_ID=<suite-id> MODEL=<model-id> THRESHOLD=0.90 ./eval-ci-gate.sh
#
# Requires: omniroute on PATH, jq, OMNIROUTE_BASE_URL and OMNIROUTE_API_KEY exported.

set -euo pipefail

SUITE_ID="${SUITE_ID:?SUITE_ID is required}"
MODEL="${MODEL:?MODEL is required}"
THRESHOLD="${THRESHOLD:-0.90}"

echo "Running eval suite '$SUITE_ID' against model '$MODEL' (gate: >= $THRESHOLD)"

SCORE=$(omniroute eval suites run "$SUITE_ID" --model "$MODEL" --output json | jq -r '.score')

echo "Score: $SCORE"

python3 -c "import sys; score=float('$SCORE'); sys.exit(0 if score >= $THRESHOLD else 1)"
