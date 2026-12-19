# Operating Dashboard Templates

Copy-paste operating artifacts for the three modes. Do not fill in a number you do not have —
leave the placeholder and mark it.

---

## Weekly CEO/COO Company Health Dashboard *(COO mode, from `ops_cadence.md`)*

```
COMPANY HEALTH — WEEK OF [DATE]

REVENUE
  ARR:                  $[X]M   (vs. plan: +/-X%, vs. LW: +/-X%)
  New ARR this week:    $[X]K
  Churned ARR:          $[X]K
  Pipeline (90-day):    $[X]M

PRODUCT
  Shipped this week:    [Brief list]
  P0/P1 incidents:      [Count] — [1-line summary if any]
  Deploy frequency:     [X per week]

CUSTOMER
  Active customers:     [X]
  NPS (rolling 30d):    [X]
  Open escalations:     [X]   (P0: [X], P1: [X])

PEOPLE
  Headcount:            [X] (vs. plan: [X])
  Open reqs:            [X]
  Attrition (30d):      [X]

CASH
  Cash on hand:         $[X]M
  Burn (last 30d):      $[X]M
  Runway:               [X] months

🔴 ISSUES (needs leadership attention):
  •
  •

🟡 WATCH (monitor, no action yet):
  •

🟢 WINS:
  •
```

**Rules:** the 🔴 section must not be empty two weeks running — if it is, either nothing needs
leadership or leadership is not looking. A blocker appearing in 🔴 three weeks in a row is a
process problem, not a resourcing problem (see the COO mode's red flags).

---

## Monthly Investor / Board Update *(COO mode, from `ops_cadence.md`)*

```
[COMPANY NAME] — MONTHLY UPDATE — [MONTH YEAR]

THE HEADLINE
[2-3 sentences: what was the defining story of this month?]

KEY METRICS
| Metric | [Month] | vs. Prior | vs. Plan |
|--------|---------|-----------|----------|
| ARR | | | |
| MRR Added | | | |
| Churn | | | |
| NRR | | | |
| Burn | | | |
| Runway | | | |

WINS
1. [Specific, concrete win with numbers]
2. [Second win]
3. [Third win]

CHALLENGES
1. [Honest description of challenge + what you're doing about it]
2. [Second challenge]

KEY DECISIONS MADE
• [Decision + brief rationale]

ASKS FROM INVESTORS
• [Specific ask with context — intros, advice, etc.]

NEXT MONTH PRIORITIES
1.
2.
3.
```

**Rules:** CHALLENGES is not optional and not the last section people read — an update with no
challenges reads as either dishonest or out of touch, and the board will supply their own
challenges for you. The CFO mode owns the numbers in KEY METRICS; the CEO mode owns THE HEADLINE
and the ASKS.

---

## Runway Decision Trigger Ladder *(CFO mode, from `cash_management.md`)*

Write this into the company's planning document the quarter it is first drafted, not onto the
crisis slide deck. Review it every quarter against actual runway.

```
At 18 months runway:  Start the fundraise. A raise takes ~6 months.      [PROACTIVE]
At 12 months runway:  Review all discretionary spend. Fundraise open.   [PREP]
At  9 months runway:  Hiring freeze. Fundraise is mandatory.            [ESCALATE]
At  6 months runway:  Cut non-essential spend 20%. Run the RIF model
                      if there is no term sheet.                        [ACT]
At  4 months runway:  Execute the RIF. Explore every financing option.
                      Notify the board.                                 [SURVIVAL]
At  3 months runway:  Emergency plan only. All options on the table:
                      bridge, strategic, wind-down.                     [LAST RESORT]
```

**Stage labels to report alongside the number** (see CR-2 of the skill):

| Stage | Runway | Meaning |
|-------|--------|---------|
| Fundraising prep | < 18 months, no plan in flight | Start now. |
| Healthy | > 12 months | Normal operations |
| Watch | 6 – 12 months | Plan must exist and be defended |
| Crisis | < 6 months | Red. Survival-mode decisions only. |

**The rule that makes the ladder work:** the triggers are decided when they are written, not when
they fire. If a runway number crosses a line and the response is "let's discuss it", the ladder has
already failed — re-draft it with the discussion held in advance.

---

## Cut vs Invest Quick Reference *(CFO mode, from `cash_management.md`)*

**Never cut:** top-of-funnel demand gen with CAC payback < 12 months · engineering capacity on the
core product · key account managers on the largest customers.

**Cut first:** conference sponsorships with no measurable pipeline · tools with < 5 users or
< 30% utilization · agency spend that could be in-house · roadmap items not tied to retention or
expansion revenue · G&A spend that is not legally required.

**Before approving any cut, state the counter-metric** (CR-6 of the skill) — the company-level
number that must not degrade for the saving to be real. A cost cut that lengthens decision cycle
time or removes engineering capacity from the core product is a false economy.
