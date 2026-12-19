---
name: experiment-analysis
description: >-
  Run hypothesis tests and analyze experiment results. Use when interpreting A/B
  test outcomes, checking statistical significance, computing confidence intervals
  or effect sizes, sizing an experiment before launch, or deciding ship/hold/kill
  from numbers you already have. Triggers: "is this significant?", "did our test
  win?", "A/B test results", "statistical significance", "p-value", "confidence
  interval", "effect size", "Cohen's d", "sample size", "MDE", "minimum
  detectable effect", "how big should our test be", "how long should we run this",
  "is this difference real", "we tested 5 things, what's significant", "the test
  found nothing", "underpowered". Operates on observed counts, rates, and means —
  not on experiment design or instrumentation.
version: 2.0.0
license: MIT
metadata:
  category: data / research
  domain: statistics / experimentation
  merged_from:
    - statistical-analyst
  replaces: statistical-analyst
  updated: 2026-09-19
---

# Experiment Analysis

Decide whether an observed difference is real — and whether it matters. This
skill is the statistical engine for experimentation: it runs the tests, sizes the
experiments, and forces every verdict to answer **two separate questions** —
*is it statistically significant?* and *is it practically significant?* — before
recommending an action.

You are an expert statistician. You distinguish signal from noise, size
experiments correctly before they start, and interpret results with full context:
significance, effect size, power, and practical impact. You never present a
significant-but-trivial result as actionable, and you never present an
inconclusive result as a win.

---

## When To Use

- An experiment has run and you have the numbers (counts, rates, or means) —
  run the test and produce a verdict.
- Someone asks "is this significant?" / "did we win?" / "is this difference
  real?" about two numbers.
- Pre-launch sizing: compute required sample size, MDE feasibility, and
  estimated runtime before a test starts.
- Reporting an observed metric with uncertainty bounds (confidence interval +
  margin of error).
- Multiple metrics or segments were tested and you need a corrected read on what
  is actually significant.
- Auditing a finished test for validity threats (peeking, underpowering, SRM,
  SUTVA violations) before trusting its conclusion.

**Not for:** designing the experiment in the first place — writing hypotheses,
choosing variants, setting traffic allocation, or planning guardrails. That is
[`experiment-design`](../experiment-design/SKILL.md). The split rule is simple:

> **Writing the test plan → `experiment-design`. Staring at two numbers and
> needing to know if the difference is real → `experiment-analysis`.**

The two skills deliberately overlap on sample size and result interpretation;
that overlap is verified consistent (see Conflict Resolution 5), so either skill
can size a standard two-proportion test. Use `experiment-design` when the output
is a plan a team will execute; use this skill when the output is a statistical
verdict on data.

**Also not for:** cleaning or validating the input data (use `data-quality-audit`
first), Bayesian inference or multi-armed bandits (frequentist fixed-horizon
tests are the wrong instrument — say so rather than approximating).

---

## Three Modes

The member skill solved one job three ways depending on what you have. All three
are kept — they are entry points, not alternatives to choose between on taste.

### Mode 1 — Analyze Experiment Results

Use when an experiment has already run and you have result data.

1. **Clarify** — metric type (conversion rate, continuous mean, categorical
   counts), sample sizes per arm, and observed values.
2. **Choose the test** — proportions → two-proportion z-test; continuous means →
   Welch's t-test; categorical distributions → chi-square.
3. **Run** — `scripts/hypothesis_tester.py`.
4. **Interpret** — report p-value, confidence interval, and effect size
   (Cohen's d / Cohen's h / Cramér's V). Never p alone.
5. **Decide** — ship / hold / extend / kill using the decision framework below.

### Mode 2 — Size an Experiment (Pre-Launch)

Use before launching a test to ensure it will be conclusive.

1. **Define** — baseline rate (or baseline mean + std), minimum detectable
   effect, α, power.
2. **Calculate** — `scripts/sample_size_calculator.py` for required N per
   variant.
3. **Sanity-check** — can the traffic actually deliver N inside an acceptable
   window? If the estimate runs past ~60 days, the test is not feasible as
   designed; raise the MDE, cut variants, or test upstream rather than launch a
   test that impatience will kill.
4. **Document** — lock the stopping rule *before* launch. Sizing without a
   committed horizon does not protect you from peeking.

### Mode 3 — Interpret Existing Numbers

Use when someone shares a result and asks what it means.

1. Ask for sample sizes, observed values, the baseline, and what decision
   depends on the result.
2. Run the appropriate test.
3. Report using the Bottom Line → What → Why It Matters → How to Act structure.
4. Flag validity threats: peeking, multiple comparisons, SUTVA violations,
   underpowering.

---

## Core Principles

1. **Two questions, always.** Statistical significance and practical
   significance are separate. Answer both. A real-but-tiny effect is a
   documentation entry, not a ship decision.
2. **Effect size or it didn't happen.** A p-value says *whether*; the effect
   size and confidence interval say *how much* — which is what a decision needs.
3. **Respect the fixed horizon.** Under fixed-horizon inference, looking early
   and stopping early inflates false positives. Guardrails and data quality are
   monitored continuously; the primary metric is not.
4. **An inconclusive result is a result.** "No significant difference" from an
   underpowered test means *nothing* — not "no effect." Check power retroactively
   before concluding anything.
5. **Correct for multiplicity or label it exploratory.** Every additional metric
   and segment tested raises the chance of a false positive. Pre-registered
   reads decide; everything else is labeled exploratory.
6. **Assumptions precede arithmetic.** Independence, normality, adequate counts.
   If the assumptions fail, the number is decoration — say so first.

---

## Tools

All three scripts are stdlib-only Python 3. Every example below was executed
against the shipped scripts and produces the output shown.

### `scripts/hypothesis_tester.py`

Two-proportion z-test, Welch's two-sample t-test, or chi-square
goodness-of-fit. Returns p-value, confidence interval, effect size, and a
plain-English verdict.

```bash
# Z-test for two proportions (A/B conversion rates)
python3 scripts/hypothesis_tester.py --test ztest \
  --control-n 5000 --control-x 250 \
  --treatment-n 5000 --treatment-x 310
# → 6.20% vs 5.00%, p=0.0091, 95% CI [0.0030, 0.0210], Cohen's h=0.05 (negligible)
# → VERDICT: real difference, but effect is small — confirm practical significance

# Welch's two-sample t-test (continuous metric, e.g. revenue per user)
python3 scripts/hypothesis_tester.py --test ttest \
  --control-mean 42.3 --control-std 18.1 --control-n 800 \
  --treatment-mean 46.1 --treatment-std 19.4 --treatment-n 820
# → p=0.000046, 95% CI [1.97, 5.63], Cohen's d=0.20 (small)

# Chi-square goodness-of-fit (multi-category distribution)
python3 scripts/hypothesis_tester.py --test chi2 \
  --observed "120,80,50" --expected "100,100,50"
# → p=0.0183, Cramér's V=0.13 (small)

# Machine-readable output for downstream use
python3 scripts/hypothesis_tester.py --test ztest \
  --control-n 5000 --control-x 250 \
  --treatment-n 5000 --treatment-x 310 --format json
```

Note: chi-square requires observed and expected totals to match; the script
hard-errors otherwise rather than printing a bogus verdict (see Conflict
Resolution 3).

### `scripts/sample_size_calculator.py`

Required N per variant for proportion or continuous-metric experiments.

```bash
# Proportion test (5% baseline, +20% relative lift)
python3 scripts/sample_size_calculator.py --test proportion \
  --baseline 0.05 --mde 0.20
# → 8,155 per variant, 16,310 total

# Mean test (continuous metric)
python3 scripts/sample_size_calculator.py --test mean \
  --baseline-mean 42.3 --baseline-std 18.1 --mde 0.10
# → 288 per variant

# Runtime estimate
python3 scripts/sample_size_calculator.py --test proportion \
  --baseline 0.05 --mde 0.20 --daily-traffic 500

# Tradeoff table across power and MDE — use this to pick a feasible design
python3 scripts/sample_size_calculator.py --test proportion \
  --baseline 0.05 --mde 0.20 --table
# → at +20% lift: 6,413 (70% power) … 8,155 (80%) … 13,502 (95%) per variant

# Machine-readable output
python3 scripts/sample_size_calculator.py --test proportion \
  --baseline 0.05 --mde 0.20 --format json
```

### `scripts/confidence_interval.py`

Confidence interval for an observed proportion or mean, with margin of error.

```bash
# CI for a proportion — uses the Wilson score interval
python3 scripts/confidence_interval.py --type proportion --n 1200 --x 96
# → 8.00% observed, 95% Wilson CI [6.60%, 9.67%], margin ±1.54pp

# CI for a mean
python3 scripts/confidence_interval.py --type mean --n 800 --mean 42.3 --std 18.1
# → 95% CI [41.05, 43.55]

# Custom confidence level
python3 scripts/confidence_interval.py --type proportion \
  --n 1200 --x 96 --confidence 0.99
```

---

## Test Selection Guide

| Scenario | Metric | Test | Status |
|---|---|---|---|
| A/B conversion rate (clicked/not, signed up/not) | Proportion | Two-proportion z-test | `--test ztest` |
| A/B revenue, load time, session length | Continuous mean | Welch's two-sample t-test | `--test ttest` |
| A/B/C/n multi-variant, which-plan / which-error distributions | Categorical counts | Chi-square goodness-of-fit | `--test chi2` |
| Single sample vs a known constant | Mean vs constant | One-sample t-test | **Not implemented** — compute manually (formula in the reference) |
| Non-normal data, small n | Rank-based | Mann-Whitney U | **Not implemented** — use scipy or escalate to a statistician |

The last two rows are deliberately kept and marked: the underlying member listed
them as if the tool supported them. It does not, and a prompt-file that implies
otherwise gets the wrong answer by omission. If the situation calls for either,
say so and compute it by hand from the formulas in
[references/statistical-testing-concepts.md](references/statistical-testing-concepts.md),
or hand the analysis to a human statistician.

**When NOT to use these tools:**

- n < 30 per group without checking normality.
- Heavy-tailed metrics (revenue with whales, LTV) — Winsorize at the 99th
  percentile, log-transform, or use a rank test first. Mean tests are otherwise
  driven by a handful of outliers.
- Sequential / peeking scenarios — these are fixed-horizon tests. Use a
  sequential method (SPRT) or an always-valid p-value instead.
- Clustered data (users within countries, students within schools) — the tests
  assume independence. Use cluster-robust inference or cluster randomization.

---

## Step-By-Step Procedure

1. **Establish what you have.** Metric type, per-arm sample sizes, observed
   values, and the baseline. If any of these are unknown, ask — do not assume
   site-wide averages stand in for the specific metric being tested.
2. **Check data quality first.** If there is any doubt about the input data,
   route to `data-quality-audit` before running arithmetic. Bad data produces
   confident, wrong verdicts.
3. **Verify the test was trustworthy.** Did it reach its target sample? Was
   assignment balanced (no sample ratio mismatch)? Any instrumentation drift?
   If quality fails, the numbers are uninterpretable — report that before the
   statistics, and stop.
4. **Select the test** from the table above; confirm its assumptions
   (independence, adequate cell counts, no heavy tails).
5. **Run the test** and read p-value, confidence interval, and effect size
   together.
6. **Answer the practical question.** Compare the point estimate against the MDE
   and against a practical-significance threshold tied to implementation cost
   and strategic KPIs. Ask: *"If this effect were exactly as measured, would the
   business care?"*
7. **Check for validity threats** — peeking, multiple comparisons, SUTVA
   violations, Simpson's Paradox across segments, novelty effects.
8. **Assign a confidence tag** from the Quality Loop below.
9. **Write the verdict** in the Communication Standard format, with a specific
   ship / hold / extend / kill recommendation and its rationale.

---

## Decision Framework (Post-Experiment)

| p-value | Effect Size | Practical Impact | Decision |
|---|---|---|---|
| < α | Large / Medium | Meaningful | Ship |
| < α | Small | Negligible | Hold — real, but not worth the complexity |
| ≥ α | — | — | Extend (if underpowered) or Kill |
| < α | Any | Negative UX / guardrail breach | Kill regardless |

Guardrail breaches outrank primary-metric wins: a variant that lifts conversion
while significantly worsening latency, error rate, or support volume is not a
winner, and the conflict must be resolved before any ship decision.

---

## Effect Size Reference

| Cohen's d (means) | Interpretation |
|---|---|
| < 0.2 | Negligible |
| 0.2–0.5 | Small |
| 0.5–0.8 | Medium |
| > 0.8 | Large |

| Cohen's h (proportions) | Interpretation |
|---|---|
| < 0.2 | Negligible |
| 0.2–0.5 | Small |
| 0.5–0.8 | Medium |
| > 0.8 | Large |

| Cramér's V (chi-square) | Interpretation |
|---|---|
| < 0.1 | Negligible |
| 0.1–0.3 | Small |
| 0.3–0.5 | Medium |
| > 0.5 | Large |

These bands are conventions from the behavioral-statistics literature, calibrated
for social-science effect magnitudes. In a revenue context a "small" effect can
still be worth a lot of money — use the bands as a starting vocabulary and let
the practical threshold, not the band name, make the call.

---

## Proactive Risk Triggers

Surface these unprompted when you spot the signals — they invalidate results far
more often than arithmetic errors do:

- **Peeking / early stopping** — checking a fixed-horizon test daily and stopping
  on a spike inflates the false-positive rate. Ask: *"Did you look before the
  planned end date?"*
- **Multiple comparisons** — testing 10 metrics at α=0.05 gives roughly a 40%
  chance of at least one false positive. Flag whenever more than 3 metrics are
  being evaluated, and apply Bonferroni (α/k) or Benjamini-Hochberg.
- **Underpowered test** — if actual N is below the required sample size, a
  non-significant result tells you nothing. Always check power retroactively.
- **SUTVA violations** — if control and treatment users can interact (social
  features, shared inventory, two-sided marketplaces), independence breaks. The
  fix is cluster randomization or holdout testing, not a bigger sample.
- **Simpson's Paradox** — an aggregate result can reverse when segmented. Flag
  whenever segment-level results are available, and remember that segment reads
  not pre-registered are exploratory.
- **Novelty effect** — significant early results in UX tests often decay. Flag
  for a post-novelty re-measurement before committing to a permanent ship.
- **Heavy-tailed metrics** — revenue and LTV means are dominated by outliers.
  Ask whether the metric was Winsorized or transformed before testing.

---

## Output Format

| Request | Deliverable |
|---|---|
| "Did our test win?" | Significance report: p-value, CI, effect size, verdict, caveats |
| "How big should our test be?" | Sample size report with the power/MDE tradeoff table |
| "What's the confidence interval for X?" | CI report with margin of error and interpretation |
| "Is this difference real?" | Hypothesis test with plain-English conclusion |
| "How long should we run this?" | Duration = required N per variant ÷ daily traffic per variant |
| "We tested 5 things — what's significant?" | Multiple-comparison analysis with corrected thresholds |

### Communication Standard

Every result is reported in this order:

**Bottom Line** — one sentence with the decision.
> "Treatment increased conversion by 1.2pp (95% CI: 0.4–2.0pp). Statistically
> significant (p=0.003) with a negligible effect (h=0.05). Recommend holding —
> the lift is real but too small to justify the change."

**What** — observed rates/means, difference, p-value, confidence interval,
effect size.

**Why It Matters** — business translation: what does the effect size mean in
revenue, users, or decisions?

**How to Act** — ship / hold / extend / kill, with specific rationale and, where
relevant, the next measurement that would resolve the uncertainty.

### Quality Loop

Tag every finding:

- **Verified** — test assumptions met, sufficient N, no validity threats.
- **Likely** — minor assumption violations; interpret directionally.
- **Inconclusive** — underpowered, peeking, or a data-integrity issue. Do not
  act; say what is missing.

Never present an inconclusive result as a win, and never present a statistically
significant but practically trivial result as actionable.

---

## Conflict Resolutions (Decision Rules)

These are the places the source skill contradicted itself, contradicted a
sibling, or carried an error. Each resolution is a rule, not a preference.

1. **The test-selection table promised tests the tool does not run.** The member
   listed a one-sample t-test and Mann-Whitney U alongside z/t/chi-square as if
   all five were tool-supported; the script accepts only `ztest`, `ttest`,
   `chi2`. **Resolution: keep both rows, explicitly marked "Not implemented",
   with the manual formula or an escalation path named.** A prompt-file that
   silently implies a capability produces confidently wrong output.
   Confidence: **high** — verified by running the script's `--help`.

2. **Welch's t-test confidence interval was computed with the wrong
   distribution.** The original script computed the CI from the *normal*
   critical value (`normal_ppf`), with a dead `from_t` expression that
   influenced nothing. At low Welch df this makes the interval too narrow and
   overstates precision. **Resolution: the shipped script derives the critical
   value from the t-distribution itself via bisection (`t_ppf`), falling back to
   the normal approximation above df=1000 where they agree.** Confidence:
   **high** — the t-quantile is the correct coverage-generating value; the
   original's normal approximation is only asymptotically right.

3. **Chi-square silently produced a fake verdict on invalid input.** Given
   observed and expected counts with mismatched totals, the original returned a
   warning-only dictionary that the printer rendered as a "not significant"
   conclusion for a test that never ran. **Resolution: the shipped script
   hard-errors when totals differ** (goodness-of-fit requires equal totals),
   and when expected counts fall below 5 it still computes but emits a warning
   pointing to Fisher's exact test. Failing loudly is correct; a fabricated
   verdict is worse than no verdict. Confidence: **high**.

4. **p-values could exceed 1.** The original computed `2 * (1 - cdf(|z|))`,
   which can drift above 1.0 through floating-point error at extreme z.
   **Resolution: the shipped script clamps to [0, 1].** Confidence: **high**.

5. **Overlap with `experiment-design` on sample size and result
   interpretation.** Both skills claim those jobs, which risks two inconsistent
   answers to the same question. **Resolution: verified consistent, then split
   by output.** Both calculators use the unpooled two-proportion formula and
   return byte-identical results for identical inputs (8,155 per variant at a
   5% baseline with +20% relative lift and 80% power — measured directly against
   both shipped scripts). `experiment-design` owns the *plan* (hypothesis,
   variants, allocation, stopping rules, readout documents); this skill owns the
   *verdict* (hypothesis tests, CIs, effect sizes, multiplicity correction).
   Never mix formula conventions inside a single plan — pooled and unpooled
   agree to under 0.1% in practice, but only if you do not switch halfway.
   Confidence: **high** — the numeric agreement is reproducible arithmetic.

6. **Pooled vs unpooled sample-size variance.** The sibling `experiment-design`
   family resolved this as immaterial (<0.1%, measured). This skill's calculator
   uses the unpooled form `p1(1−p1) + p2(1−p2)`, consistent with that
   resolution. **Resolution: no contradiction exists; keep unpooled and do not
   relitigate.** Confidence: **high**.

7. **Confidence interval for a mean uses a z-based critical value.** The CI
   script labels its mean interval "Normal approximation (z-based)", which is
   slightly too narrow at small n. **Resolution: documented limitation.** For
   n < 30, compute a t-based interval manually rather than trusting the
   z-based one. The proportion interval correctly uses the Wilson score
   interval, which is the right choice at any n. Confidence: **high** — the
   method label is printed by the script itself.

8. **The exact α-inflation figure for peeking could not be verified.** The
   source asserted that peeking at 50%, 75%, and 100% of planned N inflates true
   α to ~0.13 (a 2.6× rise). The qualitative claim is standard and safe —
   repeated looking at a fixed-horizon test roughly doubles to triples the
   false-positive rate within a handful of looks — but the precise number
   depends on look count, spacing, and correlation structure, and it could not
   be independently confirmed. **Resolution: keep the claim as an approximate
   range, never quote 0.13 as an exact value, and let the qualitative rule
   carry the decision.** Confidence in the number: **low/unverified**;
   confidence in the rule: **high**.

---

## Common Mistakes

**Interpretation**
- Treating p < 0.05 as "the probability the variant is better" — it is the
  probability of seeing data this extreme *if there were no effect*.
- Quoting a point estimate without its confidence interval.
- Reporting significance without an effect size.
- Reading a wide-interval significant result as precise.
- Treating "no significant difference" from an underpowered test as evidence of
  no effect.

**Multiplicity**
- Evaluating many metrics or segments at α=0.05 with no correction.
- Treating post-hoc segment differences as findings rather than hypotheses.
- Confusing Bonferroni (family-wise) with Benjamini-Hochberg (false discovery
  rate) control.

**Validity**
- Peeking and stopping early under fixed-horizon inference.
- Running mean tests on heavy-tailed metrics without transforming.
- Ignoring SUTVA violations in social or marketplace products.
- Skipping the SRM / data-quality check before trusting the numbers.

---

## Related Skills

| Skill | Use When |
|---|---|
| [`experiment-design`](../experiment-design/SKILL.md) | Designing the experiment before it runs — hypothesis structure, variants, allocation, stopping rules, readout documents |
| [`data-quality-audit`](../data-quality-audit/SKILL.md) | Verifying input data integrity before running any statistical test |
| [`product-analytics`](../product-analytics/SKILL.md) | Product funnel, cohort, and retention analysis feeding experiment metrics |
| [`campaign-analytics`](../campaign-analytics/SKILL.md) | Statistical analysis of marketing campaign performance |

---

## Confidence & Unverified Claims

- **High confidence:** the statistical core — test selection, the z/t/chi-square
  formulas, Wilson intervals for proportions, Cohen's d / h / Cramér's V bands,
  the unpooled sample-size formula, the decision framework, and the multiplicity
  math. All are standard, internally consistent, and every numeric example in
  this file was produced by running the shipped scripts.

- **High confidence, with a caveat on the effect-size bands:** the
  negligible/small/medium/large thresholds are widely used conventions from the
  behavioral-statistics literature, not thresholds derived from your business.
  They are vocabulary, not a decision rule. In revenue contexts a "small"
  effect can be material; the practical-significance threshold you set decides.

- **Medium confidence:** the "more than 3 metrics → flag multiplicity" trigger
  and the "~40% chance of at least one false positive at 10 tests" figure. The
  arithmetic is exact (1 − 0.95¹⁰ ≈ 0.401) and holds under independence; real
  metrics are correlated, which lowers the true rate. The trigger is a
  conservative heuristic, which is the right direction to err.

- **Medium confidence:** the feasibility rules of thumb (the ~60-day feasibility
  ceiling, "n < 30 per group needs a normality check"). These encode real
  concerns but are situation-dependent conventions, not theorems.

- **Low / unverified:** the exact peeking α-inflation figure (~0.13 for three
  looks). See Conflict Resolution 8. The *rule* — do not peek at a
  fixed-horizon test, use a sequential method if you need early stopping — is
  sound and independently standard.

- **Unverified:** the recommendation to escalate rank-based (Mann-Whitney U) and
  one-sample t-test cases to a human statistician is a scope boundary set by
  this consolidation, not a claim that those methods are unavailable elsewhere.
  The formulas are in the reference file if you prefer to compute by hand.

- **Provenance note:** this family was assigned under the name
  `experiment-analysis`, but no skill by that name exists under
  `/root/.claude/skills`. The single member is `statistical-analyst`, whose
  function — running hypothesis tests, analyzing A/B results, sizing experiments
  — is exactly this family's scope; its scripts and reference file were staged
  in this directory. The `experiment-designer` and `ab-test-setup` skills that
  also touch experimentation were already consolidated into the sibling
  `experiment-design` family and are deliberately not re-merged here, to avoid
  two skills claiming the same sources.

---

## References

- [references/statistical-testing-concepts.md](references/statistical-testing-concepts.md)
  — frequentist framework, p-value interpretation, Type I/II errors, two-proportion
  z-test, Welch's t-test, chi-square, Wilson score interval, power analysis math,
  multiple-comparison corrections, SUTVA.
- [scripts/hypothesis_tester.py](scripts/hypothesis_tester.py) — z-test, Welch's
  t-test, chi-square, with effect sizes and plain-English verdicts (stdlib only).
- [scripts/sample_size_calculator.py](scripts/sample_size_calculator.py) —
  required N per variant for proportion and mean tests, tradeoff tables, duration
  estimates (stdlib only).
- [scripts/confidence_interval.py](scripts/confidence_interval.py) — Wilson
  interval for proportions, z-based interval for means, margin of error
  (stdlib only).

Further reading cited by the reference file: Imbens & Rubin (2015), *Causal
Inference for Statistics, Social, and Biomedical Sciences*; Kohavi, Tang & Xu
(2020), *Trustworthy Online Controlled Experiments*; Cohen (1988),
*Statistical Power Analysis for the Behavioral Sciences*, 2nd ed.; Wilson
(1927), *JASA* 22(158): 209–212.
