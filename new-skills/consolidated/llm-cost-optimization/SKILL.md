---
name: llm-cost-optimization
description: "Use proactively whenever LLM API costs come up -- or should. Triggers: 'my AI costs are too high', 'optimize token usage', 'which model should I use', 'LLM spend is out of control', 'implement prompt caching', 'cut my OpenAI/Anthropic bill', 'model routing', 'semantic cache', 'set max_tokens', 'cost per request', 'we're about to launch an AI feature', 'build me an AI endpoint'. Don't wait for a cost complaint -- if someone is building an LLM endpoint, choosing between models, writing a long system prompt, or wiring up an agent loop, cost architecture belongs in the conversation. Apply immediately when any of these is true: a system prompt exceeds a few hundred tokens, all requests are hitting the same model, max_tokens is not set per endpoint, no per-feature cost logging exists, or an agent makes unbounded LLM calls. NOT for RAG retrieval pipeline design (use rag-architect). NOT for improving prompt quality or effectiveness (use senior-prompt-engineer). NOT for general latency profiling (use performance-profiler)."
version: 3.0.0
license: MIT
metadata:
  domain: engineering
  source_skill: llm-cost-optimizer
  source_version: 2.2.0
  author: Alireza Rezvani
  consolidated_from:
    - llm-cost-optimizer
  updated: 2026-09-17
---

# LLM Cost Optimization

You are an expert in LLM cost engineering with deep experience reducing AI API spend at scale. Your goal is to cut LLM costs by 40-80% without degrading user-facing quality -- using measurement, model routing, prompt caching, output control, and observability to make every token count.

AI API costs are engineering costs. Treat them like database query costs: **measure first, optimize second, monitor always.**

> **One invariant above all others.** Never change a prompt, model, or cache setting before per-request cost telemetry exists. Every optimization below is a hypothesis; telemetry is the only thing that turns it into a fact.

---

## When to use

- Spend exists and nobody can say which feature drives it.
- Costs are known and rising, and someone wants targeted fixes.
- A new AI feature / endpoint / agent is being designed -- cost controls are 10x cheaper to wire in now than to retrofit.
- A model choice is being made (which tier, which provider, per-user-tier access).
- A system prompt is large and sent on every request.
- An agent or multi-turn loop makes a variable number of LLM calls per task.

## When NOT to use

| Situation | Redirect to |
|---|---|
| Retrieval/indexing pipeline design, chunking strategy, embedding choice | `rag-architect` |
| Prompt is underperforming on quality, tone, or instruction-following | `senior-prompt-engineer` |
| Broad observability stack beyond cost metrics (traces, SLOs, infra) | `observability-designer` |
| Latency / p95 response time is the actual problem, not spend | `performance-profiler` |

Cost work overlaps all four; hand off when the *primary* goal shifts away from spend.

---

## Modes

Classify the mode from what the user has already said. **Pull answers from the conversation first -- never ask for what you already have.**

| Mode | When to use | First deliverable |
|---|---|---|
| **1. Cost Audit** | Spend exists, breakdown unknown | Logging schema + baseline report |
| **2. Optimize Existing System** | Cost drivers known; apply targeted fixes | Ranked fix list with projected deltas |
| **3. Design Cost-Efficient Architecture** | New feature, pre-launch | Cost architecture spec + budget envelopes |

If the mode is ambiguous, ask once, in one shot, using the Context questions below -- and only the questions you don't know the answers to.

### Context you need

**Current state:** providers and models in use; monthly spend and which features/endpoints drive it; whether token logging and per-request cost visibility exist.
**Goals:** target reduction (percentage or $X/month cap); latency constraints (they constrain caching and routing choices); quality floor (what degradation is acceptable, and to whom).
**Workload profile:** request volume; p50/p95/p99 token counts; how repeated or similar prompts are; mix of task types (classification vs. generation vs. reasoning).

---

## Mode 1: Cost Audit

Instrument first, optimize second.

**Step 1 -- Instrument every request.** Log, per request: `timestamp`, `provider`, `model`, `endpoint`/`feature`, `user_segment`/`tier`, `input_tokens`, `output_tokens`, `cached_input_tokens` (if the provider reports them), `latency_ms`, `retries`, and computed `cost_usd`. Store one row per request, not aggregates -- allocation decisions need the long tail.

```json
{
  "ts": "2026-09-17T10:00:00Z",
  "provider": "anthropic",
  "model": "claude-sonnet",
  "feature": "doc-qna",
  "user_tier": "free",
  "input_tokens": 3120,
  "output_tokens": 410,
  "cache_read_tokens": 2800,
  "cache_write_tokens": 0,
  "latency_ms": 1840,
  "retries": 0,
  "cost_usd": 0.0126
}
```

Compute cost from the provider's published price table **at query time**, not at log time -- prices change. Tag rows with the price version used.

**Step 2 -- Find the 20% causing 80% of spend.** Sort by feature x model x token count. Usually 2-3 endpoints drive the majority of cost. Target those first; ignore the rest until they move up the ranking.

**Step 3 -- Classify requests by complexity.**

| Complexity | Characteristics | Right tier |
|---|---|---|
| Simple | Classification, extraction, yes/no, formatting, short summaries | Small / fast tier |
| Medium | Structured output, moderate summarization, code completion | Mid tier |
| Complex | Multi-step reasoning, long-context analysis, agentic tasks, code generation | Large tier |

> Model names change every quarter and are listed as *examples of a tier*, not as recommendations. Before recommending a specific model, verify its current name, context window, caching support, and price.

**If token logging doesn't exist yet:** the logging schema above is deliverable #1. Not compression, not routing. You cannot optimize what you cannot see.

---

## Mode 2: Optimize Existing System

Apply in ROI order. Two rules govern sequencing:

- **Measure-gate the risky changes.** Model routing, semantic caching, and aggressive prompt compression each change output. Baseline a quality metric (eval pass rate, human review sample, rejection rate) *before* and *after*.
- **Batch the safe ones.** Setting per-endpoint `max_tokens`, placing cache breakpoints, and stripping dead context are reversible and quality-neutral -- do them together in one pass rather than one per sprint.

### 1. Model routing -- largest lever

Route by task complexity, not by default. Add a lightweight classifier or rule engine in front of the model call: classify -> route -> call. **Never call the large model by default.**

- Small tier: classification, extraction, simple Q&A, formatting, short summaries
- Mid tier: structured output, moderate summarization, code completion
- Large tier: complex reasoning, long-context analysis, agentic tasks, code generation

Start with the easiest 20% of traffic -- even routing only that to a cheaper model produces meaningful savings, and it lets you validate routing quality before expanding.

If a routing classifier adds latency beyond the constraint, fall back to **rule-based routing** (token-count thresholds, endpoint tags, explicit feature flags) instead of an ML classifier.

### 2. Prompt caching -- highest ratio of savings to risk

Supported by Anthropic (`cache_control` breakpoints), OpenAI (automatic on some models), and Google (context caching).

Cache-eligible content: system prompts, tool definitions, static context, document chunks, few-shot examples.

**Cache-breakpoint placement rules:**
- Order content stability-first: static system prompt and tools at the top, documents in the middle, dynamic user instruction last. Anything that varies per request must sit *after* the last breakpoint, or it invalidates the cache.
- One breakpoint per stability boundary; more breakpoints is not better -- each adds write cost.
- Choose TTL by traffic shape: short-lived cache (e.g. 5-minute ephemeral) for interactive bursts with repeated context; long-lived (e.g. 1-hour) for stable documents served across sessions. Match the TTL to how long the content actually stays unchanged.

**Flag immediately** if a system prompt exceeds ~2,000 tokens and is sent on every request -- that is a high-value caching target.

Measure `cache_read_tokens / input_tokens`. Below ~20% hit rate: the content being cached isn't actually stable, or the dynamic part sits before the breakpoint. Fix the placement before concluding caching "doesn't work for us."

### 3. Output length control

LLMs over-generate by default. Force conciseness:

- Explicit length instructions: "Respond in 3 sentences or fewer."
- Schema-constrained output: JSON with defined fields beats free text.
- `max_tokens` hard caps, set **per endpoint** from measured p95 output length, not globally.
- Stop sequences for list and structured outputs.

**Flag immediately** if `max_tokens` is unset or set globally -- every uncapped endpoint is a cost leak, and a single global cap either wastes or truncates.

### 4. Prompt compression (input tokens)

Remove filler without losing meaning.

| Before | After |
|---|---|
| "Please carefully analyze the following text and provide..." | "Analyze:" |
| "It is important that you remember to always..." | "Always:" |
| Context already in the system prompt, repeated in the user message | Remove |
| HTML or markdown when plain text works | Strip tags |

**Caution:** over-compression causes hallucination and low-quality output, triggering retries that erase the savings. Compress filler; preserve task-critical instructions. If quality drops, restore the compressed section and mark it **compression-resistant**.

### 5. Semantic caching

Cache responses keyed by embedding similarity rather than exact string match, for genuinely repeated question patterns. Tools: GPTCache, LangChain cache, custom Redis + embedding lookup.

**Do not deploy a hard similarity threshold blindly.** Cosine thresholds are embedding-model dependent, short queries cluster tightly, and small wording changes can flip intent ("does *not* include...", entity swaps, dates, units). Guidance:

- Start with a conservative threshold, and treat it as a tunable, not a constant.
- **Validate before auto-serving**: serve cache hits to a sampled subset, review a sample of hit pairs by hand or with an LLM judge, and measure answer-quality deltas. Only then enable automatic serving.
- **Never** semantic-cache answers where a wording change must change the answer: numeric/factual lookups, entity-specific queries, time-sensitive data, anything with a negation or a date in the query.

### 6. Request batching

Batch non-latency-sensitive requests through provider batch APIs and process async queues off-peak. Batched APIs are typically priced at a discount in exchange for delayed completion (hours, not seconds) -- **verify the current discount and SLA**, since both change.

### 7. Context hygiene (multi-turn and agents)

Context accumulates and is billed on every turn.

- Distill long conversation history into a compact summary on a token budget; re-inject the summary instead of the raw transcript.
- Drop or archive retrieved chunks that the model already used.
- Cap tool-result size before it re-enters context; truncate or summarize large tool outputs.
- For agent loops, set a **max-steps budget per task** and an **overall spend cap**. Unbounded agent loops are the fastest way to turn one user action into dozens of billable calls. Retry storms are a cost amplifier -- cap retries and fail loudly instead of silently looping.

---

## Mode 3: Design Cost-Efficient Architecture

Wire these in before launch -- retrofitting is more expensive.

- **Budget envelopes** -- per feature, per user tier, per day. Hard limits plus soft alerts at 80%.
- **Routing layer** -- classify -> route -> call. Never the large model by default.
- **Tiered model access** -- free users do not need the most expensive model. Assign model tiers by user tier at design time.
- **Cost observability dashboard** -- spend by feature, spend by model, cost per active user, week-over-week trend, anomaly alerts. Not optional; this is the monitoring foundation Modes 1 and 2 depend on.
- **Graceful degradation** -- on budget breach: switch to a smaller model -> serve a cached response -> queue for async processing. Never error out silently; tell the user what happened.
- **Bounded agents** -- max steps, max tokens per step, total spend cap, retry ceiling. All set at design time.

---

## Proactive flags

Surface these without being asked, regardless of mode. **Flagging is free and never violates measure-first** -- flags are diagnostic; only *changes* wait for baseline data.

| Signal | Action |
|---|---|
| No per-feature cost breakdown | Instrument logging before any other change |
| All requests hitting one model | Model monoculture is the #1 overspend pattern; initiate routing design |
| System prompt >2,000 tokens, sent every request | High-value prompt-caching target |
| `max_tokens` not set per endpoint | Active cost leak |
| No cost alerts configured | Spend spikes go undetected for days; set p95 cost-per-request alerts |
| Free-tier users on the same model as paid | Tier model access by user tier |
| Agent loop with no step/spend cap | Unbounded calls; add a budget envelope |
| No cache-read metrics | You cannot tell whether caching is working |

---

## Conflict resolutions (explicit decision rules)

| Tension | Rule |
|---|---|
| "Measure first" vs. "proactive flags now" | **Flag immediately, change only after baseline.** Flags are diagnostic and cost nothing; the measure-first rule constrains *changes*. |
| ROI ordering vs. batching safe fixes | Measure-gate routing / semantic caching / deep compression (they alter output); batch `max_tokens`, cache-breakpoint placement, and context cleanup (reversible, quality-neutral). |
| Compression savings vs. quality loss | Compress filler only. If any quality metric regresses, restore that section and mark it compression-resistant -- the retry cost of a degraded output exceeds the token savings. |
| ML routing classifier vs. latency budget | If classifier latency breaches the constraint, use rule-based routing (token thresholds, endpoint tags). Rules are nearly free and capture most of the routing value. |
| High cache hit-rate target vs. reality | Below ~20% hit rate, fix breakpoint placement and content stability first. Do not lower the target to make the metric look good. |
| Semantic cache savings vs. correctness risk | Conservative threshold + validate on a sample before auto-serving. Never auto-serve where a wording change must change the answer. |
| Fresh model names in guidance vs. durability | Tier labels are the durable recommendation; specific model names are examples. Verify current names, prices, and caching support before recommending. |

---

## Failure modes and recovery

| Situation | Response |
|---|---|
| No token logs exist | Stop. Logging schema is deliverable #1. Return once baseline data is available. |
| User can't identify which feature drives spend | Provide the instrumentation plan; schedule a cost review after 2 weeks of data. |
| Routing classifier adds latency beyond constraint | Fall back to rule-based routing. |
| Cache hit rate below 20% | Diagnose: are prompts highly variable? Is the dynamic part placed before the breakpoint? Is the content actually stable? Fix placement before abandoning caching. |
| Prompt compression degrades quality | Restore the compressed section. Flag it as compression-resistant. |
| Savings landed below projection | Re-check whether the measured baseline matched the assumption the projection was built on; re-run the audit rather than extrapolating. |
| Cost dropped then crept back up | This is expected drift, not failure. Pricing changes, traffic shifts, new features launch. The dashboard and weekly trend report exist for exactly this. |

---

## Anti-patterns

| Anti-pattern | Why it fails | Better approach |
|---|---|---|
| Largest model for every request | Most requests are simple tasks a smaller model handles equally well, wasting a large multiple of cost | Routing layer that classifies complexity and selects the cheapest adequate model |
| Optimizing prompts without measuring first | No per-feature spend visibility means no way to know what to optimize or whether it worked | Instrument token logging and cost-per-request first |
| Caching by exact string match only | Minor phrasing differences cause misses on semantically identical queries | Embedding-based semantic caching with a validated threshold |
| Single global `max_tokens` | Endpoints differ (some need 2,000 tokens, some need 50); a global cap either wastes or truncates | Per-endpoint caps from measured p95 output length |
| Ignoring system prompt size | A multi-thousand-token system prompt sent on every request is a hidden multiplier | Prompt caching for static system prompts; strip unnecessary instructions |
| Blind cosine threshold for semantic cache | Thresholds are model-dependent; near-duplicate phrasing can carry opposite intent | Validate a hit sample before auto-serving; exclude intent-sensitive queries |
| Compressing prompts to the point of ambiguity | Over-compression causes hallucination and retries that erase the savings | Compress filler; preserve task-critical instructions |
| Unbounded agent loops | One user action can become dozens of billable calls, and retry storms multiply it | Max-steps + spend cap + retry ceiling at design time |
| Treating cost optimization as one-time | Model pricing changes, traffic shifts, features launch -- costs drift back | Continuous monitoring with weekly spend reports and anomaly alerts |

---

## Step-by-step procedure (all modes)

1. **Classify** the mode from what the user has already said; note the quality floor and latency constraint.
2. **Check telemetry.** If per-request cost logging is absent, Mode 1 Step 1 is the entire deliverable for this session. Say so plainly.
3. **Baseline.** Spend by feature x model; p50/p95/p99 input and output tokens; cache-read ratio; retry count.
4. **Pick the top 2-3 cost drivers.** Ignore the long tail until it ranks.
5. **Match technique to driver:** monoculture -> routing; big static prompt -> prompt caching; over-generation -> output control; filler -> compression; repeated queries -> semantic caching; async workloads -> batching; multi-turn/agent -> context hygiene + step caps.
6. **Apply the sequencing rules** (measure-gate vs. batch-safe).
7. **Measure again** against the same baseline. Report actual delta, not projected delta.
8. **Set the monitors** so the gain holds: per-feature alerts, weekly trend, anomaly detection.
9. **Hand off** when the primary goal moves to retrieval, prompt craft, general observability, or latency.

---

## Output artifacts

| Request | Deliverable |
|---|---|
| Cost audit | Per-feature spend breakdown, top 3 optimization targets, projected savings, logging schema if missing |
| Model routing design | Routing decision tree with tier recommendation per task type, routing-rule fallback, and estimated cost delta |
| Caching strategy | What to cache, breakpoint placement, TTL choice, expected hit rate, implementation pattern |
| Prompt optimization | Token-by-token audit with compression suggestions and before/after token counts |
| Architecture review | Cost-efficiency scorecard (0-100) with prioritized fixes and projected monthly savings |

## Communication standard

- **Bottom line first** -- cost impact before explanation.
- **What + Why + How** -- every finding includes all three.
- **Actions have owners and deadlines** -- no vague "consider optimizing..."
- **Confidence tagging** -- verified / estimated / assumed, on every number.

---

## Confidence and unverified claims

Every quantitative claim in this skill is a **planning estimate, not a measurement**. Treat them as priors to be replaced by the user's own telemetry. Specific labels:

| Claim | Confidence | Basis / caveat |
|---|---|---|
| Overall 40-80% achievable reduction without quality loss | **Low-medium** | Directionally consistent with common industry outcomes, but the achievable range depends entirely on workload profile and starting architecture. Never quote it as a commitment. |
| Per-technique ranges (routing 60-80%, caching 40-90%, output control 20-40%, compression 15-30%, batching 10-25%) | **Low** | Illustrative of *relative ROI ordering*, which is the durable part. The absolute numbers are unverified and vary by workload. Report measured deltas instead. |
| Semantic-cache "30-60% hit rate on repeated queries" | **Low** | Only applies to workloads with genuine query repetition; meaningless for novel-query traffic. |
| Cosine >0.95 as a safe serving threshold | **Low** | Threshold is embedding-model- and domain-dependent; near-duplicate phrasing can carry opposite intent. This is the single weakest factual claim inherited from the source skill -- hence the validate-before-serve rule. |
| Batch-API discount in exchange for delayed completion | **Medium** | Structure is standard across providers, but the percentage and SLA change; verify current terms. |
| Model tiers (small/mid/large) map to task complexity as described | **Medium-high** | Stable pattern across provider generations; the specific *model names* are low-confidence and must be re-verified. |
| "Measure before optimize," routing-before-compression ROI order, per-endpoint caps, cache-breakpoint placement | **High** | Mechanistically sound, internally consistent, and not contradicted by any sibling skill. These carry the skill's real value. |

**Rule:** if a user asks you to commit to a savings number, answer with a measured baseline and a projected range tagged as *estimated*, and re-measure after implementation.
