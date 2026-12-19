#!/usr/bin/env bash
# Mode E: safety snapshot of live state -> restore -> verify -> manifest update.
# Never restores without first capturing the current state (decision rule D4).
# Usage: restore_verify.sh <backupId>
#        restore_verify.sh --list
set -euo pipefail

BACKUP_DIR="${OMNIROUTE_BACKUP_DIR:-$HOME/.omniroute/backups}"
MANIFEST="$BACKUP_DIR/manifest.jsonl"

die() { echo "restore_verify: $*" >&2; exit 1; }
require() { command -v "$1" >/dev/null 2>&1 || die "required command '$1' not found"; }

cmd_list() {
  require omniroute
  echo "== available backups =="
  omniroute backup restore --list
  echo
  echo "== manifest (most recent first) =="
  [ -f "$MANIFEST" ] && tail -n 10 "$MANIFEST" || echo "(no manifest yet — run backup_guard.sh first)"
}

cmd_restore() {
  local id="${1:-}"
  [ -n "$id" ] || die "usage: restore_verify.sh <backupId>   (use --list to see ids)"
  require omniroute

  echo "== STEP 1/4 — pre-restore SAFETY snapshot (D4) =="
  echo "Restoring overwrites live state. Capturing current state first."
  # Call our own preflight so the safety snapshot is manifest-recorded.
  if command -v "$(dirname "$0")/backup_guard.sh" >/dev/null 2>&1; then
    "$(dirname "$0")/backup_guard.sh" preflight "pre-restore safety" \
      --name "safety-$(date +%Y%m%d-%H%M%S)" \
      || die "safety snapshot failed — aborting restore (D4)"
  else
    omniroute backup create --name "safety-$(date +%Y%m%d-%H%M%S)" --encrypt \
      || die "safety snapshot failed — aborting restore (D4)"
  fi

  echo "== STEP 2/4 — confirm the target backup =="
  omniroute backup restore --list | sed -n '1,20p'
  echo
  read -r -p "Restore from '$id'? This replaces live state. Type the id again to confirm: " confirm
  [ "$confirm" = "$id" ] || die "confirmation mismatch — nothing was restored"

  echo "== STEP 3/4 — restore =="
  omniroute backup restore "$id" --yes

  echo "== STEP 4/4 — verify (D7) =="
  echo "-- doctor --"
  omniroute doctor --json | (command -v jq >/dev/null 2>&1 \
    && jq '.checks[] | select(.status!="ok") | .name' || cat) || echo "doctor: non-zero exit — INVESTIGATE"
  echo "-- config present --"
  omniroute config show >/dev/null 2>&1 && echo "config: readable" || echo "config: UNREADABLE — investigate"
  echo "-- providers --"
  omniroute providers list 2>/dev/null | sed -n '1,10p' || echo "(providers list unavailable — check manually)"
  echo
  echo "Verification incomplete until a LIVE request through a provider succeeds."
  read -r -p "Run a minimal live request now to finish verification? [y/N] " live
  if [ "$live" = "y" ] || [ "$live" = "Y" ]; then
    read -r -p "provider/model to test: " target
    omniroute chat "ping" --model "$target" >/dev/null 2>&1 \
      && echo "live request: OK — restore verified" \
      || echo "live request: FAILED — restore is NOT verified"
  fi

  local ts; ts="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  printf '{"ts":"%s","mode":"restore-test","trigger":"restore %s","restore_tested":"%s","notes":"post-restore verification"}\n' \
    "$ts" "$id" "$ts" >> "$MANIFEST" || echo "warning: could not append to $MANIFEST"
  echo "== done — manifest updated: $MANIFEST =="
}

case "${1:-}" in
  --list|-l) cmd_list ;;
  "") die "usage: restore_verify.sh <backupId>   (or --list)";;
  *) cmd_restore "$1" ;;
esac
