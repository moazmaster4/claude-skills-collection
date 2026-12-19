#!/usr/bin/env sh
# settings-snapshot.sh -- read-only admin baseline for an OmniRoute instance.
#
# Emits the CHANGE-record block from omni-admin Mode 1 / step 1: every GET
# settings route plus all four embedded-service statuses, in a diffable form.
# Run it BEFORE and AFTER a change; the diff is the "did it take effect?" answer.
#
# READ-ONLY. This script never PUTs a setting or stops a service. Destructive
# verbs (purge-*, qdrant/cleanup, stop, update, rotate-key, require-login) stay
# as deliberate hand-checked curl calls -- see omni-admin "Destructive-operations
# hygiene".
#
# Caveats (see omni-admin "Confidence and unverified claims"):
#   * Every route below comes from a generated member file, not a live server.
#     A 404 is reported and skipped, not treated as fatal.
#   * No member documents a response schema. Field names are NOT guessed here --
#     each route's raw JSON body is emitted, so you read the real names from the
#     first successful run and then diff raw against raw.
#
# Needs: curl, jq.  Export OMNIROUTE_BASE_URL and OMNIROUTE_API_KEY first.
# Scheme is http by default unless the server was started with TLS flags
# (omni-admin R2; the members' https:// examples fail on a default install).

set -u

: "${OMNIROUTE_BASE_URL:?export OMNIROUTE_BASE_URL (e.g. http://localhost:20128)}"
: "${OMNIROUTE_API_KEY:?export OMNIROUTE_API_KEY}"

BASE="${OMNIROUTE_BASE_URL%/}"
AUTH="Authorization: Bearer ${OMNIROUTE_API_KEY}"

for tool in jq curl; do
  command -v "$tool" >/dev/null 2>&1 || {
    echo "STATUS: failed"
    echo "CHECKS: $tool is not installed -- this script needs it."
    echo "NEXT:    install $tool, or read the routes directly, e.g.:"
    echo "  curl $BASE/api/settings -H \"$AUTH\" | python3 -m json.tool"
    exit 1
  }
done

# Section -> route list. Read-only verbs only.
SETTINGS_ROUTES="
  /api/settings
  /api/settings/memory
  /api/settings/qdrant
  /api/settings/qdrant/health
  /api/settings/qdrant/embedding-models
  /api/settings/compression
  /api/settings/compression/mcp-accessibility
  /api/settings/payload-rules
  /api/settings/combo-defaults
  /api/settings/proxy
  /api/settings/ip-filter
  /api/settings/system-prompt
  /api/settings/thinking-budget
  /api/settings/quota-store
  /api/tags
"
SERVICES="9router cliproxy mux bifrost"

ok=0; missing=0; fail=0

echo "=================================================================="
echo "OMNIROUTE ADMIN SNAPSHOT   $(date -u '+%Y-%m-%dT%H:%M:%SZ')"
echo "TARGET: $BASE"
echo "AUTH:   bearer-key (management-session routes will 401/403 if"
echo "        management auth is on -- see omni-admin R9)"
echo "=================================================================="

for route in $SETTINGS_ROUTES; do
  body=$(curl -sS -m 10 -o - -w '\n%{http_code}' \
           "$BASE$route" -H "$AUTH" 2>/dev/null) || {
    echo "--- GET $route"
    echo "  STATUS: request-failed (curl error)"
    fail=$((fail + 1)); continue
  }
  code=$(printf '%s' "$body" | tail -n1)
  json=$(printf '%s' "$body" | sed '$d')

  echo "--- GET $route"
  case "$code" in
    200)
      if printf '%s' "$json" | jq -e . >/dev/null 2>&1; then
        printf '%s' "$json" | jq -c . | sed 's/^/  /'
      else
        printf '%s\n' "$json" | sed 's/^/  /raw: /'
      fi
      ok=$((ok + 1)) ;;
    404)
      echo "  STATUS: not-mapped (404) -- route not present on this build"
      missing=$((missing + 1)) ;;
    401|403)
      echo "  STATUS: needs-dashboard-session ($code) -- get a session cookie via"
      echo "    POST /api/auth/login (omni-access-keys Mode 02); not a Bearer-key job"
      fail=$((fail + 1)) ;;
    *)
      echo "  STATUS: http-$code"
      fail=$((fail + 1)) ;;
  esac
done

echo "=================================================================="
echo "SERVICES (LOCAL_ONLY routes -- run from the host, not over a tunnel)"
echo "=================================================================="
for svc in $SERVICES; do
  body=$(curl -sS -m 10 -o - -w '\n%{http_code}' \
           "$BASE/api/services/$svc/status" -H "$AUTH" 2>/dev/null) || {
    echo "--- $svc: request-failed (curl error)"; fail=$((fail + 1)); continue
  }
  code=$(printf '%s' "$body" | tail -n1)
  json=$(printf '%s' "$body" | sed '$d')
  echo "--- GET /api/services/$svc/status"
  case "$code" in
    200)
      # Try the common supervisor-state shapes; fall back to raw.
      state=$(printf '%s' "$json" | jq -r '
        (.state // .status // .running // .supervisor.state // .data.state // empty)' 2>/dev/null)
      ver=$(printf '%s' "$json" | jq -r '
        (.version // .meta.version // .data.version // empty)' 2>/dev/null)
      [ -n "$state" ] && echo "  state=$state"
      [ -n "$ver" ]   && echo "  version=$ver"
      printf '%s' "$json" | jq -c . | sed 's/^/  /' ;;
    404) echo "  STATUS: not-mapped (404) -- service not installed? try POST install"; missing=$((missing + 1)) ;;
    401|403) echo "  STATUS: needs-dashboard-session ($code)"; fail=$((fail + 1)) ;;
    *) echo "  STATUS: http-$code"; fail=$((fail + 1)) ;;
  esac
done

echo "=================================================================="
echo "SUMMARY: reachable=$ok  not-mapped=$missing  blocked-or-failed=$fail"
echo "NEXT:    diff this file against the post-change snapshot; the effective"
echo "         config is in the RESPONSE, not the request (omni-admin R6)."
echo "=================================================================="
