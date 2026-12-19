---
name: omni-db-backups
description: Decide when and how to back up, restore, and recover the OmniRoute SQLite database and configuration. Covers snapshot strategy, retention, encryption-key continuity, scheduled backups, restore verification, offline SQLite repair, and the sync-vs-backup distinction. Use when the user says back up OmniRoute, restore OmniRoute, snapshot the router database, backup before an update or key rotation, lost STORAGE_ENCRYPTION_KEY, corrupt SQLite database, or how long to keep backups.
version: 1.0.0
metadata:
  family: omni-db-backups
  domain: devtools
  product: omniroute
  members_read:
    - /root/.claude/skills/omni-db-backups/SKILL.md
  siblings:
    - name: omni-cli
      path: /root/skills_merged/omni-cli/SKILL.md
      owns: "the `omniroute` CLI / REST command reference, including exact `backup`, `restore`, `sync` flags"
    - name: omni-sync-cloud
      path: /root/.claude/skills/omni-sync-cloud/SKILL.md
      owns: "cloud worker auth and remote sync targets (REST surface, largely unmapped)"
  generated_stub: true
---

<!-- Consolidated from a generator-produced stub. The member advertised capabilities it did not document;
     this file supplies the decision logic and marks every unverified claim. Command flags live in omni-cli. -->

## When to use

Use this skill for the **judgement** behind OmniRoute data protection:

- "Back up OmniRoute before I update / rotate keys / reconfigure providers."
- "Restore OmniRoute to yesterday's state" / "roll back a bad change."
- "How long should I keep backups?" / "Set up a backup schedule."
- "My backups go to the cloud — is that safe? What about the encryption key?"
- "The database won't open / `doctor` says SQLite is incompatible / I think the DB is corrupt."
- "I lost `STORAGE_ENCRYPTION_KEY` — what do I do?"
- "Move my OmniRoute setup to a new machine" (decide *bundle* vs *snapshot*).
- "Prove the backup actually works."

**Do not use** this skill for:

- Exact CLI flag reference, subcommand syntax, or the REST API → **`omni-cli`** owns that. This skill names commands only to anchor a decision; verify flags there.
- Provider OAuth, tunnels, MCP, pricing, evals, compression → other `omni-*` skills.
- A router that is not `omniroute` — confirm with `omniroute --version` first.

## Scope of what is protected

A backup is only useful if it can restore **identity**, not just files. OmniRoute stores:

1. **Configuration** — providers, routing combos, fallback chains, context-engineering and compression settings, policies.
2. **The SQLite database** — provider connections, API keys and OAuth tokens held as **encrypted columns**, sessions, audit and usage records. Default on-disk location group: `~/.omniroute/` (backups land in `~/.omniroute/backups/`).
3. **The encryption key** — `STORAGE_ENCRYPTION_KEY` (in `.env`). The DB columns are ciphertext without it.

> **The single point of failure is not the database — it is the key.** A perfectly replicated, encrypted, cloud-backed-up database restores to a brick if `STORAGE_ENCRYPTION_KEY` is gone. Key continuity is a first-class backup concern, not an afterthought (see D8).

## Modes

Five modes. They are not competing implementations — they answer five different questions.

### Mode A — Pre-flight snapshot (before anything destructive)

**Question:** "I am about to change something; how do I make it reversible?"

Trigger on: version `update`, `providers rotate`, `sync import`, `policy import`, `reset-encrypted-columns --force`, any schema/migration work, and any command you have not run before.

1. `omniroute doctor --json` — abort the change if any check is `fail`. A sick instance backed up gives you a sick backup.
2. Take a named snapshot *now*, before the change, while the instance is still healthy.
3. Record the manifest entry (see Output format) with `scope: pre-flight` and the reason.
4. Proceed with the change. If it goes wrong, Mode E restores to the snapshot you just took.

Rule: **the snapshot must precede the change, not follow the failure.** A post-mortem backup captures the broken state.

### Mode B — Scheduled rolling snapshots

**Question:** "How do I keep continuous protection without thinking about it?"

1. Enable a schedule with a cron expression, plus cloud offsite, encryption, and a retention count.
2. Apply the retention arithmetic in **D5** so the window covers your realistic "discovered-too-late" interval.
3. Verify the schedule actually ran — see **D6**. A cron on a sleeping laptop is a silent no-op.
4. Keep one out-of-window offline copy (D5) that retention cannot age out.

Rule: **schedule + no staleness check = assumed protection.** Verify cadence, do not trust it.

### Mode C — Migration bundle (sync, not backup)

**Question:** "How do I reproduce this setup on another machine?"

Use a **sync bundle** (export → import/push/pull), not a snapshot:

- **Backup/snapshot** answers *"restore this machine to a past state"* — a recovery primitive, taken on a schedule, opaque archive.
- **Sync bundle** answers *"reproduce this config over there"* — a migration primitive, taken on demand, selective by include list, mergeable on import (`--merge` vs `--replace`), and safely previewable with `--dry-run`.

Rule: **never substitute one for the other.** A bundle is not a point-in-time recovery image (it may be partial by include list and merged on arrival); a snapshot is not a migration tool (it is whole-state, and restoring it onto a differently-configured machine clobbers that machine).

For anything crossing a trust boundary, prefer the secret-stripping export option (see D3) and re-enter credentials at the destination.

### Mode D — Offline SQLite recovery (server will not start)

**Question:** "The CLI or server cannot run at all; how do I rescue the database?"

This mode operates on the raw SQLite file and uses only the SQLite engine — it is the fallback when Mode A/B/E cannot run. It is standard SQLite practice, not an OmniRoute-specific feature.

**Order of operations — diagnose before touching anything:**

1. **Work on a copy, never on the live file.** Copy the DB aside first; all repair below runs against the copy.
2. **Check integrity, read-only:**
   ```bash
   sqlite3 copy.db "PRAGMA integrity_check;"
   sqlite3 copy.db "PRAGMA quick_check;"      # faster, shallower
   ```
   `ok` → the file is structurally sound; look elsewhere (key, permissions, native binary).
3. **Native-binary failure** (matches `doctor` reporting "native binary fail" or "SQLite incompatible"): rebuild the binding rather than repairing data:
   ```bash
   npm rebuild better-sqlite3      # run in the OmniRoute app directory
   ```
4. **Take a consistent copy of a live DB** — do **not** `cp` a running WAL-mode database in place:
   ```bash
   sqlite3 live.db ".backup 'rescue.db'"          # online backup API; safe vs a live writer
   # or
   sqlite3 live.db "VACUUM INTO 'rescue.db';"      # compacted consistent copy
   ```
   Acceptable second best when the writer can be paused: `PRAGMA wal_checkpoint(TRUNCATE);` *then* copy.
5. **Salvage a corrupt file** (SQLite >= 3.29):
   ```bash
   sqlite3 corrupt.db ".recover" > salvage.sql     # or: .recover into a fresh db
   sqlite3 fresh.db < salvage.sql
   ```
   Then `PRAGMA integrity_check;` on `fresh.db`.
6. **Lost `STORAGE_ENCRYPTION_KEY`** — the DB is intact but unreadable. There is no decryption path; the remedy is destructive and documented in **D8**.

Rule: **integrity_check before repair, always.** Running `.recover` on a healthy file out of habit produces a subtly different file for no benefit.

### Mode E — Restore and verify

**Question:** "Roll it back — and prove it worked."

1. **Take a safety snapshot of the current live state first** (D4). Restoring is itself destructive.
2. Compare timestamps: confirm the candidate backup predates the damage but postdates the last known-good state.
3. Restore (interactive picker, or by backup id with `--list` then a confirmable restore).
4. **Verify** against the recorded expected state (D7): provider list, combo definitions, a live request through a provider, and `doctor` all clean.
5. Record `restore_tested` in the manifest.

Rule: **a restore that was never verified is an assumption, not a backup.**

## Decision rules (conflict resolutions)

These resolve tensions found inside the member skill and between the member and its siblings.

### D1 — `backup` bare vs `backup create` parameterised
The curated surface documents bare `omniroute backup` (one-shot, default path `~/.omniroute/backups/`) *and* `backup create --name --cloud --encrypt --key-file --exclude --retention`. These are **not** competing implementations: bare is the shorthand, `create` is the explicit form.

**Rule (high):** Use bare `backup` for interactive pre-flight snapshots. Use `create` for anything scheduled, offsite, or scripted, because a scheduled job must pin its own name, retention, and encryption rather than inherit whatever defaults happen to be live.

### D2 — `backup status` shares the flag list of `backup create`
**Rule (medium, matches sibling R10):** the shared flags are **filters**, not mutators — they scope the status query (to a name, a retention window) and do not write. Never add `--encrypt` to a `status` call expecting it to encrypt existing archives.

### D3 — Excludes must never reach identity data
`--exclude <pattern>` is a footgun: excluding a logs or cache table is harmless; excluding a credentials or connections table produces a backup that restores to a router with no providers.

**Rule (high):** `--exclude` is for caches, transient logs, and telemetry **only**. Never exclude identity/credential/session tables from a *backup*. Secret stripping belongs to the **export-for-sharing** path (the `--no-secrets` style option on config export), which is a different artifact with a different purpose — and never to a recovery backup.

### D4 — Restore is destructive; snapshot before you restore
**Rule (high):** immediately before any restore, take a fresh snapshot of the *current* state labelled `scope: pre-restore`. If the restore targets the wrong backup, the pre-restore snapshot is the only way back to "the mess I at least had".

### D5 — Retention arithmetic
`--retention <n>` bounds how many snapshots survive. A short retention plus a slowly-detected corruption (bad migration noticed on day 9, retention = 7 daily) destroys every good copy.

**Rule (high):** set retention so that `n × cadence >= 2× your realistic detection delay`, **and** keep at least one copy that retention cannot reach — a monthly local archive plus one cloud/offsite copy. Adapted 3-2-1: **3** copies (live + local snapshot + offsite), **2** different locations/media, **1** offline or retention-immune.

### D6 — A schedule that never ran is not a schedule
**Rule (medium):** after enabling a schedule, confirm execution within the first cadence interval via `backup status`, and put a staleness check in routine maintenance. If the most recent backup is older than `cadence × 1.5`, treat protection as down and take a manual Mode A snapshot.

### D7 — Backups are assumptions until restored
**Rule (high):** verify on a defined cadence (a scratch instance, or at minimum a `--list` + integrity probe of the archive). Record the verification date in the manifest. An encrypted, cloud-replicated, retention-managed archive that has never been restored is a hypothesis.

### D8 — Key continuity is the real backup
`STORAGE_ENCRYPTION_KEY` in `.env` decrypts the credential columns. Losing it makes a pristine database worthless.

**Rule (high):**
- Back up the key **separately** from the database backup, in a secret store / password manager / separate volume — never inside `~/.omniroute/backups/` or the same archive.
- `--cloud` **must** imply encryption of the archive (see D9); otherwise you are uploading provider API keys in recoverable form.
- If the key is truly lost, the documented last resort is `reset-encrypted-columns --force`, which **nulls out the encrypted credential columns** so they can be re-entered. Use it only then: it destroys those credentials deliberately, and it is not a way to "fix" a healthy database.
- Confirm the key is healthy before relying on any restore: `doctor` flags a missing `STORAGE_ENCRYPTION_KEY`.

### D9 — Encryption that travels with the ciphertext is not encryption
**Rule (high):** if `--key-file` points inside the backup directory (or the same volume, or the same cloud bucket), the encryption protects nothing. The key file must be **off-path** — different volume, secret store, or at minimum a different directory tree — and it must itself be in the key-continuity plan from D8.

### D10 — "Incremental" is not implemented anywhere
The member's description advertises *"export, import, and incremental snapshot strategies"*, and `cli-backup-sync` repeats *"trigger incremental snapshots"*. **No incremental command, flag, or endpoint is documented in any skill**, and the member's own endpoint section reads *"No endpoints mapped for this area yet."*

**Rule (low confidence in the claim, high confidence in the workaround):** treat "incremental" as unverified. Achieve the *intent* — bounded cost, bounded restore time, no reliance on a single ancient full backup — with:
1. **Rolling full snapshots + retention** (Mode B) — snapshot size is bounded by config+DB size, which is small for a router, so full-each-time is cheap.
2. **Differential by inspection** — `sync diff` between source and target to see what actually changed before pushing a bundle.
3. **Selective migration** — a sync bundle with an include list, when only part of the state needs to move.

Do not invent an incremental flag. If a future version adds one, `omniroute backup --help` is the authority, not this file.

### D11 — REST surface vs CLI surface
The member (a generated stub) authenticates via *"a valid Bearer token or session cookie"* from `POST /api/auth/login`, or `REQUIRE_API_KEY=false` for local development. The CLI surface uses `OMNIROUTE_BASE_URL` + `OMNIROUTE_API_KEY` environment variables.

**Rule (medium):** these are two different surfaces, not a contradiction — REST for programmatic callers, CLI/env for operators. **Prefer the CLI/env surface for all backup work**: backup and restore are whole-state operations that belong to the operator, and the CLI path additionally handles the local snapshot directory. Only touch the REST path if you are building automation that cannot shell out — and confirm the endpoints actually exist first (`GET /api/openapi/spec`), because this skill's own endpoint inventory is empty.

## Step-by-step procedure (general runbook)

1. **Confirm the tool and product.** `omniroute --version`. Not `omniroute`? This skill does not apply.
2. **Confirm health before protecting anything.** `omniroute doctor --json`; filter failures. A backup of a broken instance is a backup of a broken instance.
3. **Classify the task** into a mode:
   - About to change something → **A**
   - Want continuous protection → **B**
   - Reproducing config elsewhere → **C**
   - Server will not start / DB suspect → **D**
   - Rolling back → **E**
4. **Check the key.** Is `STORAGE_ENCRYPTION_KEY` present and backed up somewhere off-path (D8)? If not, fix that first — it is the highest-severity gap in the whole system.
5. **Decide excludes and retention** against D3 and D5. Default: exclude nothing identity-related; retention sized to detection delay; one out-of-window copy.
6. **Dry-run or preview where the surface supports it** (`sync import --dry-run`, `sync push --dry-run`) — never apply a bundle blind.
7. **Execute**, pinning `--name`, `--encrypt`, `--key-file` (off-path), `--retention` explicitly for anything scheduled or scripted (D1).
8. **Record the manifest** (Output format) immediately, while the facts are true.
9. **Verify** (D7): integrity probe of the archive, and a real restore test on a defined cadence.
10. **On failure, read the symptom, not the command** — see the table below.

### Failure routing

| Symptom | Meaning | Next step |
|---|---|---|
| `doctor` → `STORAGE_ENCRYPTION_KEY missing` | DB columns unreadable, not corrupt | Restore the key from its off-path store; if truly lost, `reset-encrypted-columns --force` and re-enter keys (D8) |
| `doctor` → native binary fail / SQLite incompatible | Node binding mismatch, data intact | `npm rebuild better-sqlite3` in the app directory |
| `integrity_check` returns non-`ok` | Structural corruption | Mode D step 1-5, on a copy |
| Provider keys work nowhere after restore | Key/config mismatch, or restore hit the wrong backup | Check manifest timestamps; verify key matches the backup's era |
| Backups stop appearing | Cron not firing (host asleep, schedule disabled) | D6 staleness check; take a manual Mode A snapshot now |
| Restore made it worse | Restored over live state without a safety copy | The pre-restore snapshot (D4) is your rollback; if absent, Mode D salvage |

## Output format

Every backup, restore, and verification appends one JSONL record to `~/.omniroute/backups/manifest.jsonl`. The manifest is the skill's deliverable: it is what turns "I have backups" into "I have a verified recovery position".

```json
{
  "id": "<snapshot id or name>",
  "ts": "2026-09-19T14:03:11Z",
  "mode": "pre-flight | scheduled | migration | safety | restore-test",
  "trigger": "before providers rotate | cron | manual | pre-restore",
  "scope": "config+db",
  "location": "~/.omniroute/backups/<id>",
  "offsite": true,
  "encrypted": true,
  "key_location": "off-path: <store or volume, never the backup dir>",
  "retention": 14,
  "out_of_window_copy": "monthly-local + cloud",
  "size_bytes": 1048576,
  "integrity": "ok | fail | untested",
  "restore_tested": "2026-09-01T09:00:00Z | null",
  "notes": "pre-flight before provider key rotation"
}
```

Fields that must never be null: `id`, `ts`, `mode`, `scope`, `integrity`, `restore_tested-or-explicit-null-with-a-scheduled-date`. An `integrity: untested` entry older than one verification cadence is a finding, not a record.

Report to the user as a short table: what was protected, where it is, whether it is encrypted and where the key lives, how long retention covers, and the last verified restore date.

## Bundled scripts

- `scripts/backup_guard.sh` — Mode A pre-flight in one command: health gate, named snapshot, manifest append, integrity probe. `backup_guard.sh preflight "before providers rotate"`.
- `scripts/restore_verify.sh` — Mode E: safety snapshot of live state, restore-by-id prompt, post-restore verification checklist, manifest update.

Both are defensive: they refuse to run destructive steps without the safety snapshot, and they degrade gracefully (skip the integrity probe with a warning) if `sqlite3` is not installed.

## Confidence & unverified claims

**High confidence:**
- The decision logic (D1-D9) and the mode taxonomy — internally coherent, and consistent with the curated command surface in `omni-cli`.
- The offline SQLite techniques in Mode D (`.backup`, `VACUUM INTO`, `wal_checkpoint`, `.recover`, `integrity_check`) — standard SQLite engine behaviour, independent of this product.
- `reset-encrypted-columns --force` nulls encrypted credential columns and is a lossy last resort for a lost `STORAGE_ENCRYPTION_KEY` — stated by the curated source, and the dry-run-first usage pattern is safe to recommend.
- `npm rebuild better-sqlite3` in the app directory for native-binary/SQLite-incompatible `doctor` failures — documented in two independent sources.

**Medium confidence:**
- D2 (`backup status` flags are filters, not mutators) — reasoned from the shared flag list; matches sibling resolution R10, not observed in a running binary.
- D6/D5 retention arithmetic — sound as reasoning, but the actual semantics of `--retention <n>` (count of snapshots vs days, and whether it prunes cloud copies too) is not pinned down by any source. **Confirm with `omniroute backup --help` before setting a number you depend on.**
- D11 REST-vs-CLI auth: the member's own endpoint inventory is empty, so the REST auth description may itself be a generator placeholder.

**Low confidence / treat as unverified:**
- **"Incremental snapshot strategies"** — advertised in the member and in `cli-backup-sync`, with no corresponding command, flag, or endpoint anywhere. Handled by D10; do not act as though incremental backup exists.
- **The REST API surface for this area** — the member literally says *"No endpoints mapped for this area yet."* Any backup-related endpoint you assume should be confirmed against `GET /api/openapi/spec` first.
- **Exact on-disk paths and defaults** — `~/.omniroute/backups/` comes from the curated `cli-serve` source; verify on your install, since directory layout can vary by platform and version.
- **`backup auto`** — appears in the command list without a description of how it differs from `backup enable --cron`. Do not rely on it; prefer the explicit `enable` form.

**Known gap:** no source documents a restore-time conflict-resolution policy (what happens when the live DB has newer sessions/usage rows than the backup). Assume restore is whole-state replacement, take the D4 safety snapshot, and confirm behaviour on a scratch instance before relying on it in production.
