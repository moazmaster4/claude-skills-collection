---
name: product-analytics
description: Use when defining product KPIs or choosing a metric framework (AARRR, North Star, HEART), staging KPIs by product maturity (pre-PMF, growth, mature), designing metric dashboards or dashboard layers, running cohort or retention analysis, computing funnel conversion, or interpreting feature adoption trends and retention curves.
version: 2.0.0
metadata:
  family: product-analytics
  consolidated_from:
    - product-analytics
  domain: product
  outputs:
    - scripts/metrics_calculator.py
    - references/metrics-frameworks.md
    - references/dashboard-templates.md
---

# Product Analytics

Define, track, and interpret product metrics across discovery, growth, and mature product stages —
and compute them from raw event CSVs when the data is available.

## When To Use

- Choosing a metric framework (AARRR, North Star, HEART) for a product or a specific initiative.
- Defining stage-appropriate KPIs (pre-PMF, growth, mature).
- Designing dashboards or dashboard layers, or fixing an existing dashboard.
- Running cohort analysis or retention-curve interpretation.
- Computing funnel conversion from per-user stage data.
- Interpreting feature adoption and connecting metric movement to product changes.

Do NOT use for: A/B test design and significance (use `experiment-designer`), feature prioritization
scoring (use `product-manager-toolkit`), or revenue/finance metrics like ARR, MRR, LTV, CAC payback
(use `saas-metrics-coach` — product metrics feed those, but are not them).

## Modes / Frameworks

Three complementary frameworks, credited to the source member `product-analytics`. They solve
different jobs and are NOT mutually exclusive — see the selection rule below.

### AARRR (Pirate Metrics) — funnel visibility mode

Breaks the user journey into five stages: Acquisition, Activation, Retention, Revenue, Referral.
Use when the job is finding *where in the funnel* users are lost.

### North Star — strategic alignment mode

A single metric capturing long-term customer value delivered, plus the input levers that move it
(acquisition quality, activation quality, engagement depth, retention durability). Use when the job
is aligning the whole company on one definition of progress.

North Star criteria: reflects real user value, sensitive to product improvements, predictive of
sustainable growth, understandable across functions.

### HEART — UX quality mode

Happiness, Engagement, Adoption, Retention, Task Success — paired with Goals → Signals → Metrics.
Use when the job is measuring the quality of a specific experience (onboarding, a workflow, a redesign).

### Framework selection rule

| Situation | Recommended framework |
|---|---|
| Early growth, funnel bottlenecks, unknown conversion | AARRR |
| Company-wide strategic alignment, mixed-maturity org | North Star (with AARRR as the operational layer beneath it) |
| UX / product quality optimization for a specific flow | HEART |

Explicit decision rule: **AARRR answers "where", North Star answers "what matters most", HEART
answers "how good is the experience".** A mature setup uses North Star on top, AARRR as the
operational metric tree, and HEART scoped to experience-level work. See
`references/metrics-frameworks.md` for the full worked B2B SaaS example.

## Step-By-Step Procedure

1. **Select the framework** using the selection rule above. State the job ("find where we lose
   users" vs "align the org" vs "measure this flow's quality") before naming a framework.
2. **Define stage-appropriate KPIs.**
   - Pre-PMF: activation rate, week-1 retention, time-to-first-value, problem-solution fit
     interview score (qualitative is legitimate here).
   - Growth: funnel conversion by stage, monthly retained users, feature adoption among new
     cohorts, expansion / upsell proxies.
   - Mature: net revenue retention–aligned product metrics, power-user share and depth of use,
     churn risk indicators by segment, reliability and support-deflection metrics.
3. **Design dashboard layers** — keep the three layers separate, one decision horizon each:
   - Executive: 5–7 directional metrics (North Star trend, activation, W8 retention, paid conversion).
   - Product health: acquisition funnel by channel/segment, activation funnel with drop-offs,
     cohort retention matrix, feature adoption distribution, reliability tied to outcomes.
   - Feature: per-feature only — exposure/eligibility, first-use adoption, repeat usage,
     time-to-adoption, impact on primary outcomes.
4. **Run the analysis** using `scripts/metrics_calculator.py` (see Tooling).
5. **Interpret** using the retention-curve reading rules below; connect movement to the release
   timeline and annotate releases on charts.
6. **Act**: propose exactly one clear product action per major metric risk or opportunity.

## Cohort Analysis Method

1. Define the cohort anchor event (signup, activation, first purchase).
2. Define the retained behavior (active day, key action, repeat session) — be explicit, since this
   choice changes every number.
3. Build the retention matrix by cohort period and age.
4. Compare **curve shape across cohorts**, never single-point snapshots.
5. Flag early drop points and investigate journey friction at that step.

## Retention Curve Interpretation

- Sharp early drop, low plateau → onboarding mismatch or weak initial value.
- Moderate drop, stable plateau → healthy core audience with predictable churn.
- Flattening at a low level → occasional-use product; revisit the value metric.
- Improving newer cohorts → onboarding or positioning changes are working.

## Dashboard Design Rules

- Show trends, not isolated point estimates.
- One owner per KPI; each KPI paired with target, threshold, and decision rule.
- Keep each dashboard to one decision horizon (weekly ops vs quarterly strategy).
- Annotate major product releases on charts; add threshold bands for risk detection.
- Show metric definitions next to charts; include a short "what changed" narrative block.
- Use cohort and segment filters by default; compare like periods (weekly vs weekly).

## Tooling — `scripts/metrics_calculator.py`

CLI for retention, cohort matrices, and funnel conversion from CSV. Text and JSON output.

```bash
# Per-cohort retention matrix (DEFAULT for retention work)
python3 scripts/metrics_calculator.py cohort events.csv --cohort-grain week --max-period 84 --format json

# Blended retention curve — single-cohort input only (see decision rule below)
python3 scripts/metrics_calculator.py retention events.csv --max-period 30

# Funnel conversion
python3 scripts/metrics_calculator.py funnel funnel.csv --stages visit,signup,activate,pay
```

**CSV format — retention/cohort:** `user_id,cohort_date,activity_date`
(one row per user-active-day; `cohort_date` is the anchor date).

**CSV format — funnel:** `user_id,stage` (one row per user-stage reached).

Column names are overridable with `--user-column`, `--cohort-column`, `--activity-column`,
`--stage-column`.

### Verified tooling caveats and decision rules

These were confirmed by running the script; they are the main correctness traps:

1. **`retention` produces a BLENDED curve across all cohorts in the file.** It pools every user
   into one base regardless of cohort date. This collides with the anti-pattern "averaging across
   segments hides differences".
   **Decision rule:** use `cohort` (per-cohort matrix) as the default for retention analysis. Use
   `retention` only when the input file is already a single cohort (one `cohort_date` value) or
   when you deliberately want a blended population curve and say so.
2. **`cohort --cohort-grain month` still reports `age_days`.** Monthly cohorts are indexed by
   calendar month but aged in days, so a 30-row month-grain matrix is a day-resolution matrix
   over a month bucket.
   **Decision rule:** for monthly grain, read `age_days` in multiples of ~30 (or use
   `--max-period 30` to approximate month-1, filtering to the ages you care about); for clean
   period alignment use `--cohort-grain week` with `--max-period` as a multiple of 7 (e.g. 84 =
   12 weeks).
3. **`funnel` counts distinct users per stage with no order enforcement.** Stages are treated as
   sets, not sequences, so a user who reached a later stage without the earlier ones inflates it:
   `conversion_from_previous` can exceed 1.0 (observed: `pay` = 2.0000 when a user had only `pay`).
   **Decision rule:** treat any `conversion_from_previous > 1.0` as a data-quality signal — either
   the stage event is not nested under earlier stages, or the data is missing earlier-stage rows.
   Clean the data or redefine stages before reporting the funnel. Do not report the numbers as-is.

## Anti-Patterns

| Anti-pattern | Fix |
|---|---|
| **Vanity metrics** — pageviews or total signups without activation context | Always pair acquisition metrics with activation rate and retention |
| **Single-point retention** — reporting "30-day retention is 20%" | Compare retention curves across cohorts, not isolated snapshots |
| **Dashboard overload** — 30+ metrics on one screen | Executive layer: 5–7 metrics. Feature layer: per-feature only |
| **No decision rule** — KPI with no threshold or action plan | Every KPI needs target, threshold, owner, and "if below X, then Y" |
| **Averaging across segments** — blended metrics hiding segment differences | Always segment by cohort, plan tier, channel, or geography |
| **Ignoring seasonality** — this week vs last week unadjusted | Period-over-period plus same-period-last-year context |

## Output Format

When producing analysis for the user, return:

1. **Framework and KPI set** — named framework, the stage, and the KPI list with a one-line
   definition each (definitions belong next to every number).
2. **Numbers** — table form: metric / current / target / delta / owner / action (executive block
   from `references/dashboard-templates.md`), or cohort matrix / funnel stage rows from the script.
3. **Curve reading** — which retention-curve shape applies and what it implies.
4. **One action per major risk or opportunity** — the decision rule that fires ("if below X, then Y").

## Confidence & Unverified Claims

- **High confidence:** the three frameworks, their purposes, and the selection rule; KPI-by-stage
  lists; dashboard layering; cohort method; anti-pattern table — all are standard, internally
  coherent product practice with no factual claims that strain belief. No web verification was
  needed; the only attribution claims ("HEART is a UX-oriented framework from Google") are
  well-established.
- **High confidence (empirically verified, not assumed):** all three tooling caveats above were
  reproduced by running the script against sample data — the blended-retention behavior, the
  month-grain day-aging mismatch, and funnel conversion exceeding 1.0 under non-nested stages.
- **Medium confidence:** the specific KPI *values* suggested in templates (W8 retention as the
  headline medium-term retention metric, "5–7 executive metrics") are conventions, not laws. They
  are sound defaults but should be re-fit to the product's own retention curve shape and decision
  cadence — a product whose plateau forms at week 4 is mis-served by a W8 headline metric.
- **Unverified:** nothing is presented as fact-checked external data. Example North Star metrics
  ("weekly active teams", "successful transactions per active buyer") are illustrative, not
  researched benchmarks; do not cite them as industry standards.

## Cross-References

- `experiment-designer` — A/B test planning once a metric opportunity is identified.
- `product-manager-toolkit` — RICE prioritization of metric-driven features.
- `product-discovery` — assumption mapping when metrics reveal unknowns.
- `saas-metrics-coach` — SaaS revenue metrics (ARR, MRR, churn, LTV).

## References

- `references/metrics-frameworks.md` — full AARRR / North Star / HEART definitions and selection table.
- `references/dashboard-templates.md` — executive, product-health, and feature-adoption dashboard templates.
- `scripts/metrics_calculator.py` — retention, cohort matrix, funnel conversion CLI.
