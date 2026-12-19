---
name: project-management
description: Senior project management for enterprise software, SaaS, and digital transformation initiatives. Portfolio health scoring, quantitative risk analysis (EMV, Monte Carlo, three-point estimation), resource capacity planning, prioritization models (WSJF, RICE, ICE, MoSCoW, MCDA, Kano), RACI and stakeholder alignment, and executive-level reporting. Use when a user needs project plans, status reports, risk assessments, resource allocation, project roadmaps, milestone tracking, team capacity planning, portfolio health reviews, program management, or executive-level project reporting — especially for multi-workstream, multi-million-dollar initiatives.
version: 2.0.0
category: business
domain: project-management
source-members:
  - senior-pm
license: MIT
---

# Senior Project Management

Strategic project management for enterprise software, SaaS, and digital
transformation initiatives: portfolio management, quantitative analysis tools,
and executive-level reporting frameworks for complex, multi-project portfolios.

## When to Use

- Project plans, status reports, or risk assessments for enterprise-scale work
- Portfolio health reviews across multiple projects and workstreams
- Resource capacity planning and allocation across a portfolio
- Prioritization decisions between competing initiatives
- Executive-level reporting with RAG status and recommendations
- Program management with complex dependencies and multi-million-dollar budgets

**Boundary with `strategy-cascade-alignment`.** That skill aligns *goals* —
whether team OKRs connect to company strategy. This skill prioritizes and
tracks *work* — which projects get done, when, at what risk. The two meet at
"strategic alignment %" as a portfolio KPI and at the WSJF/RICE selection step,
which should consume the company objectives that `strategy-cascade-alignment`
validates.

---

## Modes / Frameworks

| Mode | Origin | Use it when |
|------|--------|-------------|
| **Portfolio health mode** | senior-pm + `project_health_dashboard.py` | Multi-dimensional scoring and RAG status across projects |
| **Risk mode** | senior-pm + `risk_matrix_analyzer.py` | Quantitative risk: probability, impact, EMV, response strategy |
| **Capacity mode** | senior-pm + `resource_capacity_planner.py` | Utilization, bottleneck identification, reallocation scenarios |
| **Prioritization mode** | senior-pm + `references/portfolio-prioritization-models.md` | Choosing what to fund/do next |
| **Reporting mode** | senior-pm + executive report and RACI templates | Board-ready output and governance |

---

## Step-by-Step Procedure

### Portfolio health review (weekly)

1. **Data collection and validation**
   ```bash
   python3 scripts/project_health_dashboard.py current_portfolio.json
   ```
   ⚠️ If any project's composite score is < 60 or a critical data field is
   missing, STOP and resolve data integrity before proceeding.
2. **Risk assessment update**
   ```bash
   python3 scripts/risk_matrix_analyzer.py current_portfolio.json
   ```
   ⚠️ If any risk score exceeds 18 (the Avoid threshold), STOP and escalate to
   the project sponsor before proceeding.
3. **Capacity analysis**
   ```bash
   python3 scripts/resource_capacity_planner.py current_portfolio.json
   ```
   ⚠️ If any team's utilization is > 90% or < 60%, flag for immediate
   reallocation discussion before the next step.
4. **Executive summary generation** — synthesize the outputs into the executive
   report format, highlight critical issues and recommendations, and prepare
   stakeholder communications.

A realistic portfolio to test against is in `assets/sample_project_data.json`,
with expected script output in `assets/expected_output.json`.

### Monthly strategic review

1. **Prioritization review** — apply WSJF/RICE/ICE to current priorities;
   assess strategic alignment; identify optimization opportunities
2. **Risk portfolio analysis** — update risk appetite and tolerance; review
   correlation and concentration; adjust mitigation investment
3. **Resource optimization planning** — analyse the coming quarter's capacity
   constraints; plan reallocation and hiring; identify skill gaps
4. **Stakeholder alignment session** — present health and recommendations;
   gather feedback; align on the next quarter's priorities

### Quarterly portfolio optimization

1. **Strategic alignment assessment** — evaluate contribution to business
   objectives; assess market and competitive position changes
2. **Financial performance review** — risk-adjusted ROI across the portfolio;
   budget performance and forecast accuracy; investment allocation
3. **Capability gap analysis** — emerging technology and skill requirements;
   make-vs-buy-vs-partner decisions
4. **Portfolio rebalancing** — three-horizons model for innovation balance;
   efficient-frontier risk-return optimization; sunset decisions

---

## Portfolio Health Scoring

**Weighted dimensions:**

| Dimension | Weight | What it measures |
|-----------|--------|------------------|
| Timeline Performance | 25% | Schedule adherence, milestone achievement, critical path |
| Budget Management | 25% | Spend variance, forecast accuracy, cost efficiency |
| Scope Delivery | 20% | Feature completion, requirement satisfaction, change control |
| Quality Metrics | 20% | Code coverage, defect density, technical debt, security posture |
| Risk Exposure | 10% | Risk score, mitigation effectiveness, exposure trends |

**RAG status:**

- 🟢 **Green:** composite > 80 *and* every dimension > 60
- 🟡 **Amber:** composite 60–80, *or* any dimension 40–60
- 🔴 **Red:** composite < 60, *or* any dimension < 40

A single failing dimension can force Red even with a healthy composite — that
is intentional, to stop a strong average hiding a localized failure.

## Risk Quantification

**Risk score** = probability (1–5) × impact (1–5) × category weight, where
category weights are Technical 1.2×, Resource 1.1×, Financial 1.4×,
Schedule 1.0×.

**Expected Monetary Value (EMV)** = probability × financial impact. EMV is a
dollar figure; the weighted risk score is a dimensionless priority. Compute both
— they answer different questions (how bad * vs how much $).

```python
def calculate_emv(risks):
    category_weights = {"Technical": 1.2, "Resource": 1.1, "Financial": 1.4, "Schedule": 1.0}
    total_emv = 0
    for risk in risks:
        risk["score"] = risk["probability"] * risk["impact"] * category_weights[risk["category"]]
        total_emv += risk["probability"] * risk["financial_impact"]
    return total_emv

def risk_adjusted_budget(base_budget, portfolio_risk_score, risk_tolerance_factor):
    return base_budget * (1 + portfolio_risk_score * risk_tolerance_factor)
```

**Response strategies by score:** Avoid (> 18 — eliminate through
scope/approach change) · Mitigate (12–18 — reduce probability or impact) ·
Transfer (8–12 — insurance, contracts, partnerships) · Accept (< 8 — monitor
with contingency).

**Three-point estimation** for schedule inputs:
`expected = (optimistic + 4×most_likely + pessimistic) / 6`,
`std_dev = (pessimistic − optimistic) / 6`.

**Portfolio risk correlation:** combine individual risk EMVs with their
correlation coefficients — correlated risks do not diversify, and a portfolio
that looks diversified on paper may not be.

**Risk appetite:** Conservative (risk scores 0–8, 25–30% contingency) ·
Moderate (8–15, 15–20%) · Aggressive (15+, 10–15%).

## Prioritization Models — Selection Logic

```
if resource_constrained and agile_methodology and cost_of_delay_quantifiable:
    → WSJF
elif customer_facing and reach_metrics_available:
    → RICE
elif quick_prioritization_needed or ideation_phase:
    → ICE
elif multiple_stakeholder_groups_with_differing_priorities:
    → MoSCoW
elif complex_tradeoffs_across_incommensurable_criteria:
    → MCDA
```

- **WSJF** = (user value + time criticality + risk reduction) / job size —
  resource-constrained agile portfolios with quantifiable cost-of-delay
- **RICE** = (reach × impact × confidence) / effort — customer-facing
  initiatives with quantifiable reach
- **ICE** = (impact + confidence + ease) / 3 — rapid prioritization when
  analysis time is short
- **MoSCoW** — stakeholder groups with genuinely differing priorities
- **MCDA** — complex trade-offs across incommensurable criteria

Full scoring guidance, worked examples, Kano analysis, three-horizons
portfolio balance, efficient-frontier analysis, and hybrid approaches are in
`references/portfolio-prioritization-models.md`.

## Capacity Planning

Target utilization 70–85% for sustainable productivity. Below 60% invites
thriving-on-busywork and slack-erosion of throughput; above 90% removes the
buffer that absorbs variability and guarantees missed dates. Identify
bottleneck resources on the critical path across the portfolio, and run
what-if reallocation scenarios before committing.

## Success Metrics (canonical)

These targets supersede the differing figures that appeared across the source
skill's own files (see Conflict Resolutions).

| KPI | Target |
|-----|--------|
| On-time delivery | > 85% of projects within 10% of planned timeline |
| Budget variance | < ±10% average (stretch: < 5%) |
| Portfolio quality score | > 85 composite |
| Risk mitigation coverage | > 90% of risks with active plans |
| Resource utilization | 70–85% average |
| Strategic alignment | > 90% of investment aligned to business priorities |
| Innovation balance | 70% operational / 20% growth / 10% transformational |
| Stakeholder satisfaction | > 8.5 / 10 executive average |
| Time-to-value | < 6 months average post-completion |
| Risk resolution time | < 7 days high, < 30 days medium |
| Risk prediction accuracy | > 70% |

Delivery-level and team-health KPIs (velocity, predictability, cycle time,
defect escape rate, WIP compliance) are tabulated in
`references/portfolio-kpis.md`.

---

## Assets and Templates

| File | Content |
|------|---------|
| `assets/project_charter_template.md` | 12-section charter: executive summary, success criteria with KPIs and quality gates, RACI with decision authority, risk and mitigation, budget with contingency, timeline with critical path |
| `assets/executive_report_template.md` | Board-level reporting: RAG dashboard with trends, financial performance vs objectives, risk heat map, capacity analysis, forward recommendations |
| `assets/raci_matrix_template.md` | Stakeholder roster with decision authority, phase-based RACI, escalation paths, communication protocols, conflict resolution |
| `assets/sample_project_data.json` | 4-project portfolio with financials, resource allocation, risk register, quality metrics, dependencies |
| `assets/expected_output.json` | Demonstrates the scripts' output shape and how the three tools complement each other |
| `references/risk-management-framework.md` | Risk categories with weightings, EMV and Monte Carlo methodology, VaR and real options, response-strategy decision trees, maturity model, 90-day implementation plan |
| `references/portfolio-prioritization-models.md` | All prioritization models with selection logic and worked examples |
| `references/portfolio-kpis.md` | Delivery, quality, team-health, and portfolio KPI formulas and targets |

---

## Handoff Protocols

**To a Scrum Master:** strategic priorities and success criteria, resource
allocation and team composition, risks needing sprint-level attention, quality
standards and acceptance criteria. Ongoing: weekly velocity and health review,
retrospective insights, impediment escalation, capacity feedback.

**To a Product Owner:** market prioritization and competitive analysis, user
value frameworks and measurement criteria, feature prioritization aligned to
portfolio objectives, resource and timeline constraints. Decision support: ROI
analysis for feature investments, risk assessment for product decisions,
customer feedback integration.

**From the executive team:** business objective updates and priority changes,
budget and resource approvals, risk appetite adjustments, market strategy
decisions; performance expectations on health, timeline, quality, and
stakeholder communication.

---

## Conflict Resolutions

This family has a single member, but the member contradicted *itself* across
its files, which had to be reconciled:

1. **On-time delivery target.** SKILL.md said > 80%; `portfolio-kpis.md` said
   > 85%. **Resolution (high confidence):** adopt 85%. The stricter figure is
   used consistently, and the definition is pinned to "within 10% of planned
   timeline" from SKILL.md so the two files cannot drift apart again.
2. **Budget variance target.** SKILL.md said < 5% average;
   `portfolio-kpis.md` said ±10%. **Resolution (high confidence):** adopt
   < ±10% as the committed target with < 5% labelled a stretch goal. A 5%
   portfolio-wide budget-variance target is unrealistic for multi-workstream
   programs and sets the reporting up to look like perpetual failure; 10% is
   defensible, and 5% remains an aspiration for mature portfolios.
3. **Strategic alignment target.** SKILL.md said > 95%;
   `portfolio-kpis.md` said > 80%. **Resolution (high confidence):** adopt
   > 90% as the committed target. 95% invites misclassification (projects
   re-labelled "aligned" to hit the number) while 80% is too permissive for a
   portfolio that is supposed to execute strategy.
4. **Resource utilization band.** SKILL.md said 75–85%, the methodology
   section said 70–85%, and `portfolio-kpis.md` said 70–85%.
   **Resolution (high confidence):** adopt 70–85%. Three of four statements
   agree, and the wider band correctly accommodates variable-demand teams.
5. **EMV vs weighted risk score conflation.** The source code computed both a
   category-weighted score and an EMV in one loop with misleading naming that
   implied EMV should include the category weight.
   **Resolution (high confidence):** they are separated and defined
   explicitly — EMV = probability × financial impact (dollars); weighted
   score = probability × impact × category weight (priority). Both are kept;
   the distinction is now stated in the Risk Quantification section.

---

## Confidence & Unverified Claims

**High confidence.** The three-tier analysis workflow, weighted health
scoring, RAG thresholds, EMV/three-point formulas, and prioritization selection
logic are internally coherent and executable. The scripts were verified to run
against `sample_project_data.json` during consolidation, and the
`expected_output.json` asset matches their real output shape.

**Medium confidence.**

- **Category risk weights** (Financial 1.4×, Technical 1.2×, Resource 1.1×,
  Schedule 1.0×) and **response-strategy score bands** (Avoid > 18, Mitigate
  12–18, Transfer 8–12, Accept < 8) are calibrated heuristics, not industry
  standards. Recalibrate to your organization's loss history.
- **Contingency reserve bands** by risk appetite (25–30% / 15–20% / 10–15%)
  are conventional ranges; verify against your finance team's norms.
- **Innovation balance** (70/20/10) is a commonly cited allocation, not a
  validated optimum.

**Low confidence / unverifiable.** All the KPI targets are internally set
goals, not externally sourced benchmarks — the "> 85% on-time" or "> 8.5/10
satisfaction" figures have no industry source behind them and should be
treated as starting defaults to calibrate against your own baseline. The
correlation-based portfolio risk formula assumes inputs (pairwise correlation
coefficients) that most organizations do not actually have; without them it
degrades to the uncorrelated sum of squares.
