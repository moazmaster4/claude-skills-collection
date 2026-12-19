---
name: multi-agent-architecture
description: >-
  Design, orchestrate, and evaluate multi-agent systems. Use when the user asks to
  design an agent architecture, pick an orchestration pattern (supervisor, swarm,
  pipeline, orchestrator, router, evaluator), define agent roles and tool schemas,
  specify inter-agent communication protocols and handoff contracts, prevent agent
  call loops, add quality gates or human-in-the-loop approval, or evaluate agent
  performance from execution logs. Covers architecture selection, workflow
  scaffolding, inter-agent protocol, and runtime evaluation.
version: 2.0.0
license: MIT
metadata:
  category: engineering
  domain: multi-agent-systems
  consolidated_from:
    - agent-designer
    - agent-protocol
    - agent-workflow-designer
  updated: 2026-09-17
---

# Multi-Agent Architecture

Design production-grade multi-agent systems: choose the right topology, define roles
and tool contracts, wire a loop-safe communication protocol, and evaluate the result
against cost, latency, and quality metrics.

This skill consolidates three complementary bodies of technique:

| Source skill | What it contributes | Named mode |
|---|---|---|
| `agent-designer` | Architecture pattern catalog, role/tool design, evaluation methodology, three working scripts | ARCHITECTURE mode, EVALUATION mode |
| `agent-workflow-designer` | Workflow patterns, handoff contracts, context/cost discipline, scaffolder script | WORKFLOW mode |
| `agent-protocol` | Inter-agent invocation syntax, loop prevention, isolation rules, conflict surfacing, quality loop | PROTOCOL mode |

## When to use

- A single well-structured prompt is insufficient for the task's complexity.
- The user needs specialist agents with explicit boundaries and handoff contracts.
- The user asks "should I use a supervisor / swarm / orchestrator / pipeline pattern?"
- An agent team keeps looping, deadlocking, or silently disagreeing.
- Tool schemas, retry/timeout policy, or quality gates need to be specified.
- Execution logs exist and performance/cost must be diagnosed.

**When NOT to use:** the task is solvable by one well-structured prompt. Over-orchestration
is the single most common failure mode here (see Pitfalls). Reach for this skill only
after a single-agent attempt has a named, concrete shortfall.

## Modes

### MODE 1 — ARCHITECTURE (from `agent-designer`)

Whole-system design: topology, roles, tools, memory, scaling.

**Pattern catalog** (selection is driven by team size + performance requirements):

| Pattern | Team size | Complexity | Choose when |
|---|---|---|---|
| Single Agent | 1 | Low | Simple, focused tasks with clear boundaries |
| Supervisor | 2–8 | Medium | Hierarchical decomposition with centralized control |
| Swarm | 3–20 | High | Distributed problem solving, fault tolerance, parallelism |
| Hierarchical | 5–50 | Very high | Multi-level organizational structure |
| Pipeline | 3–15 | Medium | Sequential processing with specialized stages |

**Role specification framework** — define all five for every agent:
Identity (name, purpose, core competencies) → Responsibilities (primary tasks, decision
boundaries, success criteria) → Capabilities (tools, knowledge domains, processing limits)
→ Interfaces (input/output formats, protocols) → Constraints (security boundaries,
resource limits, operating guidelines).

**Common archetypes:** Coordinator, Specialist, Interface, Monitor.

**Tool design principles:** single responsibility; idempotency (same operation safely
repeatable, failed operations safely retryable); composability (standard interfaces,
chain-friendly outputs); robustness (input validation, graceful degradation, timeouts);
schema design with strong typing, standardized error responses, and versioning.

**Memory patterns:** short-term (context windows, session state, cache), long-term
(persistent storage, knowledge base, experience replay, consolidation), shared
(collaborative knowledge with access control and partitioning).

**Scaling:** horizontal (agent replication, load distribution, resource pooling) vs
vertical (capability enhancement, tool expansion, larger context). Optimize via caching,
parallelism, and systematic bottleneck elimination — measure before optimizing.

**Script support:**

```bash
# Design an architecture from requirements JSON
python3 scripts/agent_planner.py assets/sample_system_requirements.json -o my_arch
# -> my_arch.json, my_arch_diagram.mmd (Mermaid), my_arch_roadmap.json

# Generate OpenAI/Anthropic-compatible tool schemas
python3 scripts/tool_schema_generator.py assets/sample_tool_descriptions.json -o my_tools
# -> my_tools.json, my_tools_openai.json, my_tools_anthropic.json,
#    my_tools_validation.json, my_tools_examples.json
```

Input schemas for both scripts are documented in `references/` and demonstrated by the
files in `assets/`.

### MODE 2 — WORKFLOW (from `agent-workflow-designer`)

Deterministic control flow *between* agents, once the architecture is chosen.

| Pattern | Use when |
|---|---|
| `sequential` | Strict step-by-step dependency chain |
| `parallel` | Independent subtasks fan out, then fan in |
| `router` | Dispatch by intent/type, with a fallback handler |
| `orchestrator` | Dynamic planning and DAG dependency management |
| `evaluator` | A generator + quality-gate loop is mandatory before finalization |

**Handoff minimum contract** — every edge in the workflow must carry:
`workflow_id`, `step_id`, `task`, `constraints`, `upstream_artifacts`, `budget_tokens`,
`timeout_seconds`.

```bash
python3 scripts/workflow_scaffolder.py orchestrator --name incident-triage \
  --output workflows/incident-triage.json
```

**Discipline (non-negotiable in this mode):**
1. Start with the smallest pattern that satisfies the requirements.
2. Keep handoff payloads explicit and bounded — never pass full upstream context when a
   targeted artifact will do.
3. Validate intermediate outputs before fan-in synthesis.
4. Enforce budget and timeout limits on every step; track per-step cost accumulation.

### MODE 3 — PROTOCOL (from `agent-protocol`)

Rules that prevent chaos, loops, and circular reasoning once agents talk to each other.
Originally written for C-suite agent teams; the vocabulary generalizes to any bounded
role set — swap the role names, keep the rules.

**Invocation syntax:**
```
[INVOKE:role|question]
[CHAIN: cro → cfo → coo]
```

**Response format:**
```
[RESPONSE:role]
Key finding: [one line — the actual answer]
Supporting data:
  - [data point 1]
  - [data point 2]
Confidence: [high | medium | low]
Caveat: [one line — what could make this wrong]
[/RESPONSE]
```

**Loop prevention (hard rules):**

| Rule | Behavior |
|---|---|
| No self-invocation | Always blocked |
| Max chain depth = 2 | A→B→C allowed; the third hop is blocked — state an assumption instead |
| No circular calls | If A called B, B cannot call A in the same chain |
| Chain tracking | Every invocation carries `[CHAIN: ...]`; agents check before re-invoking |

When blocked, return instead:
```
[BLOCKED: cannot invoke cfo — circular call detected in chain cro→cfo]
State assumption used instead: [explicit assumption]
```

**Isolation rules:** during independent-analysis phases, NO invocations are allowed —
each role forms its own view before cross-pollination, to prevent anchoring and
groupthink. If data is needed from another role, state it explicitly:
`[ASSUMPTION: runway ~12 months — not verified with CFO]`. During critique phases, an
agent may *reference* another's output but not invoke it.

**Invoke when** the question needs domain data you don't have, an error would materially
change the recommendation, or the question is cross-functional. **Assume when** data is
directionally clear, you are in an isolation phase, the chain is at depth 2, or the
question is minor relative to the main analysis.

**Conflict resolution between agents — never silently pick one:**
```
[CONFLICT: CFO projects 14-month runway; CRO expects 18+ months]
Resolution: [conservative (worse case) | probabilistic (weight by confidence)
              | escalate to human | time-box (gather data within 48h)]
```

**Broadcast pattern:** `[BROADCAST:all|question]` — all roles respond independently, none
sees another's response before forming its own; aggregate after all respond.

**Quality loop before output reaches the decision-maker:**
1. **Self-verify** — source attribution for every data point; assumption audit (if >50% of
   findings are unverified, flag low confidence); confidence score per finding
   (high = verified + multiple sources; medium = single source / reasonable inference;
   low = assumption-based); contradiction check against known context and past decisions;
   "so what?" test — cut any finding with no stated consequence.
2. **Peer-verify** — when a recommendation touches another domain, that domain's owner
   validates it first (math, feasibility, timeline, risk). Skip for single-domain,
   time-critical, or explicitly quick-take requests.
3. **Critic pre-screen** — for irreversible, high-cost, or bet-the-company decisions:
   state the weakest point, the missing perspective, the quantified cost if wrong, and a
   proceed/adjust/rethink verdict. Also trigger when *everyone agrees* — suspicious
   consensus is a signal, not a result.
4. **Course-correct** — after the decision-maker responds: log approvals, re-verify
   modified parts, log rejections with a do-not-resurface marker, and run a 30/60/90-day
   post-decision review.

Verification level by stakes: low → self-verify only; medium → self + peer; high → self
+ peer + critic; critical → all of the above plus a full multi-role session.

### MODE 4 — EVALUATION (from `agent-designer`)

Post-hoc diagnosis from execution logs.

```bash
python3 scripts/agent_evaluator.py assets/sample_execution_logs.json -o evaluation
# -> evaluation.json, evaluation_summary.json,
#    evaluation_recommendations.json, evaluation_errors.json
```

**Dimensions:** task performance (success rate, completion time, quality, partial
success); reliability (availability, error rates, recovery time, fault tolerance);
cost efficiency (token consumption, cost per task, resource utilization); user
experience (response latency, satisfaction, predictability); scalability (load
handling, concurrency, degradation patterns at capacity).

**Bottleneck analysis targets:** per-agent performance, tool-usage inefficiency,
communication overhead, and resource contention. Identify the highest-impact improvement
before changing anything.

## Conflict resolutions (decision rules)

The three source skills overlap and, in two places, contradict. Resolutions:

### CR1 — Call-chain depth: hard limit vs multi-level delegation
`agent-protocol` makes "maximum depth = 2" an unconditional hard rule. `agent-designer`'s
Hierarchical pattern (5–50 agents) is *defined* by multi-level delegation with feedback
loops, which cannot exist under a depth-2 cap. Taken at face value, one of them is wrong.

**Hypotheses considered:**
1. Depth-2 is right universally — hierarchical multi-agent systems are inherently
   loop-prone and should be flattened. (Refuted: real hierarchical systems work; the rule
   was written for a 9-role advisory board, not arbitrary topologies.)
2. Depth limits are wrong universally — unbounded chaining is fine. (Refuted: unbounded
   synchronous chains demonstrably recurse and burn budgets; the protocol's rule exists
   because the failure is real.)
3. **The two govern different coordination mechanisms** — depth-2 constrains *synchronous
   request/response invocation chains*, while hierarchical feedback flows over
   *asynchronous shared state and event logs*. (Supported: `agent-designer`'s own
   communication section treats message queues, event sourcing, and shared state as
   first-class; `agent-workflow-designer` models handoffs as artifacts, not calls.)
4. Depth should scale with team size rather than being fixed. (Plausible but
   unverified — no source supports a formula; inventing one is worse than a stated
   default.)

**Resolution (confidence: HIGH):** both are conditionally true. Decision rule:
- **Use depth ≤ 2** for synchronous `INVOKE`-style request/response chains in a bounded
  role set, where each hop is an LLM reasoning step. Exceeding it means paying for a
  chain whose tail is increasingly divorced from the original intent.
- **Allow deeper structures** when feedback travels as state or events (queues, logs,
  shared stores, handoff artifacts) rather than as nested synchronous calls, and when
  intermediate results are persisted and bounded by the handoff contract.
- If a design needs nested synchronous calls beyond depth 2, treat that as a design
  smell: convert the inner calls into a workflow with explicit handoff artifacts.

### CR2 — Terminology collision between pattern vocabularies
`agent-designer` (Single/Supervisor/Swarm/Hierarchical/Pipeline) and
`agent-workflow-designer` (sequential/parallel/router/orchestrator/evaluator) name
overlapping concepts differently. Supervisor-vs-orchestrator and Pipeline-vs-sequential
are the worst offenders; reading both side by side implies conflicting guidance.

**Resolution (confidence: HIGH):** these are different layers, not competing answers.
Architecture patterns describe *who exists and reports to whom*; workflow patterns
describe *how control and data flow for a given task*. Mapping:

| Architecture (topology) | Typical workflow (control flow) |
|---|---|
| Single Agent | `sequential` or `evaluator` |
| Supervisor | `router` or `orchestrator` |
| Swarm | `parallel` |
| Hierarchical | `orchestrator` (nested) |
| Pipeline | `sequential` |

Decision rule: pick the architecture pattern from team size and performance requirements
(MODE 1), then pick the workflow pattern from the dependency shape of the specific task
(MODE 2). The two selections are independent.

### CR3 — Isolation vs shared memory
`agent-protocol` forbids cross-role queries during independent-analysis phases;
`agent-designer` prescribes shared memory as a collaboration mechanism. Both are stated
without qualification, so they appear mutually exclusive.

**Resolution (confidence: HIGH):** they govern different things. Isolation protects
*judgment formation*; shared memory stores *verified durable facts*. Decision rule:
isolation applies while an agent is forming its own position on a question (reads of
other agents' *in-progress reasoning* are forbidden; reads of pre-existing durable facts
from the knowledge base are allowed and normal). Once positions are formed, cross-agent
invocation resumes subject to the loop-prevention rules. A knowledge base is not an
in-progress opinion.

### CR4 — Conflict handling: always escalate to a human vs resolve by protocol
`agent-protocol` says never silently pick one of two conflicting agent outputs — always
surface it, and often escalate. `agent-designer`'s decentralized orchestration describes
consensus protocols and conflict-resolution strategies (last-writer-wins, merge
strategies) that resolve without a human.

**Resolution (confidence: MEDIUM):** scale- and stakes-dependent. In small bounded teams
with a human decision-maker, surface every material conflict and escalate the
high-stakes ones — the cost of a silent wrong pick is far higher than the latency of
asking. In large distributed systems operating at machine speed, protocol-level
resolution (merge strategies, convergence) is the only executable option, because no
human is in the loop in time. Decision rule: if a human is available and the decision is
irreversible or costly, surface and escalate; if the decision is reversible, cheap, and
high-frequency, resolve by protocol and log the resolution for later audit.

## Step-by-step procedure

1. **Classify the request.** Designing a new system → MODE 1. Wiring control flow for an
   existing set of agents → MODE 2. Agents miscommunicating, looping, or disagreeing →
   MODE 3. Diagnosing live performance → MODE 4. Many real requests need 1 then 2.
2. **Check the single-agent baseline first.** Name the concrete shortfall that one
   well-structured prompt cannot cover. If you cannot name one, stop — recommend the
   single-agent approach.
3. **Requirements analysis.** Goal, tasks, constraints (max response time, budget per
   task, quality threshold), team size, performance requirements (high throughput / fault
   tolerance / low latency), safety requirements.
4. **Select the architecture pattern** using the MODE 1 table, or let
   `scripts/agent_planner.py` score the options from a requirements file.
5. **Define roles** using the five-part role specification framework. Assign each agent
   exactly one archetype.
6. **Select the workflow pattern** for the task's dependency shape; scaffold it with
   `scripts/workflow_scaffolder.py`.
7. **Design tool schemas** with `scripts/tool_schema_generator.py`; enforce single
   responsibility, idempotency, and explicit error conditions.
8. **Write the handoff contract** for every edge (the seven required fields).
9. **Apply the protocol rules** if agents invoke each other: invocation/response format,
   chain tracking, the four loop-prevention rules, and isolation phases.
10. **Add failure handling:** retry with exponential backoff plus jitter, bounded max
    attempts, transient-vs-permanent failure classification, graceful degradation,
    fallbacks, and circuit breakers (open/half-open/closed) to prevent cascading failure.
11. **Add quality gates:** the evaluator pattern for output validation, plus human-in-the
    loop approval at critical checkpoints with confidence-based escalation triggers.
12. **Dry-run with small context budgets** before scaling. Never scale an unvalidated flow.
13. **Evaluate** with `scripts/agent_evaluator.py` once execution logs exist; act on the
    highest-impact bottleneck first.

## Output format

Deliverables, in this order:

1. **Pattern decision** — the chosen architecture pattern and workflow pattern, each with
   the one-sentence reason it won and the runner-up it beat.
2. **Agent roster** — per agent: identity, responsibilities, capabilities, interfaces,
   constraints (the five-part framework).
3. **Topology diagram** — Mermaid (`agent_planner.py` emits `_diagram.mmd` automatically).
4. **Tool schemas** — the generated schema files, plus a list of which tools each agent
   may call.
5. **Workflow config** — the scaffolded JSON, including retry/timeout/budget per step.
6. **Protocol summary** — invocation rules in force, isolation phases, and the
   conflict-resolution policy chosen (per CR4).
7. **Evaluation plan** — the metrics and thresholds that will prove the system works, and
   the health score that will prove it has degraded.
8. **Roadmap** — phased implementation plan with named risks per phase.

Every recommendation carries a confidence label (high / medium / low) and, for anything
unverified, an explicit `[ASSUMPTION: ...]` tag rather than silent assertion.

## Pitfalls

- **Over-orchestrating** tasks solvable by one well-structured prompt — the #1 failure.
- **Missing timeout/retry policy** for external-model calls.
- **Passing full upstream context** instead of targeted artifacts.
- **Ignoring per-step cost accumulation** until the bill arrives.
- **Invoking to validate your own conclusion** — a confirmation-bias loop, not research.
  Ask open-ended questions instead.
- **Hiding conflicts** between agents to make the synthesis look clean.
- **Vague invocation questions** — poor questions return poor responses. Scope them.
- **Treating suspicious consensus as success** — pre-screen it (MODE 3, step 3).

## References

- `references/agent_architecture_patterns.md` — full pattern catalog
- `references/tool_design_best_practices.md` — tool design in depth
- `references/evaluation_methodology.md` — evaluation methodology
- `references/workflow-patterns.md` — workflow pattern templates and selection heuristics
- `references/invocation-patterns.md` — cross-functional invocation patterns with examples
- `assets/` — sample input files for all three scripts
- `scripts/` — `agent_planner.py`, `tool_schema_generator.py`, `agent_evaluator.py`,
  `workflow_scaffolder.py` (all self-contained, standard library only)

## Confidence & unverified claims

- **HIGH** on CR1–CR3 resolutions: the reconciliations follow directly from what the
  source skills themselves say about coordination mechanisms and communication layers.
- **MEDIUM** on CR4: the scale/stakes split is a reasonable synthesis, but neither source
  states it; it is an interpolation, not a quote.
- **Flagged — implementation-roadmap durations are placeholders, not estimates.**
  `agent_planner.py` emits fixed phase durations ("2-3 weeks", "3-4 weeks") that always
  sum to "8-12 weeks" regardless of project size. Treat these as structural scaffolding
  for a plan, never as a schedule commitment. Replace with real estimates before sharing.
- **Flagged — integration code snippets are outdated.** The original skill's README showed
  `openai.ChatCompletion.create(..., functions=...)` and a hardcoded
  `claude-3-opus-20240229` model id. Both predate current SDKs; they were omitted here.
  `tool_schema_generator.py` still emits OpenAI- and Anthropic-format JSON, which is the
  durable part — but verify the field names against your current SDK version before use.
- **Flagged — pattern team-size ranges are heuristics, not measured thresholds.** They
  come from the planner's scoring function, not from benchmarked data. Use them as a
  starting point for discussion and override freely when the task shape says otherwise.
- **Unverified:** the protocol's depth-2 limit and Phase-2 isolation rules are design
  decisions from one advisory-board implementation. They are coherent and defensible, and
  CR1 establishes when they do and do not apply, but they have not been validated outside
  that original context.
