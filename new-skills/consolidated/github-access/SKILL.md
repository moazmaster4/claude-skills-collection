---
name: github-access
description: >-
  Do GitHub work from a permissioned agent environment: pick the right tool (gh
  vs git), construct the exact permission grant for any issue, PR, branch, or
  search operation, triage a failed GitHub command before asking for anything,
  and escalate for permission exactly once. Use when: pushing a branch, opening
  or approving a PR, commenting on or closing an issue, cloning or fetching a
  repo, deleting a remote branch, force-pushing, running gh search, or any "gh
  command failed / permission denied / not authorized" failure. Triggers: push
  this branch, open a PR, approve this PR, merge the PR, comment on the issue,
  clone this repo, delete the remote branch, force-push, gh permission denied,
  gh command failed, how do I get permission to, gh is not authorized, which
  permission do I need for, gh search prs, gh search commits.
version: 1.0.0
license: MIT
metadata:
  merged_from_family: github-access
  domain: tooling / git
  members_read: 2
  members:
    - permissioned-github
    - omni-github-skills
  reclassified_out_of_family:
    - omni-github-skills (skill discovery, not GitHub access — see C2)
  canonical_owner_of_permission_protocol: /root/skills_merged/skill-collection (Mode E)
  scripts_bundled: none — deliberately, see Confidence
  updated: 2026-09-19
---

# GitHub Access — the right tool, the exact grant, one ask

The agent environment restricts GitHub operations to a known subset. This skill
is the operational front-end for that restriction: **which binary to use, which
permission string to request, and how to escalate when a command is refused.**

The agent is restricted by default to a subset of GitHub actions. Everything in
this skill exists to make each request land inside that subset on the first try,
and to make the rare escalation cost the user exactly one prompt.

---

## When to use

Use this skill whenever a task touches **GitHub as a remote system** — reading
or writing issues, pull requests, branches, or search results — and especially
when a GitHub command has just failed.

| Intent | Mode |
|--------|------|
| Decide whether a command is `gh` or `git`, and shape it correctly | [A — Route-the-operation](#mode-a--route-the-operation) |
| Translate a planned command into its permission string | [B — Construct-the-grant](#mode-b--construct-the-grant) |
| A GitHub command just failed — figure out why before asking for anything | [C — Triage-the-failure](#mode-c--triage-the-failure) |
| A failure is confirmed as a permission failure — ask, then re-run | [D — Escalate-once](#mode-d--escalate-once) |
| Filter, count, or transform GitHub output | [E — Compose-without-pipes](#mode-e--compose-without-pipes) |

**Do not use this skill for:**

- Merging branches and archiving the losers, merge-strategy choice, or
  tag-before-delete archival — `/root/skills_merged/git-branch-merge/`.
- git worktrees for parallel work, port allocation, worktree teardown —
  `/root/skills_merged/git-worktree-parallel-dev/`.
- Discovering, scoring, vetting, or installing agent skills *from* GitHub —
  `/root/skills_merged/skill-collection/` (Modes A–D). That skill also carries
  the canonical, full permission protocol in its Mode E — see
  [Sibling boundaries](#sibling-boundaries).
- Local OmniRoute REST calls to `localhost:20128`. That is a local server, not
  GitHub's API — see [C1](#c1--who-owns-the-permission-protocol).

---

## Sibling boundaries

This skill owns **GitHub access operations and their permission grants**.

The full permission protocol — the format, the action table, and all eleven
worked examples — is owned canonically by `/root/skills_merged/skill-collection/`
(Mode E, "GitHub-permission-protocol"), which absorbed it from
`permissioned-github`. This skill **mirrors the operational core** so it can be
executed without opening a second file, and **defers canonical ownership**
there. The two are kept in agreement by construction: the tables below are the
same rules, reorganized for lookup during live work. If they ever appear to
diverge, `skill-collection` Mode E is authoritative and this file is stale.

---

## Modes / frameworks

### Mode A — Route-the-operation

Two binaries, one rule each. Picking wrong guarantees a failure.

| Operation | Binary | Mandatory shape |
|-----------|--------|-----------------|
| Issues, PRs, PR review/approve/merge, code search (`gh search prs`) | **`gh`** | Always pass **`-R ORG/REPO`** |
| Commit search (`gh search commits`) | **`gh`** runs it, but the **permission is `git.*`** — see [C5](#c5--gh-search-commits-maps-to-gitread-not-ghread) |
| Push, fetch, clone, checkout, remote branch delete | **`git`** | Remote URL or `origin` remote |

**Hard rules.**

- Do **not** use `curl` against GitHub's servers, and do **not** write scripts
  that call the GitHub API directly. GitHub work goes through `gh`/`git`.
  (Calling a *local* server on `localhost:20128` is a different channel and is
  unaffected — see [C1](#c1--who-owns-the-permission-protocol).)
- Do **not** pipe or redirect `gh` output — it will not work in this
  environment. Use [Mode E](#mode-e--compose-without-pipes) instead.
- Always set `-R ORG/REPO` on `gh`. An unscoped `gh` command does not name the
  resource and the grant cannot be built.

### Mode B — Construct-the-grant

The environment grants permissions in exactly this shape:

```text
<command-binary>.<action>(<resource_json>)
```

`resource_json` fields:

| Field | Required? | Meaning |
|-------|-----------|---------|
| `org` | **Mandatory** | GitHub organization. `*` = all organizations. |
| `repo` | **Mandatory** | GitHub repository. `*` = all repositories. |
| `pr` | Optional | Pull request number. `*` = all pull requests. |
| `issue` | Optional | Issue number. `*` = all issues. |
| `branch` | **Mandatory for `git.*` actions only** | Branch name. `*` = all branches. |

**Action table.**

| Binary | Action | Covers | Scoping notes |
|--------|--------|--------|---------------|
| `gh` | `read` | View PR details; `gh search prs` | `pr` is `*` for search |
| `gh` | `create` | Create issues or PRs | |
| `gh` | `update` | Comment, review, edit, close, reopen | |
| `gh` | `approve` | Approve a PR | |
| `gh` | `merge` | Merge a PR | |
| `git` | `read` | Clone, pull, fetch, checkout; `gh search commits` | **`branch` must be `*`** — read cannot be scoped to one branch |
| `git` | `create` | Push a branch that does not yet exist on the remote | |
| `git` | `update` | Push to an existing remote branch, **including force-push** | |
| `git` | `delete` | Delete a remote branch | |

**Anything outside this table is unsupported and will not be granted.** If the
needed operation is not listed, stop and tell the user what cannot proceed and
why — do not search for a workaround, and do not attempt an unlisted action
hoping it happens to be allowed.

**Keep the grant lean.** Omit empty fields rather than populating them with
placeholders. Never widen a scope to save a future prompt — see
[C6](#c6--lean-grant-vs-the-temptation-of-a-broad-one).

**Lookup — the common cases.**

```text
gh issue create --title "Bug report" --body "Description" -R myorg/myrepo
  → gh.create({"org": "myorg", "repo": "myrepo", "issue": "*"})

gh issue close 123 --comment "closing issue" -R myorg/myrepo
  → gh.update({"org": "myorg", "repo": "myrepo", "issue": "123"})

gh pr comment 123 --body "Looks good" -R myorg/myrepo
  → gh.update({"org": "myorg", "repo": "myrepo", "pr": "123"})

gh pr review 123 --approve --body "Looks good" -R myorg/myrepo
  → gh.approve({"org": "myorg", "repo": "myrepo", "pr": "123"})

git push origin feature/my-feature        # branch already exists on the remote
  → git.update({"org": "myorg", "repo": "myrepo", "branch": "feature/my-feature"})

git push origin feature/my-feature        # first push of a branch not yet on remote
  → git.create({"org": "myorg", "repo": "myrepo", "branch": "feature/my-feature"})

git fetch --all
  → git.read({"org": "myorg", "repo": "myrepo", "branch": "*"})

git clone https://github.com/myorg/myrepo.git
  → git.read({"org": "myorg", "repo": "myrepo", "branch": "*"})

git push origin --delete feature/my-feature
  → git.delete({"org": "myorg", "repo": "myrepo", "branch": "feature/my-feature"})

gh search prs -R myorg/myrepo --author alice
  → gh.read({"org": "myorg", "repo": "myrepo", "pr": "*"})
     (org-wide search uses `--owner myorg`; the grant then uses `repo: "*"`)

gh search commits -R myorg/myrepo --author alice
  → git.read({"org": "myorg", "repo": "myrepo", "branch": "*"})
     (commit search reuses the git read permission — request git.*, not gh.*)
```

### Mode C — Triage-the-failure

`permissioned-github` says to ask only after a command fails, but does not say
how to tell a *permission* failure from every other kind. Asking for a grant
when the real problem is a typo or a dead network wastes the user's one prompt
and trains them to approve blindly. Triage first, always.

| Symptom | Likely cause | Remedy |
|---------|--------------|--------|
| Message names a missing scope, permission, or authorization; or the word "denied" | **Permission failure** | Mode D — construct the grant and ask |
| `command not found` / `gh: command not found` | **Tool not installed** | Do not ask for permission. Report it; fall back to `git` for branch work; for issue/PR work, tell the user `gh` is unavailable |
| 401 / `Bad credentials` / `not logged in` | **Authentication failure** | Not a permission failure. Credentials need configuration — report it; do not request an action grant |
| 403 with a *policy* or *billing* reason, or a 404 on a repo that should exist | **Repository/org-level block** | Not grantable via this protocol. Report what was returned |
| Rate-limit message (secondary rate limit, `abuse detection`) | **Throughput limit** | Wait and retry the *same* command; no permission is needed |
| Timeout, DNS, or connection refused to github.com | **Network failure** | Retry once; then report. Not a permission failure |
| The command is on the action table but returned a syntax error | **Command shape** | Re-shape per Mode A (missing `-R`?) and retry; no permission needed |

**Ordering rule.** Triage → **then** decide. Never ask for a permission to
diagnose a non-permission failure, and never retry a command whose failure you
have not classified.

### Mode D — Escalate-once

Run this only after Mode C confirms a permission failure.

1. Construct the permission string per Mode B, keeping it lean and omitting
   empty fields.
2. Call `ask_permission` with `Action="custom"` and
   `Target=<permission-string>`. **Do not set `BypassSandbox`.**
3. Re-run the original command that was denied — unchanged.

**Escalation discipline.**

- **Ask once per distinct grant.** A distinct grant is the tuple
  (binary, action, org, repo, pr/issue/branch). Do not re-ask for a grant that
  was already requested in this session — either it was granted and the retry
  will succeed, or it was refused and re-asking only spams the user.
- **Never retry a denied command without a new grant.** A denied command
  re-run unchanged is an infinite loop with prompts.
- **A second denial of the same tuple means stop.** Report that the operation
  is not authorized, what was attempted, and what the user can do.
- **Confirm before destructive grants.** `git.delete` (remote branch) and
  `git.update` used as a force-push destroy recoverable state. State the
  target plainly and get an explicit go-ahead before requesting the grant —
  deletion and destruction are the class of action that always asks first.

**Fallback if `ask_permission` is not a callable tool in this runtime.** The
tool's availability depends on the host agent runtime and is not guaranteed.
If it is absent, do not silently skip the step: print the exact permission
string and the exact command it unlocks, and ask the user to grant it. A
correct, visible request is still useful; an invisible one is not.

### Mode E — Compose-without-pipes

The environment forbids piping or redirecting `gh` output. Filtering must
happen inside the command, using `gh`'s own output-control flags:

| Need | Instead of | Use |
|------|-----------|-----|
| Select fields | `gh pr list \| jq ...` | `gh pr list --json number,title,state` |
| Filter or transform | `... \| grep` / `awk` | append `--jq '<JMESPath>'` to the `--json` call |
| Full row template | `... \| column -t` | `--template '<format>'` |
| Find by content | `gh issue list \| grep bug` | `gh issue list --search 'bug in:title'` |
| Fewer rows | `... \| head` | `--limit 10` |
| Only open/closed | `... \| grep OPEN` | `--state open` |
| Across an org | `gh search prs -R o/r` | `gh search prs --owner myorg` (grant then uses `repo: "*"`) |

For `git`, the equivalent is native querying rather than shell plumbing:
`git branch --list`, `git for-each-ref`, `git log --format=...`,
`git remote -v`.

**Do not attempt to work around the pipe restriction** with temp files,
`tee`, process substitution, or a wrapper script. The restriction applies to
redirecting `gh` output, not to a particular syntax.

---

## Conflict resolutions

### C1 — Who owns the permission protocol

`skill-collection` Mode E and this skill both present the `gh`/`git` permission
protocol, because `permissioned-github` was absorbed into the former and is the
primary member of the latter.

*Resolution: one canonical owner, one mirror.* Rule: **`skill-collection`
Mode E is authoritative for the protocol's wording and examples; this file
restates the same rules in lookup form for live GitHub work and defers to it.
** The rules are identical by construction; if they ever differ, Mode E wins
and this file is stale. Both files agree that the `curl` prohibition targets
GitHub's servers, and that a local server on `localhost:20128` is a separate,
unaffected channel.

### C2 — `omni-github-skills` is named like a GitHub skill but is not one

Despite the `github` in its name, `omni-github-skills` documents searching,
scoring, malware/secret-scanning, and importing **agent skills from GitHub
repositories** into Claude/Gemini/OpenCode/Hermes directories. That is skill
curation, not GitHub access, and its body is an auto-generated stub with no
mapped endpoints.

*Resolution: reclassified out of the family.* Rule: **anything about acquiring,
vetting, or installing skills → `/root/skills_merged/skill-collection/`
(Modes A–B). This skill handles GitHub operations themselves.** Read as a
candidate, retained as an explicit non-member so the next merger does not
re-attempt it.

### C3 — "Only ask after a failure" vs. "stop immediately for unsupported ops"

`permissioned-github` says both: ask only when a command fails, *and* stop
immediately and report when an operation is unsupported. Read carelessly, an
agent could either spam prompts or silently give up on a recoverable failure.

*Resolution: triage is the gate between them.* Rule: **every failure goes
through Mode C first.** If Mode C says the operation is off the action table,
stop and report — no prompt is possible. If Mode C says permission failure,
Mode D asks. If Mode C says anything else, fix the actual cause. Neither rule
is ever reached directly from a raw error message.

### C4 — Read is coarse, writes are fine-grained

`git.read` must always carry `branch: "*"` and cannot be scoped to one branch,
while `git.create`/`update`/`delete` scope to a single branch. A naive sequence
— fetch, then push — requests a wildcard read followed by a narrow write.

*Resolution: anticipate the coarse read, request it once.* Rule: **for any
session that will clone, fetch, or pull, request the `git.read` wildcard grant
up front as part of the first failure's escalation, and reuse it for every
subsequent read in that session.** Never try to narrow a read to one branch;
it is not expressible.

### C5 — `gh search commits` maps to `git.read`, not `gh.read`

The binary that runs the command is not always the binary that owns the
permission. Commit search is invoked through `gh` but consumes the **git**
read permission.

*Resolution: preserve the asymmetry, and flag it.* Rule: **map by the table in
Mode B, not by the command's own binary.** `gh search prs` → `gh.read`;
`gh search commits` → `git.read`. This is the single most likely grant to get
wrong, because the natural instinct is to request `gh.*` for a `gh` command.

### C6 — Lean grant vs. the temptation of a broad one

Requesting `repo: "*"` or `branch: "*"` once, to avoid future prompts, is a
real incentive and a real security regression: it widens what a compromised or
mistaken command can touch. `permissioned-github` says keep the grant lean and
do not populate empty fields, but gives no reason, so the rule reads as
optional politeness.

*Resolution: minimum scope is a guardrail, not etiquette.* Rule: **every grant
is scoped to the smallest resource that satisfies the current command — the
one repo, the one PR number, the one branch.** Wildcards are correct only
where the protocol forces them (`git.read`'s mandatory `branch: "*"`), or
where the operation is genuinely org/repo-wide (a `--owner` search). Accept
the extra prompt; the cost of a prompt is a keystroke, the cost of an
over-broad grant is unbounded.

### C7 — Destructive operations vs. "just do it" autonomy

`git.delete` and force-push `git.update` are on the action table, so they are
grantable — but they destroy recoverable state on a remote that others share.

*Resolution: confirm before requesting.* Rule: **state the target and get an
explicit go-ahead before constructing a `git.delete` grant or a force-push
`git.update` grant.** Read operations and non-destructive writes (comment,
create issue, create PR, push a new branch) proceed normally. This matches the
standing rule that deletion always asks first.

---

## Step-by-step procedure

Run for any GitHub operation. Skip a step only with a reason.

1. **Route.** Identify the operation and pick `gh` or `git` (Mode A). If it is
   a `gh` command, write it with `-R ORG/REPO` from the start.
2. **Shape.** Confirm the command is on the action table (Mode B). If it is
   not, stop now and report that the operation is unsupported — no attempt,
   no prompt.
3. **Preview the grant.** Construct the permission string the command would
   need, and keep it minimal. Note whether it is a coarse read (C4) or an
   asymmetric mapping (C5).
4. **Execute.** Run the command. Do not pipe or redirect its output (Mode E).
5. **Triage on failure.** Classify the failure with Mode C before doing
   anything else.
6. **Escalate, if warranted.** Only a confirmed permission failure reaches Mode
   D: call `ask_permission` with `Action="custom"`,
   `Target=<permission-string>`, no `BypassSandbox`. If the tool is
   unavailable, print the string and the command and ask the user.
7. **Re-run the original command unchanged.** Never a modified version — a
   modified re-run invalidates the grant you just requested.
8. **Stop on a second denial of the same grant**, and report.
9. **Report** in the output format below.

---

## Output format

```text
GitHub access report

Operation: <what was attempted>
Command:    <exact command, including -R ORG/REPO>
Routed via: <gh | git>
Outcome:    <succeeded | permission-denied | unsupported | not-installed | auth-failure | network-failure>

—if a grant was needed—
Grant requested: <binary.action({...})>
Granted:        <yes | no | tool-unavailable>
Retry result:   <succeeded | denied again>

—if unsupported—
Unsupported because: <operation is not on the gh/git action table>
User action needed:  <what the user would have to do, if anything>

—if destructive—
Destructive op confirmed with user before grant: <yes | n/a>
```

---

## Confidence & unverified claims

**High confidence.** The permission format, the field list, the full `gh`/`git`
action table, the lean-grant rule, the "ask only on failure" discipline, the
`ask_permission` call shape (`Action="custom"`, `Target=<string>`, no
`BypassSandbox`), the re-run-the-original step, and the
no-piping-`gh`-output constraint are all read directly from
`permissioned-github` and are internally consistent. The eleven worked grants
were re-derived against the table and agree. Modes C, D, and E and conflicts
C1–C7 are synthesis over that verified base, not new factual claims.

**Verified in this environment.** `git` is installed at `/usr/bin/git`.
`gh` is **not installed** (`gh: command not found`), so no `gh` command, no
`--json`/`--jq`/`--search` flag syntax, and no permission string was exercised
here — every `gh`-related item is source-derived, and every `git`-derived grant
is untested against a live grant flow.

**Medium confidence.** Mode E's flag set (`--json`, `--jq`, `--template`,
`--search`, `--limit`, `--state`, and `--owner` on `gh search`) reflects `gh`'s
stable, long-standing output-control surface, but was **not verified against a
running `gh`** in this environment. Confirm exact spelling with
`gh help <command>` before relying on a specific flag combination.

**Low confidence / unverified — do not assert as fact.**

- **`ask_permission` and its `BypassSandbox` parameter are source-claimed.**
  Their availability depends on the host agent runtime. Mode D carries an
  explicit fallback for runtimes where the tool is absent.
- **"Other operations are not supported and the corresponding permission will
  not be granted"** is a claim about a grant backend that was not exercised
  here. It is treated as authoritative because it comes from the source and
  drives a safe (stop-and-report) behavior, but it is not independently
  confirmed.
- **No scripts are bundled, deliberately.** A command-to-permission parser was
  considered and rejected: mis-deriving a permission string risks issuing an
  over-broad grant, which is worse than no tool at all (see C6). The lookup
  table in Mode B is the artifact; derivation stays a human judgment.
- **`omni-github-skills`' stated capabilities** — 160+ provider categories,
  heuristic relevance scoring, malware and hardcoded-secret checking, import
  into Hermes/Claude/Gemini/OpenCode — are claims from an auto-generated stub
  whose body reads "_No endpoints mapped for this area yet._" They are
  out-of-family regardless (C2) and belong to `skill-collection`, which already
  flags them as unverified.
