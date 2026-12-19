---
name: parallel-agent-runs
description: "Multi-agent parallel execution for Claude Code: spawn N subagents that compete or collaborate on the same task in isolated git worktrees, evaluate results by metric or LLM judge, and merge the winner. Use when the user wants multiple approaches tried in parallel, agents to compete, fan-out/tournament/ensemble execution, A/B drafts, parallel optimization, or competing solutions compared. Requires a git repo."
license: MIT
metadata:
  version: 3.0.0
  author: Alireza Rezvani (merged & corrected)
  category: engineering
  updated: 2026-09-17
  source_members:
    - agenthub (v2.1.2)
  aliases:
    - agenthub
    - hub
---

# Parallel Agent Runs (AgentHub)

Spawn N parallel AI agents that work on the same task in isolated git worktrees.
The coordinator (you, the main session) evaluates the results by metric or LLM
judge and merges the winner. Every approach is preserved in the git DAG —
nothing is lost.

**Core principle: parallel competition, immutable history, best result wins.**

## When to Use

- "Try multiple approaches" / "have agents compete" / "fan-out" / "tournament"
- "Spawn N agents" / "compare different solutions" / "explore multiple strategies"
- Parallel optimization: latency, bundle size, query cost, memory
- Competing content drafts (blog posts, landing copy, threads) judged by quality
- Research synthesis where agents explore different source sets
- Bug fixes with several plausible approaches
- Test coverage gaps where different agents write different test suites

**Prerequisites:** a git repository (the session state, branches, and worktrees
are all git-based), and a task where "better" can be judged — by a number, or by
a reviewer.

**When NOT to use:** a single obvious implementation, a task with no evaluable
outcome, or a repo not under git. Also avoid it when N agents would mostly
produce the same answer — the diversity is the point.

## Related Skills

| Skill | Relationship |
|-------|--------------|
| `autoresearch-agent` | Single-agent optimization loop — use this skill when you want N agents competing instead of one iterating |
| `self-improving-agent` | Self-modifying agent — use this skill when you want external competition instead |
| `git-worktree-manager` | Git worktree utilities — this skill uses worktrees internally |

---

## How It Works

```
INIT ──> DISPATCH ──> MONITOR ──> EVALUATE ──> MERGE
                                       └──> ARCHIVE (no winner / all failed)
```

You are the **coordinator**. You don't get spawned — you spawn others. The full
coordinator playbook is in `agents/hub-coordinator.md`.

| Phase | You do | Command / script |
|-------|--------|------------------|
| **Init** | Define task, agent count, eval criteria; capture baseline | `/hub:init` or `scripts/hub_init.py` |
| **Dispatch** | Write per-agent task posts, create worktrees, spawn all agents in ONE message | `/hub:spawn` |
| **Monitor** | Read the board, check branch state | `/hub:status`, `scripts/dag_analyzer.py` |
| **Evaluate** | Rank results by metric, LLM judge, or hybrid | `/hub:eval`, `scripts/result_ranker.py` |
| **Merge** | Merge winner `--no-ff`, tag losers, clean up worktrees | `/hub:merge` |

### Slash commands

| Command | Purpose |
|---------|---------|
| `/hub:init` | Create a session — task, agent count, eval criteria |
| `/hub:spawn` | Launch N parallel subagents (supports `--template`) |
| `/hub:status` | Show DAG state, agent progress, branch status |
| `/hub:eval` | Rank results by metric or LLM judge |
| `/hub:merge` | Merge winner, archive losers, clean up |
| `/hub:board` | Read/write the message board |
| `/hub:run` | One-shot: init → baseline → spawn → eval → merge |

Each command is documented in `commands/<name>/SKILL.md`.

### One-shot vs step-by-step

```bash
# One command — full lifecycle
/hub:run --task "Reduce p50 latency below 150ms" --agents 3 \
  --eval "pytest bench.py --json" --metric p50_ms --direction lower \
  --template optimizer

# Or step by step when you want to inspect between phases
/hub:init  --task "Reduce API p50 latency" --agents 3 \
           --eval "pytest bench.py --json" --metric p50_ms --direction lower
/hub:spawn --template optimizer
/hub:status
/hub:eval
/hub:merge
```

Use `/hub:run` for well-understood, repeatable tasks. Use the step-by-step
sequence when you need to review dispatch prompts, watch progress, or override
the winner at merge time.

---

## Modes — Coordination Patterns

Four ways to organize the agents. Choose by task shape. (Source:
`references/coordination-strategies.md`.)

### Mode 1 — Fan-Out / Fan-In (default)

One coordinator dispatches the same task to N agents, each with a different
strategy or constraint. All run in parallel; results are evaluated; one winner
is merged.

```
         ┌─ Agent 1 (strategy: caching) ─┐
Task ──> ├─ Agent 2 (strategy: algorithm) ┤ ──> Evaluate ──> Merge Winner
         └─ Agent 3 (strategy: I/O) ────┘
```

**Use when:** optimization, competing implementations, A/B drafts, vendor
evaluation. **Agent count:** 2-5 (diminishing returns past 5).

### Mode 2 — Tournament (multi-round elimination)

Multiple rounds of fan-out/fan-in. Losers are eliminated, winners advance; each
round refines the task or raises the bar.

```
Round 1:  A1, A2, A3, A4  →  eval  →  A2, A4 advance
Round 2:  A2, A4           →  eval  →  A2 wins
```

**Use when:** large solution spaces that benefit from early pruning and
iterative refinement. **Implementation:** run init+spawn per round, merge the
winner into a new base branch, re-init against that base, repeat until
convergence or budget exhaustion.

### Mode 3 — Ensemble (combine all agents' work)

Each agent works on a **different subtask**; results are combined rather than
compared.

```
Agent 1: auth module
Agent 2: API routes       ──> cherry-pick all ──> combined result
Agent 3: database layer
```

**Use when:** large tasks that decompose into independent modules, or
multi-section documents. **Implementation:** give each agent a different task in
`/hub:init`, spawn with unique dispatch posts, then cherry-pick from each
instead of ranking.

### Mode 4 — Pipeline (sequential phases)

Agent N's output becomes agent N+1's input; each phase needs different
expertise.

```
Agent 1 (design) → Agent 2 (implement) → Agent 3 (test) → Agent 4 (optimize)
```

**Use when:** tasks with natural phases (design → implement → test), or
research → draft → edit workflows. **Implementation:** spawn one agent at a
time, merge its work, spawn the next from that base; each agent reads the
previous agent's result post for context.

> **Decision rule — the isolation principle:** in Modes 1-2, agents must never
> see each other's work; competition is meaningless if they copy each other.
> In Modes 3-4, agents legitimately build on prior output — but through the
> **coordinator**, who merges and re-dispatches. Agents still never read the
> board's other agent posts directly. If you find an agent reading another
> agent's branch, you have mis-configured the dispatch.

### Dispatch variation strategies

Even within fan-out, you can vary the dispatch to increase diversity:

| Strategy | Dispatch difference | Use case |
|----------|-------------------|----------|
| **Identical** | Same prompt to all | Pure competition |
| **Constrained** | Same goal, different constraints | "Use caching" vs "Use indexing" |
| **Seeded** | Same goal, different starting hints | Explore different regions of the space |
| **Role-varied** | Same goal, different personas | "As a performance engineer" vs "As a DBA" |

### Agent count

| Task complexity | Agents | Rationale |
|----------------|--------|-----------|
| Simple optimization | 2 | Two approaches is usually enough |
| Medium | 3 | Diverse approaches, manageable eval |
| Complex / creative | 4-5 | More exploration, higher eval cost |
| Subtask decomposition | N = subtasks | One per subtask (ensemble) |

---

## Modes — Agent Templates

Templates define the iteration loop embedded in each agent's dispatch prompt.
Use `--template` with `/hub:spawn` or `/hub:run`. (Source:
`references/agent-templates.md`.)

| Template | Loop | Use case |
|----------|------|----------|
| `optimizer` | Edit → eval → keep/discard → repeat ×10 | Performance, latency, size, content quality |
| `refactorer` | Restructure → test → iterate until green | Code quality, tech debt |
| `test-writer` | Write tests → measure coverage → repeat | Coverage gaps |
| `bug-fixer` | Reproduce → diagnose → fix → verify | Bug fixes with competing hypotheses |

The `optimizer` template is the flagship: each agent makes one focused change,
runs the eval command, commits if the metric improved, and reverts if not —
repeating up to 10 times. The template embeds the full loop in the dispatch
prompt, so it works standalone with no external dependencies.

The coordinator assigns **different strategies** per agent (e.g., caching /
algorithm / I/O batching for a latency task; benefit-led / social-proof /
urgency framings for landing copy).

---

## Evaluation Modes

### Metric-based (objective)

Best when a number exists: latency, throughput, size, pass rate, accuracy, word
count, readability, conversion.

```bash
python3 scripts/result_ranker.py --session 20260317-143022 \
  --eval-cmd "pytest bench.py --json" --metric p50_ms --direction lower
```

The ranker locates each agent branch's worktree via `git worktree list`, runs the
eval command with that worktree as its working directory, parses the metric from
stdout, and produces a ranked table with deltas from baseline.

> **Requirement:** the worktrees must exist at eval time. The ranker skips —
> silently — any branch without a worktree. If your eval comes back with fewer
> agents than you spawned, check that worktree provisioning happened in the
> dispatch phase.

### LLM judge (subjective)

Best for code quality, readability, architecture, or content. You read each
agent's diff (`git diff base...agent-branch`) and rank by, in order:

1. **Correctness** — does it solve the stated task?
2. **Completeness** — does it handle edge cases?
3. **Simplicity** — fewer lines changed = less risk
4. **Quality** — clean execution, no anti-patterns
5. **Performance** — efficient algorithms and data structures

> **Decision rule — simplicity vs completeness:** these can pull in opposite
> directions (a thorough fix touches more lines). The ordering above is the
> tie-breaker: correctness first, completeness second, simplicity only breaks a
> tie between otherwise-equal solutions. Do not invert it — rewarding minimal
> diffs produces shallow fixes.

```bash
/hub:eval --judge    # force LLM judge mode, ignoring configured metric
```

### Hybrid

Run the metric eval first; if the top two agents are within 10% of each other,
use LLM judge to break the tie. Weighting: 70% metric, 30% qualitative.

---

## Step-by-Step Procedure

1. **Confirm prerequisites.** Verify the working directory is a git repo (the
   init script errors out otherwise) and that the task has a judgeable outcome.
2. **Init.** `/hub:init --task "..." --agents N --eval "cmd" --metric name
   --direction lower|higher`. Or skip eval for pure LLM-judge work. This creates
   `.agenthub/sessions/{session-id}/config.yaml`, `state.json`, and the board.
3. **Capture the baseline** so deltas are meaningful (the metric's current value
   before any agent runs). `/hub:run` does this automatically.
4. **Dispatch.** Write a task assignment post to `.agenthub/board/dispatch/` per
   agent — include the task, constraints, expected output format, and eval
   criteria. Assign each agent a distinct strategy.
5. **Provision worktrees.** Create one worktree per agent branch, e.g.
   `git worktree add ../hub-agent-1 hub/{session-id}/agent-1/attempt-1`. The
   scripts do **not** do this for you (see the note below).
6. **Spawn all agents in a single message** so they run truly in parallel. Each
   agent gets: its session id, the path of its worktree, its dispatch post
   location, and the instruction to write its result to
   `.agenthub/board/results/agent-{i}-result.md`.
7. **Monitor.** `/hub:status` or `python3 scripts/dag_analyzer.py --status
   --session {id}`. Read `progress/` channel posts. Watch for stuck or crashed
   agents.
8. **Evaluate.** `/hub:eval`, or `result_ranker.py` directly. For subjective
   tasks, read the diffs yourself against the judge criteria.
9. **Merge.** `/hub:merge` (or `/hub:merge --agent agent-2` to override the
   winner). This merges the winner with `--no-ff`, tags losers as
   `hub/archive/{session}/{agent}`, cleans up worktrees, and posts a merge
   summary to the board.
10. **Handle failure explicitly** — see the table below; do not auto-retry
    without user approval.

### Failure handling

| Signal | Action |
|--------|--------|
| All agents crashed | Post a failure summary; archive the session; suggest different constraints, more agents, or a simplified task. Do NOT auto-retry without user approval. |
| Some agents failed | Evaluate only the successful ones; note failures in the eval summary; proceed if any agent succeeded. |
| No improvement over baseline | Show results with negative deltas; suggest the current implementation may already be near-optimal; archive. |
| Orphan worktrees | `python3 scripts/session_manager.py --cleanup {id}` |
| Session stuck in `running` | Check the board for progress; consider a timeout. |

## Session State Machine

```
init → running → evaluating → merged
                            → archived (no winner / all failed)
```

Managed by `scripts/session_manager.py` (`--list`, `--status ID`,
`--update ID --state X`, `--cleanup ID`).

## The Message Board

Location: `.agenthub/board/`. Append-only. YAML frontmatter required on every
post. Filenames: `{seq:03d}-{author}-{timestamp}.md`.

| Channel | Writer | Reader | Purpose |
|---------|--------|--------|---------|
| `dispatch/` | Coordinator | Agents | Task assignments |
| `progress/` | Agents | Coordinator | Status updates |
| `results/` | Agents + Coordinator | All | Final results + merge summary |

```bash
python3 scripts/board_manager.py --list
python3 scripts/board_manager.py --read results
python3 scripts/board_manager.py --post --channel progress --author agent-1 \
  --message "Iteration 3: p50=145ms"
python3 scripts/board_manager.py --thread {post-id} --message "..." --author agent-1
```

Result posts should follow this shape so the ranker and the judge can read them:

```markdown
---
author: agent-2
timestamp: 2026-03-17T15:20:33Z
channel: results
sequence: 2
parent: null
---

## Result Summary

- **Approach**: Replaced O(n²) sort with a hash map
- **Files changed**: 3
- **Metric**: 142ms (baseline: 180ms, delta: -38ms)
- **Tests**: all pass
- **Confidence**: High — all tests pass
- **Limitations**: none
```

## The Git DAG Model

Branch naming: `hub/{session-id}/agent-{N}/attempt-{M}` where the session id is
a `YYYYMMDD-HHMMSS` timestamp, N is the agent number, and M increments on retry.

- The DAG is **append-only**: never rebase or force-push agent branches, never
  delete commits (only branch refs after archival), and every approach is
  preserved via git tags.
- The **frontier** is the set of branch tips with no children — the latest state
  of each agent's work. `python3 scripts/dag_analyzer.py --frontier --session
  {id}` computes it; `--graph` renders the whole DAG.

## Scripts

| Script | Purpose | Example |
|--------|---------|---------|
| `hub_init.py` | Create `.agenthub/` and a session | `python3 scripts/hub_init.py --task "Optimize queries" --agents 3 --eval "python bench.py" --metric query_ms --direction lower` |
| `board_manager.py` | Board CRUD | `python3 scripts/board_manager.py --post --channel progress --author agent-1 --message "p50=145ms"` |
| `dag_analyzer.py` | Frontier detection, DAG graph, branch status | `python3 scripts/dag_analyzer.py --status --session 20260317-143022` |
| `result_ranker.py` | Rank agents by metric or diff | `python3 scripts/result_ranker.py --session 20260317-143022 --eval-cmd "pytest bench.py --json" --metric p50_ms --direction lower` |
| `session_manager.py` | Session state machine and cleanup | `python3 scripts/session_manager.py --list` |
| `dry_run.py` | Plugin self-validation: JSON/YAML/frontmatter validity, cross-file consistency, `--help` checks, referenced-file existence — **no sessions or worktrees created** | `python3 scripts/dry_run.py --verbose` |

All scripts support `--help` and most support `--demo` for example output. All
are stdlib-only Python.

## Output Format

When running or reporting a hub session, produce:

1. **Session summary** — task, agent count, eval metric and direction, baseline
2. **Ranked results table** — rank | agent | strategy | metric | delta vs
   baseline | files changed
3. **Per-agent one-liners** — the approach each agent took and its outcome
4. **Merge decision** — which agent won, why, and the merge command used
5. **Archived approaches** — the git tags created for non-winning branches, so
   nothing is lost
6. **Failure note** (if applicable) — which agents failed and the recommended
   next step

## Confidence & Unverified Claims

**High confidence:** the coordinator lifecycle, the four coordination patterns,
the four agent templates, the board/DAG model, eval modes, failure handling, and
the script CLI interfaces — all verified against the source scripts (`hub_init`,
`board_manager`, `dag_analyzer`, `result_ranker`, `session_manager` all have
`--demo` modes you can run to see exact output). The append-only/immutability
rules are internally consistent and sound git practice.

**Corrections made in this merge:**
- The source SKILL.md and `agents/hub-coordinator.md` instruct spawning with
  `Agent(prompt: ..., isolation: "worktree")` as if `isolation` were a standard
  Agent-tool parameter. **This could not be verified** as a real parameter, and
  the scripts provably do not create worktrees (`hub_init.py` only writes config
  and a `.gitignore`). This merge documents the portable recipe instead: you
  provision worktrees with `git worktree add` and pass each agent its absolute
  path. If your harness does support an isolation parameter, use it — the
  outcome is the same.
- Consequence of the above, made explicit: `result_ranker.py` resolves worktree
  paths via `git worktree list` and **silently skips** branches with no worktree.
  The source docs imply eval always runs. A missing-worktree session now has a
  diagnosable symptom (fewer ranked agents than spawned) instead of a silent
  wrong answer.
- `dry_run.py` is plugin self-validation, not a session dry-run; the source
  lists it only as a script without saying so. Clarified.
- The source's installation section (`clawhub install`, OpenAI Codex
  instructions) was dropped — it is distribution plumbing, not operational
  guidance, and references an install channel this skill cannot verify.

**Low confidence / unverified:**
- **The 10-iteration cap and the "3 consecutive no-improvement → change angle"
  rule** in the optimizer template are defaults, not tuned optima. They are
  reasonable for a token budget; adjust per task and budget.
- **"Diminishing returns beyond 5 agents"** — practitioner heuristic, not
  measured. True for most tasks; creative or highly parallelizable work may
  benefit from more.
- **The 10% tie threshold and 70/30 weighting in hybrid eval** — arbitrary
  defaults. They are defensible starting points, not calibrated values; say so
  when you report hybrid results.
- **Cost guidance is absent.** Spawning N agents each running up to 10 eval
  iterations can consume substantial tokens and CI time. The source skill does
  not budget for this; before a large run, confirm the user accepts the cost,
  especially with the `optimizer` template.

**Strategic note:** merging only the winner is the right default, but the losing
branches are tagged, not deleted — a well-run session is a portfolio of
approaches. When a losing approach looks strong but lost on a narrow metric, say
so in the merge summary; it is often worth a follow-up tournament round.
