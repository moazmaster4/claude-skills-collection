#!/usr/bin/env sh
# providers-audit.sh — one-pass OmniRoute provider fleet audit.
#
# Walks the three checks that answer "are my providers healthy, and if not,
# is it a credential problem or a breaker problem?" — then prints the
# STATUS/CHECKS/CHANGED/NEXT block that the omni-provider-routing skill
# uses as its output format.
#
# Needs: curl, jq.  Export OMNIROUTE_URL and OMNIROUTE_KEY first.
#
# Source: omni-providers (connection test + health-matrix surfaces).
#        /api/providers/health-matrix and /api/provider-metrics are
#        curated-only endpoints — this script probes them and reports
#        "unverified" rather than assuming they exist.

set -u

: "${OMNIROUTE_URL:?export OMNIROUTE_URL, e.g. http://localhost:20128}"
: "${OMNIROUTE_KEY:?export OMNIROUTE_KEY}"

AUTH="Authorization: Bearer $OMNIROUTE_KEY"
base="$OMNIROUTE_URL"

# ---------------------------------------------------------------- helpers
# get <path>            -> stdout body, exit code from curl
get() { curl -sS --max-time 20 "$base$1" -H "$AUTH"; }

code() { curl -s -o /dev/null --max-time 20 -w '%{http_code}' "$base$1" -H "$AUTH"; }

json() { command -v jq >/dev/null 2>&1; }

if ! json; then
  echo "STATUS: failed"
  echo "CHECKS: jq is not installed; this script needs it to summarise responses"
  echo "CHANGED: none"
  echo "NEXT:    install jq and re-run"
  exit 2
fi

# ---------------------------------------------------------------- 1. alive
alive=$(code /api/providers)
case "$alive" in
  200) ;;
  401)
    echo "STATUS: failed"
    echo "CHECKS: GET /api/providers -> 401 (OMNIROUTE_KEY rejected or unset)"
    echo "CHANGED: none"
    echo "NEXT:    export a valid OMNIROUTE_KEY, or POST /api/auth/login for a session cookie"
    exit 1 ;;
  *)
    echo "STATUS: failed"
    echo "CHECKS: GET /api/providers -> ${alive:-no response} from $base"
    echo "CHANGED: none"
    echo "NEXT:    confirm OmniRoute is listening on $base (omni-cli Mode 01/02)"
    exit 1 ;;
esac

# ------------------------------------------------- 2. configured connections
conns=$(get /api/providers | jq -c 'if type=="array" then . else (.providers // .data // []) end')

if [ "$conns" = "null" ] || [ "$conns" = "[]" ]; then
  echo "STATUS: degraded"
  echo "CHECKS: GET /api/providers -> 200 but no connections configured"
  echo "CHANGED: none"
  echo "NEXT:    add a provider connection (POST /api/providers) before auditing routing"
  exit 0
fi

n_conns=$(printf '%s' "$conns" | jq 'length')
ids=$(printf '%s' "$conns" | jq -r '.[] | .id // .name // "?"')

# ------------------------------------------------- 3. health matrix (probe first)
hm_code=$(code /api/providers/health-matrix)
breaker_notes=""
if [ "$hm_code" = "200" ]; then
  # Try several plausible field shapes — the response schema is documented
  # only loosely. If none match, we fall through to the metrics probe.
  breaker_notes=$(get /api/providers/health-matrix | jq -r '
    (if type=="array" then . else (.providers // .connections // []) end)
    | map(select(
        (.circuitBreakerState? // .breakerState? // .status?)
        | tostring | test("open|half_open|trip"; "i")
      ))
    | map(.id // .connectionId // .name // "?"
        + " ("
        + ((.circuitBreakerState? // .breakerState? // .status?) | tostring)
        + if .cooldownExpiresAt? then ", cooldown until \(.cooldownExpiresAt)" else "" end
        + ")")
    | join("; ")')
else
  breaker_notes="__NO_HEALTH_MATRIX__"
fi

# ------------------------------------------------- 4. batch connectivity test
tb_code=$(code /api/providers/test-batch)
tb_summary=""
if [ "$tb_code" = "200" ] || [ "$tb_code" = "201" ]; then
  tb=$(curl -sS --max-time 60 -X POST "$base/api/providers/test-batch" \
        -H "$AUTH" -H "Content-Type: application/json" -d '{}' 2>/dev/null)
  tb_summary=$(printf '%s' "$tb" | jq -r '
    (if type=="array" then . else (.results // .providers // []) end)
    | group_by(if (.ok? // .success? // (.status?=="ok")) then "ok" else "fail" end)
    | map("\(length) \(.[0])")
    | join(", ")' 2>/dev/null)
fi

# ------------------------------------------------- 5. report
open=""
if [ -n "$breaker_notes" ] && [ "$breaker_notes" != "__NO_HEALTH_MATRIX__" ] \
   && [ "$breaker_notes" != "" ]; then
  open="; breaker open: $breaker_notes"
fi

tests="${tb_summary:-batch test unavailable}"
if [ "$hm_code" != "200" ]; then
  tests="$tests; health-matrix not found ($hm_code) — curated-only endpoint, unverified"
fi

echo "STATUS: $([ -n "$open" ] && echo degraded || echo ok)"
echo "CHECKS: $n_conns connection(s): $(echo "$ids" | tr '\n' ' '); tested: $tests$open"
echo "CHANGED: none (read-only audit)"
if [ -n "$open" ]; then
  echo "NEXT:    an open breaker is not a credential fault — do not recreate the connection; use 'omniroute resilience reset' (omni-cli Mode 11)"
else
  echo "NEXT:    none"
fi
