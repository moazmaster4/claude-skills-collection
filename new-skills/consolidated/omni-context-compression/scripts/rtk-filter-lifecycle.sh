#!/usr/bin/env bash
# rtk-filter-lifecycle.sh — inspect, validate, install, and test RTK filters, and read back
# retained raw output.
# Merged from: omni-context-rtk.
#
# Usage:
#   ./rtk-filter-lifecycle.sh config                   # GET /api/context/rtk/config
#   ./rtk-filter-lifecycle.sh list                     # filters + load diagnostics
#   ./rtk-filter-lifecycle.sh validate <file.toml>     # validate without installing
#   ./rtk-filter-lifecycle.sh install   <file.toml>    # validate and install
#   ./rtk-filter-lifecycle.sh test      <text|file>    # preview RTK compression
#   ./rtk-filter-lifecycle.sh raw       <id>           # read retained, redacted raw output
#
# CAUTION — the request bodies for /import and /test are NOT documented by the source member,
# which shows '{}' and defers to the OpenAPI spec. The field names below (content, dryRun, text)
# are INFERRED and may be rejected. Two fallbacks, in order:
#   1. GET $OMNIROUTE_BASE_URL/api/openapi/spec and read the real schema.
#   2. Use the CLI surface instead: `omniroute context-eng test`, `context-eng add`,
#      `context-eng raw-output <id>` (see the omni-cli skill, Mode 13).
#
# The right way to author a filter file is to clone a filter that is already loaded:
#   ./rtk-filter-lifecycle.sh list | jq '.filters[0]'
# …copy its shape, edit the pattern, then `validate` before you ever `install`.
#
# Requires: curl, jq. Requires OMNIROUTE_BASE_URL and OMNIROUTE_API_KEY exported.

set -euo pipefail

BASE="${OMNIROUTE_BASE_URL:-http://localhost:20128}"
AUTH=()
if [ -n "${OMNIROUTE_API_KEY:-}" ]; then
  AUTH=(-H "Authorization: Bearer $OMNIROUTE_API_KEY")
fi

post_json() {
  # $1 = route, $2 = jq filter producing the body from $TEXT/--rawfile
  local ROUTE="$1" FILTER="$2" FILE="${3:-}"
  if [ -n "$FILE" ] && [ -f "$FILE" ]; then
    jq -nc --rawfile t "$FILE" "$FILTER"
  else
    jq -nc --arg t "${TEXT:-}" "$FILTER"
  fi \
    | curl -sS -X POST "$BASE$ROUTE" "${AUTH[@]+"${AUTH[@]}"}" \
        -H "Content-Type: application/json" --data-binary @-
}

usage() {
  sed -n '2,20p' "$0" | sed 's/^# \{0,1\}//'
  exit 1
}

[ "$#" -ge 1 ] || usage
CMD="$1"; shift || true

case "$CMD" in
  config)
    curl -sS "$BASE/api/context/rtk/config" "${AUTH[@]+"${AUTH[@]}"}" | jq .
    ;;

  list)
    echo "== filters + load diagnostics"
    curl -sS "$BASE/api/context/rtk/filters" "${AUTH[@]+"${AUTH[@]}"}" | jq .
    echo
    echo "To author a new filter, clone the shape of one already loaded, e.g.:"
    echo "  $0 list | jq '.filters[0]'"
    ;;

  validate|install)
    [ "$#" -ge 1 ] || { echo "usage: $0 $CMD <file.toml>" >&2; exit 1; }
    FILE="$1"
    [ -r "$FILE" ] || { echo "error: cannot read $FILE" >&2; exit 1; }
    if [ ! -f "$FILE" ]; then echo "error: not a regular file: $FILE" >&2; exit 1; fi

    if [ "$CMD" = "validate" ]; then
      echo "== validate (no install): POST /api/context/rtk/import"
      # dryRun:true is inferred — if the server rejects it, drop the field or read the OpenAPI spec.
      post_json "/api/context/rtk/import" '{content: $t, dryRun: true}' "$FILE" | jq .
    else
      echo "== install: POST /api/context/rtk/import"
      post_json "/api/context/rtk/import" '{content: $t}' "$FILE" | jq .
      echo
      echo "Installed. Verify it loaded and check its diagnostics:"
      echo "  $0 list"
    fi
    ;;

  test)
    [ "$#" -ge 1 ] || { echo "usage: $0 test <text|file>" >&2; exit 1; }
    INPUT="$1"
    if [ -f "$INPUT" ]; then
      echo "== preview RTK on file: $INPUT"
      post_json "/api/context/rtk/test" '{text: $t}' "$INPUT" | jq .
    else
      echo "== preview RTK on literal text"
      TEXT="$INPUT" post_json "/api/context/rtk/test" '{text: $t}' | jq .
    fi
    ;;

  raw)
    [ "$#" -ge 1 ] || { echo "usage: $0 raw <id>" >&2; exit 1; }
    ID="$1"
    echo "== retained, redacted raw output for id '$ID'"
    echo "Note: the stored copy is redacted — it is an audit trail, not a byte-identical original."
    curl -sS "$BASE/api/context/rtk/raw-output/$ID" "${AUTH[@]+"${AUTH[@]}"}" | jq .
    ;;

  *)
    echo "unknown command: $CMD" >&2
    usage
    ;;
esac
