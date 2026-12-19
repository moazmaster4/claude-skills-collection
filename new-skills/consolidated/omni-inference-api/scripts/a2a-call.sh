#!/usr/bin/env bash
# a2a-call.sh — call an OmniRoute A2A skill over JSON-RPC 2.0.
#
# Source: omni-agents-a2a (curated). Wraps the envelope so callers do not have
# to remember the jsonrpc/method/id fields, and decodes the JSON-RPC error
# codes instead of leaving the caller to look up -32602.
#
# Requires: curl, jq. Needs OMNIROUTE_URL and OMNIROUTE_KEY set.
#
# Usage:
#   scripts/a2a-call.sh <skillId> '<json input>'
#   scripts/a2a-call.sh smart-routing '{"prompt_length":4000,"tools":true}'
#   scripts/a2a-call.sh --list            # print skills from the Agent Card
#   scripts/a2a-call.sh --card            # print the full Agent Card

set -euo pipefail

: "${OMNIROUTE_URL:?OMNIROUTE_URL must be set, e.g. http://localhost:20128}"
: "${OMNIROUTE_KEY:?OMNIROUTE_KEY must be set}"

card() { curl -s -m 10 -H "Authorization: Bearer $OMNIROUTE_KEY" "$OMNIROUTE_URL/.well-known/agent.json"; }

if [ "${1:-}" = "--card" ]; then
  card | jq .
  exit 0
fi

if [ "${1:-}" = "--list" ] || [ $# -lt 2 ]; then
  echo "A2A skills advertised by the Agent Card (authoritative list):"
  card | jq -r '.skills[]? | "  \(.id // .name // .skillId // "?")"' 2>/dev/null || true
  echo
  echo "Built-in skills documented by the skill:"
  echo "  smart-routing      recommend the best provider/model combo"
  echo "  quota-management   quota balance for a provider/account"
  echo "  provider-discovery providers matching capability filters"
  echo "  cost-analysis      estimate cost for a request shape"
  echo "  health-report      system health (circuits, latencies, errors)"
  echo "  list-capabilities  introspection"
  echo
  echo "Usage: scripts/a2a-call.sh <skillId> '<json input>'"
  [ "${1:-}" = "--list" ] && exit 0 || exit 2
fi

SKILL="$1"
INPUT="$2"
ID=$RANDOM

# Validate the input parses as JSON before we pay for a round trip.
if ! printf '%s' "$INPUT" | jq -e . >/dev/null 2>&1; then
  echo "FAIL  the input argument is not valid JSON: $INPUT" >&2
  exit 2
fi

RESPONSE=$(curl -s -m 60 -X POST "$OMNIROUTE_URL/a2a" \
  -H "Authorization: Bearer $OMNIROUTE_KEY" \
  -H "Content-Type: application/json" \
  -d "$(jq -nc --arg skill "$SKILL" --argjson input "$INPUT" --argjson id "$ID" \
        '{jsonrpc:"2.0", method:"tasks/send", params:{skillId:$skill, input:$input}, id:$id}')")

HTTP_OK=$(printf '%s' "$RESPONSE" | jq -e 'has("jsonrpc") or has("result") or has("error")' 2>/dev/null || echo "no")
if [ "$HTTP_OK" = "no" ]; then
  echo "FAIL  the endpoint did not return a JSON-RPC document." >&2
  echo "      $RESPONSE" >&2
  echo "      A 401 here means OMNIROUTE_KEY is wrong." >&2
  exit 1
fi

# Error path: decode the code so the caller does not have to.
if printf '%s' "$RESPONSE" | jq -e 'has("error")' >/dev/null 2>&1; then
  CODE=$(printf '%s' "$RESPONSE" | jq -r '.error.code')
  MSG=$(printf '%s' "$RESPONSE" | jq -r '.error.message // ""')
  case "$CODE" in
    -32600) FIX="bad JSON-RPC envelope — the server builds this, so report it" ;;
    -32601) FIX="check the method field (documented as tasks/send)" ;;
    -32602) FIX="skillId not on the Agent Card — run: scripts/a2a-call.sh --list" ;;
    -32603) FIX="internal server error — retry, then check health-report" ;;
    *)      FIX="see the Agent Card and the OpenAPI spec" ;;
  esac
  echo "FAIL  JSON-RPC error $CODE: $MSG" >&2
  echo "      fix: $FIX" >&2
  exit 1
fi

printf '%s' "$RESPONSE" | jq '{taskId: .result.taskId, status: .result.status, output: .result.output}'
