#!/usr/bin/env sh
# budget-guard.sh -- recommend a session spend limit from history, then apply it.
#
# Phase 1 (default, dry-run): read /api/usage/history, estimate a daily spend,
#   recommend a limitUsd, and PRINT the curl that would be run.
# Phase 2 (--apply): run it against POST /api/budget/guard.
#
# WARNING -- read before --apply:
#   * The /api/budget/guard route and its payload (limitUsd / action / degradeTo)
#     come from a migrated curated block, not from a verified spec. Confirm the
#     route exists in GET /api/openapi/spec first.
#   * The history response shape is undocumented; the cost extraction below
#     tries several field names and refuses to guess if none match.
#   * Default action is `alert` (non-disruptive). Choose `degrade` or `block`
#     deliberately -- see omni-budget-controls Mode 2 / R8.
#
# Needs: curl, jq, awk. Export OMNIROUTE_BASE_URL and OMNIROUTE_API_KEY first.

set -u

: "${OMNIROUTE_BASE_URL:?export OMNIROUTE_BASE_URL (e.g. http://localhost:20128)}"
: "${OMNIROUTE_API_KEY:?export OMNIROUTE_API_KEY}"

BASE="${OMNIROUTE_BASE_URL%/}"
AUTH="Authorization: Bearer ${OMNIROUTE_API_KEY}"

for tool in jq awk curl; do
  command -v "$tool" >/dev/null 2>&1 || { echo "missing required tool: $tool" >&2; exit 1; }
done

ACTION="alert"
DEGRADE_TO=""
DAYS=30
HEADROOM=1.25
APPLY=0

usage() {
  sed -n '2,18p' "$0" | sed 's/^# \{0,1\}//'
  cat <<EOF

options:
  --action alert|degrade|block   enforcement action (default: alert -- non-disruptive)
  --degrade-to <model>           model to fall back to (required with --action degrade)
  --days <n>                     budget window in days (default: $DAYS)
  --headroom <f>                 multiplier over the p50 daily spend (default: $HEADROOM)
  --apply                        actually POST the guard (default: dry-run, prints the curl)
  --limit <usd>                  skip the estimate and use this limit directly
  -h | --help                    this text
EOF
}

LIMIT_OVERRIDE=""
while [ $# -gt 0 ]; do
  case "$1" in
    --action)     ACTION="$2"; shift 2 ;;
    --degrade-to) DEGRADE_TO="$2"; shift 2 ;;
    --days)       DAYS="$2"; shift 2 ;;
    --headroom)   HEADROOM="$2"; shift 2 ;;
    --apply)      APPLY=1; shift ;;
    --limit)      LIMIT_OVERRIDE="$2"; shift 2 ;;
    -h|--help)    usage; exit 0 ;;
    *) echo "unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
done

case "$ACTION" in
  alert|degrade|block) ;;
  *) echo "invalid --action '$ACTION' (use alert|degrade|block)" >&2; exit 2 ;;
esac
if [ "$ACTION" = "degrade" ] && [ -z "$DEGRADE_TO" ]; then
  echo "--action degrade requires --degrade-to <model>" >&2
  exit 2
fi
if ! awk "BEGIN { exit !($DAYS > 0 && $HEADROOM > 0) }" 2>/dev/null; then
  echo "--days and --headroom must be positive numbers" >&2
  exit 2
fi

# --- estimate the limit ----------------------------------------------------
LIMIT="$LIMIT_OVERRIDE"

if [ -z "$LIMIT" ]; then
  RESP=$(curl -sS --max-time 30 -H "$AUTH" "$BASE/api/usage/history" 2>/dev/null)
  if printf '%s' "$RESP" | jq -e . >/dev/null 2>&1; then
    # Try, in order: an array of period totals, then a summary object.
    DAILY=$(printf '%s' "$RESP" | jq -r '
      ( [.[]? | (.cost // .costUsd // .totalCost // .spend // 0) | tonumber?]
        | if length > 0 then (add / length) else empty end )
      // (.summary.totalCost // .totalCost // .summary.spend // empty)
      // empty' 2>/dev/null)
    if [ -n "$DAILY" ]; then
      LIMIT=$(awk -v d="$DAILY" -v n="$DAYS" -v h="$HEADROOM" \
        'BEGIN { printf "%.2f", d * n * h }')
      echo "estimated daily spend: $DAILY  ->  recommended limit: $LIMIT  ($DAYS days x ${HEADROOM}x headroom)"
    else
      echo "could not extract a daily cost from /api/usage/history."
      echo "the response shape is undocumented; raw object follows --"
      printf '%s' "$RESP" | jq -c . | sed 's/^/  /'
      echo
      echo "re-run with --limit <usd> once you know the real field names."
      exit 3
    fi
  else
    echo "no usable JSON from /api/usage/history (is the server up? scheme http://? auth?)" >&2
    exit 3
  fi
fi

# --- build the payload -----------------------------------------------------
PAYLOAD=$(printf '{"limitUsd": %s, "action": "%s"' "$LIMIT" "$ACTION")
if [ "$ACTION" = "degrade" ]; then
  PAYLOAD="$PAYLOAD$(printf ', "degradeTo": "%s"' "$DEGRADE_TO")"
fi
PAYLOAD="$PAYLOAD }"

# --- emit or apply ---------------------------------------------------------
if [ "$APPLY" -eq 0 ]; then
  cat <<EOF

DRY RUN -- nothing was changed. Review, verify the route in
GET $BASE/api/openapi/spec , then re-run with --apply.

  curl -X POST $BASE/api/budget/guard \\
    -H "$AUTH" \\
    -H "Content-Type: application/json" \\
    -d '$PAYLOAD'

EOF
  exit 0
fi

echo "applying:"
echo "  action:   $ACTION$( [ "$ACTION" = "degrade" ] && echo " -> $DEGRADE_TO" )"
echo "  limitUsd: $LIMIT"

TMPDIR="$(mktemp -d)" || exit 1
trap 'rm -rf "$TMPDIR"' EXIT INT TERM

CODE=$(curl -sS --max-time 30 -o "$TMPDIR/resp" -w '%{http_code}' \
  -X POST "$BASE/api/budget/guard" \
  -H "$AUTH" \
  -H "Content-Type: application/json" \
  -d "$PAYLOAD" 2>/dev/null) || CODE="000"

if [ -s "$TMPDIR/resp" ]; then
  sed 's/^/  /' "$TMPDIR/resp"
  [ -n "$(tail -c 1 "$TMPDIR/resp")" ] && echo   # body may not end in a newline
fi

# curl exits 0 on HTTP 4xx/5xx; a rejected guard is NOT an applied guard.
case "$CODE" in
  2*)
    echo
    echo "verify: curl -s $BASE/api/usage/budget -H \"$AUTH\" | jq ."
    ;;
  *)
    echo
    echo "NOT APPLIED -- HTTP $CODE. The guard is NOT in force." >&2
    echo "Confirm POST /api/budget/guard exists in GET $BASE/api/openapi/spec ," >&2
    echo "and that its payload really is {limitUsd, action, degradeTo}." >&2
    exit 4
    ;;
esac
