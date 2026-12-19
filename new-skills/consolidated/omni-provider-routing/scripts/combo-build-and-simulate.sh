#!/usr/bin/env sh
# combo-build-and-simulate.sh — build a routing combo, then dry-run it.
#
# Creates a combo from a JSON target set (see templates/combo-target-sets.json)
# or reuses an existing one by name, then calls /api/routing/simulate with
# sample messages so you can see which target OmniRoute WOULD pick and why —
# before a single real request is sent and a single token is spent.
#
# Needs: curl, jq.  Export OMNIROUTE_URL and OMNIROUTE_KEY first.
#
# Source: omni-combos-routing (curated combo creation + routing simulate).
# Caveats: POST /api/combos and /api/routing/simulate payloads were never
#          documented by the members beyond '-d {}'. This script sends the
#          curated shape and reports the server's answer verbatim rather
#          than guessing at extra fields.

set -u

usage() {
  cat <<'EOF'
Usage:
  combo-build-and-simulate.sh <combo-json-file> [message...]

  <combo-json-file>   A JSON object with name, strategy and targets.
                      See templates/combo-target-sets.json.
  message...          Sample user message(s) for the dry run. Default: "Hello".

Environment:
  OMNIROUTE_URL   Base URL, e.g. http://localhost:20128
  OMNIROUTE_KEY   API key (sent as Authorization: Bearer)

Example:
  combo-build-and-simulate.sh templates/combo-target-sets.json "Refactor this function"

The JSON file may contain several named shapes (as the template does) or a
single combo. In the several-shape case, pass the shape name as the FIRST
argument and the file as the second:
  combo-build-and-simulate.sh resilient templates/combo-target-sets.json "Hi"
EOF
}

if [ "$#" -lt 1 ]; then usage; exit 2; fi

: "${OMNIROUTE_URL:?export OMNIROUTE_URL, e.g. http://localhost:20128}"
: "${OMNIROUTE_KEY:?export OMNIROUTE_KEY}"

AUTH="Authorization: Bearer $OMNIROUTE_KEY"
base="$OMNIROUTE_URL"

# ------------------------------------------------- resolve the combo spec
# Two accepted shapes:
#   1. file holds one combo object          -> use it directly
#   2. file holds { "<name>": {...}, ... }  -> pick one key
spec_file="$1"
shape=""
shift

# If a second positional arg is also a file, then $spec_file was a shape name
# and this second arg is the real spec file. "${1:-}" keeps set -u happy when
# no message was passed at all.
if [ -f "${1:-}" ]; then
  shape="$spec_file"
  spec_file="$1"
  shift
fi

if [ ! -f "$spec_file" ]; then
  echo "STATUS: failed"
  echo "CHECKS: spec file not found: $spec_file${shape:+ (shape '$shape' named but no file followed it)}"
  echo "CHANGED: none"
  echo "NEXT:    pass a path to a combo JSON file (templates/combo-target-sets.json)"
  exit 2
fi

combo=$(cat "$spec_file")
if printf '%s' "$combo" | jq -e 'type=="object" and has("targets")' >/dev/null 2>&1; then
  :
elif [ -n "$shape" ] && printf '%s' "$combo" | jq -e --arg s "$shape" 'has($s)' >/dev/null 2>&1; then
  combo=$(printf '%s' "$combo" | jq --arg s "$shape" '.[$s]')
else
  # No shape named and not a single combo: list what is available.
  keys=$(printf '%s' "$combo" | jq -r 'if type=="object" then keys[] | select(startswith("_")|not) else "" end')
  echo "STATUS: failed"
  echo "CHECKS: $spec_file has no top-level combo and no shape was named; available: $(echo "$keys" | tr '\n' ' ')"
  echo "CHANGED: none"
  echo "NEXT:    name a shape, e.g. combo-build-and-simulate.sh resilient $spec_file"
  exit 2
fi

name=$(printf '%s' "$combo" | jq -r '.name')
strategy=$(printf '%s' "$combo" | jq -r '.strategy')
ntargets=$(printf '%s' "$combo" | jq '.targets | length')

if [ -z "$name" ] || [ "$name" = "null" ]; then
  echo "STATUS: failed"
  echo "CHECKS: combo spec has no .name"
  echo "CHANGED: none"
  echo "NEXT:    add a name to the combo spec"
  exit 2
fi

msg="Hello"
if [ "$#" -ge 1 ]; then msg="$*"; fi

# ------------------------------------------------- 1. reuse or create
existing_id=$(curl -sS --max-time 20 "$base/api/combos" -H "$AUTH" \
  | jq -r --arg n "$name" '
      (if type=="array" then . else (.combos // .data // []) end)
      | map(select((.name? // "") == $n))
      | .[0].id? // empty')

created="no"
if [ -n "$existing_id" ]; then
  cid="$existing_id"
  action="reused existing combo"
else
  resp=$(curl -sS --max-time 30 -w '\n%{http_code}' -X POST "$base/api/combos" \
    -H "$AUTH" -H "Content-Type: application/json" \
    -d "$(printf '%s' "$combo")")
  http_code=$(printf '%s\n' "$resp" | tail -n1)
  body=$(printf '%s\n' "$resp" | sed '$d')

  case "$http_code" in
    200|201)
      cid=$(printf '%s' "$body" | jq -r '.id? // empty')
      if [ -z "$cid" ]; then
        # Some servers return the created object without a top-level id;
        # fall back to looking it up by name.
        cid=$(curl -sS --max-time 20 "$base/api/combos" -H "$AUTH" \
          | jq -r --arg n "$name" '
              (if type=="array" then . else (.combos // .data // []) end)
              | map(select((.name? // "") == $n)) | .[0].id? // empty')
      fi
      created="yes" ;;
    409)
      echo "STATUS: failed"
      echo "CHECKS: POST /api/combos -> 409 name conflict; a combo named '$name' already exists"
      echo "CHANGED: none"
      echo "NEXT:    PATCH the existing combo, or pick a new name"
      exit 1 ;;
    400)
      echo "STATUS: failed"
      echo "CHECKS: POST /api/combos -> 400; strategy '$strategy' may not be one of the 14"
      echo "CHANGED: none"
      echo "NEXT:    use a documented strategy (priority, weighted, round-robin, fill-first, least-used, cost-optimized, auto, random, strict-random, p2c, reset-aware, lkgp, context-optimized, context-relay)"
      exit 1 ;;
    *)
      echo "STATUS: failed"
      echo "CHECKS: POST /api/combos -> $http_code; body: $body"
      echo "CHANGED: none"
      echo "NEXT:    resolve the error above, then re-run"
      exit 1 ;;
  esac
  action="created combo"
fi

if [ -z "$cid" ]; then
  echo "STATUS: failed"
  echo "CHECKS: combo '$name' $action but no id could be resolved"
  echo "CHANGED: none"
  echo "NEXT:    read GET /api/combos and pass the id explicitly"
  exit 1
fi

# ------------------------------------------------- 2. dry-run the routing
# The curated member documents this as returning which provider would be
# selected AND WHY, with no actual API call made.
sim=$(curl -sS --max-time 30 -w '\n%{http_code}' -X POST "$base/api/routing/simulate" \
  -H "$AUTH" -H "Content-Type: application/json" \
  -d "$(jq -n --arg cid "$cid" --arg m "$msg" '{
         comboId: $cid,
         messages: [ { role: "user", content: $m } ]
       }')")

sim_code=$(printf '%s\n' "$sim" | tail -n1)
sim_body=$(printf '%s\n' "$sim" | sed '$d')

# ------------------------------------------------- 3. report
echo "STATUS: $([ "$sim_code" = "200" ] && echo ok || echo degraded)"
echo "CHECKS: combo '$name' (strategy=$strategy, $ntargets target(s)) $action as $cid;"
if [ "$sim_code" = "200" ]; then
  printf '        simulate -> %s\n' "$(printf '%s' "$sim_body" \
    | jq -c '{provider: (.provider // .selectedProvider // .target.provider?), model: (.model // .selectedModel // .target.model?), reason: (.reason // .why // .explanation?)}' 2>/dev/null \
    || echo "$sim_body")"
else
  echo "        simulate -> $sim_code (endpoint unavailable or path differs)"
  echo "        body: $sim_body"
fi
echo "CHANGED: $([ "$created" = "yes" ] && echo "combo '$name' created ($cid)" || echo "none (combo already existed)")"
if [ "$sim_code" = "200" ]; then
  echo "NEXT:    send one real request with model: \"$name\", then read GET /api/combos/$cid/metrics"
else
  echo "NEXT:    confirm the simulate path against GET /api/openapi/spec before relying on the dry run"
fi
