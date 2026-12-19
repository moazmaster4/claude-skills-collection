---
name: agent-orchestration
description: >-
  Orchestrate sub-agents for tasks too large or too uncertain for one agent: decide
  whether to delegate at all, pick the delegation shape (single-hop dispatch, a
  hierarchical discover/analyze/plan/execute pipeline, or a parallel competitive
  spawn), enforce the depth and isolation rules that keep multi-agent runs from
  looping and diverging, and report results the principal can act on. Use when the
  user says orchestrate, delegate, break this into subtasks and use agents, spawn
  agents, run agents in parallel, coordinate a team of agents, use a hierarchical
  pipeline, fan out, or asks how many agents a task needs.
version: 1.0.0
license: MIT
metadata:
  category: engineering
  domain: agent-orchestration
  author: Alireza Rezvani (merged & corrected)
  updated: 2026-09-19
  source_members:
    - orchestrator-hierarchy (v1, hierarchical delegation pipeline)
    - spawn (v1, parallel worktree dispatch via /hub:spawn)
  closest_matches_read:
    - agent-protocol (inter-agent invocation + loop prevention)
    - agent-workflow-designer (workflow pattern selection + scaffolding)
    - omni-agents-a2a (OmniRoute JSON-RPC A2A client)
  deferred_to_siblings:
    - parallel-agent-runs (competitive worktree tournaments, eval, merge)
    - multi-agent-architecture (design-time topology, workflow patterns, inter-agent protocol)
    - agent-message-board (board CRUD for AgentHub sessions)
---

# Agent Orchestration

Decide *whether* to delegate, then *how* to delegate, then keep the run from looping,
diverging, or burning the budget while the agents work.

Two source skills contribute genuinely different orchestration styles, and the
assignment's closest matches were checked against already-merged siblings before
anything was duplicated (see "Sibling boundaries").

| Source | Style | Named mode |
|---|---|---|
| `orchestrator-hierarchy` | Deep hierarchical delegation through fixed phases — discover → analyze → plan → present → execute, with nested sub-agents at every level | MODE A — Hierarchical Pipeline |
| `spawn` | Flat parallel dispatch of N independent agents on the same task in isolated worktrees | MODE B — Parallel Spawn |

A third, unnamed-in-source style is the one you will actually use most often, and it
is the correct default: a single hop to one or two sub-agents with no ceremony.
It is recorded here as MODE C so that the two heavier modes are never reached by
default.

---

## When to use

- The user asks to **orchestrate**, **delegate**, or **coordinate** agents, or says
  "break this into subtasks and use agents", "spawn agents", "run agents in parallel",
  "fan out", "use a hierarchical pipeline".
- The task is too large, too uncertain, or too multi-disciplinary for one pass, and
  the user wants to know *how many* agents and *in what shape*.
- A multi-agent run is already in progress and is looping, diverging, or producing
  contradictory sub-agent outputs.
- هيكل هرمي، تفويض، تقسيم المهام على وكلاء، تشغيل وكلاء بالتوازي — النسخة العربية من
  هذه الطلبات (المصدر `orchestrator-hierarchy` مكتوب بالعربية).

**When NOT to use:** the task is solvable by one well-structured prompt. Delegating
such a task does not make it better; it makes it slower, costlier, and less
accountable. Name the concrete shortfall that a single agent cannot cover before
invoking any mode — if you cannot name one, stop.

**The one question that decides the mode:** does the task have one goal that many
approaches could reach (→ MODE B, agents compete), or many parts that one approach
must cover (→ MODE A, agents specialize)? If neither — one goal, one obvious path —
use MODE C or no delegation at all.

---

## Sibling boundaries

Content that already lives in a merged sibling is **not** repeated here. Follow the
pointer, do not restate.

| Topic | Go to | Rule |
|---|---|---|
| Competitive tournaments: N agents on the same task, metric/LLM-judge eval, merge the winner, archive losers | `parallel-agent-runs` | MODE B below gives only the dispatch contract and the isolation rule; the full init → spawn → eval → merge lifecycle lives there |
| Designing a multi-agent system: topology choice (supervisor / swarm / pipeline / orchestrator / router / evaluator), role and tool schemas, workflow scaffolding | `multi-agent-architecture` | That skill owns *design-time* architecture. This skill owns *runtime* delegation decisions |
| Inter-agent invocation syntax, `[INVOKE:role|q]`, `[CHAIN: ...]`, loop prevention, isolation phases, quality loop | `multi-agent-architecture` (MODE 3 PROTOCOL) | The two delegation-relevant consequences are restated in CR2 and CR3 below because they bind *this* skill's modes; the protocol itself is not duplicated |
| AgentHub message board reads, writes, threads | `agent-message-board` | Board plumbing is referenced, not re-specified |
| OmniRoute JSON-RPC A2A (`omni-agents-a2a`) | `omni-cli` and the omni skill family | Out of scope: that skill is a client for one product's remote A2A API, not a delegation technique. Its one transferable idea — discover a remote agent's capabilities via its agent card before calling it — is noted in the pitfalls |

---

## MODE A — Hierarchical Pipeline (from `orchestrator-hierarchy`)

Deep delegation for large, uncertain, multi-disciplinary tasks where nobody yet knows
what the work even is. The source defines a fixed five-phase pipeline, in Arabic, with
parallel sub-agents in the first three phases:

```
Phase 1: اكتشف (Discover)   — 4 agents in parallel
           discover-explore, discover-research, discover-structure, discover-risks
Phase 2: حلل (Analyze)      — 4 agents in parallel
           analyze-requirements, analyze-architecture, analyze-impact, analyze-alternatives
Phase 3: خطط (Plan)         — 4 agents in parallel
           plan-breakdown, plan-dependencies, plan-verification, plan-resources
Phase 4: اعرض وانتظر         — aggregator presents; the principal decides
Phase 5: نفذ (Execute)      — nested: executor-implement → test → review → optimize
```

**Use when:** the task is genuinely unscoped ("rebuild the onboarding flow", "is this
system salvageable"), multiple disciplines must agree before anything is built, and
the cost of a wrong direction is high.

**The source's seven rules, preserved and qualified** — the qualifications are this
merge's corrections, not the source's words:

| # | Source rule (Arabic) | Meaning | Qualification |
|---|---|---|---|
| 1 | لا تنفذ أي شيء بنفسك — استخدم task tool دائماً | Never do anything yourself; always delegate | **Qualified — see CR1.** Applies to *execution* of decomposable subtasks, not to framing, synthesis, adjudication, or delivery, which stay with the orchestrator |
| 2 | كل agent يشغل agents فرعيين جواه | Every agent spawns its own sub-agents | Applies in Phase 5 execution; discovery/analysis agents should stay flat (see CR2) |
| 3 | الـ nesting يستمر لأقصى درجة | Nesting continues to the maximum degree | **Qualified — see CR2.** Unbounded nesting is a recursion and budget hazard |
| 4 | كل agent يعمل حاجة واحدة محدودة | Each agent does one bounded thing | Held unconditionally. This is the load-bearing rule of the whole mode |
| 5 | اقرأ الملفات كاملة قبل التعديل | Read files fully before editing | Held unconditionally |
| 6 | اختبر بعد كل تغيير | Test after every change | Held, and extended: state the test that would fail if the change is wrong |
| 7 | راجع الجودة قبل التسليم | Review quality before delivery | Held unconditionally |

**Sizing the grid — this merge's addition.** The source's 4+4+4 grid is a *default
template for unknown-shape tasks*, not a mandate. Escalate, do not start there:

| Signal | Shape |
|---|---|
| One named shortfall, one discipline | No delegation — single agent |
| Task decomposes into 2–3 known parts | 2–3 sub-agents, single hop (MODE C) |
| Uncertain scope, one discipline | Discover phase only (4 agents), then decide |
| Uncertain scope, multi-disciplinary, high stakes | The full 4+4+4 grid (MODE A) |

---

## MODE B — Parallel Spawn (from `spawn`)

Flat dispatch of N independent agents on the *same* task, each in its own isolated
worktree, each pursuing a *different* strategy. Diversity is the point: if N agents
would produce the same answer, the spawn was wasted.

**Use when:** one goal, many plausible approaches — optimization (latency, size,
cost), competing bug-fix hypotheses, A/B content drafts, "try it several ways".

**Do not use when:** there is no way to judge "better" (no metric and no reviewer),
the repo is not under git, or the task has a single obvious implementation. This mode
pays for itself only if the outputs differ meaningfully.

**Dispatch contract** — copied from the source and made portable. The source's
`Agent(prompt: ..., isolation: "worktree")` form assumes an `isolation` parameter that
could not be verified as a real Agent-tool capability, and the source's own scripts
provably do not create worktrees. Use the portable recipe: provision the worktree
yourself and pass the absolute path.

```text
Agent(
  prompt: "You are agent-{i} in session {session-id}.

Your task: {task}

Read your full assignment at {board}/dispatch/{seq}-agent-{i}.md

Instructions:
1. Work in your worktree at {worktree-path} — make changes, run tests, iterate
2. Commit all changes with descriptive messages
3. Write your result summary to {board}/results/agent-{i}-result.md
   Include: approach taken, files changed, metric if available, confidence level
4. Exit when done

Constraints:
- Do NOT read or modify other agents' work
- Do NOT access {board}/results/ for other agents
- Commit early and often with descriptive messages
- If you hit a dead end, commit what you have and explain in your result"
)
```

**Templates** — the iteration loop embedded in each dispatch prompt, selected with
`--template`:

| Template | Loop | Use case |
|---|---|---|
| `optimizer` | Edit → eval → keep/discard → repeat ×10 | Performance, latency, size reduction |
| `refactorer` | Restructure → test → iterate until green | Code quality, tech debt |
| `test-writer` | Write tests → measure coverage → repeat | Test coverage gaps |
| `bug-fixer` | Reproduce → diagnose → fix → verify | Bug fix with competing approaches |

Assign **each agent a different strategy** within the template (caching vs algorithm
vs I/O for a latency task; benefit-led vs social-proof vs urgency for copy). The full
dispatch-prompt text for each template is in `references/dispatch-templates.md`.

**Critical rules, held unconditionally:**

1. **All agents in ONE message** — every Agent tool call goes in a single response.
   Sequential dispatch is not a slower version of this mode; it is a different mode.
2. **One worktree per agent**, never a shared working tree.
3. **Never modify the session config after spawn** — agents depend on stable config.
4. **Each agent gets a unique, sequentially numbered dispatch post.**

**What happens after spawn** — evaluation, ranking, and merging the winner are *not*
part of this skill. They belong to `parallel-agent-runs` (`/hub:status`, `/hub:eval`,
`/hub:merge`). Report the spawn, then hand off.

---

## MODE C — Single-Hop Dispatch (default)

One orchestrator, one to three sub-agents, one level deep, no board, no phases, no
worktrees. Reach this by default and leave it only when the task demonstrably
outgrows it.

**Use when:** the task decomposes into 2–3 parts with clear boundaries, each part is
one bounded thing, and you will synthesize the results yourself.

Procedure: name the parts → dispatch each as a separate sub-agent in one message with
its bounded scope and expected output format → read all results → synthesize and
deliver yourself. Do not let a sub-agent deliver to the principal directly; the
orchestrator owns the synthesis and the answer.

---

## Conflict resolutions (decision rules)

### CR1 — "Never do anything yourself" vs the orchestrator's own duties

`orchestrator-hierarchy` rule 1 delegates *everything*. MODE B's coordinator, and
basic practice, require the orchestrator to frame the task, write the dispatch
prompts, synthesize results, adjudicate conflicts, and deliver to the principal —
work that cannot be delegated without losing the person who is accountable.

**Hypotheses considered:**
1. Rule 1 is literal and universal — any orchestrator work is a violation. (Refuted:
   the source's own Phase 4 has an *aggregator* presenting to the principal, which is
   orchestrator-side synthesis, not delegation.)
2. Rule 1 is aspirational and safely ignored. (Refuted: it exists because an
   orchestrator that implements directly stops orchestrating — the failure is real.)
3. **The rule binds execution, not ownership.** (Supported by both sources: `spawn`
   has the coordinator writing dispatch posts, provisioning worktrees, and reporting
   to the user, while the agents alone do the implementation work.)

**Resolution (confidence: HIGH).** Decision rule:
- **Delegate:** any decomposable implementation subtask that one bounded agent can
  complete and be evaluated on.
- **Keep:** task framing, decomposition, dispatch prompts, synthesis of sub-agent
  outputs, conflict adjudication, confidence scoring, and delivery to the principal.
- If you find yourself implementing a subtask you already dispatched, stop — either
  the dispatch was too vague, or the subtask was never delegatable. Name which.

### CR2 — "Nesting to the maximum degree" vs the depth-2 call-chain cap

`orchestrator-hierarchy` rule 3 pushes nesting as deep as possible. `agent-protocol`
makes "maximum depth = 2" an unconditional hard rule. Taken at face value, MODE A
itself is illegal.

**Resolution (confidence: HIGH, and it must match `multi-agent-architecture` CR1).**
The two govern different coordination mechanisms:
- **Synchronous request/response chains** (`[INVOKE:role|q]`-style, where each hop is
  an LLM reasoning step): **cap at depth 2.** Exceed it and the tail of the chain is
  divorced from the original intent, and the budget is gone.
- **Delegation through artifacts** (dispatch posts, worktrees, result files — exactly
  what MODE A and MODE B use): **deeper structures are allowed**, because feedback
  flows as persisted state, not nested live calls.
- **Nesting budget — this merge's addition, since the source gives none:** in MODE A,
  cap at three delegation levels (orchestrator → phase agent → executor → specialist).
  Treat a fourth level as a design smell: the subtask should have been flattened or
  reassigned. The source says "maximum degree" and gives no way to know when to stop;
  a stated ceiling is more executable than an unbounded instruction, and it is a
  default to override with reason, not a measured optimum.

### CR3 — Agent isolation vs shared context

`spawn` forbids agents from reading each other's work. MODE A's nested agents
inherently build on upstream output. Both are stated without qualification.

**Resolution (confidence: HIGH, matching `parallel-agent-runs`' isolation principle).**
Isolation protects *comparison*; sharing protects *composition*:
- **In MODE B**, agents must never see each other's work, branches, or result posts.
  Competition is meaningless if agents copy each other. If an agent is reading another
  agent's branch, the dispatch was misconfigured — fix the dispatch, not the agent.
- **In MODE A/C**, later agents legitimately consume earlier output, but **through the
  orchestrator**, who merges and re-dispatches. Agents never read each other's
  in-progress reasoning directly; they receive the orchestrator's distilled artifact.
- Isolation forbids reading another agent's *in-progress opinion*. Reading a
  pre-existing durable fact from a knowledge base is always allowed.

### CR4 — Autonomous execution vs "present and wait" (Phase 4)

`orchestrator-hierarchy` Phase 4 makes a human checkpoint mandatory before execution.
That is right for high-stakes, low-reversibility work and wrong for a routine task the
user already scoped.

**Resolution (confidence: MEDIUM — a stakes-based interpolation, not a source rule).**
Gate the gate:
| Stakes | Phase 4 checkpoint |
|---|---|
| Reversible, cheap, well-scoped | Skip — proceed to execution and report |
| Operational, reversible with effort | Present the plan; proceed unless the user objects |
| Strategic, costly, or hard to reverse | Present and **wait** for explicit approval |
| Irreversible | Wait, and additionally run the sub-agent outputs through peer verification and a critic pre-screen (see `multi-agent-architecture` MODE 3) |

### CR5 — Fixed 4+4+4 roster vs "smallest pattern first"

The source prescribes 16 discovery/analysis/planning agents. Every sibling skill
warns that over-orchestration is the top failure mode.

**Resolution (confidence: HIGH).** The grid is a template for unknown-shape,
multi-disciplinary, high-stakes work — reached by escalation from MODE C, never
started at. See the sizing table under MODE A. If you cannot say why MODE C fails,
you are in MODE C.

---

## Step-by-step procedure

1. **Name the single-agent shortfall.** What specifically cannot be done in one pass?
   If you cannot answer in one sentence, do not delegate.
2. **Classify the task shape.** One goal, many approaches → MODE B. Many parts, one
   direction → MODE A or C. Neither → no delegation.
3. **Check reversibility and set the checkpoint** (CR4). Decide now whether execution
   waits for the user; do not decide mid-run.
4. **Scope each sub-agent to one bounded thing** (MODE A rule 4 — the load-bearing
   rule). If a sub-agent's scope cannot be stated in one sentence, split it.
5. **Write the dispatch.** Task, constraints, expected output format, and — for MODE B
   — the isolation constraints and the result-post path. Assign different strategies
   per agent. Never modify config after spawn.
6. **Dispatch everything in one message** so the agents run truly in parallel.
7. **Apply the depth and isolation rules while they run** (CR2, CR3). Watch for
   looping, divergence, and agents reading each other's work.
8. **Handle contradiction explicitly.** When sub-agents disagree, surface the conflict
   and pick a resolution strategy — conservative (worse case), probabilistic (weight by
   confidence), escalate, or time-box — and say which you chose. Never silently pick
   one to make the synthesis look clean.
9. **Synthesize yourself** (CR1). The orchestrator owns the answer; sub-agents supply
   parts. Do not let a sub-agent deliver to the principal.
10. **Verify before delivery** (MODE A rule 7): test after every change, state the test
    that would fail if the change is wrong, and read files fully before editing them.
11. **Report** in the output format below, including the delegation audit.

---

## Output format

```
DELEGATION DECISION
Mode: [A hierarchical | B parallel spawn | C single-hop | none] — one-sentence reason
Checkpoint: [none | report-and-proceed | present-and-wait] — per CR4

SUB-AGENTS
| # | Scope (one sentence) | Strategy / angle | Result | Confidence |

SYNTHESIS
[The answer, bottom line first — written by the orchestrator, not a sub-agent]

DISAGREEMENTS (if any)
[Conflict] — [resolution strategy chosen] — [why]

DELEGATION AUDIT
- Tasks delegated: N | kept by orchestrator: [framing, synthesis, adjudication, delivery]
- Nesting depth reached: [n] of 3 (CR2)
- Isolation held: [yes / violation found and fixed]

CONFIDENCE
[high | medium | low] — [what is verified vs assumed]
```

---

## Pitfalls

- **Over-orchestrating** a task one prompt could solve — the number-one failure, and
  the one `orchestrator-hierarchy` rule 3 ("nest to the maximum") actively invites.
- **Delegating the synthesis.** A sub-agent cannot be accountable for the final
  deliverable. If the principal is reading a sub-agent's draft, the orchestrator
  skipped step 9.
- **Vague dispatch prompts.** Scope that cannot be stated in one sentence returns work
  that cannot be synthesized.
- **Sequential dispatch of a parallel mode.** Spawning agents one message at a time
  silently converts MODE B into MODE C with extra overhead.
- **Unbounded nesting.** Each level costs latency and tokens and drifts further from
  the original intent. Cap at three; treat four as a smell (CR2).
- **Calling a remote agent without discovering its capabilities first.** The one
  transferable idea from `omni-agents-a2a`: read the agent card / capability list
  before assuming a remote agent can do what you are about to ask.
- **Modifying session config after spawn.** Agents are running against it.

---

## References

- `references/dispatch-templates.md` — the four MODE B dispatch-prompt templates
  (`optimizer`, `refactorer`, `test-writer`, `bug-fixer`) with the full loop text,
  copied from the `spawn` / AgentHub template set and made worktree-portable.

---

## Confidence & unverified claims

**HIGH confidence:**
- The three modes and their selection logic. MODE A's five phases, the 16 named
  discovery/analysis/planning agents, and the seven rules are quoted from
  `orchestrator-hierarchy`; MODE B's dispatch contract, four templates, and four
  critical rules are quoted from `spawn`. Both are internally coherent and executable.
- CR1, CR2, CR3. Each resolution follows from what the sources themselves say, and CR2
  / CR3 are deliberately consistent with `multi-agent-architecture` CR1 and
  `parallel-agent-runs`' isolation principle so the merged set does not contradict
  itself.

**MEDIUM confidence:**
- CR4's stakes table. It is a reasonable interpolation; no source states it.
- The three-level nesting ceiling in CR2. It is more executable than the source's
  unbounded "maximum degree", but it is an invented default, not a measured optimum —
  override it with reason for a specific task and say so.

**LOW confidence / flagged:**
- **The `isolation: "worktree"` Agent-tool parameter is unverified.** The source
  (`spawn`) and its sibling both present it as standard; it could not be confirmed, and
  the source's own scripts provably do not create worktrees. This skill documents the
  portable recipe (provision the worktree, pass the absolute path) instead. If your
  harness does support such a parameter, use it — the outcome is the same.
- **The fixed 4+4+4 grid is a template, not a calibrated recommendation.** It comes
  from one implementation of a hierarchical pipeline and has not been validated against
  alternatives. The escalation ladder in MODE A is this merge's guardrail against
  reaching it unnecessarily.
- **The optimizer template's ×10 iteration cap** is a default, not a tuned optimum.
- **Cost is unbudgeted in both sources.** MODE A's 16 agents and MODE B's N agents
  each running up to 10 iterations consume substantial tokens. Before a large run,
  confirm the user accepts the cost — neither source prompts for it.
- **`orchestrator-hierarchy`'s frontmatter is incomplete** (no version, no license, no
  metadata) and it carries no scripts or references; its board and session tooling is
  inherited from the AgentHub plugin rather than bundled. Nothing in this skill depends
  on that tooling being present.
- **Dropped as out of scope:** `omni-agents-a2a`'s OmniRoute JSON-RPC client (belongs
  with the omni skill family), `agent-protocol`'s full protocol specification and output
  formats (already in `multi-agent-architecture`), and `agent-workflow-designer`'s
  pattern catalog and `workflow_scaffolder.py` (same). Retained only: the depth-2 and
  isolation consequences that bind this skill's modes, and the agent-card discovery
  habit noted in Pitfalls.
