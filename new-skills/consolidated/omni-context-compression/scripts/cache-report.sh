#!/usr/bin/env bash
# cache-report.sh — read OmniRoute cache statistics, then optionally clear them.
# Merged from: omni-cache.
#
# Usage:
#   ./cache-report.sh                 # read both stats endpoints, change nothing
#   ./cache-report.sh --clear         # DELETE /api/cache        (drops cached responses)
#   ./cache-report.sh --reset-stats   # DELETE /api/cache/stats  (zeroes the counters only)
#
# Why read-before-clear: both deletes are irreversible and neither asks for confirmation, and the
# counters are the only record of what the cache was achieving. This script always prints the
# "before" numbers first, so they survive even in the destructive branches.
#
# Requires: curl, jq. Requires OMNIROUTE_BASE_URL and OMNIROUTE_API_KEY exported
# (or source env-shim.sh first).

set -euo pipefail

BASE="${OMNIROUTE_BASE_URL:-http://localhost:20128}"
AUTH=()
if [ -n "${OMNIROUTE_API_KEY:-}" ]; then
  AUTH=(-H "Authorization: Bearer $OMNIROUTE_API_KEY")
fi

# Bare-name curl without an Authorization header is only valid when the server runs with
# REQUIRE_API_KEY=false; warn rather than silently sending an unauthenticated request.
if [ "${#AUTH[@]}" -eq 0 ]; then
  echo "warning: OMNIROUTE_API_KEY is unset — continuing unauthenticated (requires REQUIRE_API_KEY=false)" >&2
fi

echo "== GET  $BASE/api/cache"
curl -sS "$BASE/api/cache" "${AUTH[@]+"${AUTH[@]}"}" | jq .

echo
echo "== GET  $BASE/api/cache/stats   (detailed statistics for all cache layers)"
curl -sS "$BASE/api/cache/stats" "${AUTH[@]+"${AUTH[@]}"}" | jq .

case "${1:-}" in
  --clear)
    echo
    echo "== DELETE $BASE/api/cache"
    echo "Dropping cached responses. Identical requests will now re-hit the provider."
    curl -sS -X DELETE "$BASE/api/cache" "${AUTH[@]+"${AUTH[@]}"}" | jq .
    ;;
  --reset-stats)
    echo
    echo "== DELETE $BASE/api/cache/stats"
    echo "Zeroing the counters only — cached entries are untouched. New measurement window starts now."
    curl -sS -X DELETE "$BASE/api/cache/stats" "${AUTH[@]+"${AUTH[@]}"}" | jq .
    ;;
  "")
    echo
    echo "No changes made. Re-run with --clear to drop cached responses,"
    echo "or --reset-stats to zero the counters for a fresh measurement window."
    ;;
  *)
    echo "usage: $(basename "$0") [--clear | --reset-stats]" >&2
    exit 1
    ;;
esac
