---
name: financial-analysis-modeling
description: "Build and audit financial models. Use when building a financial model, operating model, three-statement model, P&L projection, budget, rolling forecast, or scenario model; analyzing financial statements or financial ratios (profitability, liquidity, leverage, efficiency, valuation); running a DCF valuation with WACC and terminal value; budget-vs-actual variance analysis; burn rate, runway, cash flow projection, or unit economics modeling. Also use when users mention financial modeling, financial analysis, FP&A, financial statements, income statement, balance sheet, cash flow, ratio analysis, budget variance, materiality, rolling forecast, base/bull/bear scenarios, burn rate, runway, LTV, CAC, gross margin, ARR, NDR, Rule of 40, DCF, WACC, NPV, sensitivity analysis, or spreadsheet model review."
version: 1.0.0
license: MIT
metadata:
  category: finance
  domain: financial-analysis-modeling
  family: financial-analysis-modeling
  consolidated-from:
    - financial-analyst   # member: statement analysis, ratio analysis, DCF, budget variance, rolling forecast
    - cfo-advisor         # member: startup operating model, three-statement model, burn/runway, unit economics
  python-tools: scripts/ratio_calculator.py, scripts/dcf_valuation.py, scripts/budget_variance_analyzer.py, scripts/forecast_builder.py, scripts/burn_rate_calculator.py, scripts/unit_economics_analyzer.py
  references: references/financial-ratios-guide.md, references/valuation-methodology.md, references/forecasting-best-practices.md, references/industry-adaptations.md, references/financial_planning.md, references/cash_management.md
  templates: assets/variance_report_template.md, assets/dcf_analysis_template.md, assets/forecast_report_template.md, assets/sample_financial_data.json, assets/sample_dcf_data.json
  updated: 2026-09-21
---

# Financial Analysis & Modeling

Build, audit, and report financial models. Two lenses live here and they are **not** interchangeable:

- **The analyst lens** (from `financial-analyst`) reads a company *as it is* — historical statements, ratios, valuation, variance against plan.
- **The builder lens** (from `cfo-advisor`) models a company *as it could be* — driver-based operating models, three-statement projections, burn, runway, scenarios.

The source members described themselves as opposites (`cfo-advisor`: *"This is not a financial analyst skill. This is strategic"*). Both were right about their own scope and wrong about the other's. The merged skill keeps both as distinct **Modes** and adds the decision rule that separates them (see DR-1).

**Scope rule (hard limit):** this skill *builds and audits the model*. It does not decide where money goes. For "should I invest in X / what should I pay for X / I have $X where does it go," use `investment-capital-allocation`.

---

## When to use

- "Build me a financial model" / "build an operating model" / "model our P&L" / "three-statement model"
- "Analyze these financial statements" / "run ratio analysis" / "how healthy is this company on paper"
- "What's the DCF / WACC / what is this business worth as a planning exercise"
- "Budget vs actual" / "explain the variance" / "materiality" / "why did we miss budget"
- "Build a forecast" / "rolling forecast" / "13-week cash flow" / "base/bull/bear scenarios"
- "What's our burn rate / runway" / "model the hiring plan" / "unit economics by cohort or channel"
- Any mention of: financial model, FP&A, income statement, balance sheet, cash flow statement, ratio, margin, EBITDA, DCF, WACC, terminal value, sensitivity, variance, materiality, rolling forecast, burn multiple, runway, LTV, CAC, NDR, ARR, Rule of 40

## When NOT to use

| Situation | Use instead |
|---|---|
| "Should I buy this equipment/software/business?" — a single go/no-go capital decision | `investment-capital-allocation` (Mode A/B/C) |
| "I have $X — where should it go?" — ranked capital plan | `investment-capital-allocation` (Mode B) |
| Pricing a company **as an acquisition target**, or "what should I pay?" | `investment-capital-allocation` (Mode D) — this skill builds the model, that one makes the call |
| Raising capital, dilution, term sheets, cap table, round structure | `cfo-advisor` / fundraising skill (owns the *supply* of capital) |
| M&A diligence, deal structure, earnouts, integration | `ma-strategy` |
| SaaS unit economics as a standalone *health read* (CAC, LTV, churn, NRR, Quick Ratio benchmarks) | `saas-metrics` |
| Building the board deck / board pack artifact itself | `board-deck-creation` (this skill supplies the numbers; that one owns the narrative and slides) |
| Personal stock, securities, crypto, or retail investment picks | none — out of scope; say so plainly |

**Shared-script note:** `dcf_valuation.py`, `ratio_calculator.py`, and `forecast_builder.py` are also bundled in `investment-capital-allocation`. That is intentional, not a mistake — the same engine serves both questions. The boundary is the *question*, not the tool: "what does the model say" is here; "should I commit capital" is there.

---

## Modes

Six named approaches. Each credited to the member it came from. Pick by the question being asked.

### Mode A — Statement Analysis & Ratio Audit *(from financial-analyst)*

Read a company as it stands today. Input: income statement, balance sheet, cash flow. Output: ratios across five categories with built-in benchmarking and interpretation.

- **Profitability:** ROE, ROA, Gross Margin, Operating Margin, Net Margin
- **Liquidity:** Current Ratio, Quick Ratio, Cash Ratio
- **Leverage:** Debt-to-Equity, Interest Coverage, DSCR
- **Efficiency:** Asset Turnover, Inventory Turnover, Receivables Turnover, DSO
- **Valuation:** P/E, P/B, P/S, EV/EBITDA, PEG

Use for: "analyze these statements," credit reviews, model *audit* (does the model's implied balance sheet look like a real company?), sector benchmarking via `references/industry-adaptations.md`.

Runs `scripts/ratio_calculator.py`.

```bash
python3 scripts/ratio_calculator.py assets/sample_financial_data.json
python3 scripts/ratio_calculator.py assets/sample_financial_data.json --format json
python3 scripts/ratio_calculator.py assets/sample_financial_data.json --category profitability
```

### Mode B — Operating Model Build *(from cfo-advisor)*

Build a company forward from drivers. This is the mode that answers "build me a financial model" for a real operating company or startup.

- **Bottoms-up, never top-down for operating purposes.** TAM→SOM→revenue is marketing copy; you cannot manage a company against it. Build revenue from quota-carrying reps × ramp curve × attainment × deal size, or the sector equivalent.
- **Headcount first.** Headcount is 60–80% of costs; model every role with start date, salary band, loaded cost multiplier (1.25–1.45), and productivity ramp.
- **Monthly, not annual**, for the first 3 years. Annual models hide the month you run out of cash.
- **All three statements.** P&L tells you if you're profitable; cash flow tells you if you're alive; balance sheet tells you if you're solvent. A model with only a P&L cannot answer the survival question.
- Assumptions on one visible, challengeable tab; version every revision; reconcile cash flow to P&L monthly; always ship a sensitivity table.

Full worked examples (revenue engine, ARR bridge, headcount model, COGS model, opex benchmarks, and a complete sample three-statement model): `references/financial_planning.md`.

Runs `scripts/burn_rate_calculator.py` for the cash/runway dimension of the same model.

```bash
python3 scripts/burn_rate_calculator.py                  # base/bull/bear/distress runway with hiring plan
python3 scripts/burn_rate_calculator.py --scenario bear --csv
```

### Mode C — DCF Valuation *(from financial-analyst)*

Value an existing, cash-generating business: WACC via CAPM, FCF projection (5-year default), terminal value by both perpetuity-growth and exit-multiple, EV→equity bridge, two-way sensitivity (discount rate × growth). Cross-check DCF output against sanity bounds — implied multiples vs comparables, and the terminal value's share of EV (if terminal value is >>75% of EV, the answer is the terminal assumption, not the forecast).

Runs `scripts/dcf_valuation.py`. Note the input schema: the DCF tool reads a **top-level** `historical` + `assumptions` block — use `assets/sample_dcf_data.json`, not the combined `sample_financial_data.json` (which nests the same data under `dcf_valuation`).

```bash
python3 scripts/dcf_valuation.py assets/sample_dcf_data.json
python3 scripts/dcf_valuation.py assets/sample_dcf_data.json --format json --projection-years 7
```

Report against `assets/dcf_analysis_template.md`.

**Boundary:** this mode *builds the valuation*. When the question is "what should I pay / should I invest," hand the output to `investment-capital-allocation`.

### Mode D — Budget Variance & BvA *(from financial-analyst, explanation tiers from cfo-advisor)*

Actual vs budget vs prior year, with materiality filtering and favorable/unfavorable classification (revenue: over budget = favorable; expenses: under budget = favorable).

Runs `scripts/budget_variance_analyzer.py`:

```bash
python3 scripts/budget_variance_analyzer.py assets/sample_financial_data.json
python3 scripts/budget_variance_analyzer.py data.json --threshold-pct 5 --threshold-amt 25000 --format json
```

Then apply the **explanation-depth tiers** (from `cfo-advisor`'s BvA framework) to whatever the analyzer surfaces:

| Variance | Required response |
|---|---|
| < ±5% | Appendix note, no main-pack explanation |
| 5–10% | One-line explanation |
| > 10% | Full paragraph: what happened, why, what changes |
| > 20% | Board-level conversation — a model assumption was wrong or an unexpected event occurred |

BvA is not about being right. "We missed budget by 15%" is a failure; "we missed by 15% because enterprise deals took 30 more days to close than modeled, and here's what we're doing" is the job. Report against `assets/variance_report_template.md`.

### Mode E — Rolling Forecast & Scenarios *(forecast engine from financial-analyst; scenario discipline from cfo-advisor)*

Driver-based revenue forecast, 13-week rolling cash projection, base/bull/bear scenarios, trend analysis.

Runs `scripts/forecast_builder.py`:

```bash
python3 scripts/forecast_builder.py assets/sample_financial_data.json
python3 scripts/forecast_builder.py data.json --scenarios base,bull,bear --format json
```

Method rule (DR-4): the **driver-based bottom-up forecast is primary**; the script's linear-regression trend is a *cross-check and fallback*, never the headline number. Drivers are challengeable; a regression on 8 quarters is not.

**Budget vs forecast:** budget = fixed expectation set at year start, updated quarterly. Forecast = rolling best current estimate, updated monthly. If forecast diverges from budget by >15%, the budget is wrong — reforecast and tell the board. Always keep a 12-month forward model; each month, actuals replace the first month.

Report against `assets/forecast_report_template.md`.

### Mode F — Cash, Runway & Unit Economics *(from cfo-advisor)*

The survival dimension of the operating model.

- **Burn:** gross vs net; burn multiple = net burn ÷ net new ARR (<1.5x healthy, >2x a problem)
- **Runway:** cash ÷ net burn, modeled monthly against the hiring plan
- **Unit economics per cohort and per channel, never blended** — blended hides deterioration. LTV = (ARPA × gross margin) ÷ monthly churn; CAC payback = CAC ÷ (ARPA × gross margin)
- **Decision triggers predefined:** at what runway do you start cutting? Decide before the crisis, not during it.

Runs `scripts/unit_economics_analyzer.py`:

```bash
python3 scripts/unit_economics_analyzer.py --csv   # per-cohort LTV, per-channel CAC, payback, ratings
```

Runway extension tactics (5 tiers, fast-cash first) and the cut-vs-invest framework: `references/cash_management.md`.

**Boundary:** this mode computes unit economics *as model drivers*. For a standalone "is my SaaS business healthy" read with stage/segment benchmarks, use `saas-metrics`.

---

## Conflict resolutions (decision rules)

These are the points where the two members gave different or apparently contradictory advice. Each resolution is the rule to follow.

**DR-1 — Analyst lens vs builder lens. (High confidence.)** `cfo-advisor` declares itself "not a financial analyst skill"; `financial-analyst` covers overlapping ground (forecasting, SaaS metrics, valuation). *Resolution:* both are conditionally correct. **Use Mode A/C/D when** you have historical statements and the question is "what is / what was / what's it worth." **Use Mode B/E/F when** the question is "what could be / what should we plan / do we survive." If the user gives you last year's statements and asks for a model, run A first to ground it, then B.

**DR-2 — Materiality filter vs explanation depth. (High confidence.)** `financial-analyst`'s analyzer defaults to a **10% or $50K** materiality filter; `cfo-advisor`'s BvA tiers demand a one-line explanation at **5–10%**. Taken naively these conflict — the default filter would suppress items the tiers say must be explained. *Resolution:* the two numbers do different jobs. The analyzer threshold controls what is *listed*; the tiers control how deeply each listed item is *explained*. **Rule: for management reporting run the analyzer at `--threshold-pct 5` so 5–10% items reach the report; keep 10%/$50K as the board-pack default.** Never suppress a 5–10% variance below the explanation tier it belongs to.

**DR-3 — Accuracy targets vs accuracy ratings. (Medium confidence.)** `financial-analyst` sets targets of **±5% revenue / ±3% expenses** but its own MAPE table rates **5–10% as "Good."** A target that labels "Good" performance a miss is internally tense. *Resolution:* the ±5%/±3% figures are **aspirational targets**; the MAPE table is the **rating scale for accuracy actually achieved.** Report both: target, achieved MAPE, and the rating. Do not present a 6% revenue MAPE as a failure — it is "Good" against the rating scale and a near-miss against the target. `cfo-advisor`'s ">20% variance → investigate immediately" is the hard floor both agree on.

**DR-4 — Driver-based vs trend-based forecasting. (High confidence.)** `cfo-advisor` forbids top-down modeling for operating purposes; `forecast_builder.py` includes linear-regression trend analysis. *Resolution:* not a contradiction — a regression is not a TAM/SOM model. **Driver-based bottom-up is the primary forecast and the headline number. Trend analysis is (a) a cross-check on the driver-based output and (b) the fallback when drivers are unknown or unmeasurable.** Say which one you used.

**DR-5 — Quick ratio definitions. (High confidence.)** `financial-analyst` defines Quick Ratio as **(Current Assets − Inventory) ÷ Current Liabilities**; `cfo-advisor`'s cash reference defines it as **(Cash + AR) ÷ Current Liabilities**. These are genuinely different formulas and both are published as "quick ratio." *Resolution:* the `financial-analyst` formula is the standard acid test and matches what `ratio_calculator.py` actually computes — **use it for ratio analysis.** The `cfo-advisor` variant is a stricter survival-style liquidity test appropriate for a startup with little inventory and no marketable securities — **use it in cash/runway Mode F, and label it "narrow quick ratio"** so the two numbers are never silently compared.

**DR-6 — DSO period basis. (High confidence.)** `financial-analyst`: DSO = 365 ÷ Receivables Turnover. `cfo-advisor`: DSO = (AR ÷ revenue) × 30. *Resolution:* mathematically the same measure on different period bases — they diverge only if the revenue basis is inconsistent. **Always state the basis (365-day annual or 30-day monthly) and never mix the two in one report.**

**DR-7 — SaaS gross margin threshold. (Medium confidence.)** `financial-analyst` states **>70%** as the SaaS target; `cfo-advisor` grades **>65% acceptable, >75% good, >80% exceptional.** *Resolution:* keep the graded scale — it is finer-grained, stage-aware, and consistent with the 70–85% band in `references/financial-ratios-guide.md`. **Read >70% as the "healthy" line within the graded scale, not as a competing single threshold.**

**DR-8 — Rule of 40 applicability. (High confidence.)** `financial-analyst` lists Rule of 40 as a SaaS key metric with no caveat; `cfo-advisor` states it **does not apply below $5M ARR** (growth is the only metric that matters there), matters at $5–20M, and is enforced at $20M+. *Resolution:* `cfo-advisor`'s stage caveat is the more precise statement and is retained. **Do not report Rule of 40 as a failing metric for a sub-$5M-ARR company — it is inapplicable, not failed.**

**DR-9 — Terminal growth bounds. (High confidence.)** `references/valuation-methodology.md` bounds terminal growth at **2.0–3.0%, not exceeding long-term GDP growth**; the DCF sample uses 2.5%, inside the band. No conflict — the bound is the rule. Flag any model breaching it.

---

## Step-by-step procedure

1. **Scope.** What is being built or audited — a company's historical position, a forward operating model, a valuation, a variance report, a forecast? Note the entity, the periods, and the audience (management / board / investor). Pick the Mode from DR-1.
2. **Collect and validate inputs before any computation.** Check for missing fields, nulls, and implausible values. Get the three statements if the task touches ratios, valuation, or a three-statement build. If inputs are missing, say precisely what is missing and what you assumed — do not fill gaps silently.
3. **Declare assumptions in one place.** Growth rates, margins, loaded-cost multipliers, ramp curves, discount rate, terminal growth. Every assumption visible and challengeable. Never hardcode a number inside a formula.
4. **Build / compute.** Run the Mode's script(s). All scripts are **Python standard library only** (`math`, `statistics`, `json`, `argparse`, `datetime`) — no numpy, pandas, or scipy, and no network calls.
5. **Cross-check.** DCF outputs against sanity bounds (implied multiples vs comparables, terminal-value share of EV). Forecast against trend regression. Ratios against sector benchmarks in `references/industry-adaptations.md`. Model balance sheet against a real company's shape.
6. **Stress the downside first.** Run bear/distress before bull. `cfo-advisor`: *"Be conservative in projections — model the downside first, then the upside. Never round in your favor."*
7. **Explain.** Apply the DR-2 tiers to every variance. "We missed by 15%" without a cause is a failure; the cause plus the response is the deliverable.
8. **Report in the template.** `variance_report_template.md`, `dcf_analysis_template.md`, or `forecast_report_template.md`. Executive summary first; every number traceable to an assumption; every assumption tagged.
9. **Set the recurrence.** Rolling forecast updated monthly with actuals replacing the first month; budget held fixed and reforecast if divergence >15%. Track achieved MAPE against the DR-3 targets.
10. **Tag every finding.** 🟢 verified (computed and cross-checked), 🟡 medium (computed, cross-check inconclusive), 🔴 assumed (input was missing or estimated).

---

## Output format

Follow the templates in `assets/`. Every deliverable carries:

- **Bottom line first** — the number or verdict, with confidence
- **What** — the outputs, tables, and sensitivity grids
- **Why** — the drivers and assumptions that produced them
- **How to act** — the decision the model supports, and the trigger conditions
- **Your decision** — what the user should decide next, stated as a decision
- **Provenance** — 🟢 verified / 🟡 medium / 🔴 assumed on every material claim, and the mode used

Never present a single-scenario forecast. Always ship the sensitivity table or the base/bull/bear spread.

---

## Sibling boundaries

- **investment-capital-allocation** — owns the *deployment* of capital: single capex go/no-go, ranked capital plans, build-vs-buy, and pricing a company **as an investment target**. This skill builds and audits models; it does not make the capital call. Three scripts are shared between the two skills by design (see the note under "When NOT to use").
- **saas-metrics** — owns SaaS unit economics as a standalone *health read* with stage/segment benchmarks and actions. This skill computes the same metrics only as drivers inside a larger financial model.
- **ma-strategy** — owns M&A: diligence checklists, deal structure, earnouts, integration. Mode C can supply the valuation input to a deal; it does not own the diligence or the terms.
- **board-deck-creation** — owns the board pack as an artifact: slide structure, narrative, cadence. This skill produces the financial sections and the numbers that go into it.
- **cfo-advisor / fundraising** — owns the *supply* of capital: burn, runway, dilution, term sheets, cap tables. Burn and runway *modeling* live here (Mode F); raising on the back of them lives there.

---

## Confidence & unverified claims

**High confidence.** The mode structure, DR-1, DR-4, DR-5, DR-6, DR-8, and DR-9 are direct restatements of what the members state or what the arithmetic forces; the formula conflicts (DR-5, DR-6) resolve to standard finance practice. All six bundled scripts were executed successfully against the bundled sample data (the DCF tool requires `assets/sample_dcf_data.json`, not the combined sample — see Mode C).

**Medium confidence.** DR-3 (targets vs ratings) and DR-7 (gross margin threshold) are reconciliations of genuinely different framings rather than one member being wrong; the resolution is the most defensible reading, not a quoted rule. DR-2's split of filter-vs-explanation is a reasonable separation of two numbers that were never reconciled in the sources.

**Low confidence / unverified — do not present as fact:**
- **Forecast accuracy targets (±5% revenue / ±3% expenses) are operational aspirations, not evidence-based accuracy levels.** No source validated them against real forecasting performance.
- **All benchmarks are rules of thumb, not researched data:** gross margin bands (65/75/80; 70–85% by sector), NDR >110% / world-class 130%+, LTV:CAC >3x, CAC payback <18mo, burn multiple <1.5x, ARR multiples (3–25x by growth band), EV/EBITDA and P/E ranges by sector, CSM ratios, and opex-as-percent-of-revenue bands. State them as starting positions to calibrate against the user's actual business, not as truth.
- **The `cfo-advisor` efficiency targets** (Rule of 40 >40, NDR >110%, gross margin >65%, runway >12mo, AR>60 days <5% of AR) are stage-dependent and were not validated for any specific sector or geography.
- **The 13-week cash projection and 18-month runway alarm triggers** are heuristics from the source skill, not tested thresholds.
- **Nothing here is audited for regulatory or accounting compliance.** Deferred revenue recognition (ASC 606), revenue recognition policies, CECL/IFRS 9 provisioning, and Basel capital treatment are *flagged* in `references/industry-adaptations.md` as considerations only. Models built for statutory reporting, audit, or regulated industries (banks, insurers, utilities, healthcare) require qualified accountants — say so plainly rather than implying this skill substitutes for them.
- **DCF valuations are model outputs, not prices.** A DCF is only as good as its terminal assumptions; it is one input among comparables and precedent transactions, and it is the wrong primary method for pre-profit startups (use multiples there).
