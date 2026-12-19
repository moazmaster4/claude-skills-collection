---
name: experiment-design
description: >-
  Use when planning, designing, prioritizing, running, or interpreting A/B tests
  and product experiments. Triggers: "A/B test", "split test", "experiment",
  "test this change", "variant", "multivariate", "MVT", "hypothesis",
  "conversion experiment", "statistical significance", "sample size",
  "minimum detectable effect", "ICE score", "test prioritization", "ship or not",
  "holdout", "test results", "why did our test fail". Covers hypothesis writing,
  metric and guardrail design, sample size and MDE, traffic allocation, stopping
  rules, and reading statistical output for a defensible ship/no-ship decision.
version: 2.0.0
license: MIT
metadata:
  category: product
  merged_from:
    - ab-test-setup
    - experiment-designer
  updated: 2026-09-18
---

# Experiment Design

Design, prioritize, run, and evaluate A/B and multivariate experiments with clear
hypotheses, rigorous statistics, and defensible decisions. Every test must produce
a learning — even when the variant loses.

---

## When To Use

- Planning an A/B, A/B/n, MVT, split-URL, or holdout experiment
- Writing a testable hypothesis and success criteria
- Estimating sample size, MDE, or test duration / feasibility
- Prioritizing a backlog of experiment ideas
- Setting stopping rules, guardrails, and traffic allocation
- Interpreting results (significance, confidence intervals, segments) and making
  a ship / iterate / reject call

**Not for**: deciding *what* to test (that's an ideation/analysis job — e.g. a
CRO or page-audit skill), or building the tracking instrumentation itself (that's
an analytics-implementation job). This skill consumes a working baseline rate; it
does not produce one.

---

## Two Modes

This skill consolidates two members that solve the same job for different
audiences. They are complementary, not redundant — pick the mode by context.

### Mode A — Product Experiment (source: `experiment-designer`)

Feature-level ship/no-ship decisions in a product team.

- Hypothesis in **If / Then / Because** form with a failure condition
- Primary metric decides ship/no-ship; guardrails prevent local-optimization damage
- **ICE** prioritization
- Holdout tests for incremental lift
- Checks for sample ratio mismatch (SRM) and instrumentation drift
- Novelty / primacy effects and delayed cohorts
- Pre-registered segments only — no post-hoc segment diving without correction

**Use when**: the decision is "do we ship this feature/behavior change", the
metric is a product funnel or engagement metric, and the cost of a wrong ship is
real (guardrails, rollback plans matter).

### Mode B — Marketing / CRO (source: `ab-test-setup`)

Landing pages, pricing pages, copy, CTAs, email, and campaign creative.

- Hypothesis in **Because / we believe / will cause** narrative form
- Variant design across copy, visual, CTA, and content axes
- Traffic allocation strategy (50/50, conservative, ramping)
- Client-side vs server-side implementation tradeoffs (flicker, dev cost)
- ICE plus a weighted scorecard when risk and strategic fit must be weighed
- Reads product/marketing context first if available

**Use when**: the decision is "which variant of a page/creative ships", the
metric is conversion or CTR, and implementation is done in a marketing tool
(PostHog, Optimizely, VWO, LaunchDarkly, Split).

If the task could be either, start in Mode A and borrow Mode B's variant-design
and allocation tables — the statistics are identical.

---

## Core Principles

1. **Start with a hypothesis** — never "let's see what happens". A specific,
   falsifiable prediction grounded in reasoning or data.
2. **Isolate one change per test** — otherwise you cannot attribute the effect.
   MVT is the exception, and it pays for interaction detection with traffic.
3. **Pre-register everything that decides the call** — primary metric, MDE,
   sample size, duration, segments, success and failure criteria — *before*
   launch. Changing any of these mid-test invalidates the test.
4. **Statistical rigor** — pre-determine sample size, don't peek and stop early
   under fixed-horizon inference, commit to the methodology.
5. **Measure what matters** — primary metric tied to business value, secondary
   metrics for diagnosis, guardrail metrics to prevent harm.
6. **Significance is not value** — a statistically significant result can be too
   small to matter. Compare the effect size against a practical threshold, not
   just p < 0.05.

---

## Step-By-Step Procedure

### 1. Load context, then ask only for what's missing

If a product/marketing context file exists (e.g. `.claude/product-marketing-context.md`,
or a marketing-context skill output), read it **before** asking questions. Then
collect only what is not already covered:

1. **Test context** — what are you trying to improve, and what change is on the table?
2. **Current state** — baseline conversion rate and traffic volume for the
   *specific page/metric*, not site-wide averages.
3. **Constraints** — technical complexity, timeline, tooling, and the smallest
   improvement worth detecting.

### 2. Write the hypothesis

Pick one format and say which one you used. Both are valid; they emphasize
different things.

**Format 1 — If / Then / Because** (Mode A, decision-grade):

```
If we change [intervention],
then [metric] will change by [expected direction and magnitude],
because [behavioral mechanism].
```

**Format 2 — Because / we believe** (Mode B, stakeholder-facing):

```
Because [observation/data],
we believe [change]
will cause [expected outcome]
for [audience].
We'll know this is true when [metrics].
```

**Weak**: "Changing the button color might increase clicks."
**Strong**: "Because users report difficulty finding the CTA (per heatmaps and
feedback), we believe making the button larger and using a contrasting color will
increase CTA clicks by 15%+ for new visitors. We'll measure click-through rate
from page view to signup start."

Hypothesis quality checklist:

- [ ] Contains explicit intervention and audience
- [ ] Specifies a measurable metric change
- [ ] States a plausible causal reason
- [ ] Includes an expected minimum effect
- [ ] Defines a failure condition (what result makes us reject this idea)

### 3. Define metrics before running the test

| Role | Purpose | Rule |
|------|---------|------|
| **Primary** | The single decision metric | One only. Must align with user value *and* the business objective. This is what calls the test. |
| **Guardrail** | Risk protection | Things that must not get significantly worse: error rate, latency, churn proxy, support contacts, refund rate. Continuous monitoring; breach pauses the test. |
| **Secondary / diagnostic** | Explain *why* | Context only. Do **not** use as a decision gate unless pre-specified. |

Example — pricing page test:
- **Primary**: plan selection rate
- **Secondary**: time on page, plan distribution
- **Guardrail**: support tickets, refund rate

### 4. Estimate sample size and duration

```bash
# Relative MDE (+20% lift on a 5% baseline)
python3 scripts/sample_size_calculator.py --baseline 0.05 --mde 0.20

# Absolute MDE (+2 points on a 12% baseline)
python3 scripts/sample_size_calculator.py --baseline 0.12 --mde 0.02 --mde-type absolute

# With a runtime estimate
python3 scripts/sample_size_calculator.py --baseline 0.05 --mde 0.20 --daily-traffic 500

# Machine-readable output
python3 scripts/sample_size_calculator.py --baseline 0.05 --mde 0.20 --json
```

Inputs: baseline rate, MDE (absolute or relative), alpha (default 0.05), power
(default 0.80). The tool also emits a heuristic **design quality score** — treat
it as a checklist of red flags, not a pass/fail gate.

For tables, duration rules, multi-variant multipliers, and the
"requirements are too high" escape hatches, see
[references/sample-size-guide.md](references/sample-size-guide.md).

**Decide feasibility first.** If the computed duration exceeds ~60 days, go to
the escape-hatch list (raise MDE, cut variants, test upstream, use a holdout, or
don't test) rather than launching a test that will be killed by impatience.

### 5. Prioritize the backlog

**ICE** (Mode A, fast):

```
ICE Score = (Impact x Confidence x Ease) / 10
```

Each factor scored 1-10. Impact = potential upside; Confidence = evidence quality
behind the hypothesis; Ease = inverse of cost/speed/complexity.

**Weighted scorecard** (Mode B, when risk and alignment matter):

| Factor | Weight | Test A | Test B | Test C |
|--------|--------|--------|--------|--------|
| Potential impact | 30% | | | |
| Confidence in hypothesis | 25% | | | |
| Ease of implementation | 20% | | | |
| Risk if wrong | 15% | | | |
| Strategic alignment | 10% | | | |
| **Total** | | | | |

Scoring: 1-5 (5 = best).

ICE has **no risk term** — a high-ICE test can still be dangerous. Use the
scorecard whenever a bad variant can do real damage (payments, trust, compliance).

### 6. Choose test type

| Type | Description | Traffic Needed |
|------|-------------|----------------|
| A/B | Two versions, single change | Moderate |
| A/B/n | Multiple variants against control | Higher (see multiplier table) |
| MVT | Multiple changes in combinations to detect interaction effects | Very high |
| Split URL | Different URLs for variants | Moderate |
| Holdout | Keep a % unexposed to the intervention to measure incremental lift | Low per-arm, long horizon |

### 7. Design the variants

| Category | Examples |
|----------|----------|
| Headlines/Copy | Message angle, value prop, specificity, tone |
| Visual Design | Layout, color, images, hierarchy |
| CTA | Button copy, size, placement, number |
| Content | Information included, order, amount, social proof |

- Make a **single, meaningful** change per variant — bold enough to plausibly
  move the metric, true to the hypothesis.
- A change too small to detect is as wasteful as testing too many things at once.

### 8. Set traffic allocation and implementation

| Approach | Split | When to Use |
|----------|-------|-------------|
| Standard | 50/50 | Default for A/B |
| Conservative | 90/10, 80/20 | Limit exposure to a risky variant |
| Ramping | Start small, increase | Technical risk mitigation |

- Users must see the same variant on return (assignment consistency).
- Balance exposure across time of day / day of week.

| Implementation | Tradeoff | Tools |
|----------------|----------|-------|
| Client-side | Quick, but can cause page flicker | PostHog, Optimizely, VWO |
| Server-side | No flicker, determined before render, needs dev work | PostHog, LaunchDarkly, Split |

### 9. Set stopping rules before launch

Define in advance, in writing:

- Fixed sample size per group **or** fixed duration (pick one as the primary)
- Minimum run duration (1 full week; 2 business cycles for B2B; through paydays
  for e-commerce)
- Guardrail breach thresholds — the specific values that trigger pausing
- Which segments will be read, named up front

Avoid:
- Continuous peeking under fixed-horizon inference (use a sequential method instead)
- Changing the success metric, targeting, or implementation mid-test
- Retroactive segmentation without a multiple-comparison correction

### 10. Pre-launch checklist

- [ ] Hypothesis documented and reviewed
- [ ] Metric definitions frozen (primary, guardrails, diagnostics)
- [ ] Sample size and duration calculated and approved
- [ ] Segments to be analyzed pre-registered
- [ ] Instrumentation validated; tracking verified in **all** variants
- [ ] Randomization and assignment verified (check for sample ratio mismatch)
- [ ] Variants QA'd on all variants
- [ ] Rollback plan documented
- [ ] Stakeholders informed; calendar hold for the analysis date

### 11. Run the test

**DO**:
- Monitor for technical issues and instrumentation drift
- Monitor guardrails continuously, against the pre-set breach thresholds
- Check assignment balance / SRM
- Document external factors (campaigns, outages, holidays)

**DON'T**:
- Peek at the primary metric and stop early under fixed-horizon inference
- Change variants mid-test
- Add traffic from new sources mid-test

**The peeking problem**: looking at results before the fixed horizon and stopping
early inflates false positives and produces wrong decisions. Pre-commit and honor
it. If the business genuinely needs early stopping, switch to a sequential /
always-valid method (Optimizely Stats Accelerator, VWO SmartStats, PostHog
Bayesian) *before* launch — not as a rescue mid-test.

### 12. Analyze and decide

Analysis checklist, in order:

1. **Quality first** — did the test reach its target sample? Was assignment
   balanced (no SRM)? Any instrumentation drift? If quality fails, the numbers
   are uninterpretable — say so before anything else.
2. **Reached sample size?** If not, the result is preliminary regardless of p.
3. **Statistically significant?** Check the confidence interval, not just p.
4. **Effect size meaningful?** Compare the point estimate against MDE and against
   a practical-significance threshold tied to business impact and implementation
   cost.
5. **Guardrail concerns?** Anything get significantly worse?
6. **Secondary metrics consistent?** Do they support the primary, or contradict it?
7. **Pre-registered segments** — read only the ones you named up front. Any other
   segment difference is exploratory and must be labeled as such.

Decision table:

| Result | Conclusion |
|--------|------------|
| Significant winner that clears the practical threshold | Ship the variant |
| Significant loser | Keep control; investigate why it lost |
| No significant difference | Underpowered or change too small — more traffic, or a bolder test |
| Mixed signals (primary up, guardrail down) | Do not ship on the primary alone; resolve the guardrail conflict first |
| Significant but effect below practical threshold | Technically real, commercially irrelevant — document and don't ship |

### 13. Document

Every test produces a written record: hypothesis, variants (with screenshots),
results (sample, metrics, confidence intervals, significance), decision, and
learnings. Templates for the full plan, results readout, quick brief, stakeholder
update, hypothesis bank, and test repository entry are in
[references/test-templates.md](references/test-templates.md). The post-test
readout structure (hypothesis, quality checks, effect size + CI, guardrail
status, pre-registered segments, decision, follow-ups) is in
[references/experiment-playbook.md](references/experiment-playbook.md).

---

## Conflict Resolutions (Decision Rules)

These are the places the two source skills disagreed or where a source
contained an error. Each resolution is a rule, not a preference.

1. **p-value interpretation — the source had it wrong.** `ab-test-setup` stated
   that 95% confidence "means <5% chance result is random". That is the classic
   misconception. A p-value is the probability of observing data *at least as
   extreme* as yours **if there were no true effect**; it is not the probability
   that the variant is better, nor the probability that the result is chance.
   **Resolution: use the definition in
   [references/statistics-reference.md](references/statistics-reference.md).**
   Confidence: **high** — standard statistical fact.

2. **Sample-size numbers disagreed by ~2.25x between the two sources' own
   materials.** `ab-test-setup`'s quick-reference table and its
   `sample-size-guide.md` table gave very different per-variant numbers for
   identical inputs (e.g. 8k vs 18k at 5% baseline, +20% lift), because the guide
   table was sourced from a more conservative online calculator.
   **Resolution: the script is canonical.** All tables in this skill were
   regenerated from `scripts/sample_size_calculator.py`. When a third-party
   calculator reports ~2-2.5x higher, treat it as a conservative upper bound and
   use it only when extra runtime is cheap; never mix conventions in one plan.
   Confidence: **high** — the discrepancy is reproducible arithmetic.

3. **Pooled vs unpooled variance in the two calculators.** `experiment-designer`
   used the pooled formula `2*pbar*(1-pbar)*(z)^2/delta^2`; `ab-test-setup` used
   unpooled `p1(1-p1)+p2(1-p2)`. **Resolution: verified immaterial** — they differ
   by under 0.1% in practice (8,159 vs 8,155 per group at baseline 0.05, +20%
   lift). The merged script uses unpooled and notes the equivalence. Do not mix
   the two within a single plan. Confidence: **high** — measured directly.

4. **When can you look at results?** One source said "don't peek, trust the
   process"; the other said "avoid repeated peeking *without proper method*" and
   "monitor guardrails continuously". **Resolution: both are conditionally
   true.** For the primary metric under fixed-horizon inference: no peeking. For
   guardrails and data quality: monitor continuously — that is not peeking,
   because it does not decide the primary call. If you need early stopping on the
   primary, pre-commit to a sequential method instead of peeking. Confidence:
   **high**.

5. **Segment analysis.** One source lists segment differences as a standard
   analysis step; the other forbids retroactive segmentation without correction
   and demands pre-registered segments only. **Resolution: pre-register the
   segments you intend to read; treat everything else as exploratory**, clearly
   labeled, and never as the basis for the ship decision. Confidence: **high** —
   the multiple-comparisons concern is real and the resolution costs nothing.

6. **Prioritization method.** ICE (no risk term) vs a weighted scorecard (risk
   15%, strategic alignment 10%). **Resolution: keep both, choose by stakes.**
   ICE for fast backlog ranking; the scorecard when a bad variant can do real
   harm. Confidence: **high**.

7. **A/B/n sample multipliers.** The source's "~1.5x for 3 variants, ~2x for 4"
   is a conservative rule of thumb, not the computed Bonferroni value.
   **Resolution: computed multipliers are now in
   [references/sample-size-guide.md](references/sample-size-guide.md)** (1.21x /
   1.33x vs control for 3 / 4 variants; 1.33x / 1.54x all-pairs), with the
   conservative rule retained and labeled. Do not apply a manual multiplier on
   top of a tool that already corrects. Confidence: **high** — derived from the
   same z-table the calculator uses.

8. **"Overpowered tests" framing.** One source called "waiting for sample size
   when you already have significance" the overpowered case and said it is fine.
   **Resolution: that is the peeking problem mislabeled, not overpowering.**
   Once you commit to a fixed horizon, honor it. Confidence: **high**.

---

## Output Format

| Artifact | Format | Description |
|----------|--------|-------------|
| Experiment Brief | Markdown doc | Hypothesis, variants, metrics, sample size, duration, owner, stopping rules |
| Sample Size Estimate | Script output | Baseline, MDE, alpha, power, n/variant, total, duration, design-quality score |
| Pre-Launch Checklist | Checklist | Implementation, tracking, variant rendering, SRM, rollback |
| Prioritized Backlog | Table | Ranked experiments with ICE and/or weighted score |
| Results Analysis Report | Markdown doc | Quality checks, significance, CI, effect size, guardrails, segments, decision |
| Test Repository Entry | Table row | One-line history: ID, name, page, dates, metric, result, lift, link |

All outputs must state a clear hypothesis, pre-registered metrics and stopping
rules, and a documented decision. Never present an inconclusive result as a win,
and never present a statistically significant but practically trivial result as
actionable. Every test ends with a learning and a next-test idea.

---

## Statistical Interpretation Guardrails

- p < alpha is evidence against the null; it is not proof the variant is better.
- A confidence interval crossing zero / no-effect means the directional claim is
  weak, even if the point estimate looks good.
- A wide interval means low precision, even when significant.
- Statistical significance ≠ business significance. Always compare the effect to
  a practical threshold tied to implementation cost and strategic KPIs.
- Type I (false positive) is controlled by alpha; Type II (false negative) by
  power. An underpowered test "finding nothing" is not evidence of no effect.

See [references/statistics-reference.md](references/statistics-reference.md).

---

## Common Mistakes

**Design**
- No clear hypothesis ("let's see what happens")
- Testing a change too small to detect
- Testing too many things at once (cannot isolate the cause)
- MDE set by optimism instead of business value

**Execution**
- Stopping early on a random spike
- Changing variants, targeting, or implementation mid-test
- Skipping implementation and SRM verification
- Adding a traffic source mid-test

**Analysis**
- Ignoring confidence intervals
- Declaring success from a p-value without effect-size context
- Cherry-picking segments post hoc
- Over-interpreting inconclusive results
- Ignoring novelty / primacy effects on short runs
- Missing sample ratio mismatch or instrumentation drift

---

## Proactive Triggers

Offer experiment design when:

1. **A conversion rate is mentioned with a "how do we improve it" question** —
   propose a structured test rather than guessing at solutions.
2. **A copy or design decision is being debated on opinion** — propose testing
   the two candidates instead.
3. **A page or campaign is underperforming** — offer a test plan with guardrails.
4. **A pricing page change is discussed** — pricing tests always need guardrail
   metrics (refunds, support, plan mix).
5. **A feature or campaign just launched** — propose a follow-up experiment to
   optimize or validate the result.
6. **Someone asks "is this significant?" / "should we ship this?"** — walk the
   analysis checklist in order, quality checks first.

---

## Confidence & Unverified Claims

- **High confidence**: the statistical content (hypothesis formats, metric
  hierarchy, sample-size formula, stopping rules, p-value and CI
  interpretation, decision table). All of it is standard, internally consistent,
  and the numeric claims were verified by running the shipped script.
- **High confidence, with a caveat on the design-quality score**: the score is a
  heuristic invented by the `ab-test-setup` source, with arbitrarily chosen
  penalties (-15 for low baseline, -20 for small MDE, etc.). It is useful as a
  red-flag checklist; it is **not** a validated instrument. Never quote it as an
  objective measure of test quality.
- **Medium confidence**: the duration rules of thumb (1 full week minimum, 4-8
  week maximum, 2 business cycles for B2B, through paydays for e-commerce). These
  are widely practiced conventions, not theorems; they encode day-of-week and
  seasonality concerns that are real but situation-dependent.
- **Medium confidence**: the A/B/n multiplier table is exact *given* Bonferroni
  on alpha, but Bonferroni is itself conservative; a Holm correction or a
  purpose-built tool will differ. The conservative rule of thumb is retained
  precisely because the exact value depends on the comparison structure.
- **Unverified**: tool-specific claims about Optimizely Stats Accelerator, VWO
  SmartStats, and PostHog's Bayesian mode (that they support sequential/early
  stopping) come from the source skills and were not independently checked. The
  statistical *principle* (use a proper sequential method instead of peeking) is
  sound regardless of which specific tool implements it; verify the feature
  exists in your tool's current version before relying on it.
- **Unverified**: the ~2-2.5x "conservative calculator" factor was measured
  against this skill's own script and the source's table; it is an observed
  ratio, not a documented spec of any calculator.

---

## References

- [references/sample-size-guide.md](references/sample-size-guide.md) — sample
  size tables, duration calculator, min/max duration rules, multi-variant
  multipliers, escape hatches for low traffic, sequential testing.
- [references/test-templates.md](references/test-templates.md) — full test plan,
  results documentation, repository entry, quick brief, stakeholder update,
  weighted prioritization scorecard, hypothesis bank.
- [references/experiment-playbook.md](references/experiment-playbook.md) —
  experiment types including holdout, metric design, stopping rules, novelty and
  primacy effects, pre-launch checklist, post-test readout template.
- [references/statistics-reference.md](references/statistics-reference.md) —
  p-value, confidence interval, MDE, power, Type I/II errors, practical
  significance, power-analysis inputs.
- [scripts/sample_size_calculator.py](scripts/sample_size_calculator.py) —
  canonical sample size, duration, and design-quality calculator (stdlib only).
