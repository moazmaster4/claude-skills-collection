#!/usr/bin/env bash
# rotate-with-grace.sh — rotate an OmniRoute API key without locking out the clients that use it.
# Derived from: omni-api-keys (create + delete are the only key endpoints; rotation is a procedure,
#               not a call) + omni-auth (a 401 from an expired/revoked key looks identical to a
#               broken server from the client's point of view).
#
# The ordering is the whole point: create -> verify -> retire. Revoking first and verifying
# second is how you lose the last working credential. See SKILL.md Mode 04.
#
# Usage:
#   OLD_KEY_ID=<key-id> ./rotate-with-grace.sh
#   OLD_KEY_ID=<key-id> DRY_RUN=1 ./rotate-with-grace.sh
#
# Requires: jq, OMNIROUTE_URL and OMNIROUTE_TOKEN exported (management token or manage-scoped key).
# Requires: OMNIROUTE_URL to be reachable — the new key is verified by doing real work with it.

set -euo pipefail

: "${OMNIROUTE_URL:?OMNIROUTE_URL is required (e.g. http://localhost:20128)}"
: "${OMNIROUTE_TOKEN:?OMNIROUTE_TOKEN is required — a session token or manage-scoped key}"
: "${OLD_KEY_ID:?OLD_KEY_ID is required — the id of the key being rotated}"

DRY_RUN="${DRY_RUN:-}"

echo "STATUS: in progress"
echo "CRED:   management surface; rotating key $OLD_KEY_ID"
echo "EXPOSURE: unknown — no-auth is irrelevant to this operation; a key rotation is required"
echo "CHANGED: (none yet)"
echo

# Step 1 — confirm the target exists. Deleting a non-existent id silently succeeds in
# too many APIs, and a typo here would retire the wrong key or none at all.
old_code=$(curl -s -o /tmp/omni-oldkey-$$.json -w '%{http_code}' \
  "$OMNIROUTE_URL/api/keys/$OLD_KEY_ID" -H "Authorization: Bearer $OMNIROUTE_TOKEN" || true)
if [ "$old_code" != "200" ]; then
  echo "STATUS: failed"
  echo "CHECKS: GET /api/keys/$OLD_KEY_ID -> $old_code"
  echo "NEXT: confirm the key id; nothing was created or revoked."
  rm -f /tmp/omni-oldkey-$$.json
  exit 1
fi
echo "CHECKS: old key $OLD_KEY_ID exists (GET -> 200)"

# Step 2 — create the replacement. Body left minimal: the members ship only the {}
# placeholder, so the server's defaults apply and scope is applied in a later PATCH.
echo "STEP 1/4: creating replacement key..."
if [ -n "$DRY_RUN" ]; then
  echo "  (dry run — skipping create)"
  NEW_ID="<dry-run>"
  NEW_VALUE="sk-dryrun"
else
  create_code=$(curl -s -o /tmp/omni-newkey-$$.json -w '%{http_code}' \
    -X POST "$OMNIROUTE_URL/api/keys" \
    -H "Authorization: Bearer $OMNIROUTE_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{}' || true)
  if [ "$create_code" != "200" ] && [ "$create_code" != "201" ]; then
    echo "STATUS: failed"
    echo "CHECKS: GET old -> 200; POST /api/keys -> $create_code"
    echo "NEXT: the replacement could not be created. The old key is untouched — this is the correct failure state."
    rm -f /tmp/omni-newkey-$$.json /tmp/omni-oldkey-$$.json
    exit 1
  fi
  # The create response is expected to carry the id and the plaintext value exactly once.
  # Both spellings are attempted because the response shape is undocumented by the members.
  NEW_ID=$(jq -r '.id // .keyId // .key_id // empty' /tmp/omni-newkey-$$.json)
  NEW_VALUE=$(jq -r '.key // .apiKey // .api_key // .secret // .plaintext // empty' /tmp/omni-newkey-$$.json)
  if [ -z "$NEW_ID" ] || [ -z "$NEW_VALUE" ]; then
    echo "STATUS: degraded"
    echo "CHECKS: POST /api/keys -> $create_code, but id/value could not be read from the response"
    echo "CHANGED: a replacement key was created; its id/value must be recovered from the dashboard"
    echo "NEXT: fetch the new key from Dashboard -> API Manager and re-run this script with the new id, or proceed manually."
    rm -f /tmp/omni-newkey-$$.json /tmp/omni-oldkey-$$.json
    exit 2
  fi
  echo "  created $NEW_ID"
fi

# Step 3 — VERIFY the replacement does real work BEFORE the old key is withdrawn.
# An inference key is proven on the proxy surface; a management key on the management surface.
# This is the step most rotations skip, and the one that prevents the lockout.
echo "STEP 2/4: verifying the replacement authenticates..."
probe_code=$(curl -s -o /dev/null -w '%{http_code}' \
  "$OMNIROUTE_URL/v1/models" -H "Authorization: Bearer $NEW_VALUE" || true)

if [ "$probe_code" != "200" ]; then
  echo "STATUS: failed"
  echo "CHECKS: replacement authenticates against /v1/models -> ${probe_code:-no response}"
  echo "CHANGED: replacement key $NEW_ID was created; old key $OLD_KEY_ID is still active and still usable"
  echo "NEXT: the replacement is not yet usable (wrong scope, or the /v1 surface is down). Fix the scope with PATCH /api/keys/$NEW_ID and re-run from STEP 2. The old key is deliberately still live."
  rm -f /tmp/omni-newkey-$$.json /tmp/omni-oldkey-$$.json
  exit 1
fi
echo "  verified — replacement reaches the proxy surface (200)"

# Step 4 — hand out the new value. The script writes it to a file rather than echoing,
# per SKILL.md rule 7: a key value is a write, not a read.
if [ -z "$DRY_RUN" ]; then
  umask 077
  printf '%s\n' "$NEW_VALUE" > "omniroute-key-$NEW_ID.txt"
  echo "STEP 3/4: wrote the new key value to omniroute-key-$NEW_ID.txt (mode 600)"
  echo "          Repoint every client at this file now. Until you do, the old key is still the live one."
else
  echo "STEP 3/4: (dry run — no key file written)"
fi

# Step 5 — retire the old key, last and only after the replacement is proven.
if [ -n "$DRY_RUN" ]; then
  echo "STEP 4/4: (dry run — old key $OLD_KEY_ID left active)"
  echo
  echo "STATUS: ok (dry run)"
  echo "NEXT: re-run without DRY_RUN once the replacement has been distributed."
  rm -f /tmp/omni-newkey-$$.json /tmp/omni-oldkey-$$.json
  exit 0
fi

echo "STEP 4/4: retiring the old key $OLD_KEY_ID..."
del_code=$(curl -s -o /dev/null -w '%{http_code}' \
  -X DELETE "$OMNIROUTE_URL/api/keys/$OLD_KEY_ID" -H "Authorization: Bearer $OMNIROUTE_TOKEN" || true)

if [ "$del_code" != "200" ] && [ "$del_code" != "204" ]; then
  echo "STATUS: degraded"
  echo "CHECKS: replacement verified (200); DELETE old -> $del_code"
  echo "CHANGED: replacement $NEW_ID created and verified; old key $OLD_KEY_ID NOT retired"
  echo "NEXT: retire the old key manually. Both keys are currently live — finish the job, do not leave it here."
  rm -f /tmp/omni-newkey-$$.json /tmp/omni-oldkey-$$.json
  exit 2
fi

rm -f /tmp/omni-newkey-$$.json /tmp/omni-oldkey-$$.json

echo
echo "STATUS: ok"
echo "CHECKS: old key existed; replacement created; replacement verified against /v1/models (200); old key revoked"
echo "CHANGED: created $NEW_ID; revoked $OLD_KEY_ID"
echo "NEXT: confirm every client read omniroute-key-$NEW_ID.txt. Any client still holding the old value now fails with 401."
