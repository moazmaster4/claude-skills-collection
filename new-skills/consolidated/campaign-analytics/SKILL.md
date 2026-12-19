---
name: campaign-analytics
description: "Analyzes marketing campaign performance end-to-end: multi-touch attribution, funnel conversion, and ROI/ROAS/CPA with industry benchmarking. Use when the user wants to analyze campaign or ad performance, choose or compare attribution models, find funnel bottlenecks, calculate marketing ROI / ROAS / CPA / CPL / CAC / CTR, benchmark channels against industry averages, reallocate budget between channels, or build a campaign performance report. Trigger phrases: \"campaign analytics\", \"attribution model\", \"multi-touch attribution\", \"first-touch\", \"last-touch\", \"time-decay\", \"position-based\", \"funnel analysis\", \"conversion funnel\", \"bottleneck\", \"drop-off\", \"marketing ROI\", \"ROAS\", \"cost per acquisition\", \"cost per lead\", \"channel performance\", \"budget reallocation\", \"campaign report\", \"A/B test analysis\"."
license: MIT
metadata:
  version: 2.0.0
  author: Alireza Rezvani (original) / consolidated by skill-merger
  category: marketing
  domain: campaign-analytics
  updated: 2026-09-17
  source-members:
    - campaign-analytics (v1.0.0)
  python-tools: scripts/attribution_analyzer.py, scripts/funnel_analyzer.py, scripts/campaign_roi_calculator.py
  tech-stack: python3-stdlib-only
---

# Campaign Analytics

Production-grade campaign performance analysis: multi-touch attribution modeling, funnel
conversion analysis, and ROI calculation with industry benchmarking. Three Python CLI tools
provide deterministic, repeatable analytics using **Python 3 standard library only** — no pip
installs, no external dependencies, no API calls, no ML models.

> Consolidated from the single source skill `campaign-analytics` v1.0.0. All three scripts and
> all three reference guides were executed and verified against `assets/sample_campaign_data.json`
> on 2026-09-17; output matched `assets/expected_output.json`.

---

## When to use

Use this skill when the user needs to:

- **Measure** campaign or channel performance (ROI, ROAS, CPA, CPL, CAC, CTR, CVR)
- **Attribute** conversions across channels — choosing, comparing, or running multiple attribution models
- **Diagnose a funnel** — where are prospects dropping off, which stage is the bottleneck
- **Benchmark** results against industry averages by channel and vertical
- **Reallocate budget** between channels based on evidence rather than intuition
- **Report** performance to stakeholders in a structured, decision-ready format

**Do NOT use this skill for:**

- Setting up tracking/tags (that is `analytics-tracking`) — this skill analyzes data already collected
- Designing experiments (that is `ab-test-setup`) — but see the A/B *documentation* template below
- GA4/Tag Manager configuration, pixel firing, or server-side tracking plumbing

---

## Modes / Frameworks

Three analysis modes, each credited to the original skill, run in sequence for a full review:

| Mode | Tool | Answers |
|------|------|---------|
| **1. Attribution** | `scripts/attribution_analyzer.py` | Which channels deserve credit for conversions? |
| **2. Funnel** | `scripts/funnel_analyzer.py` | Where do prospects drop off on the path to conversion? |
| **3. ROI & Benchmarking** | `scripts/campaign_roi_calculator.py` | Is each campaign profitable vs. industry norms? |

Two additional analytical frameworks come from the reference guides:

- **Bottleneck Diagnosis Framework** (`references/funnel-optimization-framework.md`) — a 4-step
  Quantify → Segment → Root-cause → Prioritize (ICE-scored) procedure applied to whatever the
  funnel analyzer flags.
- **Multi-model Triangulation** (`references/attribution-models-guide.md`) — run ≥3 models and
  trust channels that rank highly across several of them.

---

## Step-by-Step Procedure

### Step 0 — Validate input

All scripts accept a JSON file as a positional argument. Validate syntax first:

```bash
python3 -m json.tool your_file.json
```

Common schema errors (each produces a descriptive error, not a silent wrong answer):

- Missing required keys (`journeys`, `funnel.stages`, `campaigns`) → `KeyError`
- Funnel `stages` and `counts` of different lengths → `ValueError`
- Non-numeric monetary values in ROI data → `TypeError`

A single file can carry all three input shapes at once — see `assets/sample_campaign_data.json`,
which contains `journeys`, `funnel`, `segments`, and `campaigns` keys.

### Step 1 — Attribution: who gets credit?

Input shape:

```json
{
  "journeys": [
    {
      "journey_id": "j1",
      "touchpoints": [
        {"channel": "organic_search", "timestamp": "2025-10-01T10:00:00", "interaction": "click"},
        {"channel": "email",          "timestamp": "2025-10-05T14:30:00", "interaction": "open"},
        {"channel": "paid_search",    "timestamp": "2025-10-08T09:15:00", "interaction": "click"}
      ],
      "converted": true,
      "revenue": 500.00
    }
  ]
}
```

```bash
# Run all 5 models (default) and print a cross-model comparison table
python3 scripts/attribution_analyzer.py campaign_data.json

# One model only
python3 scripts/attribution_analyzer.py campaign_data.json --model time-decay

# Custom time-decay half-life (default 7 days)
python3 scripts/attribution_analyzer.py campaign_data.json --model time-decay --half-life 14

# Machine-readable output
python3 scripts/attribution_analyzer.py campaign_data.json --format json
```

The five implemented models:

| Model | Credit rule | Best for |
|-------|-------------|----------|
| First-Touch | 100% to first interaction | Brand awareness, top-of-funnel, new-market entry |
| Last-Touch | 100% to last interaction | Direct response, short cycles, bottom-of-funnel |
| Linear | Equal split across all touchpoints | Balanced multi-channel, long cycles, content marketing |
| Time-Decay | Exponential decay by recency (configurable half-life) | Short-to-medium cycles, e-commerce, promotions |
| Position-Based | 40% first / 20% middle / 40% last | Full-funnel B2B, mature multi-channel programs |

**Half-life selection** (from `references/attribution-models-guide.md`): 1–2 day cycle → 1–2 d;
1–2 weeks → 5–7 d; 1–3 months → 14–21 d; 3–6 months → 30–45 d; 6–12 months → 60–90 d.

### Step 2 — Funnel: where is the leak?

Input shape (single funnel):

```json
{
  "funnel": {
    "stages": ["Awareness", "Interest", "Consideration", "Intent", "Purchase"],
    "counts": [10000, 5200, 2800, 1400, 420]
  }
}
```

For segment comparison, supply shared `stages` plus a `segments` map:

```json
{
  "stages": ["Visits", "Signups", "Paid"],
  "segments": {
    "organic": {"counts": [10000, 400, 40]},
    "paid":    {"counts": [8000, 600, 30]}
  }
}
```

```bash
python3 scripts/funnel_analyzer.py funnel_data.json
python3 scripts/funnel_analyzer.py funnel_data.json --format json
```

Output per stage: conversion rate from previous stage, drop-off count and percentage, cumulative
conversion, plus both the **absolute** and **relative** bottleneck transitions. Segment mode adds
rankings and a stage-by-stage comparison table.

> **Precedence rule:** if the input JSON contains *both* `funnel` and `segments`, segment mode
> wins. To force single-funnel analysis, remove the `segments` key.

### Step 3 — ROI: is it profitable?

Input shape:

```json
{
  "campaigns": [
    {
      "name": "Spring Email Campaign",
      "channel": "email",
      "spend": 5000.00,
      "revenue": 25000.00,
      "impressions": 50000,
      "clicks": 2500,
      "leads": 300,
      "customers": 45
    }
  ]
}
```

```bash
python3 scripts/campaign_roi_calculator.py campaign_data.json
python3 scripts/campaign_roi_calculator.py campaign_data.json --format json
```

Computed per campaign: ROI %, ROAS, CPA, CPL, CAC, CTR, lead-to-customer CVR, click-to-lead rate,
CPC, CPM, profit. Each of CTR / ROAS / CPA is assessed against channel benchmarks
(`excellent` / `good` / `below_target` / `underperforming`) with warning flags and
recommendations. A portfolio summary totals spend, revenue, profit, blended metrics, and a
per-channel roll-up.

`channel` must be one of the keys the script knows (e.g. `email`, `paid_search`, `paid_social`,
`display`, `organic_search`, `organic_social`, `referral`, `direct`); anything else falls back to
the `default` benchmark band. Use underscores, not spaces.

### Step 4 — Interpret and decide

Apply the interpretation rules from `references/attribution-models-guide.md`:

- **High first-touch, low last-touch** → awareness-strong, conversion-weak. Pair with closers.
- **Low first-touch, high last-touch** → closes but starves itself. Feed it upstream awareness.
- **High linear, low first/last** → critical nurturing role. Cutting it breaks the journey with
  no visible short-term impact — the most dangerous cut to make.

Then apply the Bottleneck Diagnosis Framework (Quantify → Segment by channel/device/geo/cohort →
match symptom to root cause → prioritize fixes by ICE score = (Impact + Confidence + Ease)/3).

### Step 5 — Report

Use the templates in `assets/`:

- `assets/campaign_report_template.md` — full stakeholder report (portfolio overview, channel
  performance, attribution view, funnel analysis, budget reallocation, action items)
- `assets/channel_comparison_template.md` — channel scorecard with A–F grading, deep dives, and
  current-vs-recommended allocation scenarios
- `assets/ab_test_template.md` — A/B test documentation (see decision rule below)

---

## Conflict Resolutions (Decision Rules)

This family has a single source member, so there were no member-vs-member conflicts. Two
**internal tensions** in the original were found and resolved:

### CR-1: "Statistical significance" — promised vs. delivered (high confidence)

- **The conflict.** Best Practice #7 says *"Document A/B tests rigorously — use the provided
  template to ensure statistical validity."* The `ab_test_template.md` has fields for p-value and
  confidence level. Yet the Limitations section states *"No statistical significance testing —
  scripts provide descriptive metrics only,"* and the template's own footer concedes that
  *"Statistical significance calculations require external tools."*
- **Resolution.** Both are conditionally true. The scripts never compute significance; the
  template is a *documentation scaffold* that enforces the discipline (hypothesis, MDE, sample
  size, SRM checks) even when the math is done elsewhere.
- **Decision rule.** Use `ab_test_template.md` to *structure* every experiment, and compute the
  p-value / confidence with an external tool — an online significance calculator, or
  `scipy.stats` (`python3 -c "import scipy"` to check availability). Never leave the p-value
  field blank in a completed report; write "not computed — below MDE" explicitly if the test
  was underpowered. Only 1 in 7 tests produces a significant winner, so an explicit "inconclusive"
  verdict is a valid and expected outcome.

### CR-2: Which funnel view do you get when the file has everything? (high confidence)

- **The conflict.** The documented "Typical Workflow" implies `funnel_analyzer.py` runs a single
  funnel, but the bundled sample file contains `funnel`, `segments`, and `stages` keys, and the
  code prefers `segments`.
- **Resolution / decision rule.** `segments` takes precedence when present. If you want the
  single-funnel view from a combined file, read the JSON, drop the `segments` key, and re-run —
  or pass a dedicated funnel-only file.

---

## Reference Guides

| Guide | Location | Purpose |
|-------|----------|---------|
| Attribution Models Guide | `references/attribution-models-guide.md` | Formulas, pros/cons, selection criteria, half-life table, divergent-result interpretation, data requirements |
| Campaign Metrics Benchmarks | `references/campaign-metrics-benchmarks.md` | CTR / CPC / CPM / CPA / CPL / ROAS / CVR by channel and vertical, plus seasonal adjustment factors |
| Funnel Optimization Framework | `references/funnel-optimization-framework.md` | Stage-by-stage tactics with impact/effort, symptom→root-cause table, ICE prioritization, funnel math |

Benchmarks are also embedded in `campaign_roi_calculator.py` (`BENCHMARKS` dict) so flagging works
offline; the reference file is the fuller version and the source of truth for ranges.

---

## Best Practices

1. **Run multiple attribution models** — compare at least 3; no single model tells the full story.
2. **Match the time-decay half-life to your real sales cycle**, not the 7-day default.
3. **Segment your funnels** by channel, cohort, or geography — aggregate rates hide broken segments.
4. **Benchmark against your own history first** — industry benchmarks give context, your history
   gives the most relevant comparison. Never use benchmarks to justify cutting a channel without
   understanding its full-funnel role.
5. **Run ROI analysis on a cadence** — weekly for active campaigns, monthly for strategic review.
6. **Include all costs** — creative, tooling, and labor, not just media spend.
7. **Pair every metric** — optimizing CTR without CPA, or CPA without volume, is a known anti-pattern.
8. **Respect time lag** — B2B funnels take weeks or months; measuring too early yields incomplete data.
9. **Beware over-optimization** — narrowing the funnel (stricter targeting, intent-only leads)
   raises conversion rates while shrinking total volume.

---

## Limitations

- **Descriptive only** — no statistical significance testing (see CR-1).
- **Standard library only** — not optimized for datasets exceeding ~100K journeys.
- **Offline** — analyzes static JSON snapshots; no real-time data connections or API integrations.
- **Single-currency** — no conversion support; all monetary values assumed same currency.
- **Simplified time-decay** — exponential decay by half-life; ignores weekday/weekend and seasonality.
- **No cross-device tracking** — operates on journey data as provided; identity resolution is upstream.
- **Attribution counts converted journeys only** — channels contributing to unconverted journeys
  get zero credit. This is a structural property of rule-based attribution, not a bug.
- **Correlation, not causation** — attribution shows association between touchpoints and conversion.
- **Small-sample unreliability** — under ~100 journeys, model rankings are not dependable.

---

## Output Format

Every analysis run ends with one of these artifacts:

| Requested | Delivered |
|-----------|-----------|
| Attribution analysis | Per-model channel credit tables + cross-model comparison; JSON or text |
| Funnel analysis | Stage rates, drop-offs, absolute & relative bottlenecks; segment rankings if requested |
| ROI calculation | Per-campaign metrics + benchmark assessments + flags + recommendations, and portfolio summary |
| Full campaign review | All three, synthesized into `assets/campaign_report_template.md` |
| Channel comparison | `assets/channel_comparison_template.md` scorecard, A–F graded |
| A/B test record | `assets/ab_test_template.md`, fully populated (incl. explicit significance status) |

Communication style: **bottom line first** — recommendation before rationale. Every action item
has an owner and a deadline. Tables for prioritization, bullets for options, prose for rationale.
Match depth to the request: a quick question gets a quick answer, not a strategy document.

---

## Confidence & Unverified Claims

**High confidence** (verified by execution, 2026-09-17):

- All three scripts run under Python 3 stdlib only, produce the documented schemas, and reproduce
  `assets/expected_output.json` exactly (attribution summary: 8 journeys, 6 converted, 75%,
  $3,700; ROI portfolio: 5 campaigns, $34,000 spend, $99,000 revenue).
- Attribution math (including the 40/20/40 special cases for 1- and 2-touchpoint journeys),
  funnel bottleneck detection, and benchmark flagging logic are internally correct.
- The `weight` field bug documented elsewhere in this consolidation was *not* present in these
  scripts; they have no unused parameters.

**Medium confidence**:

- Benchmark ranges in `references/campaign-metrics-benchmarks.md` and the embedded `BENCHMARKS`
  dict are plausible and internally consistent, and include sensible caveats (seasonality
  adjustments, "your own history is the best benchmark"). They are nonetheless *industry-average
  heuristics*, not figures this skill can source or re-verify. Treat as orientation, not targets.
- "Healthy conversion rate" bands per funnel stage (2–8%, 10–30%, 15–40%, 20–50%) are stated as
  universal ranges; real variation by industry and funnel definition is much wider than implied.

**Low confidence / unverified**:

- The claim "Position 1 averages 28–31% CTR" for organic search, the Typeform/G2-style case
  figures, and per-vertical CPA/CPL ranges are presented without primary sources. Use them as
  starting hypotheses and replace with the user's own historical data at the first opportunity.
- Seasonal adjustment factors (Q4 CPM +20–40%, etc.) are directional; they are not tied to a
  named dataset or year and should be recalibrated against the user's own year-over-year data.

---

## Related Skills

- **analytics-tracking** — USE to instrument tracking before analysis; NOT for analyzing the data.
- **ab-test-setup** — USE to design experiments on what this skill reveals; this skill only
  *documents* tests via the template.
- **paid-ads** — USE to act on budget-reallocation recommendations.
- **marketing-ops** — USE to route insights to the right execution skill.
