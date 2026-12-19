#!/usr/bin/env sh
# exposure-gate.sh -- read-only pre-flight BEFORE exposing an OmniRoute instance.
#
# Answers the omni-admin Mode 4 question: "is it safe to open a tunnel to this
# instance?" Reports posture, prints the hardening checklist, and stops.
#
# READ-ONLY BY DESIGN. It will not flip require-login, write an ip-filter, or
# open a tunnel. Reason: the *whether* is a security decision owned by
# omni-access-keys Mode 06; omni-admin owns only the *how*. A script that
# silently hardened your gateway would be the same class of bug as one that
# silently weakened it.
#
# To actually open the tunnel: omniroute tunnel create cloudflare|tailscale|ngrok
# (omni-cli Mode 15). omni-admin maps NO tunnel REST routes -- omni-admin R7:
# omni-tunnels is an empty stub with zero endpoints.
#
# Needs: curl, jq.  Export OMNIROUTE_BASE_URL and OMNIROUTE_API_KEY first.

set -u

: "${OMNIROUTE_BASE_URL:?export OMNIROUTE_BASE_URL (e.g. http://localhost:20128)}"
: "${OMNIROUTE_API_KEY:?export OMNIROUTE_API_KEY}"

BASE="${OMNIROUTE_BASE_URL%/}"
AUTH="Authorization: Bearer ${OMNIROUTE_API_KEY}"

for tool in jq curl; do
  command -v "$tool" >/dev/null 2>&1 || {
    echo "STATUS: failed"
    echo "CHECKS: $tool is not installed -- this script needs it."
    exit 1
  }
done

# get <route> -> sets $code and $json
get() {
  body=$(curl -sS -m 10 -o - -w '\n%{http_code}' "$BASE$1" -H "$AUTH" 2>/dev/null) || {
    code="000"; json=""; return
  }
  code=$(printf '%s' "$body" | tail -n1)
  json=$(printf '%s' "$body" | sed '$d')
}

probe() {
  get "$1"
  case "$code" in
    200) return 0 ;;
    404) echo "  (route $1: not-mapped 404 -- endpoint not present on this build)" >&2; return 3 ;;
    401|403) echo "  (route $1: $code -- needs a dashboard session cookie, omni-access-keys Mode 02)" >&2; return 4 ;;
    *) echo "  (route $1: http-$code)" >&2; return 5 ;;
  esac
}

echo "=================================================================="
echo "EXPOSURE GATE -- pre-flight before opening a tunnel"
echo "TARGET: $BASE   $(date -u '+%Y-%m-%dT%H:%M:%SZ')"
echo "=================================================================="

# ---- 1. Is the instance loopback-only right now? -------------------------
echo
echo "[1/4] REACHABILITY"
get "/api/health"
case "$code" in
  200) echo "  server responds on $BASE (http, per omni-admin R2)" ;;
  *)   echo "  server did not answer (http=$code) -- fix reachability first" ;;
esac
echo "  service-lifecycle routes (/api/services/*) are LOCAL_ONLY: loopback only."
echo "  That is the thing a tunnel would expose."

# ---- 2. Auth posture -----------------------------------------------------
echo
echo "[2/4] AUTH POSTURE  (the no-auth tradeoff is omni-access-keys Mode 06's call)"
if probe "/api/settings/ip-filter"; then
  mode=$(printf '%s' "$json" | jq -r '(.mode // .filterMode // empty)' 2>/dev/null)
  bl=$(printf '%s' "$json" | jq -r '(.blacklist // [] | length)' 2>/dev/null)
  wl=$(printf '%s' "$json" | jq -r '(.whitelist // [] | length)' 2>/dev/null)
  bans=$(printf '%s' "$json" | jq -r '(.tempBans // .temp_bans // [] | length)' 2>/dev/null)
  [ -n "$mode" ]  && echo "  ip-filter mode=$mode"
  [ -n "$bl" ]    && echo "  blacklist entries=$bl"
  [ -n "$wl" ]    && echo "  whitelist entries=$wl"
  [ -n "$bans" ]  && echo "  temp bans=$bans"
  if [ "$wl" = "0" ] && [ "$bl" = "0" ]; then
    echo "  RISK: ip-filter is EMPTY -- nothing is restricted"
  fi
fi
echo "  NOTE: require-login state is not readable from any documented GET route."
echo "        Confirm it in the dashboard, or be ready to flip it ON via"
echo "        POST /api/settings/require-login BEFORE you open the tunnel."

# ---- 3. Egress -----------------------------------------------------------
echo
echo "[3/4] EGRESS  (a tunnel changes ingress, not egress)"
if probe "/api/settings/proxy"; then
  host=$(printf '%s' "$json" | jq -r '(.host // .url // .baseUrl // empty)' 2>/dev/null)
  if [ -n "$host" ] && [ "$host" != "null" ]; then
    echo "  proxy configured: $host"
    echo "  testing it -- a published instance that cannot reach providers is worse"
    get "/api/settings/proxy/test"
    case "$code" in
      200) echo "  proxy/test: http-200 (verify the body says reachable)" ;;
      405) echo "  proxy/test: 405 -- GET is wrong; the route is POST. Run:"
           echo "    curl -X POST $BASE/api/settings/proxy/test -H \"$AUTH\" -d '{}'" ;;
      *)   echo "  proxy/test: http-$code" ;;
    esac
  else
    echo "  no egress proxy configured (direct)"
  fi
fi

# ---- 4. Key handling ------------------------------------------------------
echo
echo "[4/4] CREDENTIALS  (owned by omni-access-keys)"
echo "  The key you hold will traverse the tunnel. Check:"
echo "    omniroute keys list --json   # is it scoped? does it expire? (omni-access-keys Mode 03)"
echo "    have omni-access-keys Mode 04's staged rotation ready, because:"
echo "      omniroute tunnel rotate <type>   # invalidates the old URL (omni-cli Mode 15)"
echo "  The 9Router service key is a separate credential and rotates atomically:"
echo "    POST /api/services/9router/rotate-key  -- plaintext never returned,"
echo "    service restarts, old key dies at that instant (omni-admin R5)."

# ---- Verdict ---------------------------------------------------------------
echo
echo "=================================================================="
echo "CHECKLIST before 'omniroute tunnel create <cloudflare|tailscale|ngrok>':"
echo "  [ ] require-login is ON (POST /api/settings/require-login)"
echo "  [ ] ip-filter whitelist covers exactly who needs in"
echo "  [ ] egress verified (proxy/test) so the published instance actually works"
echo "  [ ] the travelling API key is scoped + rotatable"
echo "  [ ] no-auth tradeoff explicitly accepted -- omni-access-keys Mode 06"
echo "  [ ] 'custom' tunnel provider is UNVERIFIED; only cloudflare/tailscale/ngrok"
echo "      have commands (omni-admin R7)"
echo "  [ ] a tunnel URL is a credential: rotate it on leak or handoff"
echo "=================================================================="
