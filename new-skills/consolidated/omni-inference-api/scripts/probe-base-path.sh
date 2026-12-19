#!/usr/bin/env bash
# probe-base-path.sh — resolve the OmniRoute REST path prefix (/api/v1 vs /v1).
#
# Resolves conflict R1 of the omni-inference-api skill. The family's generated
# (OpenAPI-derived) section documents everything under /api/v1/...; its curated
# section documents everything under /v1/... Neither could be confirmed against
# a running server, so probe instead of assuming.
#
# Exports OMNIROUTE_PREFIX for the rest of the session and prints what it found.
# Requires: curl, jq. Needs OMNIROUTE_URL set; OMNIROUTE_KEY optional (some
# servers run with REQUIRE_API_KEY=false).
#
# Usage:
#   source scripts/probe-base-path.sh
#   echo "$OMNIROUTE_PREFIX/models"

set -uo pipefail

: "${OMNIROUTE_URL:?OMNIROUTE_URL must be set, e.g. http://localhost:20128}"
AUTH=()
[ -n "${OMNIROUTE_KEY:-}" ] && AUTH=(-H "Authorization: Bearer $OMNIROUTE_KEY")

code() { curl -s -m 5 -o /dev/null -w '%{http_code}' "$@"; }
body() { curl -s -m 8 "$@"; }

echo "== OmniRoute gateway probe: $OMNIROUTE_URL =="

# 0. Is anything listening, and is it OmniRoute?
ROOT=$(code "${AUTH[@]}" "$OMNIROUTE_URL/api/v1")
if [ "$ROOT" = "000" ]; then
  echo "FAIL  nothing is listening at $OMNIROUTE_URL (connection refused)."
  echo "      Start the server (omni-cli skill, Mode 01) or fix OMNIROUTE_URL."
  echo "STATUS: failed"
  return 1 2>/dev/null || exit 1
fi
if [ "$ROOT" = "401" ]; then
  echo "WARN  got 401 — OMNIROUTE_KEY is missing or wrong; continuing, but"
  echo "      every authenticated probe below will report 401 rather than 200."
fi

# 1. The openapi spec lives under /api in every member that mentions it.
SPEC=$(code "${AUTH[@]}" "$OMNIROUTE_URL/api/openapi/spec")
echo "  /api/openapi/spec                 -> $SPEC"

# 2. The two candidate prefixes for the model listing.
API_MODELS=$(code "${AUTH[@]}" "$OMNIROUTE_URL/api/v1/models")
V1_MODELS=$(code "${AUTH[@]}" "$OMNIROUTE_URL/v1/models")
echo "  /api/v1/models                    -> $API_MODELS"
echo "  /v1/models                        -> $V1_MODELS"

PREFIX=""
if [ "$API_MODELS" = "200" ]; then
  PREFIX="/api/v1"
elif [ "$V1_MODELS" = "200" ]; then
  PREFIX="/v1"
else
  echo "FAIL  neither prefix answered 200 for the model listing"
  echo "      (/api/v1 -> $API_MODELS, /v1 -> $V1_MODELS)."
  echo "      If both are 401, fix OMNIROUTE_KEY and re-run."
  echo "STATUS: failed"
  return 1 2>/dev/null || exit 1
fi
export OMNIROUTE_PREFIX="$PREFIX"
echo "  => OMNIROUTE_PREFIX=$PREFIX"

# 3. Curated-only paths — the ones that appear in the curated section but not in
#    the OpenAPI-derived route list. Confirm them now or stop trusting them.
echo "== curated-only paths (verify before relying on them) =="
for p in /v1/models/image /v1/models/tts /v1/models/stt /v1/models/embedding /v1/models/web \
         /v1/web/search /v1/web/fetch /v1/images/edits /v1/images/variations; do
  C=$(code "${AUTH[@]}" "$OMNIROUTE_URL$p")
  case "$C" in
    200|401|403|405) NOTE="reachable" ;;
    404)             NOTE="NOT present on this server" ;;
    *)               NOTE="unexpected" ;;
  esac
  printf '  %-32s -> %s  (%s)\n' "$p" "$C" "$NOTE"
done

# 4. The other surfaces this family documents.
echo "== other surfaces =="
AGENT=$(code "${AUTH[@]}" "$OMNIROUTE_URL/.well-known/agent.json")
MCP_SSE=$(code "${AUTH[@]}" "$OMNIROUTE_URL/api/mcp/sse")
MCP_TOOLS=$(code "${AUTH[@]}" "$OMNIROUTE_URL/api/mcp/tools")
WS=$(code "${AUTH[@]}" "$OMNIROUTE_URL/api/v1/ws?handshake=1")
printf '  %-32s -> %s\n' "/.well-known/agent.json (A2A card)" "$AGENT"
printf '  %-32s -> %s\n' "/api/mcp/sse (MCP SSE transport)" "$MCP_SSE"
printf '  %-32s -> %s\n' "/api/mcp/tools (MCP tool ground truth)" "$MCP_TOOLS"
printf '  %-32s -> %s\n' "/api/v1/ws?handshake=1 (WS descriptor)" "$WS"

# 5. A2A skill list from the Agent Card — the authoritative list (resolves R5).
if [ "$AGENT" = "200" ]; then
  echo "== A2A skills advertised by the Agent Card =="
  body "${AUTH[@]}" "$OMNIROUTE_URL/.well-known/agent.json" \
    | jq -r '.skills[]? | "  - \(.id // .name // .skillId // "?")"' 2>/dev/null \
    || echo "  (card parsed, but no .skills[] array — inspect it directly)"
fi

# 6. MCP tool count from the server, to replace the contradictory numbers (R4).
if [ "$MCP_TOOLS" = "200" ]; then
  echo "== MCP tools reported by the server =="
  COUNT=$(body "${AUTH[@]}" "$OMNIROUTE_URL/api/mcp/tools" | jq 'if type=="array" then length elif .tools then (.tools|length) else empty end' 2>/dev/null)
  [ -n "$COUNT" ] && echo "  server reports $COUNT tools (frontmatter says 37; body says 13 scopes; table lists 26 — trust the server)"
fi

echo
echo "STATUS: ok"
echo "NEXT: use \$OMNIROUTE_PREFIX for REST calls, e.g."
echo "      curl \$OMNIROUTE_URL\$OMNIROUTE_PREFIX/chat/completions ..."
