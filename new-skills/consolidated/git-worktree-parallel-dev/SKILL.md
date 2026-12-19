---
name: git-worktree-parallel-dev
description: >-
  Run parallel feature work safely with git worktrees: create prepared worktrees
  with deterministic port allocation, .env sync, and optional dependency install;
  then clean up stale, dirty, or merged worktrees with safety checks. Use when: you
  need 2+ concurrent branches open locally, isolated dev servers per feature or
  hotfix, multiple agents that must not share a branch, or repeatable cleanup
  instead of ad-hoc rm -rf. Optimized for multi-agent workflows where each agent or
  terminal session owns one worktree.
version: 1.1.0
metadata:
  source: git-worktree-manager
  domain: devtools
  updated: 2026-09-17
---

# Git Worktree Parallel Development

Production workflow for parallel branch development with isolated ports, env sync,
and cleanup safety checks. Each worktree behaves like an independent local app
without stepping on another branch.

## When to Use

- You need 2+ concurrent branches open locally.
- You want isolated dev servers for feature, hotfix, and PR validation.
- You are working with multiple agents that must not share a branch.
- Your current branch is blocked but you need to ship a quick fix now.
- You want repeatable cleanup instead of ad-hoc `rm -rf`.

## Modes / Frameworks

| Mode | Tool | Purpose |
|------|------|---------|
| **Create & prepare** | `scripts/worktree_manager.py` | Create a worktree from a new or existing branch, allocate non-conflicting ports, copy `.env*` files, optionally install dependencies |
| **Inspect & clean up** | `scripts/worktree_cleanup.py` | Detect stale, dirty, and merged worktrees; optionally remove only the safe ones |

Both tools accept `--input <json-file>` or stdin JSON for automation pipelines, and
emit `--format text` (human review) or `--format json` (machine flows).

## Procedure

### 1. Create a fully-prepared worktree

```bash
python3 scripts/worktree_manager.py \
  --repo . \
  --branch feature/new-auth \
  --name wt-auth \
  --base-branch main \
  --install-deps \
  --format text
```

Or drive it from JSON:

```bash
cat config.json | python3 scripts/worktree_manager.py --format json
# or
python3 scripts/worktree_manager.py --input config.json --format json
```

The script creates the branch if it does not exist, allocates ports, persists them
to `.worktree-ports.json` inside the worktree, copies `.env*` files from the main
repo, and runs the dependency install matching the detected lockfile.

### 2. Run parallel sessions

Convention:

- Main repo: integration branch (`main`/`develop`) on default ports.
- Worktree A: feature branch + offset ports.
- Worktree B: hotfix branch + next offset.

Each worktree contains its own `.worktree-ports.json` with its assigned ports.

### 3. Docker compose

Map allocated ports through a per-worktree override file:

```bash
docker compose -f docker-compose.yml -f docker-compose.worktree.yml up -d
```

Three patterns are documented in
[references/docker-compose-patterns.md](references/docker-compose-patterns.md):
override file per worktree, `.env`-driven ports via compose variable substitution,
and project-name isolation (`docker compose -p myapp_wt_auth`) so containers,
networks, and volumes do not collide.

### 4. Port allocation

Default strategy is `base + (index * stride)` with collision checks —
app: `3000`, Postgres: `5432`, Redis: `6379`, stride `10`:

- Slot 0: `3000 / 5432 / 6379`
- Slot 1: `3010 / 5442 / 6389`
- Slot 2: `3020 / 6452 / 6399`

Full strategy, collision-avoidance rules, and edge cases in
[references/port-allocation-strategy.md](references/port-allocation-strategy.md).

### 5. Cleanup with safety checks

```bash
python3 scripts/worktree_cleanup.py --repo . --stale-days 14 --format text
python3 scripts/worktree_cleanup.py --repo . --remove-merged --format text
```

Scan for stale worktrees by age, inspect dirty trees and branch merge status, then
remove only merged + clean worktrees — or force explicitly when changes are
intentionally discarded.

## Script Interfaces

- `python3 scripts/worktree_manager.py --help` — create/list worktrees;
  allocate/persist ports; copy `.env*`; optional dependency install.
- `python3 scripts/worktree_cleanup.py --help` — stale detection by age; dirty-state
  detection; merged-branch detection; optional safe removal.

Dependency install is lockfile-driven: `pnpm-lock.yaml` → `pnpm install`,
`yarn.lock` → `yarn install`, `package-lock.json` → `npm install`,
`bun.lockb` → `bun install`, `requirements.txt` → `pip install -r`.

## Validation Checklist

Before claiming setup complete:

1. `git worktree list` shows the expected path + branch.
2. `.worktree-ports.json` exists and contains unique ports.
3. `.env` files copied successfully (if present in the source repo).
4. Dependency install command exits with code `0` (if enabled).
5. Cleanup scan reports no unintended stale dirty trees.

## Operational Checklists

**Before creation:** main repo has a clean baseline or intentional WIP commits;
target branch naming convention is set; the base branch (`main`/`develop`) exists;
no reserved local ports are occupied by non-repo services.

**After creation:** `git status` shows the expected branch; `.worktree-ports.json`
exists; the app boots on the allocated app port; DB and cache endpoints target the
isolated ports.

**Before removal:** the branch has an upstream and is merged when intended; no
uncommitted files remain; no running containers or processes depend on this worktree
path.

## Decision Matrix

- Need isolated dependencies and server ports → **create a new worktree**.
- Need only a quick local diff review → **stay on the current tree**.
- Need a hotfix while the feature branch is dirty → **create a dedicated hotfix
  worktree**.
- Need an ephemeral reproduction branch for bug triage → **create a temporary
  worktree and clean up the same day**.

## Common Pitfalls

1. Creating worktrees inside the main repo directory.
2. Reusing `localhost:3000` across all branches.
3. Sharing one database URL across isolated feature branches.
4. Removing a worktree with uncommitted changes.
5. Forgetting to prune old metadata after branch deletion.
6. Assuming merged status without checking against the target branch.

## Best Practices

1. One branch per worktree, one agent per worktree.
2. Keep worktrees short-lived; remove after merge.
3. Use a deterministic naming pattern (`wt-<topic>`).
4. Persist port mappings in a file, not in memory or terminal notes.
5. Run the cleanup scan weekly in active repos.
6. Use `--format json` for machine flows and `--format text` for human review.
7. Never force-remove dirty worktrees unless the changes are intentionally
   discarded.

## CI and Team Integration

- Map worktree path naming to the task ID (`wt-1234-auth`).
- Include the worktree path in the terminal title to avoid wrong-window commits.
- In automated setups, persist creation metadata in CI artifacts/logs.
- Trigger the cleanup report in scheduled jobs and post a summary to the team
  channel.

## Failure Recovery

- `git worktree add` fails due to an existing path → **inspect the path; do not
  overwrite.**
- Dependency install fails → **keep the worktree created**, mark status, and
  continue manual recovery.
- Env copy fails → **continue with a warning** and an explicit list of missing
  files.
- Port allocation collides with an external service → **rerun with adjusted base
  ports.**

## Output Format

```text
Worktree: <path>
Branch: <branch> (base: <base-branch>)
Ports: app=<n> db=<n> redis=<n>  (persisted to .worktree-ports.json)
Env files copied: <list or "none">
Dependencies: <installed via <tool> | skipped>
Validation: <which of the 5 checklist items passed>
```

## Conflict Resolutions & Decision Rules

| Question | Decision rule |
|----------|---------------|
| Ports in the script output or from `.worktree-ports.json`? | **Always read the persisted file.** Ports assigned in memory or terminal notes drift the moment a second terminal opens; the file is the source of truth and survives process restarts. |
| Remove a worktree that is dirty? | **No, unless the changes are intentionally discarded.** The cleanup tool removes only merged + clean worktrees by default; a force removal must be an explicit decision, never the default path. |
| Assume a branch is merged? | **Never** — check merge status against the target branch explicitly. This is pitfall #6 and the cleanup tool exists precisely to make the check mechanical. |
| Stride of 10 with only 3 services — wasteful? | **Keep it.** The stride must stay >= the number of services so future port additions do not collide with the next slot's block. Reserve a contiguous block per worktree. |
| Worktree inside the main repo directory? | **Never** — pitfall #1. Create worktrees outside or in a dedicated sibling directory. |

## Confidence & Unverified Claims

- **High confidence:** the two-script workflow, deterministic port formula, lockfile
  detection list, validation checklist, and failure-recovery rules are internally
  coherent and operationally executable. Both scripts are self-contained stdlib
  Python.
- **Medium confidence — default port bases and stride.** `3000`/`5432`/`6379` with
  stride `10` are sensible defaults for a typical Node + Postgres + Redis stack, but
  they are conventions, not requirements. Any project whose services use different
  ports must override the bases — and if you also run local infrastructure outside
  worktrees, offset the bases to avoid global collisions (per the reference).
- **Unverified — lockfile commands.** The mapping (`bun.lockb` → `bun install`,
  `requirements.txt` → `pip install -r`) reflects the script's embedded table. Lock
  file formats and tool invocations change (e.g. `bun.lock` vs `bun.lockb`, pnpm
  settings); confirm against the toolchain in the target repo before relying on the
  automatic install.
- **Unverified — CI integration specifics.** The CI/team guidance (task-ID naming,
  terminal titles, scheduled cleanup reports) is advisory and assumes a CI platform
  that can persist creation metadata and run scheduled jobs.
- **Note:** the README in the source referenced installation paths for other agents
  (`~/.codex/skills`, `~/.openclaw/skills`); those are distribution details and are
  not load-bearing for using the skill.
