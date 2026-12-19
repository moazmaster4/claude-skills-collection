#!/usr/bin/env bash
# device-diff.sh — snapshot a key's device fingerprints and report what is new since last run.
# Derived from: omni-api-keys, /api/keys/{id}/devices.
#
# Why this exists: the device tracker is IN-MEMORY, per the member's own description, so a
# server restart silently erases the entire fingerprint history. Persistent detection therefore
# requires you to snapshot it yourself. This script is that snapshot, plus the diff.
#
# What the data can and cannot do: fingerprints are a masked IP + User-Agent pair. That is
# enough to tell two devices apart, not enough to geolocate, block, or build an IP allowlist —
# the member states IPs are masked before storage and the route never sees the raw client IP.
# Treat an unknown fingerprint as grounds for rotation (SKILL.md Mode 04), not as an identity.
#
# Usage:
#   KEY_ID=<key-id> ./device-diff.sh                       # first run = baseline, later runs = diff
#   KEY_ID=<key-id> STATE_DIR=./device-state ./device-diff.sh
#
# Requires: jq, OMNIROUTE_URL and OMNIROUTE_TOKEN exported (management token or manage-scoped key).

set -euo pipefail

: "${OMNIROUTE_URL:?OMNIROUTE_URL is required (e.g. http://localhost:20128)}"
: "${OMNIROUTE_TOKEN:?OMNIROUTE_TOKEN is required — a session token or manage-scoped key}"
: "${KEY_ID:?KEY_ID is required}"

STATE_DIR="${STATE_DIR:-./device-state}"
mkdir -p "$STATE_DIR"

NOW=$(date -u +%Y%m%dT%H%M%SZ)
CUR="$STATE_DIR/devices-$KEY_ID-$NOW.json"
PREV="$STATE_DIR/devices-$KEY_ID-latest.json"

code=$(curl -s -o "$CUR" -w '%{http_code}' \
  "$OMNIROUTE_URL/api/keys/$KEY_ID/devices" -H "Authorization: Bearer $OMNIROUTE_TOKEN" || true)

if [ "$code" != "200" ]; then
  echo "STATUS: failed"
  echo "CHECKS: GET /api/keys/$KEY_ID/devices -> ${code:-no response}"
  echo "CRED:   management surface"
  echo "NEXT: a $code here usually means the token lacks the manage scope, or the key id is wrong. See SKILL.md R6."
  rm -f "$CUR"
  exit 1
fi

# The response shape is undocumented by the members (their payloads are all the placeholder {}).
# Accept an array, or an object wrapping one under several plausible keys, and otherwise say so.
shape=$(jq -r 'if type == "array" then "array" else (.devices // .data // .items | if type == "array" then "wrapped" else "unknown" end) end' "$CUR" 2>/dev/null || echo "unparsed")

if [ "$shape" = "unknown" ] || [ "$shape" = "unparsed" ]; then
  echo "STATUS: degraded"
  echo "CHECKS: GET /api/keys/$KEY_ID/devices -> 200, but the response body was not a recognised device list"
  echo "CHANGED: saved the raw response to $CUR — diff it manually against $PREV"
  echo "NEXT: consult GET /api/openapi/spec for the real schema and adjust this script."
  exit 2
fi

list() {
  # Emit one canonical "maskedIP | userAgent" line per device, sorted, so that ordering
  # never produces a false diff.
  jq -r '
    (if type == "array" then . else (.devices // .data // .items) end)[]
    | [ (.ip // .maskedIp // .masked_ip // .clientIp // "?"),
        (.userAgent // .user_agent // .ua // "?") ]
    | join(" | ")
  ' "$1" | sort -u
}

current_count=$(list "$CUR" | wc -l | tr -d ' ')

if [ ! -f "$PREV" ]; then
  # First run: baseline only. Diffing against nothing would report every device as new,
  # which is true but useless — the operator cannot act on "devices exist".
  cp "$CUR" "$PREV"
  echo "STATUS: ok"
  echo "CHECKS: GET /api/keys/$KEY_ID/devices -> 200; baseline snapshot taken ($current_count device(s))"
  echo "CHANGED: wrote baseline $PREV"
  echo "NEXT: re-run after a change window or a server restart. New fingerprints on the next run are the signal."
  exit 0
fi

new=$(comm -13 <(list "$PREV") <(list "$CUR"))
gone=$(comm -23 <(list "$PREV") <(list "$CUR"))
new_count=$(printf '%s' "$new" | grep -c . || true)
gone_count=$(printf '%s' "$gone" | grep -c . || true)

# The tracker is in-memory. A server restart empties it, which is indistinguishable from
# "nobody used this key" — and if we advanced the baseline to the empty list, the pre-restart
# devices would be silently written off. Detect the wipe instead and keep the old baseline.
prev_count=$(list "$PREV" | wc -l | tr -d ' ')
if [ "$current_count" -eq 0 ] && [ "$prev_count" -gt 0 ]; then
  cp "$CUR" "$STATE_DIR/devices-$KEY_ID-wiped-$NOW.json"
  echo "STATUS: degraded"
  echo "CHECKS: GET /api/keys/$KEY_ID/devices -> 200 but EMPTY; previous snapshot held $prev_count device(s)"
  echo "CHANGED: wiped snapshot archived to devices-$KEY_ID-wiped-$NOW.json; baseline $PREV deliberately RETAINED"
  echo
  echo "TRACKER WIPED — the in-memory device history is gone, almost certainly from a server restart."
  echo "  Previous devices (still your reference baseline):"
  list "$PREV" | sed 's/^/  /'
  echo
  echo "NEXT: do not treat this as clean. The window between the last snapshot and now is unauditable —"
  echo "      any key active across the restart has history this diff cannot see. If that is a concern,"
  echo "      rotate the key under Mode 04."
  exit 0
fi

cp "$CUR" "$PREV"

echo "STATUS: ok"
echo "CHECKS: GET /api/keys/$KEY_ID/devices -> 200; $current_count device(s) now, diffed against previous snapshot"
echo "CHANGED: baseline advanced to $PREV (read-only against the server)"
echo
if [ "$new_count" -gt 0 ]; then
  echo "NEW DEVICES ($new_count) — each is a candidate compromise signal:"
  printf '%s\n' "$new" | sed 's/^/  /'
  echo
fi
if [ "$gone_count" -gt 0 ]; then
  echo "DEPARTED DEVICES ($gone_count) — informational only:"
  printf '%s\n' "$gone" | sed 's/^/  /'
  echo
fi

if [ "$new_count" -eq 0 ] && [ "$gone_count" -eq 0 ]; then
  echo "NEXT: none — device set is unchanged."
elif [ "$new_count" -gt 0 ]; then
  echo "NEXT: identify each new fingerprint. Unrecognised means rotate the key under Mode 04 (create -> verify -> retire);"
  echo "      confirmed exfiltration means revoke immediately and accept the client outage."
else
  echo "NEXT: none — devices only left; no new exposure."
fi
