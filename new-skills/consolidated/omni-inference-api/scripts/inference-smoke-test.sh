#!/usr/bin/env bash
# inference-smoke-test.sh — one request per OmniRoute capability.
#
# Source: omni-inference (curated). Walks the discover -> call -> verify shape
# the skill prescribes for each capability, so you can confirm a gateway is
# wired up end to end instead of only testing chat.
#
# Requires: curl, jq. Needs OMNIROUTE_URL and OMNIROUTE_KEY set.
# Uses OMNIROUTE_PREFIX from scripts/probe-base-path.sh if it is in the
# environment; otherwise resolves the prefix itself.
#
# Each step is independently skippable via env vars, so a gateway that only has
# a chat provider configured does not fail the whole run:
#   SKIP_IMAGE=1 SKIP_TTS=1 scripts/inference-smoke-test.sh
#
# Model ids used here are examples of SHAPE, not recommendations. The script
# picks the first model the server actually advertises for each kind.

set -uo pipefail

: "${OMNIROUTE_URL:?OMNIROUTE_URL must be set, e.g. http://localhost:20128}"
: "${OMNIROUTE_KEY:?OMNIROUTE_KEY must be set}"
AUTH=(-H "Authorization: Bearer $OMNIROUTE_KEY")

# Resolve the prefix if the probe script has not already exported it.
if [ -z "${OMNIROUTE_PREFIX:-}" ]; then
  if [ "$(curl -s -m 5 -o /dev/null -w '%{http_code}' "${AUTH[@]}" "$OMNIROUTE_URL/api/v1/models")" = "200" ]; then
    OMNIROUTE_PREFIX="/api/v1"
  else
    OMNIROUTE_PREFIX="/v1"
  fi
fi
echo "== prefix: $OMNIROUTE_PREFIX =="

PASS=0; FAIL=0
ok()   { echo "  ok    $1"; PASS=$((PASS+1)); }
bad()  { echo "  FAIL  $1"; echo "        $2"; FAIL=$((FAIL+1)); }

# Pick the first model the server advertises, falling back to the documented id.
first_model() { # $1 = kind, $2 = fallback id
  local KIND="$1" FALLBACK="$2" M
  M=$(curl -s -m 10 "${AUTH[@]}" "$OMNIROUTE_URL$OMNIROUTE_PREFIX/models/$KIND" 2>/dev/null \
        | jq -r '.data[0].id // empty' 2>/dev/null)
  [ -n "$M" ] && printf '%s' "$M" || printf '%s' "$FALLBACK"
}

echo "== 1. model discovery =="
MODELS=$(curl -s -m 10 "${AUTH[@]}" "$OMNIROUTE_URL$OMNIROUTE_PREFIX/models")
if printf '%s' "$MODELS" | jq -e '.data | length > 0' >/dev/null 2>&1; then
  ok "catalog reachable, $(printf '%s' "$MODELS" | jq '.data | length') models"
  printf '        first: %s\n' "$(printf '%s' "$MODELS" | jq -r '.data[0].id')"
else
  bad "model catalog" "got: $(printf '%s' "$MODELS" | head -c 200)"
fi

echo "== 2. chat completion (OpenAI format) =="
CHAT_MODEL=$(first_model chat claude-opus-4-7)
CHAT=$(curl -s -m 60 -X POST "$OMNIROUTE_URL$OMNIROUTE_PREFIX/chat/completions" \
  "${AUTH[@]}" -H "Content-Type: application/json" \
  -d "$(jq -nc --arg m "$CHAT_MODEL" '{model:$m, messages:[{role:"user", content:"Reply with the single word: ok"}]}')")
if printf '%s' "$CHAT" | jq -e '.choices[0].message.content' >/dev/null 2>&1; then
  ok "chat ($CHAT_MODEL) -> $(printf '%s' "$CHAT" | jq -r '.choices[0].message.content | .[0:40]')"
else
  bad "chat ($CHAT_MODEL)" "$(printf '%s' "$CHAT" | jq -c '.error // .' 2>/dev/null | head -c 200)"
fi

echo "== 3. embeddings =="
if [ "${SKIP_EMBED:-0}" != "1" ]; then
  EMB_MODEL=$(first_model embedding text-embedding-3-large)
  EMB=$(curl -s -m 60 -X POST "$OMNIROUTE_URL$OMNIROUTE_PREFIX/embeddings" \
    "${AUTH[@]}" -H "Content-Type: application/json" \
    -d "$(jq -nc --arg m "$EMB_MODEL" '{model:$m, input:["one","two"], encoding_format:"float"}')")
  if printf '%s' "$EMB" | jq -e '.data[0].embedding | length > 0' >/dev/null 2>&1; then
    ok "embeddings ($EMB_MODEL) -> $(printf '%s' "$EMB" | jq '.data | length') vectors, $(printf '%s' "$EMB" | jq '.data[0].embedding | length') dims"
  else
    bad "embeddings ($EMB_MODEL)" "$(printf '%s' "$EMB" | jq -c '.error // .' 2>/dev/null | head -c 200)"
  fi
else
  echo "  skip  embeddings (SKIP_EMBED=1)"
fi

echo "== 4. text-to-speech =="
if [ "${SKIP_TTS:-0}" != "1" ]; then
  TTS_MODEL=$(first_model tts tts-1)
  if curl -s -m 60 -X POST "$OMNIROUTE_URL$OMNIROUTE_PREFIX/audio/speech" \
       "${AUTH[@]}" -H "Content-Type: application/json" \
       -d "$(jq -nc --arg m "$TTS_MODEL" '{model:$m, input:"OmniRoute smoke test.", voice:"alloy", response_format:"mp3"}')" \
       --output /tmp/omni-tts.mp3 -w '%{http_code}' | grep -q '^200'; then
    ok "tts ($TTS_MODEL) -> $(wc -c < /tmp/omni-tts.mp3) bytes of audio"
  else
    bad "tts ($TTS_MODEL)" "non-200 status; voices are per-model — check /models/tts"
  fi
else
  echo "  skip  tts (SKIP_TTS=1)"
fi

echo "== 5. image generation =="
if [ "${SKIP_IMAGE:-0}" != "1" ]; then
  IMG_MODEL=$(first_model image dall-e-3)
  IMG=$(curl -s -m 90 -X POST "$OMNIROUTE_URL$OMNIROUTE_PREFIX/images/generations" \
    "${AUTH[@]}" -H "Content-Type: application/json" \
    -d "$(jq -nc --arg m "$IMG_MODEL" '{model:$m, prompt:"a red bicycle on a wet street", n:1, size:"1024x1024"}')")
  if printf '%s' "$IMG" | jq -e '.data[0] | has("url") or has("b64_json")' >/dev/null 2>&1; then
    ok "image ($IMG_MODEL) -> $(printf '%s' "$IMG" | jq '.data | length') result(s)"
  else
    bad "image ($IMG_MODEL)" "$(printf '%s' "$IMG" | jq -c '.error // .' 2>/dev/null | head -c 200)"
  fi
else
  echo "  skip  image (SKIP_IMAGE=1)"
fi

echo "== 6. web search (tool surface) =="
if [ "${SKIP_WEB:-0}" != "1" ]; then
  WEB=$(curl -s -m 60 -X POST "$OMNIROUTE_URL$OMNIROUTE_PREFIX/web/search" \
    "${AUTH[@]}" -H "Content-Type: application/json" \
    -d '{"model":"tavily/search","query":"OmniRoute","max_results":3}')
  if printf '%s' "$WEB" | jq -e '.results[0].url' >/dev/null 2>&1; then
    ok "web search -> $(printf '%s' "$WEB" | jq '.results | length') results"
  else
    bad "web search" "$(printf '%s' "$WEB" | jq -c '.error // .' 2>/dev/null | head -c 200)"
  fi
else
  echo "  skip  web search (SKIP_WEB=1)"
fi

echo
echo "STATUS: $([ "$FAIL" -eq 0 ] && echo ok || echo degraded)"
echo "CHECKS: passed=$PASS failed=$FAIL"
echo "NEXT:   $([ "$FAIL" -eq 0 ] && echo 'none — every configured capability answers' || echo 'inspect the FAIL lines above; each names the model it tried')"
