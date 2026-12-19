# Prioritization Frameworks and Remediation Strategy

Five frameworks for ranking debt, when to use each, how the executable versions differ
from the textbook formulas, sprint allocation guidance, and refactoring patterns.

## Choosing a framework

| Framework | Use when | Avoid when |
|---|---|---|
| **Cost of Delay (CoD)** | Clear business metrics, well-understood customer impact, enterprise software | Estimates are guesses — the numerator is only as good as the impact scores |
| **WSJF** | SAFe/Agile portfolio planning, quarterly batches across teams | Single-sprint tactical decisions (too coarse) |
| **RICE** | Product-focused teams, user/developer-experience work,Reach is measurable | You cannot estimate Reach at all |
| **Fowler's quadrants** | Understanding *why* the debt exists and what the fix strategy is | You need a ranked list — quadrants classify, they do not rank |
| **Risk-impact matrix** | Regulated industries, security/compliance-driven work | Everything looks medium |

Team maturity progression: start with the risk-impact matrix, move to RICE once Reach is
measurable, adopt CoD when impact data is reliable.

Multi-framework default (what the references recommend): WSJF for quarterly planning,
CoD for sprint decisions, risk-impact for security review. Regulated industries should
invert to risk-impact primary; product companies to RICE primary.

## The formulas — reference vs. executable

The `debt_prioritizer.py` implementations are normalised variants, not the textbook
formulas. Both are correct for *ranking*; neither produces a number comparable to a
textbook score. When reporting, compare ranks within one run, never raw scores across
frameworks or against externally published benchmarks.

**Cost of Delay**
- Reference: `(Business Value + Urgency + Risk Reduction) / Effort`, each 1-10.
- Script: `(0.3*BV + 0.3*Urgency + 0.2*Risk + 0.2*TeamProductivity) / (hours * risk_factor / 8)`.
  Urgency is derived from the interest-rate daily cost, which in turn is derived from the
  impact scores — so urgency and business value are correlated by construction. Expect
  compressed score spread; rely on the ordering.

**WSJF**
- Reference: `(BV + Time Criticality + Risk Reduction) / Job Size`, each 1-20, with bands
  (>10 highest, 5-10 high, 2-5 medium, <2 low).
- Script: `(BV + TimeCriticality + RiskReduction) / size_points`, where TimeCriticality is
  `cost_of_delay / 10` clamped to 1-10. Do not apply the reference's 1-20 bands to script
  output — the script's scale is roughly half.

**RICE**
- Reference: `(Reach x Impact x Confidence) / Effort` with Impact on a 0.25-3 scale and
  Confidence as a percentage.
- Script: Reach is capped at 10 and derived from team size and velocity impact; Impact is
  1-10; Confidence is 0-10. The ordering is what transfers, not the magnitude.

## Fowler's debt quadrants

| Quadrant | Attitude | Example | Strategy |
|---|---|---|---|
| Reckless & deliberate | "We don't have time for design" | Skipping design review to hit a date | Immediate remediation; also fix the process that allowed it |
| Prudent & deliberate | "Ship now, deal with consequences" | A deliberate shortcut with a known payback plan | Planned remediation on the roadmap |
| Reckless & inadvertent | "What's layering?" | Accumulated coupling nobody noticed | Education and guardrails; prevention over remediation |
| Prudent & inadvertent | "Now we know how we should have done it" | A design that was right at the original scale | Opportunistic improvement; lowest priority |

Classifying debt into quadrants changes the *strategy*, not just the rank: reckless &
deliberate debt signals a process problem that refactoring alone will not fix.

## Risk-impact matrix

Plot likelihood (1-5) against severity (1-5):
- High/high -> **critical**, immediate action.
- High/low or low/high -> **important**, planned action.
- Medium/medium -> **monitor**, watch and reassess.
- Low/low -> **accept**, and record the decision.

Impact categories: security, reliability, performance, compliance, productivity.

## Combining frameworks

Weighted blend (use sparingly — it hides which framework is doing the work):

```
Final Priority = 0.4 x CoD + 0.3 x RICE + 0.3 x Risk
```

Tier-based alternative, usually clearer:
1. Security/compliance items (risk-impact)
2. High business-value items (RICE/CoD)
3. Developer-productivity items (WSJF)
4. Technical-excellence items (quadrants)

## Sprint allocation

**Debt-to-feature ratio by velocity band:**

| Team velocity vs capacity | Debt share | Rationale |
|---|---|---|
| < 70% | 60% debt / 40% features | Debt is the blocker; pay it down before adding scope |
| 70-85% | 30% debt / 70% features | Balanced maintenance |
| > 85% | 15% debt / 85% features | Opportunistic debt reduction only |

**Default planning assumption**: 20% of sprint capacity for debt. That is also the
prioritizer's hardcoded default (`sprint_capacity_hours * 0.2`). The table above is the
strategic adjustment when you have velocity data; the 20% is where you start without it.

Other allocation rules:
- Include a "debt tax" in feature estimates for work touching high-debt areas.
- Track debt points completed per sprint and the interest-rate trend; alert when
  accumulation exceeds paydown.
- Identify 1-2 major debt themes per quarter and schedule dedicated sprints around
  feature releases.

**Cadence**: weekly scanner run, sprint-planning prioritisation, monthly dashboard,
quarterly executive review.

## Refactoring strategies

**Strangler fig** — build new functionality around the old system and migrate gradually.
For large monoliths, high-risk critical-path changes, long migrations. Steps: identify
extraction boundaries, add an abstraction layer, route new features to the new
implementation, migrate existing features incrementally, remove the old one.

**Branch by abstraction** — an abstraction layer supporting two implementations in
parallel. When old and new must coexist, when rollback is required, for A/B-testing
infrastructure changes. Steps: create the interface, implement it for the current system,
redirect direct calls, build the new version behind the same interface, switch by
configuration, remove the old implementation.

**Feature toggles** — flags controlling which code path runs. Gradual rollout, risk
mitigation on large changes, experimental refactors. Steps: find decision points, add
toggle checks, implement both paths, test both, shift the toggle, remove the old path and
the toggle. Toggles that never get removed become debt of their own.

**Parallel run** — execute old and new implementations side by side and compare outputs.
Critical business logic, data-pipeline changes, algorithm improvements. Steps: implement
the new version alongside the old, run both on the same inputs, log discrepancies,
investigate and fix, build confidence, switch, remove the old.

## Common pitfalls

- **Analysis paralysis** — timebox scoring; "good enough" ordering beats perfect ordering
  that arrives a sprint late.
- **Technical-only prioritisation** — every debt item needs a business story; a purely
  technical rank will not survive a roadmap conversation.
- **Inconsistent application** — different teams using different frameworks produces
  non-comparable backlogs. Standardise one primary framework org-wide.
- **Over-engineering the process** — a framework nobody applies scores nothing. Start with
  the risk-impact matrix and add sophistication only when it changes decisions.
- **Neglecting stakeholder buy-in** — include product and business stakeholders in
  framework design, not just the engineering output.
- **All-or-nothing** — incremental debt reduction compounds; a stopped programme resets to
  zero benefit.

## Measuring whether prioritisation is working

Leading indicators: framework adoption across teams, time-to-decision, stakeholder
satisfaction with decisions, scoring consistency between team members.
Lagging indicators: debt reduction velocity, business outcome improvements, incident
reduction, developer satisfaction.

Ask quarterly: are we making better debt decisions than before, do stakeholders trust the
process, is debt work producing measurable value, and is the process sustainable?
