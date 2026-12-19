---
name: change-documentation
description: >-
  Track every code change with a structured, append-only record. Use when the
  user asks to document a change, create a technical change record, manage a
  change lifecycle, keep an audit trail of what changed and why, hand off
  in-progress work to a future AI session, resume work another session started,
  or retroactively document an existing project's history. Covers init, create,
  update, status, validation, session handoff, and bulk retroactive import,
  backed by a strict state machine and a JSON schema enforced on every write.
version: 2.0.0
metadata:
  family: change-documentation
  domain: engineering / docs
  category: change management / documentation
  tier: powerful
  source_member: tc-tracker (/root/.claude/skills/tc-tracker)
  bundled_assets:
    - scripts/tc_init.py
    - scripts/tc_create.py
    - scripts/tc_update.py
    - scripts/tc_status.py
    - scripts/tc_validator.py
    - references/tc-schema.md
    - references/lifecycle.md
    - references/handoff-format.md
  language: python3 (stdlib only — no pip installs)
  conventions: append-only audit trail, state-machine lifecycle, TC-NNN-MM-DD-YY-slug IDs
---

# Change Documentation

A **Technical Change (TC)** is a structured record that captures **what**
changed, **why** it changed, **who** changed it, **when** it changed, **how it
was tested**, and **where work stands** for the next session. Records live as
JSON in `docs/TC/` inside the target project, validated against a strict schema
and a state machine on every write.

The value this skill adds over a commit log is threefold: it survives session
death (the handoff block), it is queryable by state (the registry), and it is
self-auditing (the validator). A commit message is none of those.

Five stdlib-only Python scripts do the work — no `pip install`, no network, no
dependencies beyond a Python 3 interpreter:

| Script | Purpose |
|---|---|
| `scripts/tc_init.py` | Create `docs/TC/` scaffolding in a project (idempotent) |
| `scripts/tc_create.py` | Create a new TC record with a sequential ID |
| `scripts/tc_update.py` | Update fields, status, files, tests, handoff — atomic, re-validated |
| `scripts/tc_status.py` | View one TC or the whole registry |
| `scripts/tc_validator.py` | Validate a record or registry against schema + state machine |

Every script supports `--help` and `--json`, and uses exit codes `0` (ok) /
`1` (warnings) / `2` (errors).

## Scope note — what this skill is *not*

The assignment for this family named `changelog-generator` as the likely
member. That member was **already merged** as
`/root/skills_merged/changelog-generation/` (Keep a Changelog rendering from
Conventional Commits plus a commit linter). Re-merging it here would duplicate a
sibling and contradict it. The member whose assets were already staged in this
directory — five `tc_*.py` scripts plus the TC schema and handoff references —
is **`tc-tracker`**, and its own SKILL.md already draws the boundary:
> "Do NOT use this skill when the user only wants a changelog from git history
> (use `engineering/changelog-generator`)."

So: **this skill owns the per-change record.** The boundaries, all checked
against already-merged siblings:

- **`changelog-generation`** (merged) — git history → Keep a Changelog release
  notes, and commit-message linting. *Use that, not this, when the ask is
  release notes from commits.* This skill is the granular audit trail that
  *feeds* a changelog, not a renderer for one.
- **`roadmap-communication`** (merged) — owns the changelog→release-notes
  boundary and the communication layer. Its rule R3 applies here too: never
  ship a raw internal record as user-facing release notes. A TC record is an
  engineering artifact, not a customer document.
- **`release-management`** (merged) — owns release orchestration: tagging,
  artifacts, version bumps, rollback. A TC reaching `deployed` *records* that a
  change shipped; it does not perform the deploy.
- **`tech-debt-analysis`** — owns long-lived debt items. A TC is a discrete
  change with a lifecycle; debt is open-ended. Do not track debt as TCs.

## When to use

- The user asks to "track this change" or wants an audit trail for code
  modifications.
- The user wants to **hand off in-progress work to a future AI session**, or
  resume work a previous session started.
- The user needs structured change documentation that goes beyond commit
  messages — motivation, scope, affected files, test evidence, decisions.
- Onboarding an existing project and wanting **retroactive** change
  documentation for undocumented history.
- The user invokes `/tc init`, `/tc create`, `/tc update`, `/tc status`,
  `/tc resume`, or `/tc close` (see R5 — the slash command itself is not
  bundled; invoke the scripts directly).

## When NOT to use

- **The user only wants a changelog from git history** — use
  `changelog-generation`. That is a rendering job; this is a record-keeping job.
- **The change is trivial** — a typo, whitespace, formatting — and will not
  affect behavior. Filing a TC for it is noise (see anti-patterns).
- **The user wants to track tech debt items** — use `tech-debt-analysis`.
- **The artifact the user wants is customer-facing release notes** — use
  `roadmap-communication`. Read R3 above; a TC record is the wrong voice.
- **There is no project directory to store records in.** Records live at
  `{project_root}/docs/TC/`. Without a repo, there is nowhere append-only to
  put them.

## Storage layout

```
docs/TC/
├── tc_config.json          # Project settings (name, default author, categories)
├── tc_registry.json        # Master index + recomputed statistics
├── records/
│   └── TC-001-09-20-26-user-auth/
│       └── tc_record.json  # Source of truth for one change
└── evidence/
    └── TC-001/             # Log snippets, command output, screenshots
```

**TC ID convention:** `TC-NNN-MM-DD-YY-slug` — sequential number, creation date
as `MM-DD-YY`, kebab-case functionality slug. Example (generated by
`tc_create.py` on 2026-09-20): `TC-001-09-20-26-user-auth`. `NNN` never recycles,
even after a deletion — see "Cancelled work" below.

**Sub-TCs** (`TC-NNN.A`, `TC-NNN.A.1`) exist in the schema (`parent_tc`,
`sub_tcs`) but are **not creatable through the CLI** — see R4.

## Modes

### Mode 1 — Initialize tracking

```bash
python3 scripts/tc_init.py --root . --project "My Project" [--json] [--force]
```

Creates `docs/TC/`, `records/`, `evidence/`, `tc_config.json`, and
`tc_registry.json`. **Idempotent** — re-running reports "already initialized"
with current stats rather than overwriting. `--force` re-initializes while
preserving the existing registry. If `--project` is omitted, the name is
auto-detected from the directory.

The generated `tc_config.json` sets `auto_track: true` and
`default_author: "Claude"`. Note R6 (auto-tracking) and R7 (author naming)
before relying on either.

### Mode 2 — Create a change record

```bash
python3 scripts/tc_create.py \
  --root . \
  --name "user-authentication" \
  --title "Add JWT-based user authentication" \
  --scope feature \
  --priority high \
  --summary "Adds JWT login + middleware" \
  --motivation "Required for protected endpoints"
```

Required: `--name`, `--title` (5–120 chars), `--scope`, `--summary` (10+ chars),
`--motivation`. Optional: `--priority` (defaults to `medium`), `--author`,
`--session-id`, `--platform`, `--model`, `--json`.

The script generates the next sequential TC ID, creates the record directory,
writes a fully populated `tc_record.json` at status `planned` with an `R1`
creation revision, and updates the registry. Scope and priority are
closed enums — `--scope` is enforced by argparse and rejects anything outside
`feature|bugfix|refactor|infrastructure|documentation|hotfix|enhancement`.

**Always pass `--author`** using the schema's convention (`ai:claude-sonnet`,
`user:micha`). Without it the record's audit trail reads as a bare `"Claude"`,
which loses the agent-vs-human distinction the schema was designed to carry
(R7).

### Mode 3 — Update a record (the workhorse)

```bash
# Status transition (validated against the state machine)
python3 scripts/tc_update.py --root . --tc-id TC-001-09-20-26-user-auth \
  --set-status in_progress --reason "Starting implementation"

# Record affected files (repeatable; action defaults to 'modified')
python3 scripts/tc_update.py --root . --tc-id TC-001-09-20-26-user-auth \
  --add-file src/auth.py:created \
  --add-file src/middleware.py:modified

# Add a test case with its procedure and expected result
python3 scripts/tc_update.py --root . --tc-id TC-001-09-20-26-user-auth \
  --add-test "Login returns JWT for valid credentials" \
  --test-procedure "POST /login with valid credentials" \
  --test-expected "200 + token in body"

# Append handoff data for the next session
python3 scripts/tc_update.py --root . --tc-id TC-001-09-20-26-user-auth \
  --handoff-progress "JWT middleware wired up" \
  --handoff-next "Write integration tests" \
  --handoff-next "Update README" \
  --handoff-blocker "Waiting on test fixtures" \
  --handoff-context "Do not extend legacy_auth; new code goes in src/auth/"

# Freeform notes and tags (both repeatable)
python3 scripts/tc_update.py --root . --tc-id TC-001-09-20-26-user-auth \
  --note "Pair-reviewed with @micha" --tag auth --tag security
```

`--tc-id` accepts the **full ID or a unique prefix**. Every invocation appends a
sequential `R<n>` revision entry, refreshes `updated`, and re-validates against
the schema before writing **atomically** (`.tmp` file, then rename — a
crash mid-write cannot leave a half-written record).

### Mode 4 — Review status

```bash
# Single TC
python3 scripts/tc_status.py --root . --tc-id TC-001-09-20-26-user-auth

# Whole registry
python3 scripts/tc_status.py --root . --all [--json]
```

The registry summary lists every TC with status, scope, priority, and title,
plus counts by status. Useful at the start of a session to see what is open.

### Mode 5 — Validate

```bash
python3 scripts/tc_validator.py --record docs/TC/records/<TC-ID>/tc_record.json
python3 scripts/tc_validator.py --registry docs/TC/tc_registry.json
```

Enforces the schema, checks state-machine legality, verifies sequential `R<n>`
and `T<n>` IDs, and asserts approval consistency (`approved=true` requires both
`approved_by` and `approved_date` — verified firing in R2). Run it after any
out-of-band edit (see the sanctioned-edit exception in R2/R3) and before
trusting a record you did not write yourself.

### Mode 6 — Session handoff and resume

The handoff block at `session_context.handoff` is the single most important
field for AI continuity. It is what lets a new session pick up cleanly when a
previous one expires, without re-deriving context.

Write it with Mode 3's `--handoff-*` flags. Structure and field-by-field quality
rules — including good/bad examples for every field — are in
`references/handoff-format.md`. The five fields:

- `progress_summary` — what has been done, past tense, concrete
- `next_steps` — ordered, each small enough to finish in 5–15 minutes
- `blockers` — what is preventing progress *right now*
- `key_context` — decisions, gotchas, and patterns the next session must know
- `files_in_progress` — files mid-edit, with state (`editing`, `needs_review`,
  `partially_done`, `ready`)
- `decisions_made` — architectural decisions with rationale and timestamp

**The quality bar:** a handoff is good if a fresh session with no other context
can make progress within five minutes of reading the record. If the next
session has to ask "what was I doing?", the previous handoff failed.

**Resume recipe** (from `references/handoff-format.md`; the `/tc resume`
command is not bundled — R5):

1. Read `docs/TC/tc_registry.json`; find TCs with status `in_progress` or
   `blocked`.
2. Read each `tc_record.json` and display the handoff block to the user.
3. Ask: "Resume `<TC-ID>`?"
4. If yes, archive the previous `current_session` into `session_history` with an
   `ended` timestamp and a summary, then start a new `current_session`.
5. Append a revision noting the session resume, then work `next_steps` in order.

### Mode 7 — Non-blocking bookkeeping

TC tracking must not interrupt the main workflow. This is a operating rule, not
a preference:

- **Never stop to update TC records inline.** Keep coding.
- At natural milestones, **spawn a background subagent** to update the record.
- Surface questions only when genuinely needed ("This work matches no active TC
  — create one?"), and ask **once per session, not per file**.
- At session end, write a final handoff block before closing.

The delegation prompt pattern (from `references/handoff-format.md`):

> "Read `docs/TC/records/<TC-ID>/tc_record.json`. Update the handoff section
> with: progress_summary='...'; add next_step '...'; add blocker '...'. Use
> `tc_update.py` so revision history is appended. Then update `last_active` and
> write atomically."

### Mode 8 — Retroactive bulk creation

For onboarding a project with undocumented history: build a
`retro_changelog.json` (one entry per **logical change**, not per file), then
feed it to `tc_create.py` **in a loop** — one invocation per entry. Sequential
numbering is preserved across calls (verified: a second create produced
`TC-002-...` correctly).

There is **no `--batch` flag**; the member's mention of "extend the script for
batch mode" is a suggestion for future work, not a shipped feature. Group
commits by feature, not by file — one TC per logical unit.

## The state machine

```
                +-----------+
                |  planned  |
                +-----------+
                  |       ^
                  v       |
                +-------------+
        +-----> | in_progress | <-----+
        |       +-------------+       |
        |         |       |           |
        v         |       v           |
   +---------+    |  +-------------+  |
   | blocked |<---+  | implemented |  |
   +---------+       +-------------+  |
        |                  |          |
        v                  v          |
   +---------+         +--------+     |
   | planned |         | tested |-----+
   +---------+         +--------+
                            |
                            v
                       +----------+
                       | deployed |
                       +----------+
                            |
                            v
                       in_progress (rework / hotfix)
```

| From | Allowed transitions |
|---|---|
| `planned` | `in_progress`, `blocked` |
| `in_progress` | `blocked`, `implemented` |
| `blocked` | `in_progress`, `planned` |
| `implemented` | `tested`, `in_progress` |
| `tested` | `deployed`, `in_progress` |
| `deployed` | `in_progress` |

Same-status transitions are no-ops and always allowed. **Anything else is
rejected with exit 2** — verified: `in_progress -> deployed` returned
`ERROR: Invalid transition 'in_progress' -> 'deployed'. Allowed: blocked,
implemented`. The full transition table, state definitions, and recovery flows
are in `references/lifecycle.md`.

**Recovery flows** (from `references/lifecycle.md`):

- *"I committed before testing"* — status is `implemented`; write and run tests,
  set their results, then transition `implemented -> tested`.
- *"Production bug in a deployed TC"* — `deployed -> in_progress`, add a
  revision summarizing the rework, then walk forward through
  `implemented -> tested -> deployed` again.
- *"Blocked, then unblocked"* — `in_progress -> blocked` with the blockers
  recorded; on unblock, `blocked -> in_progress` and move the blockers to
  `notes`.
- *"Cancelled work"* — **there is no `cancelled` state.** Add a final revision
  ("Cancelled — reason: ..."), move to `blocked`, add a `[CANCELLED]` tag, and
  **leave the record in place**. Never delete it; history is append-only.

## Validation rules (what the tools actually enforce)

1. **State-machine adjacency** — only transitions in the table above are
   accepted; invalid ones are rejected at exit 2.
2. **Sequential IDs** — `revision_history` uses `R1, R2, R3...`; `test_cases`
   uses `T1, T2, T3...`. Gaps are flagged.
3. **Append-only history** — existing revision entries are never modified or
   deleted.
4. **Approval consistency** — `approved=true` requires both `approved_by` and
   `approved_date` (one-directional; see R2).
5. **TC ID format** — must match `TC-NNN-MM-DD-YY-slug`.
6. **Sub-TC ID format** — must match `TC-NNN.A` or `TC-NNN.A.N` (schema only;
   see R4).
7. **Atomic writes** — JSON is written to `.tmp` then renamed.
8. **Registry statistics** — recomputed on every registry write. Never edit
   them by hand.

## Conflict resolutions (decision rules)

Defects and contradictions found in the member, resolved explicitly. **R1, R2,
R3, R5, R6, and R7 were confirmed by executing the shipped scripts** against a
fresh test project, not by reading alone.

### R1 — The documented state entry conditions are NOT enforced (confirmed bug)

`references/lifecycle.md` publishes a "Required Before Moving Forward" table
claiming that `blocked` requires blockers, `implemented` requires all target
files recorded, `tested` requires a passing test case, and `deployed` requires
approval. **None of this is enforced.** Verified by execution: a record moved
`planned -> in_progress -> implemented -> tested -> deployed` with **zero files
recorded, zero test cases, and `approved: false`** — every transition accepted,
and `tc_validator.py` reported the resulting record `VALID`.

The tool enforces **adjacency only**. The documented entry conditions are
aspirational.

**Resolution:** keep using the tool as-is (the state machine's real guarantee —
no skipping phases — still holds and is valuable), and move the entry
conditions into an explicit **human/subagent review gate** in the procedure
below. Never tell a user the tool enforces them, and never assert in an audit
that a `deployed` TC was necessarily approved or tested — the record does not
prove it. **Confidence: high** (reproduced end to end).

### R2 — The documented `deployed` precondition is unreachable through the sanctioned interface (confirmed contradiction)

`tc_update.py` has **no flag for approval** — no `--approve`, no
`--approved-by`, no `--approved-date`. The member's anti-pattern table
simultaneously forbids the only alternative: *"Overwriting `tc_record.json`
directly with a text editor — use `tc_update.py`."* So the documented path to
`deployed` (approval set) is impossible, and the forbidden path is the only
way. Meanwhile `tc_validator.py` **does** enforce the rule — verified by
hand-setting `approved: true` with no approver, which produced two validation
errors and exit 1.

**Resolution — a sanctioned exception with the validator as the gate.**
Approval fields are the one case where a direct JSON edit is correct, and it
must be followed by validation:

```bash
python3 - <<'EOF'
import json
p = "docs/TC/records/<TC-ID>/tc_record.json"
d = json.load(open(p))
d["approval"].update({
    "approved": True,
    "approved_by": "user:micha",
    "approved_date": "2026-09-20T12:00:00+00:00",
    "approval_notes": "Reviewed in #pr-1234; coverage full for auth module",
})
json.dump(d, open(p, "w"), indent=2)
EOF
python3 scripts/tc_validator.py --record docs/TC/records/<TC-ID>/tc_record.json
```

Do this *before* the `--set-status deployed` transition so the record is
internally consistent at the moment it ships. If you skip it, the record is
`deployed` and unapproved simultaneously — legal to the tool, but a false audit
trail (see R1). **Confidence: high** (both halves verified by execution).

### R3 — Test-case status can never become `pass` through the CLI (confirmed gap)

`--add-test` always creates a case with `status: "pending"`. There is **no flag
to update an existing test case's status, results, or evidence** — so the
documented `tested` precondition (a `pass`) cannot be satisfied by `tc_update.py`
at all, independent of R1's non-enforcement.

**Resolution:** apply the same sanctioned-edit recipe as R2 to record test
outcomes — set `status`, `actual_result`, `tested_by`, `tested_date`, and any
`evidence` directly, then run `tc_validator.py`. Do this before transitioning to
`tested`, so the record reflects real evidence at the moment it claims to be
tested. **Confidence: high** (verified: no CLI surface exists for it).

### R4 — Sub-TCs are documented but uncreatable through the CLI

The schema defines `parent_tc` and `sub_tcs`, and the member documents a full
`TC-NNN.A` / `TC-NNN.A.1` sub-TC ID convention. `tc_create.py` has **no
`--parent` flag**, so no sub-TC can be created.

**Resolution — two documented workarounds; do not promise `--parent`:**
- *Preferred for today:* create **sibling** TCs (each gets its own sequential
  ID) and cross-link them with `--tag` and `related_tcs`. This works with the
  shipped tools and preserves the registry's sequential guarantee.
- *If the hierarchy genuinely matters:* hand-populate `parent_tc` on the child
  and `sub_tcs` on the parent, following the `TC-NNN.A` convention, then run
  `tc_validator.py` — the validator accepts the format.

The sibling approach is recommended because it degrades gracefully: the
registry stays flat and queryable, and nothing depends on an unimplemented
hierarchy. **Confidence: high** (argparse surface inspected; no such flag).

### R5 — The `/tc` slash-command dispatcher documents files that are not bundled (confirmed dangling reference)

The member's SKILL.md describes a `/tc` dispatcher at `commands/tc.md`. That
file **does not exist** in the skill directory (which contains only
`SKILL.md`, `README.md`, `references/`, and `scripts/`). Worse, most of the
dispatched subcommands have no implementation at all — a grep for
`resume`, `export`, `dashboard`, and `close` across all five scripts returns
nothing.

**Resolution:** invoke the scripts directly and treat the dispatcher as
repo-level scaffolding outside this skill. The real mapping:

| Documented command | Reality |
|---|---|
| `/tc init` | `scripts/tc_init.py` — works |
| `/tc create <name>` | `scripts/tc_create.py` — works |
| `/tc update <tc-id>` | `scripts/tc_update.py` — works |
| `/tc status [tc-id]` | `scripts/tc_status.py` — works |
| `/tc resume <tc-id>` | **Not implemented** — use the manual recipe in Mode 6 |
| `/tc close <tc-id>` | **Partly** — `tc_update.py --set-status deployed` works, but the "set approval" half is not (R2) |
| `/tc export` | **Not implemented** — no script; read `tc_record.json` / `tc_registry.json` directly |
| `/tc dashboard` | **Approximated** by `tc_status.py --all` |

**Confidence: high** (directory listing plus grep across all five scripts).

### R6 — `auto_track: true` is a config value nothing reads

`tc_config.json` is generated with `auto_track: true`, which reads as a promise
of automatic change tracking. **No script reads the flag.** There is no hook, no
file watcher, no automatic TC creation.

**Resolution:** treat `auto_track` as a placeholder for future tooling. The
shipped way to get continuous tracking is the **non-blocking bookkeeping
pattern** (Mode 7) — a background subagent at milestones, plus a final handoff
at session end. Do not tell a user tracking is automatic; it is not.
**Confidence: high** (config inspected; no consumer exists).

### R7 — The default author does not match the schema's own convention

The schema documents `created_by` values like `user:micha` or
`ai:claude-opus` — a typed identifier separating human from agent. The scripts
default it to the bare literal `"Claude"` (via `config.default_author`), which
loses that distinction and can look like a human author named Claude in an
audit.

**Resolution:** always pass `--author` on `tc_create.py` and `tc_update.py`
using the typed form (`ai:<model>` or `user:<handle>`). Correct this at init
time by editing `tc_config.json`'s `default_author` after `tc_init.py` runs, so
every subsequent record inherits the right convention. **Confidence: high.**

### R8 — Minor: the registry display omits zero-count statuses

`tc_status.py --all` prints only statuses with a nonzero count, whereas the
schema's `statistics.by_status` carries all six keys. This is a display choice,
not data loss — the underlying registry JSON is complete. Read it with `--json`
if you need the full vector. **Confidence: high.**

## Step-by-step procedure

1. **Decide whether this warrants a TC.** A discrete change with a lifecycle
   (feature, fix, refactor, hotfix)? Yes. A typo? No. Long-lived debt? No —
   that is `tech-debt-analysis`. Release notes? `changelog-generation`.
2. **Initialize once per project** (Mode 1). Idempotent, so it is safe to run
   defensively. Then set `default_author` in `tc_config.json` to a typed
   identifier (R7).
3. **Create the TC early, at `planned`** (Mode 2) — before code, not after. The
   record's value is capturing intent (`motivation`, `scope`) while it still
   exists; a retroactive TC loses the "why".
4. **Work with the non-blocking pattern** (Mode 7). Do not update inline.
   Spawn a background subagent at milestones to transition status, record
   files, and append handoff data.
5. **Respect the state machine.** Transitions are adjacency-checked and
   rejected at exit 2 — walk phases in order, never skip.
6. **Apply the pre-transition review gate** (because of R1). Before each
   forward transition, confirm the *documented* entry condition by inspection,
   not by trust in the tool:
   - `→ blocked`: at least one entry in `handoff.blockers`
   - `→ implemented`: all target files recorded in `files_affected`
   - `→ tested`: at least one test case at `pass` (or an explicit `skip` with
     rationale) — record outcomes via the R3 recipe
   - `→ deployed`: approval set via the R2 recipe, then validated
7. **Record evidence, not assertions.** Capture log snippets, command output,
   and screenshots under `docs/TC/evidence/<TC-NNN>/` and reference them from
   `test_cases[*].evidence`.
8. **Write the handoff before you stop** (Mode 6), every session. Even if
   nothing changed, update `next_steps` — a stale handoff is a failed handoff.
9. **Validate before trusting anyone's record** (Mode 5), including your own
   after any sanctioned JSON edit.
10. **Close properly.** Approval (R2), then `--set-status deployed`. If the
    work is cancelled instead, follow the "Cancelled work" recipe — never
    delete a record.

## Output format

A TC record is a JSON object at
`docs/TC/records/<TC-ID>/tc_record.json`. The canonical example, matching the
fields actually written by `tc_create.py` (verified by execution):

```json
{
  "tc_id": "TC-001-09-20-26-user-auth",
  "parent_tc": null,
  "title": "Add JWT auth",
  "status": "planned",
  "priority": "high",
  "created": "2026-09-20T12:33:22+00:00",
  "updated": "2026-09-20T12:33:22+00:00",
  "created_by": "Claude",
  "project": "My Project",
  "description": {
    "summary": "Adds JWT login",
    "motivation": "Need protected endpoints",
    "scope": "feature",
    "detailed_design": null,
    "breaking_changes": [],
    "dependencies": []
  },
  "files_affected": [],
  "revision_history": [
    { "revision_id": "R1", "timestamp": "...", "author": "Claude",
      "summary": "TC record created",
      "field_changes": [ { "field": "status", "action": "set",
                           "new_value": "planned", "reason": "initial creation" } ] }
  ],
  "sub_tcs": [],
  "test_cases": [],
  "approval": { "approved": false, "approved_by": null, "approved_date": null,
                "approval_notes": "", "test_coverage_status": "none" },
  "session_context": { "current_session": { "session_id": "...",
        "platform": "claude_code", "model": "unknown",
        "started": "...", "last_active": "..." },
    "handoff": { "progress_summary": "", "next_steps": [], "blockers": [],
                 "key_context": [], "files_in_progress": [], "decisions_made": [] },
    "session_history": [] },
  "tags": [], "related_tcs": [], "notes": "",
  "metadata": { "project": "My Project", "created_by": "Claude",
                "last_modified_by": "Claude", "last_modified": "...",
                "estimated_effort": null }
}
```

The complete schema — including `files_affected` actions
(`created|modified|deleted|renamed`), `test_cases` evidence structure,
`approval.test_coverage_status`, and the registry schema with its recomputed
statistics — is in `references/tc-schema.md`.

Status output from `tc_status.py` is human-readable text by default and
identical content as JSON with `--json`.

## Anti-patterns

| Anti-pattern | Why it is bad | Do this instead |
|---|---|---|
| Editing `revision_history` to "fix" a typo | History is append-only; tampering destroys the audit trail | Add a new revision that corrects the field |
| Skipping the state machine ("just set status to deployed") | Bypasses validation and hides skipped phases | Walk `in_progress -> implemented -> tested -> deployed` |
| Creating one TC per file changed | Fragments related work and explodes the registry | One TC per logical unit (feature, fix, refactor) |
| Updating TC inline between every code edit | Slows the main agent, wastes context | Spawn a background subagent at milestones |
| Marking `approved=true` without `approved_by` | Validator rejects it; misleading audit trail | Always set `approved_by` and `approved_date` together |
| Overwriting `tc_record.json` in a text editor (outside the R2/R3 exception) | Risks corruption mid-write and skips validation | Use `tc_update.py` (atomic write + schema check) |
| Putting secrets in `notes` or evidence | Records are committed to the repo | Reference an env var or external secret store |
| Reusing TC IDs after deletion | Breaks the sequential guarantee and confuses history | Increment forward only — never recycle |
| Letting `next_steps` go stale | Defeats the purpose of the handoff | Update on every milestone, even if nothing changed |
| Deleting a record to "cancel" it | History is append-only; deletion breaks the audit trail | Final revision + `blocked` + `[CANCELLED]` tag |
| Changing status without a `--reason` | Future maintainers cannot reconstruct intent | Always supply `--reason` |

## Failure handling

- **Invalid state transition** — rejected, exit 2, and the error names the
  exact illegal move plus the allowed targets ("Invalid transition
  'in_progress' -> 'deployed'. Allowed: blocked, implemented"). Fix the
  transition, do not work around it.
- **Missing required field on create** — argparse exits 2 before any file is
  written; nothing is left half-created.
- **Invalid scope/priority value** — rejected by argparse's closed enum; the
  accepted values are listed in `--help`.
- **Unknown `--tc-id`** — reported explicitly; remember IDs may be given as a
  unique prefix, so lengthen the prefix if it is ambiguous.
- **Re-initializing an initialized project** — safe by default; `tc_init.py`
  reports "already initialized" with current stats and preserves the registry.
  Use `--force` only to rebuild config deliberately.
- **Validator failure** — exit 1 with numbered errors naming the exact field.
  Never publish or transition a record that does not validate.

## Cross-references

- **`changelog-generation`** — Keep a Changelog rendering from Conventional
  Commits and commit linting. This skill's records are the granular audit trail
  that *feeds* a changelog; use that skill to render one.
- **`roadmap-communication`** — owns the changelog→release-notes boundary. A TC
  record is an engineering artifact; convert, don't copy, before it faces a
  customer.
- **`release-management`** — release orchestration (tagging, artifacts,
  rollback). A TC's `deployed` records that a change shipped; it does not ship it.
- **`tech-debt-analysis`** — long-lived debt items rather than discrete changes.
- **`coding-principles-enforcement` / code review** — a pre-merge review fits
  naturally into the `tested -> deployed` transition; capture the reviewer in
  `approval.approved_by`.
- **Decision logs** — significant entries in `decisions_made` should be
  promoted to a project-wide decision log.

## Confidence & unverified claims

**High confidence** — verified by reading *and* executing the shipped scripts
against a fresh test project (Python 3.13.7), so these are observed behavior,
not inference:

- All five scripts run; `--help`, `--json`, and the exit-code convention (0/1/2)
  behave as documented.
- `tc_init.py` is idempotent and creates exactly the documented layout;
  `tc_create.py` generates `TC-NNN-MM-DD-YY-slug` IDs with sequential numbering
  preserved across calls (`TC-001`, then `TC-002`).
- `tc_update.py` appends sequential `R<n>` revisions, accepts file/test/handoff
  updates, and writes atomically.
- The state machine **rejects** illegal transitions at exit 2 (tested
  `in_progress -> deployed`) — this part of the member's claims is accurate.
- R1 through R8 — each confirmed by execution or direct inspection, as noted
  per resolution.

**Medium confidence:**

- The atomic-write claim (`.tmp` then rename) is a code-level reading, not a
  crash-injection test. It is plausible and the pattern is present, but it was
  not verified by actually killing a process mid-write.
- The "quality bar" for handoffs (a fresh session progressing within five
  minutes) is a well-formed operational heuristic from the member, not a
  measured result. Treat it as a target, not a finding.

**Low confidence / unverified — treat as defaults, not guarantees:**

- **R1 is the important one for anyone using this skill for compliance.** The
  documented entry conditions for `blocked`, `implemented`, `tested`, and
  `deployed` are *not enforced*. If you are relying on a `deployed` TC as proof
  of review or testing, it does not prove that. Enforce those conditions with
  the step-6 review gate and your own process; the record alone is not
  evidence.
- The `auto_track: true` config flag implies automation that does not exist
  (R6). Do not build a workflow on the assumption that changes are tracked
  automatically — they are only as current as your last `tc_update.py` call.
- The retroactive bulk-import workflow (Mode 8) is verified in the sense that a
  loop of `tc_create.py` calls works and preserves numbering; the *quality* of
  retroactive documentation is untested, and retroactive records will be weaker
  on `motivation` and `decisions_made` than contemporaneous ones by
  construction. Prefer writing TCs before code when possible.
- The sub-TC `TC-NNN.A` ID format is schema-documented but has no creator path
  (R4); the format's validation was inferred from the schema and the validator's
  documented checks, not exercised by creating a real sub-TC.
- No claim in this skill was validated against a real team's audit or release
  process. The lifecycle, the review gate, and the non-blocking pattern are
  coherent practice, not an audited procedure.
