#!/usr/bin/env bash
# key-audit.sh — inventory every OmniRoute API key and flag the risky ones.
# Derived from: omni-api-keys (scope axes: scope, allowed-models, rate-limit, cost, expiration)
#               + omni-auth (401 handling — an expired key is indistinguishable from a revoked one
#                 to the client that holds it).
#
# Usage:
#   ./key-audit.sh
#   NEAR_EXPIRY_DAYS=14 ./key-audit.sh
#   COST_BUDGET_USD=50 ./key-audit.sh
#
# Requires: jq, OMNIROUTE_URL and OMNIROUTE_TOKEN exported.
# OMNIROUTE_TOKEN must be a SESSION/management token or a key with the 'manage' scope —
# an inference-only key will get 401 here. See SKILL.md R6.

set -euo pipefail

: "${OMNIROUTE_URL:?OMNIROUTE_URL is required (e.g. http://localhost:20128)}"
: "${OMNIROUTE_TOKEN:?OMNIROUTE_TOKEN is required — a session token or manage-scoped key}"

NEAR_EXPIRY_DAYS="${NEAR_EXPIRY_DAYS:-14}"
COST_BUDGET_USD="${COST_BUDGET_USD:-}"

# Health probe first: confirm the server is reachable BEFORE reasoning about credentials.
# See SKILL.md Mode 01 — separates "server down" from "credential wrong".
health=$(curl -s -o /dev/null -w '%{http_code}' "$OMNIROUTE_URL/api/health" || true)
if [ "$health" != "200" ]; then
  echo "STATUS: failed"
  echo "CHECKS: /api/health -> ${health:-no response}"
  echo "NEXT: start or repair the server (omni-cli Mode 01); no credential work will help until it answers."
  exit 1
fi

code=$(curl -s -o /tmp/omni-keys-$$.json -w '%{http_code}' \
  "$OMNIROUTE_URL/api/keys" -H "Authorization: Bearer $OMNIROUTE_TOKEN")

if [ "$code" != "200" ]; then
  echo "STATUS: failed"
  echo "CHECKS: /api/health -> 200; GET /api/keys -> $code"
  echo "CRED:   management surface"
  echo "NEXT: a $code on /api/keys with a healthy server means the token is missing, expired, or lacks the manage scope. Re-login via POST /api/auth/login (SKILL.md Mode 02)."
  rm -f /tmp/omni-keys-$$.json
  exit 1
fi

now_epoch=$(date +%s)

# Field names in the /api/keys response are NOT documented by this skill's members —
# every payload in them is the placeholder {}. The jq below uses ?// fallbacks so an
# unknown shape is reported rather than crashing; confirm real names via
# GET /api/openapi/spec before relying on the flags.
echo "STATUS: ok"
echo "CHECKS: /api/health -> 200; GET /api/keys -> 200"
echo "EXPOSURE: unknown — run 'omniroute tunnel list' (omni-cli Mode 15) before any no-auth decision"
echo "CHANGED: (read-only audit — nothing modified)"
echo

jq -r --argjson now "$now_epoch" --argjson near "$((NEAR_EXPIRY_DAYS * 86400))" '
  (if type == "array" then . else (.keys // .data // [.]) end)[]
  |
  # Normalise candidate field spellings. Each may be absent, and the response shape itself
  # is undocumented by the source skill — hence the alternation across plausible names.
  (.id         // .keyId        // .key_id        // "<unknown-id>") as $id
  | (.name      // .label        // ""              ) as $name
  | (.scope     // .scopes       // ""              ) as $scope
  # NOTE on the alternative operator: jq treats BOTH null and false as empty for a // b,
  # so .active // .enabled would skip a legitimately false value and report an inactive
  # key as "unknown". Test for presence explicitly instead.
  | (if .active  != null then .active
     elif .enabled != null then .enabled
     elif .status  != null then .status
     else null end) as $active
  | (.expiresAt // .expires_at   // .expiry        ) as $expRaw
  | (.maxCost   // .max_cost     // .costLimit     ) as $costRaw
  | (.allowedModels // .allowed_models // []) as $models
  # Stringify expiresAt and maxCost: they may arrive as JSON numbers, and test() below
  # requires a string. Absent fields (null from the capture above) become "" here.
  | (if $expRaw  == null then "" else ($expRaw  | tostring) end) as $exp
  | (if $costRaw == null then "" else ($costRaw | tostring) end) as $maxCost
  # Pre-compute every display string up front: jq does not allow a string interpolation
  # nested inside another interpolation.
  | (if $name != "" then "\($id)  (\($name))" else "\($id)" end) as $idline
  | (if $active == null then "unknown" else "\($active)" end) as $activeline
  | (if $scope == null or $scope == "" then "UNSCOPED — wide open" else "\($scope)" end) as $scopeLine
  | (if ($models | type) == "array"
       then (if ($models | length) == 0 then "ALL — unfiltered" else ($models | join(", ")) end)
       else ($models | tostring) end) as $modelsLine
  | (if $exp == ""
       then "NEVER — no TTL on a non-human credential violates rule 2"
       elif ($exp | test("^[0-9]+$") | not)
       then "\($exp) (unparsed — check the format)"
       elif ($exp | tonumber) <= $now
       then "\($exp)  *** EXPIRED — a client is failing with 401 right now"
       elif ($exp | tonumber) <= ($now + $near)
       then "\($exp)  *** EXPIRING within \($near / 86400 | floor) days — rotate now (Mode 04)"
       else "\($exp)" end) as $expLine
  | (if $maxCost == ""
       then "NONE — unbounded spend"
       elif ($maxCost | test("^[0-9]+(\\.[0-9]+)?$") | not)
       then "\($maxCost) (unparsed)"
       else "\($maxCost)" end) as $costLine
  |
  [ "KEY: \($idline)",
    "  active:         \($activeline)",
    "  scope:          \($scopeLine)",
    "  allowed models: \($modelsLine)",
    "  expires:        \($expLine)",
    "  cost ceiling:   \($costLine)" ]
  | .[]
' /tmp/omni-keys-$$.json

rm -f /tmp/omni-keys-$$.json
echo
echo "NEXT: fix every line above flagged with ***. Unscoped, unexpiring, unbounded keys are the audit finding, not the keys themselves."
