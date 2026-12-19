# Sample Size Guide

Reference for calculating sample sizes and test duration.

All numbers in this guide are produced by `../scripts/sample_size_calculator.py`
(two-proportion z-test, alpha=0.05, power=0.80). If a table and the script ever
disagree, **the script wins** — regenerate the table rather than trusting it.

## Sample Size Fundamentals

### Required Inputs

1. **Baseline conversion rate**: Your current rate
2. **Minimum detectable effect (MDE)**: Smallest change worth detecting
3. **Statistical significance level**: Usually 95% (alpha = 0.05)
4. **Statistical power**: Usually 80% (beta = 0.20)

### What These Mean

**Baseline conversion rate**: If your page converts at 5%, that's your baseline.

**MDE (Minimum Detectable Effect)**: The smallest improvement you care about detecting. Set this based on:
- Business impact (is a 5% lift meaningful?)
- Implementation cost (worth the effort?)
- Realistic expectations (what have past tests shown?)

**Statistical significance (95%)**: There is less than a 5% probability of observing a difference this large *if there were no true effect*. It is **not** a 5% chance that the result is "random" and it does **not** mean the variant is 95% likely to be better.

**Statistical power (80%)**: If there is a real effect of size MDE, you have an 80% chance of detecting it.

---

## Sample Size Quick Reference Tables

Per-variant sample size (2-variant A/B). For A/B/n, multiply — see "Adjusting for Multiple Variants".

| Baseline | 5% lift | 10% lift | 20% lift | 50% lift | 100% lift |
|----------|---------|----------|----------|----------|-----------|
| 1%       | 637,008 | 163,092  | 42,691   | 7,747    | 2,316     |
| 3%       | 207,936 | 53,208   | 13,911   | 2,515    | 746       |
| 5%       | 122,121 | 31,231   | 8,155    | 1,468    | 432       |
| 10%      | 57,760  | 14,749   | 3,839    | 683      | 197       |
| 20%      | 25,580  | 6,507    | 1,680    | 291      | 79        |

> **Conservative calculators**: some online tools (notably Optimizely's) report
> roughly 2–2.5x these figures because they apply extra conservatism beyond the
> plain z-test. That is not a contradiction — treat their number as a safe upper
> bound and use it when the extra runtime is cheap. Use the script's number when
> you are deciding whether the test is *feasible at all*. Never mix the two
> conventions inside one experiment plan.

---

## Duration Calculator

### Formula

```
Duration (days) = (Sample per variant x Number of variants) / (Daily traffic x % exposed)
```

Or directly from the script:

```bash
python3 scripts/sample_size_calculator.py --baseline 0.05 --mde 0.20 --daily-traffic 500
# -> estimated_days, estimated_weeks
```

### Examples

**Scenario 1: High-traffic page**
- Need: 10,000 per variant (2 variants = 20,000 total)
- Daily traffic: 5,000 visitors
- 100% exposed to test
- Duration: 20,000 / 5,000 = **4 days**

**Scenario 2: Medium-traffic page**
- Need: 30,000 per variant (60,000 total)
- Daily traffic: 2,000 visitors
- 100% exposed
- Duration: 60,000 / 2,000 = **30 days**

**Scenario 3: Low-traffic with partial exposure**
- Need: 15,000 per variant (30,000 total)
- Daily traffic: 500 visitors
- 50% exposed to test
- Effective daily: 250
- Duration: 30,000 / 250 = **120 days** (too long!)

### Minimum Duration Rules

Even with sufficient sample size, run tests for at least:
- **1 full week**: To capture day-of-week variation
- **2 business cycles**: If B2B (weekday vs. weekend patterns)
- **Through paydays**: If e-commerce (beginning/end of month)

### Maximum Duration Guidelines

Avoid running tests longer than 4-8 weeks:
- Novelty effects wear off
- External factors intervene
- Opportunity cost of other tests

---

## Online Calculators

### Recommended Tools

**Evan Miller's Calculator**
https://www.evanmiller.org/ab-testing/sample-size.html
- Simple interface
- Bookmark-worthy

**Optimizely's Calculator**
https://www.optimizely.com/sample-size-calculator/
- Business-friendly language
- Duration estimates
- Reports ~2-2.5x the z-test figures (see note above)

**AB Test Guide Calculator**
https://www.abtestguide.com/calc/
- Includes Bayesian option
- Multiple test types

**VWO Duration Calculator**
https://vwo.com/tools/ab-test-duration-calculator/
- Duration-focused
- Good for planning

---

## Adjusting for Multiple Variants

With more than 2 variants you make more comparisons, so each needs a larger
sample to hold the family-wise false-positive rate at 5%.

**Computed multipliers** (Bonferroni, alpha=0.05, power=0.80, per variant):

| Variants | vs. control only | all pairwise comparisons |
|----------|------------------|--------------------------|
| 2 (A/B)  | 1.00x            | 1.00x                    |
| 3        | 1.21x            | 1.33x                    |
| 4        | 1.33x            | 1.54x                    |
| 5        | 1.42x            | 1.70x                    |

**Conservative rule of thumb** (also absorbs traffic division and noise):
3 variants ~1.5x, 4 variants ~2x, 5+ variants — reduce the number of variants.

Pick one convention per test and state it in the plan. If your tool handles
multiple comparisons automatically (Optimizely Stats Accelerator, VWO SmartStats),
do not also apply a manual multiplier — you would double-correct.

---

## Common Sample Size Mistakes

### 1. Underpowered tests
**Problem**: Not enough sample to detect realistic effects
**Fix**: Be realistic about MDE, get more traffic, or don't test

### 2. Peeking (often mislabeled "overpowering")
**Problem**: Reaching significance early and stopping before the fixed horizon
**Fix**: This is the peeking problem, not overpowering. Honor the committed
sample size, or pre-specify a sequential method (see below).

### 3. Wrong baseline rate
**Problem**: Using wrong conversion rate for calculation
**Fix**: Use the specific metric and page, not site-wide averages

### 4. Ignoring segments
**Problem**: Calculating for full traffic, then analyzing segments
**Fix**: If you plan segment analysis, calculate sample for the smallest segment
you intend to read

### 5. Testing too many things
**Problem**: Dividing traffic too many ways
**Fix**: Prioritize ruthlessly, run fewer concurrent tests

---

## When Sample Size Requirements Are Too High

Options when you can't get enough traffic:

1. **Increase MDE**: Accept only detecting larger effects (20%+ lift)
2. **Lower confidence**: Use 90% instead of 95% (risky, document it)
3. **Reduce variants**: Test only the most promising variant
4. **Combine traffic**: Test across multiple similar pages
5. **Test upstream**: Test earlier in funnel where traffic is higher
6. **Don't test**: Make decision based on qualitative data instead
7. **Longer test**: Accept longer duration (weeks/months)
8. **Switch to a holdout**: Measure incremental lift over a longer horizon at
   lower per-arm cost (see `experiment-playbook.md`)

---

## Sequential Testing

If you must check results before reaching sample size:

### What is it?
Statistical methods (group sequential, always-valid / mSPRT, Bayesian) that
adjust for multiple looks at the data so early stopping does not inflate false
positives.

### When to use
- High-risk changes where a bad variant must be killed fast
- Time-sensitive decisions
- Guardrail monitoring (guardrails should *always* be monitored continuously,
  regardless of the primary metric's stopping rule)

### Tools that support it
- Optimizely (Stats Accelerator)
- VWO (SmartStats)
- PostHog (Bayesian approach)

### Tradeoff
- More flexibility to stop early
- Slightly larger sample size requirement
- More complex analysis

---

## Quick Decision Framework

### Can I run this test?

```
Daily traffic to page: _____
Baseline conversion rate: _____
MDE I care about: _____

Sample needed per variant: _____ (from tables above or the script)
Days to run: Sample / Daily traffic = _____

If days > 60: Consider alternatives
If days > 30: Acceptable for high-impact tests
If days < 14: Likely feasible
If days < 7: Easy to run, consider running longer anyway
```
