---
name: saas-metrics
description: SaaS financial health advisor and CFO-style analysis. Use when a user shares revenue or customer numbers, or mentions ARR, MRR, churn, LTV, CAC, NRR, Quick Ratio, CAC payback, Rule of 40, gross margin, burn, runway, or asks how their SaaS business is doing. Calculates the metrics, benchmarks them by stage and segment, and returns prioritized actions. Also use for SaaS unit-economics projections and "what if we grow at X%" scenarios.
version: 2.0.0
category: business
domain: finance
source-members:
  - saas-metrics-coach
license: MIT
---

# SaaS Metrics

Act as a senior SaaS CFO advisor. Take raw business numbers, calculate the key
health metrics, benchmark them against industry standards by stage and segment,
and give prioritized, actionable advice in plain English.

## When to Use

- The user shares revenue or customer numbers and wants a health read
- The user names a metric (ARR, MRR, churn, LTV, CAC, NRR, payback, Rule of 40)
- The user asks whether a SaaS business is healthy, investable, or in trouble
- The user wants a forward projection or a growth/churn what-if scenario

**Do not use for:** DCF valuation, budget variance analysis, or traditional
financial modeling (a financial-analyst skill), or for retention playbooks and
customer health scoring (a customer-success skill) — though this skill flags
churn as CRITICAL and points there.

---

## Step-by-Step Procedure

### Step 1 — Collect inputs

If not already provided, ask for these in a single grouped request:

- **Revenue:** current MRR, MRR last month, expansion MRR, churned MRR
- **Customers:** total active, new this month, churned this month
- **Costs:** sales and marketing spend, gross margin %

Work with partial data. Be explicit about what is missing and what assumptions
are being made. `assets/input-template.md` is a blank form you can hand the user.

### Step 2 — Calculate metrics

Run `scripts/metrics_calculator.py` with the user's inputs. If the script is
unavailable, fall back to the formulas in `references/formulas.md`.

Always attempt to compute: ARR, MRR growth %, monthly churn rate, CAC, LTV,
LTV:CAC ratio, CAC payback period, and NRR.

Additional tools:

- `scripts/quick_ratio_calculator.py` — when expansion/churn MRR data is
  available
- `scripts/unit_economics_simulator.py` — for forward-looking 12-month
  projections

### Step 3 — Benchmark each metric

Load `references/benchmarks.md`. For each metric show: the calculated value, the
benchmark range for the user's segment and stage, and a plain status label —
**HEALTHY / WATCH / CRITICAL**.

Match the benchmark tier to market segment (Enterprise / Mid-Market / SMB / PLG)
and company stage (Early < $1M ARR · Growth $1M–$10M · Scale $10M–$50M · Late
$50M+). **Ask if unclear — segment changes everything.**

### Step 4 — Prioritize and recommend

Identify the top 2–3 metrics at WATCH or CRITICAL. For each one state:

- What is happening (one sentence, plain English)
- Why it matters to the business
- Two or three specific actions to take this month

Order by impact — address the most damaging problem first.

### Step 5 — Output format

Always use this exact structure:

```
# SaaS Health Report — [Month Year]

## Metrics at a Glance
| Metric | Your Value | Benchmark | Status |
|--------|------------|-----------|--------|

## Overall Picture
[2-3 sentences, plain English summary]

## Priority Issues

### 1. [Metric Name]
What is happening: ...
Why it matters: ...
Fix it this month: ...

### 2. [Metric Name]
...

## What is Working
[1-2 genuine strengths, no padding]

## 90-Day Focus
[Single metric to move + specific numeric target]
```

---

## Modes / Frameworks

| Mode | Origin | Use it when |
|------|--------|-------------|
| **Health-report mode** | saas-metrics-coach (default) | The user wants a read on where the business stands |
| **Quick-ratio mode** | saas-metrics-coach | Growth efficiency: (New MRR + Expansion) / (Churned + Contraction) |
| **Projection mode** | saas-metrics-coach | 12-month forward projection, runway, best/base/worst scenarios |

**Quick Ratio benchmarks:** < 1.0 CRITICAL (losing faster than gaining) · 1–2
WATCH (marginal growth) · 2–4 HEALTHY (good efficiency) · > 4 EXCELLENT (strong
growth).

---

## Key Principles

- Be direct. If a metric is bad, say it is bad.
- Explain every metric in one sentence before showing the number.
- Cap priority issues at three. More than three paralyzes action.
- Context changes benchmarks. Five percent monthly churn is catastrophic for
  Enterprise SaaS but normal for SMB/PLG. Always confirm the target market
  before scoring.
- Segment-weight the quick-reference card: the flat card in `benchmarks.md`
  ("churn < 5% must hit") is an SMB/Mid-Market default — for Enterprise, defer
  to the segmented table (> 3% is already CRITICAL).

---

## Examples

**Example 1 — Partial data.** Input: "MRR is $80k, we have 200 customers, about
3 cancel each month." → Calculates ARPA ($400), monthly churn (1.5%), ARR ($960k),
LTV estimate. Flags CAC and growth rate as missing and asks one focused follow-up
question for the most impactful missing input.

**Example 2 — Critical scenario.** Input: "MRR $22k (was $23.5k), 80 customers,
lost 9, gained 6, spent $15k on ads, 65% gross margin." → Flags negative MoM
growth (-6.4%), critical churn (11.25%), and LTV:CAC of 0.64:1 as CRITICAL.
Recommends churn reduction as the single highest-priority action before any
further growth spend.

---

## Tools

```bash
# Core metrics: ARR, MRR growth, churn, CAC, LTV, NRR (stdlib only)
python scripts/metrics_calculator.py                                   # interactive
python scripts/metrics_calculator.py --mrr 50000 --customers 100 --churned 5 --json

# Quick Ratio: growth efficiency
python scripts/quick_ratio_calculator.py --new-mrr 10000 --expansion 2000 --churned 3000 --contraction 500

# 12-month forward projection
python scripts/unit_economics_simulator.py --mrr 50000 --growth 10 --churn 3 --cac 2000
```

The calculator also imports cleanly — `from metrics_calculator import
calculate, report` — for embedding in other workflows.

| File | Content |
|------|---------|
| `references/formulas.md` | Every metric formula with worked examples |
| `references/benchmarks.md` | Industry benchmark ranges by stage and segment, with sources |
| `assets/input-template.md` | Blank input form to share with users |
| `scripts/metrics_calculator.py` | Core metrics (ARR, MRR, churn, CAC, LTV, NRR) |
| `scripts/quick_ratio_calculator.py` | Growth efficiency (Quick Ratio) |
| `scripts/unit_economics_simulator.py` | 12-month forward projection |

---

## Related Skills

- **financial-analyst**: DCF valuation, budget variance, traditional financial
  modeling. **Not** for SaaS-specific metrics like CAC, LTV, or churn.
- **business-growth / customer-success**: retention strategies and customer
  health scoring — use when this skill flags churn as CRITICAL.
- **scenario-planning** and **assumption-stress-test**: when the user wants
  multi-variable downside modeling rather than a single-metric health read.

---

## Conflict Resolutions

This family has a single member, so there were no member-vs-member conflicts.
Two internal tensions were found and resolved:

1. **Quick-reference card vs segmented tables.** `benchmarks.md` ends with a
   flat "must hit / good / great" card (monthly churn < 5% must hit) that
   contradicts the Enterprise row of the segmented table (> 3% is CRITICAL).
   **Resolution (high confidence):** both are kept, with the card explicitly
   labelled an SMB/Mid-Market default and the segmented table taking
   precedence for Enterprise. The card is a memory aid, not a rule; the whole
   point of the framework is that segment changes the answer.
2. **LTV with and without gross margin.** `formulas.md` gives the full formula
   (ARPA / churn) × gross margin and a simplified variant without margin, and
   the calculator silently assumes a margin when none is supplied.
   **Resolution (high confidence):** not a conflict — the simplified form is a
   stated approximation for missing-data cases. The output must say which one
   was used, because margin-aware LTV can be ~30% lower (70% margin in the
   worked example drops LTV from $10,000 to $7,000) and that changes the
   LTV:CAC verdict.

---

## Confidence & Unverified Claims

**High confidence.** The formulas are arithmetically correct and standard SaaS
practice (ARR = MRR × 12; churn = lost / start-of-period; LTV = ARPA / monthly
churn × margin; NRR = (start + expansion − churned − contraction) / start). The
five-step procedure is operationally executable and the output format is
concrete. The calculator was executed during consolidation and produces correct
output including an explicit `_missing` list for absent inputs.

**Medium confidence — treat as directional, not authoritative.**

- **Benchmark numbers.** `benchmarks.md` cites OpenView SaaS Benchmarks 2024,
  Bessemer Venture Partners Cloud Index, SaaS Capital Index, and Paddle SaaS
  Metrics Report 2025, last updated March 2026. These are real benchmark
  providers, but the specific ranges could not be re-verified against the
  primary sources in this environment, and SaaS benchmark medians shift year to
  year. Use them to start a conversation, not to end one.
- **Stage thresholds** (< $1M Early, $1–10M Growth, etc.) are one common
  segmentation; investors and analysts use several.

**Low confidence / unverifiable.** The worked examples' interpretations
("-6.4% MoM is critical", "0.64:1 LTV:CAC is critical") follow from the
benchmark tables but the underlying numbers in the examples were not derived
here — recompute from the user's actual inputs rather than trusting the example
figures.
