#!/usr/bin/env sh
# fallback-bootstrap.sh — build a fallback chain from live model availability.
#
# A fallback chain only helps if every entry in it actually resolves on a
# configured provider. This script takes a desired model name plus an ordered
# list of candidate providers, asks each one whether it really serves that
# model, and prints the chain — registering nothing unless at least two
# candidates are live.
#
# This script does NOT call POST /api/fallback/chains. The members never
# documented that payload (not even a field name), so it prints the ready
# body and the exact command to run once you have confirmed the shape in
# GET /api/openapi/spec. Inventing the payload here would be worse than
# handing it to you.
#
# Needs: curl, jq.  Export OMNIROUTE_URL and OMNIROUTE_KEY first.
#
# Source: omni-combos-routing (fallback chains) + omni-providers (provider models).

set -u

usage() {
  cat <<'EOF'
Usage:
  fallback-bootstrap.sh <model> <provider> [provider ...]

  <model>        The model id callers use directly, e.g. claude-sonnet-4-6.
                 This is the KEY of the fallback chain — it applies when a
                 client sends that model id verbatim, not through a combo.
  <provider>...  Ordered candidate providers, preferred first.

Environment:
  OMNIROUTE_URL   Base URL, e.g. http://localhost:20128
  OMNIROUTE_KEY   API key (sent as Authorization: Bearer)

Example:
  fallback-bootstrap.sh claude-sonnet-4-6 anthropic openai google

Rule of thumb (skill Mode 06): use a fallback chain when you do NOT control
the model id callers send. If you do control it, build a combo instead —
combos give you a strategy, per-target metrics and a dry run.
EOF
}

if [ "$#" -lt 2 ]; then usage; exit 2; fi

: "${OMNIROUTE_URL:?export OMNIROUTE_URL, e.g. http://localhost:20128}"
: "${OMNIROUTE_KEY:?export OMNIROUTE_KEY}"

AUTH="Authorization: Bearer $OMNIROUTE_KEY"
base="$OMNIROUTE_URL"

model="$1"; shift

# ---------------------------------------------------------------- 1. alive
alive=$(curl -s -o /dev/null --max-time 20 -w '%{http_code}' "$base/api/providers" -H "$AUTH")
if [ "$alive" != "200" ]; then
  echo "STATUS: failed"
  echo "CHECKS: GET /api/providers -> ${alive:-no response}"
  echo "CHANGED: none"
  echo "NEXT:    fix server reachability / auth before building a chain"
  exit 1
fi

# --------------------------------- 2. map each connection to its provider id
# The connection list's provider identifier may be `provider`, `providerId`
# or `type`; fall back to the connection id/name.
conns=$(curl -sS --max-time 20 "$base/api/providers" -H "$AUTH")

lookup_id() {
  # lookup_id <provider-name> -> connection id or empty
  printf '%s' "$conns" | jq -r --arg p "$1" '
    (if type=="array" then . else (.providers // .data // []) end)
    | map(select(
        ((.provider? // .providerId? // .type? // .id? // .name? // "") | tostring)
        | ascii_downcase | test($p; "i")
      ))
    | .[0].id? // empty'
}

has_model() {
  # has_model <connection-id> -> "yes" | "no" | "unknown"
  out=$(curl -sS --max-time 20 "$base/api/providers/$1/models" -H "$AUTH" 2>/dev/null)
  [ $? -ne 0 ] && { echo unknown; return; }
  hit=$(printf '%s' "$out" | jq -r --arg m "$model" '
    (if type=="array" then . else (.models // .data // []) end)
    | map(select(((.id? // .name? // .model? // "") | tostring) | test($m; "i")))
    | length')
  case "$hit" in
    ''|null|unknown) echo unknown ;;
    0) echo no ;;
    *) echo yes ;;
  esac
}

# ------------------------------------------------- 3. probe each candidate
live=""
skipped=""
unknown=""
for cand in "$@"; do
  cid=$(lookup_id "$cand")
  if [ -z "$cid" ]; then
    skipped="$skipped $cand(no connection)"
    continue
  fi
  status=$(has_model "$cid")
  case "$status" in
    yes) live="$live $cand/$cid" ;;
    no)  skipped="$skipped $cand(no model '$model')" ;;
    *)   unknown="$unknown $cand/$cid" ;;
  esac
done

# ------------------------------------------------- 4. report
live_list=$(echo "$live"  | sed 's/^ *//; s/  */ /g')
skip_list=$(echo "$skipped" | sed 's/^ *//; s/  */ /g')
unk_list=$( echo "$unknown" | sed 's/^ *//; s/  */ /g')

count=$(echo "$live_list" | tr ' ' '\n' | grep -c . 2>/dev/null || echo 0)

if [ "$count" -lt 2 ]; then
  # A one-entry "chain" is not a chain — and zero entries means the model
  # name callers use does not resolve anywhere. Both are worth saying aloud.
  echo "STATUS: degraded"
  echo "CHECKS: model '$model' -> ${count:-0} live candidate(s): ${live_list:-none}"
  echo "CHANGED: none — no chain would be useful"
  if [ "$count" = "1" ]; then
    echo "NEXT:    a single-target chain is a plain connection; add at least one more live candidate, or use a combo if you control the model id"
  else
    echo "NEXT:    check the model name spelling against GET /api/provider-models; nothing serves '$model'"
  fi
  exit 0
fi

# Build the ordered chain body. Field names are the documented-by-convention
# shape; confirm against GET /api/openapi/spec before sending.
chain_targets=$(echo "$live_list" | tr ' ' '\n' | grep . \
  | jq -R '{provider: split("/")[0], connectionId: split("/")[1]}' | jq -s '.')
body=$(jq -n --arg m "$model" --argjson t "$chain_targets" '{model: $m, fallbacks: $t}')

echo "STATUS: ok"
echo "CHECKS: model '$model' -> $count live candidate(s): $live_list"
[ -n "$skip_list" ] && echo "        excluded: $skip_list"
[ -n "$unk_list" ]  && echo "        unverified (model listing failed): $unk_list"
echo "CHANGED: none — chain NOT registered (payload undocumented)"
echo "NEXT:    confirm the shape in GET /api/openapi/spec, then run:"
echo
echo "  curl -X POST '$base/api/fallback/chains' \\"
echo "    -H 'Authorization: Bearer \$OMNIROUTE_KEY' \\"
echo "    -H 'Content-Type: application/json' \\"
echo "    -d '$body'"
