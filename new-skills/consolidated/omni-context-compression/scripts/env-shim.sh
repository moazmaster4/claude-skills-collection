#!/usr/bin/env bash
# env-shim.sh — map the legacy OmniRoute environment names used by the omni-* REST skills onto
# the canonical pair that the `omniroute` CLI and every modern script expect.
# Merged from: omni-cache, omni-compression, omni-context-rtk.
#
# The three source members use three different names for the same two values:
#   omni-cache, omni-context-rtk        OMNIROUTE_TOKEN
#   omni-compression (curated block)    OMNIROUTE_URL + OMNIROUTE_KEY
#   omniroute CLI (canonical)           OMNIROUTE_BASE_URL + OMNIROUTE_API_KEY
#
# Source this file — it does not execute anything:
#   source ./env-shim.sh
#
# Precedence: an explicitly set canonical variable always wins; only the legacy names are
# promoted. Nothing is overwritten, so re-sourcing is safe.

if [ -z "${OMNIROUTE_BASE_URL:-}" ]; then
  if [ -n "${OMNIROUTE_URL:-}" ]; then
    # Strip an accidental scheme mismatch: the legacy skills hardcode https:// but the server
    # defaults to plain http (see the omni-cli skill, resolution R2).
    OMNIROUTE_BASE_URL="${OMNIROUTE_URL#https://}"
    OMNIROUTE_BASE_URL="http://${OMNIROUTE_BASE_URL#http://}"
  else
    OMNIROUTE_BASE_URL="http://localhost:20128"
  fi
  export OMNIROUTE_BASE_URL
fi

if [ -z "${OMNIROUTE_API_KEY:-}" ]; then
  # OMNIROUTE_TOKEN was a single-value shorthand; it is accepted as the API key.
  OMNIROUTE_API_KEY="${OMNIROUTE_KEY:-${OMNIROUTE_TOKEN:-}}"
  export OMNIROUTE_API_KEY
fi

echo "OMNIROUTE_BASE_URL=${OMNIROUTE_BASE_URL}"
if [ -n "${OMNIROUTE_API_KEY:-}" ]; then
  echo "OMNIROUTE_API_KEY=<${#OMNIROUTE_API_KEY} chars, not printed>"
else
  echo "OMNIROUTE_API_KEY=<unset — requests will be unauthenticated>"
fi
