---
name: memory-health-dashboard
description: Show AgentHub session status, agent branch progress, and DAG frontier state. Use when checking on a multi-agent run — "what are the agents doing", "is the session done", "which agents are still running", "show hub status", "session dashboard", "agent progress", "check the frontier".
version: 1.0.0
metadata:
  source_members:
    - status (agenthub /hub:status command)
  domain: agents / claude-code
  consolidated_from: 1 member
---

# Session Status Dashboard

Display the current state of an AgentHub multi-agent session: which agent branches exist, how many
commits each has, which are still on the frontier (unmerged leaves), and the recent board activity.

## When to use

- You kicked off a multi-agent run (via `agenthub`, or `parallel-agent-runs` / `agent-orchestration`)
  and want to know where it stands.
- A user asks "are the agents done?", "what's the status?", "show me the session".
- Before ranking or merging — you need to confirm every agent has posted results first.
- A run looks stalled and you need to see whether any branch is still advancing.

## When NOT to use

- **Ranking results** — that is `agent-eval-ranking` (the `/hub:eval` step). This skill only reports.
- **Merging a winner** — `git-branch-merge` owns that, and it already handles the worktree-before-ref
  ordering this skill's cleanup depends on.
- **Spawning or initializing a session** — `agenthub` / `agent-orchestration` mode A.
- **OmniRoute server health** (circuit breakers, provider status) — that is a different `health`
  surface; this skill is about agent *session* state, not router health.

## Modes / frameworks

### Mode A — Full session status (default)

Three-script sequence, credited to the source member. All three are bundled in `scripts/` and are
self-contained Python (stdlib only).

```bash
# 1. Session overview: task, agent count, base branch, eval command, state
python3 scripts/session_manager.py --status <session-id>

# 2. DAG analysis: per-agent branch table + frontier detection
python3 scripts/dag_analyzer.py --status --session <session-id>

# 3. Recent board activity
python3 scripts/board_manager.py --read progress
```

### Mode B — List and locate (run first)

There is no "latest session" shorthand — see conflict C1. When no session id is known:

```bash
python3 scripts/session_manager.py --list
```

### Mode C — Machine-readable

Every script accepts `--format json` for programmatic consumption or piping into other tooling.

### Mode D — Demo / dry-run

`--demo` on any script renders canonical sample output without touching a real repo. Use it to
verify the dashboard renders, or to see the expected shape before running against a live session.

## Conflict resolutions (explicit decision rules)

### C1 — "no argument means latest session" is NOT implemented (HIGH)

The source member advertises:

```
/hub:status                        # Status for latest session
/hub:status 20260317-143022        # Status for specific session
```

But `session_manager.py --status` **requires** a session id — it has no "latest" resolution. Running
the documented no-argument form errors out instead of showing anything.

**Resolution:** the no-arg case is a two-step. Run Mode B (`--list`) first, take the newest session
id from the list, then run Mode A with it. `--list` sorts by creation time, so the last row is the
latest. Never promise a user that a bare status call works.

### C2 — `{skill_path}` is an undefined placeholder (HIGH)

The source member writes its commands as `python {skill_path}/scripts/session_manager.py`, but
`{skill_path}` is a plugin-template variable that is never resolved in a normal skill invocation —
the same defect `git-branch-merge` found in its sibling member. Executed verbatim, every command
fails.

**Resolution:** the scripts are bundled in this skill's own `scripts/` directory. Invoke them as
`python3 <this-skill-dir>/scripts/<script>.py`, or resolve the directory once:

```bash
SKILL_DIR="$(dirname "$(readlink -f "$0")")"   # or the absolute path of this skill
python3 "$SKILL_DIR/scripts/session_manager.py" --status <session-id>
```

### C3 — The output format is accurate, verified (HIGH, favorable finding)

The member's documented output table was checked against actual script output and matches exactly —
column names, widths, and the `frontier` status label all come straight from
`dag_analyzer.py --status`. No correction needed; the format section below reproduces it faithfully.

### C4 — The `progress` board channel is real (MEDIUM)

Step 3 reads `board_manager.py --read progress`. Verified that `progress` is one of the three real
channels (`dispatch`, `progress`, `results`). Safe to use as documented; `results` is the channel to
read when checking whether agents have finished.

### C5 — The `command:` frontmatter key is plugin-specific (MEDIUM)

The source carried `command: /hub:status`. That is an AgentHub slash-command binding, not a skill
attribute, and it does not apply once the skill stands alone.

**Resolution:** dropped. The trigger phrases now live in `description`, which is what Claude Code
actually matches on. Consistent with how `git-branch-merge` handled the same key.

### C6 — "Suggest `/hub:eval`" crosses into another skill (LOW)

The member's "After Status" section advises running `/hub:eval` when all agents have posted results.

**Resolution:** kept as a *pointer*, not a procedure. This skill detects the condition (all branches
off the frontier, results posted); it does not perform ranking. Cross-reference: `agent-eval-ranking`.

## Step-by-step procedure

1. **Find the session.** If the user gave a session id, skip to step 3. Otherwise run
   `session_manager.py --list` and read off the newest id (last row).
2. **Sanity-check that a session exists.** If `--list` returns nothing, there is no AgentHub session
   in this repo — do not fabricate output; tell the user no session was found.
3. **Session overview.** `session_manager.py --status <id>` — state (`init` / `running` / `merged`),
   task, agent count, base branch, eval command, metric, timestamps.
4. **Branch and frontier status.** `dag_analyzer.py --status --session <id>` — per-agent table with
   commit counts and `frontier` vs merged/archived status.
5. **Board activity.** `board_manager.py --read progress` for in-flight notes; switch to
   `--read results` to see finished work.
6. **Interpret.**
   - Every branch off the frontier **and** results posted → the run is complete; suggest ranking.
   - Some branches still `frontier` → agents are still working; say which are done vs in-progress and
     offer to check again later.
   - All branches `frontier` but no board posts for a long while → possibly stalled; report the last
     update timestamps rather than guessing.
7. **Do not mutate.** This skill is read-only. Cleanup (`session_manager.py --cleanup`) moves
   worktrees and changes session state — that belongs to `git-branch-merge`, which orders worktree
   removal before ref deletion. Never run `--cleanup` from here.

## Output format

```
Session: 20260317-143022 (running)
Task: Optimize API response time below 100ms
Agents: 3 | Base: dev

AGENT    BRANCH                                        COMMITS  STATUS     LAST UPDATE
agent-1  hub/20260317-143022/agent-1/attempt-1         3        frontier   2026-03-17 14:35:10
agent-2  hub/20260317-143022/agent-2/attempt-1         5        frontier   2026-03-17 14:36:45
agent-3  hub/20260317-143022/agent-3/attempt-1         2        frontier   2026-03-17 14:34:22

Recent Board Activity:
  [progress] agent-1: Implemented caching, running tests
  [progress] agent-2: Hash map approach working, benchmarking
  [results]  agent-2: Final result posted
```

Present it as-is; the columns are already aligned by the script. Add at most a one-line verdict
("2 of 3 agents finished") above the block — do not reformat the table.

## Confidence & unverified claims

- **HIGH** — the three scripts' interfaces, output format, channel names, the `frontier` status label,
  and conflict C1/C2 (both reproduced by inspection and by running the scripts' `--help` / `--demo`).
- **MEDIUM** — the interpretation heuristics in step 6 (complete vs stalled). They are reasonable
  inferences from the state machine, not documented behavior.
- **LOW / unverified:**
  - Whether `--cleanup` is ever safe to run standalone. Its worktree handling was *not* exercised
    here; `git-branch-merge` documents the ordering hazard it can trip. Treated as off-limits.
  - The "last row of `--list` is the latest session" rule in C1. `--list` shows creation-ordered rows
    in demo output, but the sort key was not verified against a repo with many real sessions. If the
    ordering matters, confirm by reading the timestamps in the detail view rather than trusting row
    position.
  - AgentHub-specific runtime behavior (how `LAST UPDATE` is populated for a live agent) — no active
    session existed to observe.
  - No web search was performed; everything above was verified locally against the bundled scripts.

## Provenance

Single-member family. Source member: `status` (the AgentHub `/hub:status` command at
`/root/.claude/skills/agenthub/skills/status/`). Its three referenced scripts —
`session_manager.py`, `dag_analyzer.py`, `board_manager.py` — lived in the plugin root, not the
member's own directory; they are bundled here so the skill is self-contained. The original member is
untouched.
