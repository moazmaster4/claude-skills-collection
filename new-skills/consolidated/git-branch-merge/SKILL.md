---
name: git-branch-merge
description: >-
  Merge one git branch into a base branch and safely archive the branches that
  lost. Use when: merging a feature/hotfix/PR branch into main or develop,
  finishing a multi-agent tournament where one winner branch must be merged and
  the competing branches archived, cleaning up after a worktree-based parallel
  run, resolving a stuck or conflicted merge, deleting a branch without losing
  its commits, or pruning orphaned worktrees left behind after merges. Covers
  merge strategy choice (no-ff / fast-forward / squash), tag-before-delete
  archival, worktree teardown ordering, and post-merge reporting.
version: 1.0.0
metadata:
  category: engineering
  domain: git
  source_skills:
    - merge (agenthub /hub:merge command)
  related_skills:
    - git-worktree-manager (worktree creation, port allocation)
    - agenthub (multi-agent tournament: init/spawn/eval)
  consolidated: 2026-09-19
---

# git-branch-merge — Branch Merge, Archival & Cleanup

Merge a winning branch into a base branch, archive the branches that did not win
(preserving their commits under git tags), and tear down the worktrees that held
them — without ever losing work and without leaving orphan directories behind.

This is the terminal step of any parallel-branch workflow: one branch ships, the
rest are preserved rather than deleted, and the local checkout returns to a clean
state on the base branch.

## When to Use

Use this skill when the user wants to:

- Merge a feature, hotfix, or PR branch into `main` / `develop` and clean up after it
- Finish a multi-agent or multi-approach tournament: merge the winner, archive the losers
- Delete a branch **without losing its commits** ("archive, don't delete")
- Clean up orphaned git worktrees left over after branches were merged or deleted
- Recover from a stuck or conflicted merge, or salvage commits from an archived branch
- Decide between merge-commit, fast-forward, or squash for an incoming change

Do **not** use this skill for:

- Creating worktrees or allocating ports — use the `git-worktree-manager` skill
- Running the tournament itself (spawning agents, ranking results) — use `agenthub`
- Opening or reviewing pull requests — this skill only handles local merge + optional push

## Modes

Three modes solve the same job through different methods. Pick by situation.

### Mode A — Tournament Merge (default for parallel-agent runs)

One winner in, N losers archived. Preserves every competing approach as a git tag
so anything discarded can be recovered later. Uses `--no-ff` so each approach's
provenance is visible in history. This is the validated original technique and
remains the default.

### Mode B — Feature-Branch Merge

A single branch merged into base, then the source branch is archived (tagged and
deleted) because it is now redundant. Strategy is a real decision here, not a
fixed rule — see the decision table below.

### Mode C — Recovery

Salvage and cleanup when a merge went wrong: aborting a conflicted merge and
restoring the base branch, cherry-picking commits back out of an archive tag,
or pruning worktrees whose branches were already deleted out of band.

## Merge-Strategy Decision Rules

| Situation | Strategy | Why |
|---|---|---|
| Tournament / multi-agent winner | `--no-ff` | Provenance: history must show *which* approach won and when |
| Feature branch merged into a shared trunk | `--no-ff` | Preserves the branch's commit grouping and its merge point for bisect/revert |
| Trivial single-commit fix on an untouched base, team prefers linear history | `--ff` | History stays linear; nothing meaningful is lost |
| Noisy branch (many WIP/fixup commits) landing on a protected trunk | `--squash` | Collapses noise into one reviewable commit — use only when the individual commits carry no audit value |
| Protected branch (main/release) | merge locally, then push or open a PR | Never rewrite or force-push a shared branch |

Default is `--no-ff`. Deviate only when one of the rows above explicitly applies.

## Conflict Resolutions

The single source member (`merge`, the agenthub `/hub:merge` command) is coherent
in intent but contains defects that make it fail in practice. Each was resolved
here after testing.

### C1 — Archive order vs. worktree checkout (HIGH confidence)

- **The conflict:** the member archives losers (`git branch -D`) in step 3 and
  cleans up worktrees in step 4. Git **refuses** to delete a branch that is
  checked out in a worktree. In agenthub every agent branch *is* checked out in a
  worktree, so the member's own happy path fails.
- **Verified:** in a scratch repo, `git branch -D feat-b` with a live worktree
  returns `error: cannot delete branch 'feat-b' used by worktree at '...'`.
- **Hypotheses considered:** (a) author assumed agent branches are bare — refuted,
  agenthub documents `isolation: "worktree"`; (b) `git branch -D` overrides the
  check — refuted, `-D` never overrides a worktree checkout; (c) worktrees must be
  removed first — supported by git's documented behaviour.
- **Resolution:** **worktrees are always removed before branch refs are deleted.**

### C2 — Tag-before-delete atomicity (HIGH confidence)

- **The conflict:** the member runs `git tag` and `git branch -D` as independent
  steps. If the tag fails (name collision, invalid ref, quota), the delete still
  fires and the commits become unreachable.
- **Resolution:** tag creation and ref deletion are chained, and the ref is
  deleted only after the tag is verified to exist. Verified: pre-creating a
  colliding tag now leaves the branch intact with a warning.

### C3 — No conflict path (MEDIUM-HIGH confidence)

- **The conflict:** `git merge --no-ff` can conflict; the member has no guidance.
- **Resolution:** on conflict, abort and restore the base branch to its pre-merge
  state, then surface three explicit options (resolve manually / rebase first /
  archive instead of merging). Aborting rather than auto-resolving is deliberate:
  in a tournament, a conflicting "winner" usually means the ranking was wrong, and
  silently resolving it would bake an unreviewed conflict into the trunk.

### C4 — `--no-ff` always vs. fast-forward (MEDIUM confidence)

- **The conflict:** the member fixes `--no-ff` unconditionally; many teams prefer
  linear history.
- **Resolution:** both are conditionally correct. `--no-ff` is the default
  (provenance, and it is the member's validated technique); `--ff` and `--squash`
  are available under the explicit decision rules above. Neither is dropped.

### C5 — Winner selection with no evaluation (HIGH confidence)

- **The conflict:** the member picks "the #1 ranked agent from the most recent
  `/hub:eval`", but says nothing about what to do when no evaluation exists.
- **Resolution:** the branch to merge must be named explicitly, or taken from a
  completed ranking. If neither is available, **stop and ask the user** — never
  guess which branch wins.

### C6 — Dangling script reference (HIGH confidence)

- **The conflict:** steps 4 and 6 call `{skill_path}/scripts/session_manager.py`,
  but the member ships no `scripts/` directory; `{skill_path}` is undefined.
  Those steps are not executable as written.
- **Resolution:** this skill bundles its own self-contained `scripts/merge_branch.sh`
  so the whole procedure runs without any other skill installed.

### C7 — Missing preflight (HIGH confidence)

- **The conflict:** no check for a dirty working tree or a stale base branch
  before merging. Uncommitted changes would ride silently into the merge commit.
- **Resolution:** preflight gate — dirty tree is rejected unless explicitly
  overridden; branch existence is verified; a local base behind its upstream
  triggers a warning.

### C8 — Summary filename collision (MEDIUM confidence)

- **The conflict:** the member always writes `merge-summary.md`, so successive
  merges overwrite each other's record.
- **Resolution:** summary paths are caller-supplied and timestamped internally.

### C9 — Push and PR handling absent (MEDIUM confidence)

- **The conflict:** the merged base branch is never pushed, so the merge is local-only.
- **Resolution:** push is opt-in (`--push`), is never a force-push, and the default
  message tells the user the exact push command so a human decides. Pushing to a
  protected trunk should usually go through a PR instead — out of scope here.

### C10 — Orphaned port allocations (LOW-MEDIUM confidence)

Carried in from the sibling worktree skill's checklist: removing a worktree does
not clear its persisted `.worktree-ports.json` allocation or stop its containers.
The cleanup step below includes the manual check; port allocation itself belongs
to the `git-worktree-manager` skill.

## Step-by-Step Procedure

Follow this order. Steps 1–3 are read-only; nothing is changed until step 5.

1. **Identify the branch to merge.** Explicitly named, or the top-ranked result of
   a completed evaluation. If unknown — stop, ask the user. (Rule C5.)
2. **Dry-run the plan.**
   `bash scripts/merge_branch.sh --base main --branch <winner> --archive <losers> --dry-run`
   Review the commit count, diff stat, and file list with the user.
3. **Confirm with the user.** Show the diff summary first; never merge silently.
4. **Preflight.** Working tree clean? Both branches exist locally? Base not behind
   its upstream? Any failure aborts before any change. (Rule C7.)
5. **Merge.** Checkout base, then merge with the chosen strategy. (Rules C3, C4.)
6. **Remove worktrees.** For every branch about to be deleted, remove the worktree
   that holds it. Dirty or locked worktrees are skipped unless the user explicitly
   forces removal. Prune stale worktree metadata. (Rule C1.)
7. **Archive losers.** Tag each losing branch, verify the tag, then delete the
   branch ref. A failed tag never leads to a deletion. (Rule C2.)
8. **Push (opt-in).** `git push origin <base>` — never `--force`. On a protected
   trunk, open a PR instead. (Rule C9.)
9. **Report.** Emit the merge summary to stdout and, if requested, to a file. (Rule C8.)
10. **Verify.** `git worktree list` shows no orphans; `git tag -l` shows the archive
    tags; `git log --oneline <base>` shows the merge commit; no running dev server
    or container still points at a removed worktree path. (Rule C10.)

## Bundled Tool

`scripts/merge_branch.sh` — implements the entire procedure above. Requires only
git and coreutils. Verified against all scenarios in the test matrix below.

```bash
# Tournament merge: winner in, losers archived under a session-scoped tag prefix
bash scripts/merge_branch.sh --base main \
  --branch hub/20260317-143022/agent-1/attempt-1 \
  --archive hub/20260317-143022/agent-2/attempt-1,hub/20260317-143022/agent-3/attempt-1 \
  --task "Reduce p50 latency" \
  --tag-prefix hub/archive/20260317-143022

# Plain feature-branch merge, then archive the now-redundant source branch
bash scripts/merge_branch.sh --base main --branch feature/new-auth \
  --archive feature/new-auth --task "Add OAuth login"

# Review first, change nothing
bash scripts/merge_branch.sh --base main --branch feature/new-auth --dry-run
```

Key flags: `--mode no-ff|ff|squash`, `--dry-run`, `--yes` (skip confirmation for
automation), `--push`, `--force-remove-worktrees`, `--allow-dirty`,
`--summary-file <path>`, `--task <text>`.

Exit codes: `0` success · `1` usage or preflight failure (repo untouched) ·
`2` merge conflict, aborted, base restored · `3` merge succeeded but archival or
cleanup partially failed.

### Verified test matrix

| Scenario | Result |
|---|---|
| Dry-run plan output | pass — exits 0, no changes |
| Tournament merge, loser checked out in a worktree | pass — worktree removed first, then ref deleted, tagged |
| Merge conflict | pass — exit 2, `MERGE_HEAD` gone, base at pre-merge state |
| Nonexistent archive branch | pass — rejected before any change |
| `base == branch` | pass — rejected |
| Dirty working tree | pass — rejected unless `--allow-dirty` |
| Squash mode (2 commits) | pass — one squashed commit, source archived |
| Tag-name collision | pass — branch survives with warning |
| Dirty worktree without `--force-remove-worktrees` | pass — skipped with warning |

## Output Format

Console report, always emitted:

```
Merge complete
- Base:      main
- Merged:    feat-a -> 744d24753bc3370c985a281eee355090802ec3e1
- Mode:      no-ff
- Archived:  feat-b feat-c
- Timestamp: 20260919-203734Z
```

Optional markdown summary (frontmatter matches the agenthub board post format so
it can be dropped into `.agenthub/board/results/` unchanged):

```markdown
---
author: coordinator
timestamp: {ISO stamp}
base: {base branch}
merged: {merged branch}
mode: {no-ff|ff|squash}
---

## Merge Summary

- **Merged into**: `{base}` (commit `{sha}`)
- **Branch merged**: `{branch}`
- **Merge mode**: {mode}
- **Archived (tagged then deleted)**: {losers}
- **Archive failures**: {losers that could not be tagged}
- **Task**: {task description}
```

Merge commit message template (multi-line, machine-greppable):

```
Merge {branch} into {base}

Task: {task}
Branch: {branch}
Base: {base}
Mode: {no-ff|ff|squash}
Timestamp: {ISO stamp}
```

## Safety Rules (non-negotiable)

1. **Confirm with the user before merging** — show the diff summary first.
2. **Never force-push.** Shared branches are merged, never rewritten.
3. **Archive, don't delete.** A branch ref is deleted only after its archive tag
   exists and has been verified.
4. **Worktrees before refs.** Remove the worktree, then delete the branch it held.
5. **Never force-remove a dirty worktree** unless the user has explicitly said the
   changes are being discarded.
6. **Nothing is unrecoverable.** Every discarded approach survives under a tag.

## Mode C — Recovery Playbook

- **Conflicted merge left mid-session:** `git merge --abort` (or, for a squash
  with no `MERGE_HEAD`, `git reset --hard HEAD`), then re-merge manually or rebase
  the source branch onto base first.
- **Branch already deleted, commits needed back:** `git tag` was missed — recover
  via `git reflog` (still reachable) or `git fsck --lost-found` for dangling commits.
- **Salvage from an archive tag:** `git cherry-pick <archive-tag>`, or
  `git checkout <archive-tag> -- <path>` to pull specific files forward.
- **Orphaned worktree directory:** `git worktree prune` clears stale admin
  metadata; remove the directory by hand only after confirming nothing runs in it.
- **Wrong branch merged:** `git reset --hard ORIG_HEAD` on the base branch undoes
  the merge checkout, then re-run with the correct branch. The reset is safe
  because the source branch and its tag still exist.

## Confidence & Unverified Claims

- **HIGH** — all conflict resolutions C1, C2, C5, C6, C7 and the safety rules.
  These are git mechanical facts, verified in a scratch repo during this
  consolidation, not merely asserted by the source member.
- **MEDIUM** — C3 (abort-on-conflict is a policy choice, not a git requirement;
  auto-resolution would also be defensible for trusted single-author branches),
  C4 (the `--no-ff` default is the member's validated practice, but strategy
  preference is genuinely team-dependent), C8, C9.
- **LOW** — C10 (port-allocation cleanup is inherited from the sibling
  `git-worktree-manager` skill's checklist and was **not** tested here; it is
  advisory only).
- **Unverified:** the member implies agenthub's `session_manager.py --cleanup`
  also updates session state to `merged`. That behaviour is not reproduced by the
  bundled script — it manages git only, not the `.agenthub/` session state
  machine. If session-state bookkeeping is needed, run the agenthub tool for that
  step specifically.
- **Not claimed:** no performance numbers, no merge-success-rate statistics. The
  source member offered none and none were invented.

## What Changed vs. the Source Member

- Broadened from an agenthub-only command to a general branch-merge skill; the
  original tournament flow is preserved unchanged as Mode A.
- Fixed the worktree/ref deletion order (C1) and the tag/delete atomicity (C2).
- Added a conflict path (C3), preflight gate (C7), dry-run, and push option (C9).
- Replaced the undefined `{skill_path}/scripts/session_manager.py` dependency with
  a bundled, tested, dependency-free script.
- Kept every validated technique from the member: `--no-ff` default, tag-based
  archival, archive-don't-delete, user confirmation before merge, worktree cleanup.
- Dropped: the `command: /hub:merge` frontmatter key (it is a plugin-specific
  slash-command binding, not a skill-level attribute) and the fixed
  `merge-summary.md` filename.
