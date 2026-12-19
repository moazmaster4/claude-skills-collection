#!/usr/bin/env bash
# model-compare.sh — run one eval suite across several models and print a model -> score table.
# Merged from: cli-eval (curated "Comparing models" section).
#
# Usage:
#   SUITE_ID=<suite-id> MODELS="claude-sonnet-4-6 gpt-4o gemini-2.0-flash" ./model-compare.sh
#
# Requires: omniroute on PATH, jq, OMNIROUTE_BASE_URL and OMNIROUTE_API_KEY exported.

set -euo pipefail

SUITE_ID="${SUITE_ID:?SUITE_ID is required}"
MODELS="${MODELS:-claude-sonnet-4-6 gpt-4o gemini-2.0-flash}"

for MODEL in $MODELS; do
  omniroute eval suites run "$SUITE_ID" --model "$MODEL" --output json \
    | jq --arg m "$MODEL" '{requested: $m, model: .model, score: .score}'
done
