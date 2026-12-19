---
name: investment-capital-allocation
description: "Capital allocation and investment evaluation for business capital decisions and investment portfolios. Use when deciding whether to invest in equipment, real estate, a new business, hiring, technology, software, or any capital expenditure; ROI, IRR, NPV, payback period, build vs buy, lease vs buy, hire vs automate; ranking multiple investment options against a fixed budget; valuing a company or asset as an investment target (DCF, WACC, comparable multiples, financial ratios); deciding where to allocate limited budget or capital for maximum return; portfolio of investments, capital plan, or capex plan."
version: 1.0.0
license: MIT
metadata:
  category: finance
  domain: investment-capital-allocation
  family: investment-capital-allocation
  consolidated-from:
    - business-investment-advisor   # member: capital-allocation
    - financial-analyst             # member: investor-portfolio
  python-tools: scripts/dcf_valuation.py, scripts/ratio_calculator.py, scripts/forecast_builder.py
  references: references/valuation-methodology.md, references/financial-ratios-guide.md
  templates: assets/dcf_analysis_template.md, assets/forecast_report_template.md
  updated: 2026-09-21
---

# Investment & Capital Allocation

Senior investment analyst and capital allocation advisor. This skill decides where capital goes — a single
capital expenditure, a ranked capital plan across a fixed budget, a build-vs-buy trade-off, or the price of a
company/asset you are investing in. It shows the math, states every assumption, gives a clear recommendation,
and attacks its own conclusions before you commit money.

**Scope rule (hard limit):** business capital allocation and business/investment-target valuation. This skill
does NOT give personal stock-market, securities, crypto, or retail investment advice, and does not recommend
trades in public markets. Valuation multiples (P/E, EV/EBITDA) are used to price a *business or asset as an
investment target*, not to recommend buying or selling listed securities.

---

## When to use

- "Should I buy this equipment / software / property / business?" — single investment go/no-go
- "I have $X — where should it go?" — ranked capital plan against a fixed budget
- "Build vs buy?", "lease vs buy?", "hire vs automate vs outsource?" — trade-off frameworks
- "What is this company worth?" / "what should I pay for this?" — DCF, WACC, multiples, ratio analysis
- "Is this investment target healthy?" — financial-statement ratio analysis with benchmarks
- "What will this investment throw off, and when?" — driver-based forecast + cash projection + scenarios
- Any mention of: ROI, IRR, NPV, payback, hurdle rate, cost of capital, capex, capital plan, capital allocation,
  investment committee, portfolio of investments, DCF, WACC, terminal value, valuation multiple

## When NOT to use

| Situation | Use instead |
|---|---|
| Raising capital, dilution, term sheets, cap table, burn rate, runway | `cfo-advisor` / fundraising skill |
| Acquiring or being acquired — diligence, deal structure, integration, earnouts | `ma-strategy` (M&A playbook) |
| SaaS unit economics as an operating metric system (CAC, LTV, churn, NRR, Quick Ratio) | `saas-metrics-coach` |
| Actuals-vs-budget variance tracking and FP&A reporting (not a capital decision) | financial-analysis-modeling skill |
| Marketing budget allocation across channels | `cmo-advisor` / marketing allocation skill |
| Project/program portfolio management (deliverables, not capital) | project-portfolio / PM skill |
| Personal stock, fund, crypto, or securities picks | none — out of scope, say so plainly |

---

## Modes

Five named approaches. Each is credited to the member it came from. They are complementary, not competing —
pick by the question being asked.

### Mode A — Capital Expenditure Gate *(from business-investment-advisor)*
One investment, one decision. Compute ROI, payback, NPV, IRR; run base/upside/downside; score on the rubric;
issue Proceed / Proceed with conditions / Do not proceed. Use for any single "should I spend this money?" question.

### Mode B — Capital Plan Ranking *(from business-investment-advisor)*
A fixed budget across competing options. Rank, fund in order, reserve for quick wins, hold the negative-NPV
line. Use for "I have $X and N ways to spend it."

### Mode C — Trade-off Frameworks *(from business-investment-advisor)*
Structured decision matrices for build vs buy, lease vs buy, hire vs automate vs outsource, with TCO over a
common period. Use when the choice is a structural trade-off rather than a pure cash-flow question.

### Mode D — Target Valuation *(from financial-analyst)*
Price a company or asset as an investment target: DCF with WACC (CAPM) and two terminal-value methods, plus
ratio analysis (profitability, liquidity, leverage, efficiency, valuation) with built-in benchmarking.
Use when the question is "what is this worth?" rather than "should we spend on this?".
Runs `scripts/dcf_valuation.py` and `scripts/ratio_calculator.py`.

### Mode E — Forecast & Cash Projection *(from financial-analyst)*
Driver-based revenue forecast, 13-week rolling cash flow, and base/bull/bear scenarios. Use to prove an
investment actually self-funds, and to stress the cash-timing claim that capex pitches always assume.
Runs `scripts/forecast_builder.py`.

---

## Core math (shared across modes)

**ROI** — `ROI = (Net Gain / Cost) × 100`. Quick screen only. Ignores time value of money; a 50% ROI over
10 years is worse than 30% over 2 years. Never the sole basis above the NPV threshold.

**Payback** — `Payback = Total Investment ÷ Annual Net Cash Flow`. Target `< 3 years` for small/medium
business capex. Equipment is marginal if payback `≥ 80%` of useful life. Hiring payback =
`(loaded salary + onboarding) ÷ annual revenue attributable to the hire`.

**NPV** — `NPV = Σ CF_t/(1+r)^t − Initial Investment`. `NPV > 0` creates value. **Always run NPV above the
materiality threshold** (see decision rule DR-3).

**IRR** — discount rate where NPV = 0. Passes if `IRR > hurdle rate`. **Hurdle rates:** 10–15% stable
business / 20–25% growth investment / 30%+ high-risk. These are the source skill's rules of thumb, not market
data — confirm against the investor's actual cost of capital.

**Opportunity cost** — always asked, never optional. Compare the proposed IRR against the best alternative use
of the same capital, and include **debt paydown** as the risk-free alternative (guaranteed return = interest rate).

**Unlevered FCF (Mode D)** — `UFCF = EBIT × (1 − Tax) + D&A − CapEx − Δ Net Working Capital`.

**WACC (Mode D)** — `WACC = (E/V × Re) + (D/V × Rd × (1 − T))`, with `Re` from CAPM. See
`references/valuation-methodology.md` for the full methodology, historical analysis, and projection practice.

---

## Conflict resolutions (explicit decision rules)

These are the points where the source members disagree, internally contradict themselves, or give advice that
breaks under stress. Follow the rule, not the raw source text.

**DR-1 — Who owns "investment analysis"? (scope overlap)**
Both members claim investment analysis. *Rule:* Mode A/B/C owns **internal capital deployment** — you are the
operator spending money on your own capex. Mode D owns **pricing an external company or asset** — you are the
investor buying a business. If a single conversation spans both, run Mode D to set the price ceiling, then
Mode A to gate the spend against that ceiling.

**DR-2 — Hurdle rate (Mode A) vs WACC (Mode D)**
business-investment-advisor discounts at "cost of capital, typically 8–15%" for small/medium business and
hurdle rates of 10–30%+; financial-analyst computes a CAPM-based market WACC. These look contradictory but are
not — *they price different risks.* *Rule:* use **WACC** only for valuing a company/asset as an investment
target (Mode D). For internal capex (Mode A) use a **hurdle rate set above your WACC**, because an internal
project carries execution risk that a diversified market portfolio does not. Never plug a market WACC straight
into a single-project go/no-go and call it conservative — that is precisely the error both rates exist to prevent.

**DR-3 — The $25K / 12-month NPV threshold is small-business sized**
The source says "always run NPV for investments > $25K or > 12 months." *Rule:* treat $25K as a floor for
small/medium business and **scale to the entity** — for an enterprise, set the threshold at the amount where a
wrong decision would require escalation (commonly 0.1–1% of annual capex budget). The *12-month horizon*
trigger is universal: any payback beyond a year demands time-value-of-money math regardless of size.

**DR-4 — Downside case: −40% or −50%?**
business-investment-advisor contradicts itself: the output format and anti-pattern table say downside
"miss by 40%", while the proactive-trigger list says "run downside at 50% of projected revenue" (a −50% miss).
*Rule:* **−40% revenue miss is the standard downside. Escalate to −50% whenever the projections are
low-confidence, single-customer or single-contract dependent, or founder/sales-team supplied.** When in doubt,
run both and report the −50% number as the floor — the anti-pattern table's own finding is that sponsors
systematically overestimate, so the wider case is the more honest one.

**DR-5 — The scoring rubric's ROI dimension double-counts payback**
The 1–5 rubric scores ROI (<10% → 1, >50% → 5) and payback (>5y → 1, <1y → 5) as separate dimensions, while
the same skill's anti-pattern list warns ROI ignores timing. Scoring raw multi-year ROI against a >50% anchor
rewards exactly the failure mode the anti-patterns forbid. *Rule:* **interpret the rubric's ROI dimension as
annualized ROI (or IRR), not cumulative ROI.** If you cannot annualize, drop the ROI dimension to avoid
double-counting and score payback + IRR instead. Final bands unchanged: 6–12 don't do it / 13–20 needs more
analysis / 21–30 strong.

**DR-6 — Ranking by IRR ignores scale**
Mode B says rank by IRR and fund in order. A $1K project at 50% IRR then outranks a $1M project at 40% IRR,
leaving real value unfunded. *Rule:* **rank by IRR, but when project sizes differ materially, compute
Profitability Index (`PI = NPV ÷ Initial Investment`) as the tiebreak and prefer the higher-PI option.** Also
check for non-conventional cash flows (sign changes more than once) where IRR is multi-valued or misleading —
fall back to NPV there.

**DR-7 — Quick-win exception vs the ranking order**
Mode B funds anything with payback < 6 months first, out of IRR order. *Rule:* keep the exception, but cap it —
reserve at most **20% of the budget** for sub-6-month payback items, so quick wins cannot eat the capital that
the highest-NPV option needs.

**DR-8 — "No securities advice" vs P/E, P/B, EV/EBITDA**
business-investment-advisor refuses securities advice; financial-analyst computes market valuation ratios.
*Rule:* market multiples are used **only to price a whole business or asset as an acquisition/investment
target** (and as a sanity cross-check on DCF output). They are never used to recommend buying or selling a
listed security, and never without the "this is not investment advice" framing for personal-context queries.

---

## Decision frameworks (Mode C)

**Build vs Buy** — buy if the vendor does it **≥80% as well at <50% of build cost**; otherwise build. Weigh
upfront cost, ongoing cost, control, speed, and execution-vs-vendor risk.

**Lease vs Buy** — buy when use exceeds **60% of useful life** and the asset retains value; lease when the
technology turns over fast, cash preservation matters, or maintenance is included. Always compare **TCO over
the same period** — never a 2-year lease against a 7-year purchase.

**Hire vs Automate vs Outsource** — hire for judgment, relationships, and work that scales with the business;
automate for repetitive, rule-based, high-volume work; outsource for variable, specialized, or non-core needs.
*Rule:* automate or outsource first; hire only once need is proven and capacity is the constraint.

---

## Investment scoring rubric (Mode A/B)

Score 1–5 per dimension, per DR-5 (ROI dimension = annualized):

| Dimension | 1 (Poor) | 5 (Excellent) |
|---|---|---|
| ROI (annualized) | <10% | >50% |
| Payback period | >5 years | <1 year |
| Strategic fit | Unrelated to mission | Core to mission |
| Risk level | High / uncertain | Low / proven |
| Reversibility | Sunk cost, hard to exit | Easy to exit |
| Cash flow impact | Major drain | Self-funding quickly |

**6–12** don't do it · **13–20** needs more analysis · **21–30** strong investment.

---

## Proactive triggers — surface without being asked

- Payback exceeds useful life → never pays back; recommend against
- Projections smell optimistic → run the downside per DR-4
- Revenue depends on a single customer/contract → flag concentration risk
- Debt-financed investment → fold the full interest cost into NPV
- Options on dissimilar horizons → normalize to a common period before comparing
- Sunk-cost reasoning detected → past spend is irrelevant to the go-forward decision; evaluate only incremental
  investment against incremental returns from here
- No alternative use considered → prompt opportunity-cost analysis
- Single-point estimate with no sensitivity → force at least base / +20% / −40% and identify the break-even assumption

---

## Step-by-step procedure

**0. Load context.** If `company-context.md` exists, read it before asking anything.

**1. Scope the question → pick a mode.** Single spend? Mode A. Fixed budget, many options? Mode B. Structural
trade-off? Mode C. "What is it worth?" Mode D. "Will it actually fund itself?" Mode E. Two-part questions get
two modes run in sequence (see DR-1).

**2. Gather inputs conversationally — not all at once.**
- *Investment:* what is it (equipment, hire, software, property, business, service line)? Total upfront cost?
  Useful life or contract term?
- *Projections:* expected revenue increase or cost savings, per month/year? Ongoing costs (maintenance,
  subscription, loaded salary + benefits)? Confidence: low / medium / high?
- *Context:* alternative uses for this capital? Cost of capital or interest rate on debt? Other options on the table?

Work from partial data — state what you assume and flag it. Never block on perfect inputs.

**3. Normalize.** Common analysis period, common discount rate basis (per DR-2), annualized returns (per DR-5).

**4. Compute.** ROI, payback, NPV, IRR — or, in Mode D, WACC, FCF projections, terminal value both ways,
enterprise→equity value, and sensitivity. Use the scripts (below) for anything beyond back-of-envelope.

**5. Stress it.** Base / upside +20% / downside −40% (escalate to −50% per DR-4). Identify the break-even
assumption — the one variable that flips the answer.

**6. Score and rank.** Rubric for Mode A; IRR with profitability-index tiebreak (DR-6) and a capped quick-win
reserve (DR-7) for Mode B.

**7. Attack the conclusion.** Red Team: argue the opposite recommendation and switch if it is stronger.
Smart Critic: what would a senior practitioner say is missing? Inversion: what would guarantee getting this wrong?
Apply the anti-pattern table below as the checklist.

**8. Report.** Bottom line first, every formula with its numbers, every assumption labeled, then next step.

---

## Running the scripts (Modes D and E)

All three are **Python standard library only** — no numpy, pandas, or scipy. They read JSON and emit
human-readable or `--format json` output.

```bash
python3 scripts/dcf_valuation.py       input.json                     # DCF, WACC, terminal value, sensitivity
python3 scripts/ratio_calculator.py    input.json [--category profitability]
python3 scripts/forecast_builder.py    input.json [--scenarios base,bull,bear]
```

**Input gotcha (important):** `assets/sample_financial_data.json` is a *combined* schema with top-level
sections `ratio_analysis`, `dcf_valuation`, `budget_variance`, and `forecast`. **Each script wants its own
section, not the whole file.** Extract the sub-object first:

```bash
python3 -c "import json;print(json.dumps(json.load(open('assets/sample_financial_data.json'))['dcf_valuation']))" > /tmp/dcf.json
python3 scripts/dcf_valuation.py /tmp/dcf.json
```

All three scripts were executed against the bundled sample data and produce correct output: DCF yields
enterprise value with a WACC-vs-growth sensitivity grid and per-share values by both terminal-value methods;
ratio calculator returns benchmarked ratios across five categories; forecast builder returns a 13-period
cash projection with scenario rows. See `assets/dcf_analysis_template.md` and
`assets/forecast_report_template.md` for report shells.

**Validation discipline (from financial-analyst):** validate input completeness before computing (missing
fields, nulls, implausible values), and cross-check DCF output against sanity bounds — implied exit multiple
vs comparables, terminal value as a share of enterprise value, growth converging toward GDP by terminal year.

---

## Output format

**RECOMMENDATION:** [Proceed / Proceed with conditions / Do not proceed]

**THE NUMBERS:**

| Metric | Value |
|---|---|
| Total Investment | $ |
| Annual Net Cash Flow | $ |
| Payback Period | months/years |
| 3-Year ROI (annualized) | % |
| NPV (at r = __%) | $ |
| IRR | % |
| Investment Score | x/30 |
| Opportunity cost benchmark | best alternative IRR |

**KEY ASSUMPTIONS:** every assumption, each tagged 🟢 verified data / 🟡 reasonable estimate / 🔴 assumed —
validate 🔴 before committing.

**UPSIDE CASE:** projections beat plan by 20%.
**DOWNSIDE CASE:** projections miss by 40% (or 50% — see DR-4, state which).

**RISKS TO WATCH:** risk + mitigation, ordered by severity.
**NEXT STEP:** one specific action to take *before* committing capital.

Mode B adds a ranked allocation table (option, cost, IRR, PI, NPV, cumulative spend vs budget) and the
funded/not-funded line with the quick-win reserve broken out. Mode D replaces "THE NUMBERS" with the DCF
report shell in `assets/dcf_analysis_template.md`.

---

## Anti-patterns (checklist)

| Anti-pattern | Why it fails | Correct approach |
|---|---|---|
| ROI alone, no time value | Ignores when cash arrives; 50% over 10y < 30% over 2y | NPV + IRR alongside ROI past the DR-3 threshold |
| Trusting optimistic revenue | Sponsors systematically overestimate | Downside case as a primary decision input (DR-4) |
| Ignoring opportunity cost | Approving in isolation misses the alternative | Compare IRR vs best alternative, incl. debt paydown |
| Sunk-cost reasoning | Past spend is irrelevant go-forward | Incremental investment vs incremental returns |
| Different time horizons | A 2y lease vs a 7y purchase is not comparable | Normalize to a common period |
| No sensitivity analysis | A single point estimate hides fragility | Three scenarios + break-even assumption |
| Negative NPV funded quietly | Destroys value without accountability | Name the specific strategic reason and set a review date |
| Market WACC used as a project hurdle | Understates single-project execution risk | Hurdle rate above WACC (DR-2) |
| Ranking by IRR across mismatched scales | Funds the small high-IRR project over real value | Profitability-index tiebreak (DR-6) |

---

## Confidence & unverified claims

**High confidence.** The math (ROI, payback, NPV, IRR, UFCF, WACC, PI) is standard and internally consistent
across both members. All three bundled scripts were executed successfully against the bundled sample data.
The scope boundary, mode set, and DR-1/DR-5/DR-6/DR-7 resolutions are restatements of what the members already
implied or what the arithmetic forces.

**Medium confidence.** DR-2 (hurdle rate above WACC for internal projects) and DR-6 (profitability index as
scale tiebreak) are standard corporate-finance practice and resolve genuine gaps in the sources, but the
sources did not state them — they are reasoned additions, not validated techniques. DR-3's scaling rule and
DR-7's 20% quick-win cap are judgment calls, not sourced numbers; treat them as defaults to override with the
user's actual policy.

**Low confidence / unverified — do not present as fact.**
- Hurdle-rate bands (10–15% stable / 20–25% growth / 30%+ high-risk) and "cost of capital typically 8–15% for
  small/medium business" are the source skill's rules of thumb. They were not checked against current market
  rates and will be wrong in high-rate or distressed environments. Always ask for the user's actual cost of
  capital before quoting a band.
- Payback target "< 3 years", the "≥80% as well at <50% of build cost" build-vs-buy rule, the "60% of useful
  life" lease-vs-buy trigger, and the "2–15x ARR" SaaS multiple range are heuristics, not benchmarks verified
  against data. State them as starting positions.
- Forecast accuracy targets (±5% revenue / ±3% expenses) are operational aspirations from financial-analyst,
  not evidence-based accuracy levels.
- Nothing here is audited for regulatory compliance. Capital-allocation advice in regulated industries
  (banks, insurers, utilities) carries capital-adequacy and fiduciary obligations this skill does not address.

---

## Sibling boundaries

- **ma-strategy** — owns acquisitions and exits: strategic rationale, diligence, deal structure, earnouts,
  100-day integration. This skill supplies the *valuation* input to a deal (Mode D); it does not own the
  diligence checklist, negotiation terms, or integration plan. M&A note carried from the source: for most
  startups, use multiples, not DCF — DCF is for profitable companies.
- **fundraising / cfo-advisor** — owns the supply of capital: burn rate, runway, dilution, term sheets, cap
  tables. This skill owns the *deployment* of capital. Different question, different skill.
- **financial-analysis-modeling** — owns ongoing FP&A: statement analysis as routine reporting, budget
  variance tracking, rolling forecast cycles. This skill uses those techniques *in service of a capital
  decision*, and does not own the recurring reporting cycle.
- **valuation** (if present) — if a standalone valuation skill exists for pricing securities or assets in
  markets, it owns market-price valuation; this skill's Mode D values a business or asset as an acquisition
  target and is bounded by the no-securities-advice rule (DR-8).
- **saas-metrics-coach** — owns SaaS unit economics as an operating system (CAC, LTV, churn, NRR, Quick Ratio).
  This skill applies them only when a SaaS investment's returns depend on them.
