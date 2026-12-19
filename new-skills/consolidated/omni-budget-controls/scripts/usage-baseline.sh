#!/usr/bin/env sh
# usage-baseline.sh — read-only baseline report for an OmniRoute instance.
# Emits the STATUS/CHECKS/DRIVERS/TOP-CALLS/NEXT block from omni-budget-controls Mode 1.
#
# Needs: curl, jq, mktemp.  Export OMNIROUTE_BASE_URL and OMNIROUTE_API_KEY first.
# Scheme is http by default unless the server was started with TLS flags.
#
# NOTE: field names below carry `// a // b` fallbacks because no member of this
# family documents the response schemas. After one successful run, replace them
# with the server's real names (see GET /api/openapi/spec). A missing field is
# reported, never silently turned into a zero.

set -u

: "${OMNIROUTE_BASE_URL:?export OMNIROUTE_BASE_URL (e.g. http://localhost:20128)}"
: "${OMNIROUTE_API_KEY:?export OMNIROUTE_API_KEY}"

BASE="${OMNIROUTE_BASE_URL%/}"
AUTH="Authorization: Bearer ${OMNIROUTE_API_KEY}"
TOP="${1:-10}"   # how many expensive calls to rank

if ! command -v jq >/dev/null 2>&1; then
  echo "STATUS: failed"
  echo "CHECKS: jq is not installed -- this script needs it to parse responses."
  echo "NEXT:    install jq (e.g. 'apt-get install jq' / 'brew install jq'), or read the endpoints directly:"
  echo "  curl $BASE/api/usage/budget -H \"$AUTH\" | python3 -m json.tool"
  exit 1
fi

TMPDIR="$(mktemp -d)" || exit 1
trap 'rm -rf "$TMPDIR"' EXIT INT TERM

# get <path> <outfile> -> sets HTTPCODE
get() {
  HTTPCODE=$(curl -sS --max-time 30 -o "$2" -w '%{http_code}' -H "$AUTH" "$BASE$1" 2>/dev/null) || HTTPCODE="000"
}

json_ok() {  # json_ok <file>
  jq -e . "$1" >/dev/null 2>&1
}

echo "STATUS: probing"

# --- budget status ---------------------------------------------------------
get /api/usage/budget "$TMPDIR/budget.json"

if [ "$HTTPCODE" = "200" ] && json_ok "$TMPDIR/budget.json"; then
  LIMIT=$(jq -r '.limit // .limitUsd // .maxUsd // empty' "$TMPDIR/budget.json" 2>/dev/null)
  SPENT=$(jq -r '.spent // .used // .consumed // .totalCost // empty' "$TMPDIR/budget.json" 2>/dev/null)
  if [ -n "$LIMIT" ] && [ -n "$SPENT" ]; then
    PCT=$(awk -v s="$SPENT" -v l="$LIMIT" 'BEGIN { if (l > 0) printf "%.0f", s / l * 100; else print "?" }')
    echo "CHECKS: budget read: $SPENT of $LIMIT ($PCT%)"
  else
    echo "CHECKS: budget read: 200 OK, but limit/spent fields not recognised -- raw:"
    jq -c . "$TMPDIR/budget.json" | sed 's/^/  /'
    echo "  -> replace the field names in this script with the real ones"
  fi
else
  echo "CHECKS: budget read FAILED (HTTP $HTTPCODE)"
  if [ -s "$TMPDIR/budget.json" ]; then
    sed -n '1,3p' "$TMPDIR/budget.json" 2>/dev/null | sed 's/^/  /'
    echo    # the body may not end in a newline
  fi
  echo "NEXT:    resolve auth (401) or scheme (000/TLS error -> use http://) before anything else"
  exit 1
fi

# --- aggregates ------------------------------------------------------------
get /api/usage/analytics "$TMPDIR/analytics.json"

if [ "$HTTPCODE" = "200" ] && json_ok "$TMPDIR/analytics.json"; then
  echo "DRIVERS: (from /api/usage/analytics; grouping name unknown -- adjust the .[] path to the real array)"
  jq -c '[.[]? | {name: (.provider // .model // .connectionId // .key // "?"),
                 cost: (.cost // .costUsd // .totalCost // .spend // 0)}]
         | sort_by(.cost) | reverse | .[0:3][]' "$TMPDIR/analytics.json" 2>/dev/null | sed 's/^/  /'
else
  echo "DRIVERS: /api/usage/analytics unavailable (HTTP $HTTPCODE)"
fi

# --- most expensive calls (attribution comes from call-logs) ---------------
get /api/usage/call-logs "$TMPDIR/call-logs.json"

if [ "$HTTPCODE" = "200" ] && json_ok "$TMPDIR/call-logs.json"; then
  echo "TOP-CALLS: (costliest of the fetched window)"
  jq -c "[.[]?]
         | sort_by(.cost // .costUsd // 0) | reverse | .[0:${TOP}][]
         | {id, provider, model, status, cost: (.cost // .costUsd // 0),
            latencyMs: (.latencyMs // .latency // 0)}" "$TMPDIR/call-logs.json" 2>/dev/null | sed 's/^/  /'
else
  echo "TOP-CALLS: /api/usage/call-logs unavailable (HTTP $HTTPCODE) -- try /api/usage/logs or /api/usage/request-logs"
fi

cat <<'EOF'
NEXT:     1. confirm the numbers with `omniroute pricing diff --model <m>` (a stale pricing table manufactures fake spend)
          2. check `omniroute usage quota --provider <id> --check` -- a provider near quota with a distant reset is a routing problem, not a budget problem
          3. only then set a limit (Mode 2): size from p50, never below p95, soft alert at 80%
EOF
