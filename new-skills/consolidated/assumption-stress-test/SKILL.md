---
name: assumption-stress-test
description: Business assumption stress testing — take any business assumption and break it before the market does. Revenue projections, market size, competitive moat, hiring velocity, customer retention. Produces counter-evidence, a quantified downside ladder (bear / stress / catastrophic), a sensitivity rating, and a hedge with an early-warning indicator. Use when validating a forecast, a business plan, an investor-pitch number, a market-size claim, or before betting the company on an assumption everyone agrees on. Triggers on stress test, stress-test, assumption testing, business assumption, validate assumption, downside case, bear case, sensitivity analysis, counter-evidence, base rate, pre-mortem, forecast accuracy, TAM validation, moat durability, hiring plan risk.
version: 2.0.0
category: business
domain: strategy
source-members:
  - stress-test
license: MIT
---

# Assumption Stress Test

Take any business assumption and break it before the market does. Revenue
projections. Market size. Competitive moat. Hiring velocity. Customer
retention.

## When to Use

- A forecast, plan, or pitch rests on a number that has not been challenged
- The team agrees on an assumption — that agreement is the risk
- A decision is about to commit resources based on an untested belief
- You need the downside case, not just the base case and the upside

**Boundary with `scenario-planning`.** That skill models 2–3 variables hitting
*together* and the cascade between them. This skill takes *one* assumption and
interrogates it deeply: is the number even real? Use this skill for
single-assumption validation; use `scenario-planning` for compound adversity.

## Why Most Assumptions Are Wrong

Founders are optimists by nature. That is a feature — building something from
nothing requires optimism. It becomes a liability when the assumptions in a
business model get inflated by the same optimism that got the venture started.

**The most dangerous assumptions are the ones everyone agrees on.** When the
whole team believes the $50M market is real, when every investor call goes well
so the round is assumed to close, when the model shows $2M ARR by December and
nobody questions it — that is maximum exposure.

Stress testing is not pessimism. It is calibration.

---

## Modes / Frameworks

| Mode | Origin | Use it when |
|------|--------|-------------|
| **Five-step method (core)** | stress-test | The default: isolate → counter-evidence → downside → sensitivity → hedge |
| **Assumption-type patterns** | stress-test | Working from a known category (revenue, market size, moat, hiring, competitive response) |

---

## The Method

### Step 1: Isolate the assumption

State it explicitly. Not "our market is large" but "the total addressable market
for B2B spend management software in German SMEs is €2.3B."

The more specific the assumption, the more testable it is. Vague assumptions are
unfalsifiable — and therefore useless.

**Common assumption types:**

| Type | Examples |
|------|----------|
| Market size | TAM, SAM, SOM; growth rate; customer segments |
| Customer behavior | Willingness to pay, churn, expansion, referrals |
| Revenue model | Conversion rates, deal size, sales cycle, CAC |
| Competitive position | Moat durability, competitor response speed, switching cost |
| Execution | Team velocity, hire timeline, product timeline, operational scaling |
| Macro | Regulatory environment, economic conditions, technology availability |

### Step 2: Find the counter-evidence

For every assumption, actively search for evidence that it is wrong.

Ask: who has tried this and failed? What data contradicts this? What does the
bear case look like? If a smart skeptic examined this, what would they point
to? **What is the base rate for assumptions like this?**

**Sources of counter-evidence:** comparable companies that failed in adjacent
markets · churn data from similar businesses · the historical accuracy of
similar forecasts · industry reports with conflicting data · what competitors
who tried this actually found.

The goal is not to find a reason to stop — it is to surface what is unknown.

### Step 3: Model the downside

Most plans model the base case and the upside. Stress testing means modelling
the downside explicitly.

**For quantitative assumptions (revenue, growth, conversion):**

| Scenario | Assumption Value | Impact on plan |
|----------|-----------------|----------------|
| Base case | Original value | |
| Bear case | −30% | |
| Stress case | −50% | |
| Catastrophic | −80% | |

At each level answer: **does the business survive? Does the plan still make
sense?**

**For qualitative assumptions (moat, product-market fit, team capability):**

- What is the earliest signal this assumption is wrong?
- How long would it take to notice?
- What happens between when it breaks and when it is detected?

### Step 4: Calculate sensitivity

Some assumptions matter more than others. Sensitivity analysis answers: **if
this one assumption changes, how much does the outcome change?**

- If CAC doubles, how does that change runway?
- If churn goes from 5% to 10%, how does that change NRR in 24 months?
- If the deal cycle is 6 months instead of 3, how does that affect Q3 revenue?

**High sensitivity = the assumption is a key lever. Wrong = big problem.**
Rank assumptions by sensitivity so effort goes where the leverage is.

### Step 5: Propose the hedge

For every high-risk assumption there should be a hedge:

- **Validation hedge** — test it before betting on it (pilot, customer
  conversation, small experiment)
- **Contingency hedge** — if it is wrong, what is plan B?
- **Early warning hedge** — the leading indicator that says it is breaking
  before it is too late to act, and the threshold at which to act

---

## Patterns by Assumption Type

### Revenue projections

**Common failures:** bottom-up model assumes 100% of pipeline converts · no
account taken of deal slippage, churn, or seasonality · a new channel assumed to
work before it is tested at scale.

**Stress questions:** What is the actual historical win rate on pipeline? If
the top 3 deals slip to next quarter, what happens to the number? What if the
new sales rep takes 4 months to ramp, not 2? If expansion revenue does not
materialize, what is the growth rate?

**Test:** build the revenue model from historical win rates, not hoped-for ones.

### Market size

**Common failures:** TAM calculated top-down from an industry report without
bottoms-up validation · total market conflated with serviceable market · 100% of
SAM assumed reachable.

**Stress questions:** How many companies in the ICP actually exist — can you
name them? What is the serviceable obtainable market in years 1–3? What
percentage of the ICP is currently spending on *any* solution to this problem?
What does "winning" require in market share?

**Test:** build a list of target accounts. Count them. Multiply by ACV. That is
the SAM.

### Competitive moat

**Common failures:** a technology advantage that can be rebuilt in 6 months ·
network effects that have not yet materialized · a data advantage that requires
scale the company does not have.

**Stress questions:** If a well-funded competitor copied the best feature in 90
days, what do customers do? What is retention among customers who have tried
alternatives? Is the moat real today or theoretical at scale? What would parity
cost a competitor?

**Test:** ask churned customers why they left, and whether a competitor could
have kept them.

### Hiring plan

**Common failures:** time-to-hire assumes a standard cycle rather than the
current market · ramp time not modelled (3–6 months before full productivity) ·
key-hire dependency, where the plan only works if one specific person joins.

**Stress questions:** What if the VP Sales hire takes 5 months, not 2? What does
execution look like with only 70% of planned headcount? Which single person, if
they left tomorrow, would most damage the plan? Is the plan achievable with the
current team if hiring freezes?

**Test:** model the plan with zero net new hires. What still works?

### Competitive response

**Common failures:** assuming incumbents will not respond (they will if you are
winning) · underestimating response speed · ignoring resource asymmetry.

**Stress questions:** If the market leader copies the product in 6 months, how
does pricing change? What is the response if a competitor raises $30M to attack
this space? Which customers have vendor relationships with competitors?

---

## Output Format

```
ASSUMPTION: [Exact statement]
SOURCE: [Where this came from — model, investor pitch, team gut feel]

COUNTER-EVIDENCE
• [Specific evidence that challenges the assumption]
• [Comparable failure case]
• [Data point that contradicts the assumption]

DOWNSIDE MODEL
• Bear case (−30%): [Impact on plan]
• Stress case (−50%): [Impact on plan]
• Catastrophic (−80%): [Impact on plan — does the business survive?]

SENSITIVITY
This assumption has [HIGH / MEDIUM / LOW] sensitivity.
A 10% change → [X] change in outcome.

HEDGE
• Validation: [How to test this before betting on it]
• Contingency: [Plan B if it is wrong]
• Early warning: [Leading indicator to watch — and the threshold at which to act]
```

---

## Conflict Resolutions

This family has a single member, so there were no member-vs-member conflicts.
The member did have structural defects that were repaired:

1. **Broken frontmatter.** The source carried only a name and a description that
   read as a slash-command reference (`/em -stress-test — Business Assumption
   Stress Testing`), with no triggers, version, or metadata. **Resolution (high
   confidence):** rewritten with a full description carrying strong trigger
   phrases, explicit `triggers`-style keywords embedded in the description, and
   version/metadata. The slash-command framing is dropped so the skill is
   invokable by intent rather than depending on a plugin namespace.
2. **Inherited boundary with `scenario-planning`.** The sibling skill explicitly
   excludes single-assumption testing and points here. **Resolution (high
   confidence):** the boundary is stated symmetrically from this side too, so
   whichever skill is invoked first the routing is consistent. When a request is
   ambiguous, ask the user whether they want one assumption interrogated deeply
   or several modelled together.
3. **Empty Impact column.** The source's downside table had blank impact cells
   by design (to be filled per case) but no instruction that they must be
   completed. **Resolution (high confidence):** the method now states that every
   severity level must answer the survival question explicitly — an unfilled
   downside ladder is not a finished stress test.

---

## Confidence & Unverified Claims

**High confidence.** The five-step method is internally coherent and executable
on a single stated assumption; the output format is concrete and testable. The
assumption-type patterns reflect realistic, commonly-observed failure modes in
revenue models, TAM calculations, moat claims, and hiring plans. The framing is
ethical — it surfaces unknowns rather than manufacturing fear, and it
deliberately notes the goal is not to find a reason to stop.

**Medium confidence.**

- **The downside ladder (−30 / −50 / −80%)** is a useful default spacing, not a
  calibrated scale. Some assumptions fail catastrophically at −20%; others
  tolerate −80% trivially. Set the rungs relative to the assumption's own
  variance, and always answer the survival question rather than trusting the
  percentage.
- **"Ask for the base rate"** is sound advice that is often impossible to
  follow — base rates for novel assumptions frequently do not exist. Say so
  when they don't; an honest "no comparable exists" is itself a finding.
- **Sensitivity ratings** (HIGH/MEDIUM/LOW) are only as good as the model
  behind them; a sensitivity computed on a broken model is misleading.

**Low confidence / unverifiable.** The claim that "the most dangerous
assumptions are the ones everyone agrees on" is a compelling thesis, not a
measured result — consensus can also indicate a well-established truth. The
specific worked examples (CAC doubling, churn 5%→10%, deal cycle 3→6 months)
are illustrative inputs, not analysed cases.
