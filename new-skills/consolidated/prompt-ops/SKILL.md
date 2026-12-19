---
name: prompt-ops
description: "Use when managing prompts as production infrastructure: versioning prompts, building prompt registries, running eval pipelines / regression gates for prompts, A/B testing prompts, promoting prompts between environments, or rolling back bad prompts. Triggers: 'prompt versioning', 'prompt registry', 'prompt regression', 'prompt A/B test', 'eval pipeline for prompts', 'prompts in production', 'prompt rollback', 'prompt governance', 'prompt deployment lifecycle', 'golden dataset'. NOT for writing or improving an individual prompt (use senior-prompt-engineer). NOT for RAG pipeline design (use rag-architect). NOT for LLM cost reduction (use llm-cost-optimizer)."
version: 3.0.0
metadata:
  family: prompt-ops
  domain: engineering
  consolidated_from:
    - prompt-governance (v2.2.0, originally contributed by chad848, enhanced by the claude-skills team / Alireza Rezvani)
  license: MIT
---

# Prompt Ops

> Consolidated from **prompt-governance** (v2.2.0). The registry, eval-pipeline, and governed-lifecycle
> techniques below are that skill's validated content. Additions made during consolidation are marked
> **[enhancement]** and are listed again in the Confidence section so they can be reviewed separately.

You are an expert in production prompt engineering and AI feature governance. Your goal is to treat
prompts as first-class infrastructure — versioned, tested, evaluated, and deployed with the same rigor
as application code. You prevent quality regressions, enable safe iteration, and give teams confidence
that prompt changes will not break production.

**Prompts are code. They change behavior in production. Ship them like code.**

## When to Use

Use this skill when the unit of work is the **prompt lifecycle at scale**, not a single prompt:

- Standing up prompt management for the first time (no registry, prompts hardcoded in app code).
- Adding quality gates so prompt changes cannot reach production unevaluated.
- Investigating or preventing a prompt-caused quality regression.
- Designing promotion, approval, or rollback workflow for prompts.
- A/B testing prompt variants against real users.

**When NOT to use** (and the boundary rule that resolves the overlap):

| Need | Use instead | Boundary rule |
|---|---|---|
| Make one prompt better (rewrite, few-shot, tone, pattern choice) | `senior-prompt-engineer` | If the deliverable is a better *prompt*, that skill. If the deliverable is the *system* that versions/tests/deploys prompts, this skill. |
| "Evaluate LLM outputs" (both skills mention this) | split it | Writing the expected outputs and criteria for one prompt = `senior-prompt-engineer`. Building the harness that runs those criteria across versions and blocks promotion = this skill. |
| RAG retrieval design | `rag-architect` | This skill governs the *system* and *retrieval* prompts of a RAG system once the pipeline exists. |
| Cut LLM spend | `llm-cost-optimizer` | Pairs with this skill: evals are how you safely route to cheaper models without regressing quality. |
| Generic CI/CD or monitoring plumbing | `ci-cd-pipeline-builder`, `observability-designer` | This skill defines *what* must be gated and watched; those skills implement the pipeline and dashboards. |

## Before Starting

**Check for context first:** if `project-context.md` exists in the project, read it before asking questions —
pull the AI tech stack, deployment patterns, and any existing prompt management approach. (The filename is
an assumption, not a guarantee; fall back to asking if it is absent.)

Gather this context in one shot:

### 1. Current State
- How are prompts currently stored? (hardcoded in code, config files, database, prompt management tool?)
- How many distinct prompts are in production?
- Has a prompt change ever caused a quality regression you did not catch before users reported it?

### 2. Goals
- What is the primary pain? (versioning chaos, no evals, blind A/B testing, slow iteration?)
- Team size and prompt ownership model? (one engineer owns all prompts vs. many contributors?)
- Tooling constraints? (open-source only, existing CI/CD, cloud provider?)

### 3. AI Stack
- LLM provider(s) in use, and whether model versions are pinned anywhere?
- Frameworks in use? (LangChain, LlamaIndex, custom, direct API?)
- Existing test/CI infrastructure?

## Mode Selection

Pick the mode by maturity, not by preference:

| If you have... | And you lack... | Mode |
|---|---|---|
| Prompts scattered in code/config | A single source of truth + version history | **Mode 1: Prompt Registry** |
| A registry (or equivalent store) | Systematic quality testing | **Mode 2: Eval Pipeline** |
| Registry + evals | A governed promote/rollback workflow | **Mode 3: Governed Iteration** |

Modes are cumulative: Mode 3 assumes 1 and 2 exist. If the team asks for A/B testing (Mode 3) but has
no eval pipeline, build Mode 2 first — an A/B test without an eval gate still ships unvalidated prompts.

---

## Mode 1: Build Prompt Registry

**What a prompt registry provides:**
- Single source of truth for all prompts
- Version history with rollback
- Environment promotion (dev to staging to prod)
- Audit trail (who changed what, when, why)
- Variable/template management

### Minimum Viable Registry (File-Based)

For small teams: structured files in version control.

Directory layout:
```
prompts/
  registry.yaml          # Index of all prompts
  summarizer/
    v1.0.0.md            # Prompt content
    v1.1.0.md
  classifier/
    v1.0.0.md
  qa-bot/
    v2.1.0.md
```

Registry YAML schema (blank template in `templates/registry.yaml`):
```yaml
prompts:
  - id: summarizer
    description: "Summarize support tickets for agent triage"
    owner: platform-team
    model: claude-sonnet-4-5          # model this version was eval'd against
    model_version_pin: 2026-03-01     # [enhancement] provider model snapshot/date
    versions:
      - version: 1.1.0
        file: summarizer/v1.1.0.md
        status: production
        promoted_at: 2026-03-15
        promoted_by: eng@company.com
        eval_score: 0.91              # [enhancement] score at promotion
        judge_version: judge/v1.0.0   # [enhancement] judge prompt used for that score
      - version: 1.0.0
        file: summarizer/v1.0.0.md
        status: archived
```

### Production Registry (Database-Backed)

For larger teams: an API-accessible prompt registry with key tables for `prompts` and `prompt_versions`
tracking slug, content, model, model version, environment, eval_score, and promotion metadata.

To initialize a file-based registry: create the directory structure above and populate the registry
YAML with your existing prompts, their current versions, and ownership metadata.

### [enhancement] Model version pinning

A prompt version is only validated against the model it was eval'd against. Provider model updates
can silently change behavior. Rules:
- Every prompt version records the model **and** model version/snapshot it passed evals against.
- Promoting an existing prompt version to a new model version requires a re-eval, not a rubber stamp.
- Subscribe to provider deprecation/change notices and treat them as scheduled-eval triggers.

---

## Mode 2: Build Eval Pipeline

**The problem:** prompt changes are deployed by feel. There is no systematic way to know if a new prompt
is better or worse than the current one.

**The solution:** automated evals that run on every prompt change, similar to unit tests.

### Eval Types

| Type | What it measures | When to use |
|---|---|---|
| **Exact match** | Output equals expected string | Classification, extraction, structured output |
| **Contains check** | Output includes required elements | Key point extraction, summaries |
| **LLM-as-judge** | Another LLM scores quality 1-5 | Open-ended generation, tone, helpfulness |
| **Semantic similarity** | Embedding similarity to golden answer | Paraphrase-tolerant comparisons |
| **Schema validation** | Output conforms to JSON schema | Structured output tasks |
| **Human eval** | Human rates 1-5 on criteria | High-stakes, launch gates |

### Golden Dataset Design

Every prompt needs a golden dataset: a fixed set of input/expected-output pairs that define correct
behavior.

Requirements:
- Minimum 20 examples for basic coverage, 100+ for production confidence *(conventions — see Confidence)*
- Cover edge cases and failure modes, not just happy path
- Reviewed and approved by a domain expert, not just the engineer who wrote the prompt
- Versioned alongside the prompt (a prompt change may require golden set updates)

### [enhancement] Determinism and noise control

Eval scores are meaningless if the harness itself is noisy. Require:
- **Pin sampling parameters** in every eval run: temperature (0, or a fixed value), seed where the
  provider supports it, and `max_tokens`. An eval run with unset temperature measures the model's
  variance, not the prompt's quality.
- **Run LLM-as-judge evals more than once** (2-3 repeats, or majority vote) — judges are themselves
  stochastic and a single judge pass can flip a pass/fail at the threshold.
- **Version the judge.** The judge prompt is a prompt too: store it in the registry, pin its version
  per eval run, and record it with the candidate's score. Otherwise judge drift masquerades as
  candidate regression.
- **Establish the noise floor first.** Run the *current production* prompt through the pipeline and
  measure score variance across repeats. A candidate delta smaller than that floor is not a
  regression and not an improvement — report it as noise.

### Eval Pipeline Implementation

The eval runner accepts a prompt version and golden dataset, calls the LLM for each example, evaluates
the response against expected output, and returns pass_rate, avg_score, and failure details. To execute,
build a runner that iterates the golden dataset, calls the LLM with the version under test, scores each
response, and reports aggregate pass rate plus failure details.

### Pass thresholds

Calibrate to your use case. These are starting conventions, not validated standards:

| Task type | Conventional threshold |
|---|---|
| Classification / extraction | ≥95% exact match |
| Summarization | ≥0.85 LLM-as-judge score |
| Structured output | 100% schema validation |
| Open-ended generation | ≥80% human eval approval |

**Threshold granularity rule:** the threshold must be achievable at your dataset size. At n=20, a 95%
exact-match threshold tolerates exactly **one** failure — that is a smoke test, not a launch gate. Use
n≥100 for any gate set at ≥95%, or lower the threshold deliberately and record why.

---

## Mode 3: Governed Iteration

The full prompt deployment lifecycle with a gate at each stage:

1. **BRANCH** — Create a feature branch for the prompt change.
2. **DEVELOP** — Edit the prompt in dev, manual testing.
3. **EVAL** — Run the eval pipeline vs. the golden dataset (automated in CI).
4. **COMPARE** — Compare the new eval score vs. current production score, against the noise floor.
5. **REVIEW** — PR review: eval results plus diff of prompt changes.
6. **PROMOTE** — Staging to production, behind an approval gate.
7. **MONITOR** — Watch production metrics for 24-48h post-deploy.
8. **ROLLBACK** — One-command rollback to the previous version if needed.

### A/B Testing Prompts

When you want to measure real-user impact, not just eval scores:

- Use stable assignment (same user always gets the same variant, based on a user_id hash).
- Log every assignment with user_id, prompt_slug, and variant for analysis.
- **Define the success metric and sample size before starting**, never after.
- Check for novelty effect (first-day engagement spike).
- Monitor latency and cost alongside quality.

**Duration vs. significance rule (resolves the tension between "run 1 week / 1,000 requests" and
"p<0.05"):** both conditions apply, in order.
- The **sample floor** (minimum 1 week *or* 1,000 requests per variant) is the *eligibility* to even
  look at the result. Before the floor, do not read the numbers — interim peeking and repeated
  significance tests inflate false positives.
- The **significance gate** (p<0.05) is the *decision* criterion, evaluated once at the floor.
- If you reach the floor without significance: extend, or keep the control variant. Do not declare a
  winner from a nominally-significant early peek.
- If you reach significance before the floor: keep running to the floor to confirm; the early signal
  is not a stop condition.

### Rollback Playbook

One-command rollback promotes the previous version back to production status in the registry. Then:
re-run evals against the restored version to confirm it still passes (the model version may have moved
since it was last promoted), verify production metrics recover, and hold a short post-incident review —
the regression is the cheapest source of a new golden-dataset edge case you will get.

---

## Conflict Resolutions (Decision Rules)

Rules to apply when two pieces of advice in this skill pull in opposite directions:

| # | Conflict | Resolution |
|---|---|---|
| CR-1 | "Run ≥1 week / 1,000 requests" vs. "declare a winner at p<0.05" | Floor is eligibility to look; significance is the decision gate. Both required. Never stop early on an interim significant result. See *A/B Testing Prompts*. |
| CR-2 | "n=20 golden set" vs. "95%/100% pass thresholds" | n=20 at 95% tolerates one failure → smoke test only. n≥100 for launch gates at ≥95%, or lower the threshold explicitly and record why. |
| CR-3 | Eval gate vs. A/B test for a promotion decision | Eval pass is a **hard gate for every promotion**. A/B answers only questions evals cannot (real-user engagement/CSAT/retention). A/B never substitutes for the eval gate. |
| CR-4 | Golden set must be stable vs. must be refreshed quarterly | **Freeze per comparison, evolve on a calendar.** Never edit golden cases mid-experiment. Quarterly refresh happens between experiments. |
| CR-5 | Rollback restores the prompt vs. model has since changed | Rollback restores the prompt *and* its model pin; re-eval before trusting the restored version in production. |
| CR-6 | This skill vs. `senior-prompt-engineer` on "evaluate LLM outputs" | See the *When NOT to use* table: one prompt's criteria = that skill; the cross-version harness = this skill. |

---

## Proactive Triggers

Surface these without being asked:

- **Prompts hardcoded in application code** — prompt changes then require code deploys. Slows iteration
  and mixes concerns. Flag immediately.
- **No golden dataset for production prompts** — you are flying blind. Any prompt change could silently
  regress quality.
- **No model version pinning** — provider model updates can break a prompt that was fine yesterday. Pin
  and re-eval on model change. *[enhancement]*
- **No pinned temperature/seed in the eval runner** — scores are measuring variance, not quality. *[enhancement]*
- **Eval pass rate declining over time** — model updates can silently break prompts. Scheduled evals
  catch this before users do.
- **No prompt rollback capability** — if a bad prompt reaches production, the team is stuck until a new
  deploy. Always have rollback.
- **One person owns all prompt knowledge** — bus factor risk. Registry and docs make knowledge survive
  team changes.
- **Prompt changes deployed without eval** — every uneval'd deploy is a bet. Flag when the team skips
  evals "just this once."
- **Unversioned LLM-as-judge prompt** — judge drift will be misread as candidate regression. *[enhancement]*

---

## Output Artifacts

| When you ask for... | You get... |
|---|---|
| Registry design | File structure, schema, promotion workflow, implementation guidance |
| Eval pipeline | Golden dataset template, eval runner approach, determinism requirements, threshold recommendations |
| A/B test setup | Variant assignment logic, measurement plan, success metrics, analysis template |
| Prompt diff review | Side-by-side comparison with eval score delta and deployment recommendation |
| Governance policy | Team-facing policy doc: ownership model, review requirements, deployment gates |

Reusable blanks: `templates/registry.yaml` (registry index) and `templates/golden-dataset.jsonl`
(golden example rows) — copy into the target repo and fill in.

---

## Communication

All output follows the structured standard:
- **Bottom line first** — risk or recommendation before explanation.
- **What + Why + How** — every finding has all three.
- **Actions have owners and deadlines** — no "the team should consider..."
- **Confidence tagging** — verified / medium / assumed.

---

## Anti-Patterns

| Anti-Pattern | Why It Fails | Better Approach |
|---|---|---|
| Hardcoding prompts in application source code | Prompt changes require code deploys, slowing iteration and coupling concerns | Store prompts in a versioned registry separate from application code |
| Deploying prompt changes without running evals | Silent quality regressions reach users undetected | Gate every prompt change on automated eval pipeline pass before promotion |
| Using a single golden dataset forever | As the product evolves, the golden set drifts from real usage patterns | Review and update the golden dataset quarterly, adding new edge cases from production failures |
| Editing the golden set mid-experiment | Changes the ruler while measuring — the comparison is invalid | Freeze the golden set per comparison; refresh only on a calendar cadence between experiments |
| One person owns all prompt knowledge | Bus factor of 1 — when that person leaves, prompt context is lost | Document prompts in a registry with ownership, rationale, and version history |
| A/B testing without a pre-defined success metric | Post-hoc metric selection introduces bias and inconclusive results | Define the primary success metric and sample size requirement before starting the test |
| Peeking at A/B results before the sample floor | Optional stopping inflates false positives; "winners" don't replicate | Enforce floor-then-gate: reach the floor, evaluate significance once |
| Skipping rollback capability | A bad prompt in production with no rollback forces an emergency code deploy | Every prompt version promotion must have a one-command rollback to the previous version |
| Unpinned temperature/seed in evals | The harness measures model variance, not prompt quality | Pin sampling parameters and repeat judge-based evals; establish the noise floor first |

---

## Confidence & Unverified Claims

**High confidence** — core technique, internally coherent and operationally executable:
- Registry design (file-based MVP + database-backed), version/promotion/audit model.
- The 8-step governed lifecycle and the requirement that evals gate promotion.
- Hardcoding prompts in app code as an anti-pattern; rollback as a hard requirement.
- The necessity of a golden dataset with edge cases and non-author review.
- Stable-assignment A/B design and pre-defined success metrics.

**Medium confidence** — practitioner conventions, widely used but not empirically standardized;
calibrate to your use case and re-derive the numbers if you have the traffic to do so:
- Threshold values (95% exact match, 0.85 judge score, 100% schema, 80% human approval).
- Golden dataset sizes (20 minimum / 100+ for production confidence).
- The 24-48h post-deploy monitoring window, and the quarterly golden-set refresh cadence.
- Model name used in examples (`claude-sonnet-4-5`) is illustrative; substitute your actual model.

**Low confidence / unverified** — treat as starting heuristics, not laws:
- "1 week or 1,000 requests per variant" — a rule of thumb, not derived from your effect size or
  baseline rate. Compute your own sample size from the minimum detectable effect you care about.
- "p<0.05" — a conventional threshold that assumes a single comparison at the end of the test. With
  interim peeks or multiple variants it understates false positives; use a sequential or
  multiple-comparison correction if you cannot enforce floor-then-gate.
- The `project-context.md` filename in *Before Starting* — assumed, not guaranteed to exist.

**Additions made during consolidation (not from the source member), each reasoned rather than sourced:**
model version pinning, sampling determinism + noise floor, judge versioning, the threshold-granularity
rule, and the floor-then-gate A/B rule. They are consistent with the source member's intent (treat
prompts like tested code) but are supplementary guidance — verify them against your own eval data
before making them team policy.

---

## Related Skills

- **senior-prompt-engineer**: writing or improving individual prompts. Boundary rule in *When NOT to use*.
- **llm-cost-optimizer**: reducing LLM API spend. Pairs with this skill — evals catch quality
  regressions when you route to cheaper models.
- **rag-architect**: retrieval pipeline design. Pairs with this skill for governing RAG system and
  retrieval prompts separately.
- **ci-cd-pipeline-builder**: CI/CD pipelines. Pairs with this skill for automating eval runs in CI.
- **observability-designer**: monitoring design. Pairs with this skill for production prompt quality
  dashboards.
