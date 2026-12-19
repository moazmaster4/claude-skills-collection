#!/usr/bin/env bash
# Mode A pre-flight: health gate -> named snapshot -> manifest append -> integrity probe.
# Refuses to snapshot an unhealthy instance (a backup of a broken instance is a broken backup).
# Usage: backup_guard.sh preflight "before providers rotate"
#        backup_guard.sh preflight "pre-restore safety" --name safety-$(date +%F)
set -euo pipefail

BACKUP_DIR="${OMNIROUTE_BACKUP_DIR:-$HOME/.omniroute/backups}"
MANIFEST="$BACKUP_DIR/manifest.jsonl"
DB_GUESS="${OMNIROUTE_DB:-$HOME/.omniroute/omniroute.db}"

die() { echo "backup_guard: $*" >&2; exit 1; }

require() { command -v "$1" >/dev/null 2>&1 || die "required command '$1' not found"; }

preflight() {
  local reason="${1:-manual}"; shift || true
  local name=""
  while [ $# -gt 0 ]; do
    case "$1" in
      --name) name="$2"; shift 2 ;;
      *) die "unknown argument: $1" ;;
    esac
  done
  [ -n "$reason" ] || die "usage: backup_guard.sh preflight \"reason\" [--name <name>]"

  require omniroute
  mkdir -p "$BACKUP_DIR"

  echo "== 1/4 health gate =="
  if ! omniroute doctor --json > "$BACKUP_DIR/.doctor.json" 2>/dev/null; then
    echo "FAIL: omniroute doctor reported failure(s):" >&2
    if command -v jq >/dev/null 2>&1; then
      jq '.checks[] | select(.status=="fail")' "$BACKUP_DIR/.doctor.json" >&2 || cat "$BACKUP_DIR/.doctor.json" >&2
    else
      cat "$BACKUP_DIR/.doctor.json" >&2
    fi
    die "refusing to back up an unhealthy instance; fix the failing checks first"
  fi
  echo "ok"

  echo "== 2/4 snapshot =="
  # Explicit create, not bare backup: a pre-flight must pin its own name/encryption.
  local -a create_args=(backup create --name "${name:-preflight-$(date +%Y%m%d-%H%M%S)}" --encrypt)
  # Key file must be OFF-PATH (decision rule D9): never inside the backup directory.
  if [ -n "${OMNIROUTE_KEY_FILE:-}" ]; then
    case "$OMNIROUTE_KEY_FILE" in
      "$BACKUP_DIR"/*) die "OMNIROUTE_KEY_FILE lives inside the backup dir — that is not encryption (D9)" ;;
    esac
    create_args+=(--key-file "$OMNIROUTE_KEY_FILE")
  fi
  omniroute "${create_args[@]}"

  echo "== 3/4 integrity probe =="
  local integrity="untested"
  if command -v sqlite3 >/dev/null 2>&1 && [ -f "$DB_GUESS" ]; then
    # Read-only probe on a COPY — never open the live DB for repair.
    local probe; probe="$(mktemp)"
    trap 'rm -f "$probe"' RETURN
    sqlite3 "$DB_GUESS" ".backup '$probe'" 2>/dev/null || true
    if [ -s "$probe" ]; then
      if [ "$(sqlite3 "$probe" 'PRAGMA integrity_check;' 2>/dev/null)" = "ok" ]; then
        integrity="ok"
      else
        integrity="fail"
      fi
    fi
  else
    echo "warning: sqlite3 not found or DB not at $DB_GUESS — integrity left untested" >&2
  fi
  echo "integrity: $integrity"

  echo "== 4/4 manifest =="
  local ts; ts="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  local key_loc="unspecified"
  [ -n "${OMNIROUTE_KEY_FILE:-}" ] && key_loc="off-path"
  local notes="pre-flight snapshot"
  [ -n "$name" ] && notes="named snapshot: $name"

  # Minimal JSON string escaping (inputs are operator-supplied reason/name).
  json_esc() { local s="$1"; s="${s//\\/\\\\}"; s="${s//\"/\\\"}"; printf '%s' "$s"; }

  printf '{"ts":"%s","mode":"pre-flight","trigger":"%s","scope":"config+db","location":null,"offsite":false,"encrypted":true,"key_location":"%s","integrity":"%s","restore_tested":null,"notes":"%s"}\n' \
    "$ts" "$(json_esc "$reason")" "$key_loc" "$integrity" "$(json_esc "$notes")" >> "$MANIFEST" \
    || die "could not append to $MANIFEST"
  echo "manifest: $MANIFEST"

  echo "== done =="
  echo "snapshot recorded. Next: schedule a restore test (restore_verify.sh) — a backup is an assumption until restored (D7)."
}

case "${1:-}" in
  preflight) shift; preflight "$@" ;;
  *) echo "usage: backup_guard.sh preflight \"reason\" [--name <name>]" >&2; exit 2 ;;
esac
