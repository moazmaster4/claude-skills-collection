---
name: scenario-planning
description: Cross-functional what-if modeling for cascading, multi-variable scenarios. Models compound adversity across all business functions simultaneously — how one problem triggers the next. Use when facing complex risk scenarios, strategic decisions with major downside, contingency planning, crisis preparation, or when the user asks "what if X AND Y both happen?" Triggers on scenario planning, war room, what-if analysis, risk modeling, cascading effects, compound risk, adversity planning, contingency planning, crisis planning, multi-variable scenario, pre-mortem, cascade mapping, early warning signals, hedging strategy.
version: 2.0.0
category: business
domain: strategic-planning
source-members:
  - scenario-war-room
license: MIT
---

# Scenario Planning — Multi-Variable Cascade Modeling

Model cascading what-if scenarios across all business functions. Not
single-assumption stress tests — compound adversity that shows how one problem
creates the next.

## When to Use

- The user faces two or three risks that could hit together and wants to know
  the combined effect
- A strategic decision carries major downside that needs quantifying before
  committing
- The team needs hedges and trigger points now, before a scenario materializes
- A pre-mortem or crisis-planning session is required

**Boundary with `assumption-stress-test`.** That skill breaks *one* assumption
deeply (counter-evidence, downside ladder, sensitivity, hedge). This skill
models *2–3 variables hitting together* and the cascade between them. Use
`assumption-stress-test` when the question is "is this number real?"; use this
skill when the question is "what happens if several things go wrong at once?"
Both produce hedges — that is complementary, not duplicative.

## What This Is Not

- Not a single-assumption stress test (`assumption-stress-test`)
- Not financial modeling only — every function gets modeled
- Not worst-case-only — three severity levels are modeled
- Not paralysis by analysis — outputs concrete hedges and triggers

---

## Modes / Frameworks

| Mode | Origin | Use it when |
|------|--------|-------------|
| **6-step cascade model** | scenario-war-room (core) | The default: variables → domain impact → cascade → severity → triggers → hedges |
| **Shell scenario mode** | references/scenario-planning.md | Building structured alternative futures (2×2) rather than a single cascade chain |
| **Pre-mortem mode** | references/scenario-planning.md | Generating the failure narrative before the decision is made |
| **Monte-carlo-thinking mode** | references/scenario-planning.md | Reasoning about distributions and probability ranges without a simulation engine |
| **Modeler mode** | scripts/scenario_modeler.py | Running a structured cascade model interactively or on sample data |

---

## The 6-Step Cascade Model

### Step 1: Define scenario variables (max 3)

State each variable with what changes (specific, quantified), probability, and
timeline.

```
Variable A: Top customer (28% ARR) gives 60-day termination notice
  Probability: 15% | Timeline: Within 90 days

Variable B: Series A fundraise delayed 6 months beyond target close
  Probability: 25% | Timeline: Q3

Variable C: Lead engineer resigns
  Probability: 20% | Timeline: Unknown
```

More than 3 variables is noise — you cannot meaningfully prepare for
five-variable collapse. Model the 3 that actually worry the team.

### Step 2: Domain impact mapping

For each variable, each relevant role models the impact:

| Domain | Owner | Models |
|--------|-------|--------|
| Cash & runway | CFO | Burn impact, runway change, bridge options |
| Revenue | CRO | ARR gap, churn cascade risk, pipeline |
| Product | CPO | Roadmap impact, PMF risk |
| Engineering | CTO | Velocity impact, key person risk |
| People | CHRO | Attrition cascade, hiring freeze implications |
| Operations | COO | Capacity, OKR impact, process risk |
| Security | CISO | Compliance timeline risk |
| Market | CMO | CAC impact, competitive exposure |

### Step 3: Cascade effect mapping (the core)

Show how Variable A triggers consequences in domains that trigger Variable B's
effects. Name the cascade explicitly and mark where it can be interrupted.

```
TRIGGER: Customer churn ($560K ARR)
  ↓
CFO: Runway drops 14 → 8 months
  ↓
CHRO: Hiring freeze; retention risk rises (morale hit)
  ↓
CTO: 3 open engineering reqs frozen; roadmap slips
  ↓
CPO: Q4 feature launch delayed → customer retention risk
  ↓
CRO: NRR drops; reduced account velocity → more churn risk
  ↓
CFO: [Secondary cascade — potential death spiral if not interrupted]
```

### Step 4: Severity matrix

| Scenario | Definition | Recovery |
|----------|------------|---------|
| **Base** | One variable hits; others don't | Manageable with a plan |
| **Stress** | Two variables hit simultaneously | Requires significant response |
| **Severe** | All variables hit; full cascade | Existential; requires board intervention |

For each level state runway impact, ARR impact, headcount impact, and the
timeline to an unacceptable state (the trigger point).

### Step 5: Trigger points (early warning signals)

Define the measurable signal that tells you a scenario is unfolding *before* it
is confirmed:

```
Trigger for customer churn risk:
  - Sponsor goes dark for > 3 weeks
  - Usage drops > 25% MoM
  - No Q1 QBR confirmed by Dec 1

Trigger for fundraise delay:
  - < 3 term sheets after 60 days of process
  - Lead investor requests > 30-day extension on diligence
  - A competitor raises at a lower valuation (market signal)

Trigger for engineering attrition:
  - Glassdoor activity from the engineering team
  - 2+ referral interview requests from engineers
  - An above-market counter was required in the last 3 months
```

### Step 6: Hedging strategies

For each scenario, define actions to take **now** that reduce impact if the
scenario materializes:

| Hedge | Cost | Impact | Owner | Deadline |
|-------|------|--------|-------|---------|
| Establish $500K credit line | $5K/yr | Buys 3 months if churn hits | CFO | 60 days |
| 12-month retention bonus for 3 key engineers | $90K | Locks team through fundraise | CHRO | 30 days |
| Diversify to < 20% revenue concentration per customer | Sales effort | Reduces single-customer risk | CRO | 2 quarters |
| Compress fundraise timeline, run a parallel process | CEO time | Closes before runways merge | CEO | Immediate |

---

## Output Format

Every session produces:

```
SCENARIO: [Name]
Variables: [A, B, C]
Most likely path: [which combination actually plays out, with probability]

SEVERITY LEVELS
Base (A only):   [runway/ARR impact] — recovery: [X actions]
Stress (A+B):    [runway/ARR impact] — recovery: [X actions]
Severe (A+B+C):  [runway/ARR impact] — existential risk: [yes/no]

CASCADE MAP
[A → domain impact → B trigger → domain impact → end state]

EARLY WARNING SIGNALS
- [Signal 1 → which scenario it indicates]
- [Signal 2 → which scenario it indicates]
- [Signal 3 → which scenario it indicates]

HEDGES (take these actions now)
1. [Action] — cost: $X — impact: [what it buys] — owner: [role] — deadline: [date]
2. [Action] — cost: $X — impact: [what it buys] — owner: [role] — deadline: [date]
3. [Action] — cost: $X — impact: [what it buys] — owner: [role] — deadline: [date]

RECOMMENDED DECISION
[One paragraph. What to do, in what order, and why.]
```

---

## Rules for Good Sessions

- **Max 3 variables.** More is noise, not rigor.
- **Quantify or estimate.** "Revenue drops" is useless; "$420K ARR at risk over
  60 days" is usable. Use ranges when uncertain.
- **Don't stop at first-order effects.** The damage is always in the cascade,
  not the initial hit.
- **Model recovery, not just impact.** Every scenario needs a "what we do" path.
- **Separate base case from sensitivity.** Don't conflate "what probably
  happens" with "what could happen."
- **Don't over-model.** 3–4 scenarios per planning cycle is the right number.
  More creates analysis paralysis.

---

## Common Scenarios by Stage

- **Seed:** co-founder leaves + product misses launch; funding runs out + bridge
  terms unfavorable
- **Series A:** miss ARR target + fundraise delayed; key customer churns +
  competitor raises
- **Series B:** market contraction + burn multiple spikes; lead investor wants
  a pivot + the team resists

## Integration with C-Suite Roles

| Scenario Type | Primary Roles | Cascade To |
|--------------|---------------|------------|
| Revenue miss | CRO, CFO | CMO (pipeline), COO (cuts), CHRO (layoffs) |
| Key person departure | CHRO, COO | CTO (if eng), CRO (if sales) |
| Fundraise failure | CFO, CEO | COO (runway extension), CHRO (hiring freeze) |
| Security breach | CISO, CTO | CEO (comms), CFO (cost), CRO (customer impact) |
| Market shift | CEO, CPO | CMO (repositioning), CRO (new segments) |
| Competitor move | CMO, CRO | CPO (roadmap response), CEO (strategy) |

---

## Tools

```bash
python scripts/scenario_modeler.py     # Interactive cascade builder with sample scenario
python scripts/scenario_modeler.py -i  # Guided custom scenario
```

`references/scenario-planning.md` covers Shell's scenario methodology (adapted
for startups, including the 2×2), mental Monte Carlo heuristics, pre-mortem
facilitation and prompt variants, cascade mapping formats and common cascade
patterns, trigger-based contingency design, and how many scenarios to model
before the exercise stops paying for itself.

---

## Conflict Resolutions

This family has a single member, so there were no member-vs-member conflicts.
Two boundary questions were resolved:

1. **Overlap with `assumption-stress-test`.** This skill's own framing draws an
   explicit line ("Not a single-assumption stress test"). **Resolution (high
   confidence):** the boundary is real and both survive as separate skills. The
   decision rule: single assumption, depth-first → `assumption-stress-test`;
   two-to-three variables, cascade-first → this skill. When a user's request is
   ambiguous, ask which they want rather than silently picking.
2. **Probability estimates on variables.** The model asks for point
   probabilities (15%, 25%) on events that are genuinely uncertain.
   **Resolution (medium confidence):** keep the point estimate as a
   *conversation forcing device* — the value is in making the team commit to a
   number and defend it, not in the number's accuracy. The output should state
   probability as an estimate, and severity decisions should not hinge on
   precision that is not there. This is the Monte-carlo-thinking mode's
   explicit guidance (reason in ranges).

---

## Confidence & Unverified Claims

**High confidence.** The 6-step cascade model is internally coherent and
executable as written; the severity ladder (base/stress/severe) and the
output format are concrete and testable. The modeler script was executed during
consolidation and runs correctly on its sample scenario.

**Medium confidence.**

- **Domain-to-owner mapping** (CFO owns cash, CHRO owns people, etc.) is a
  sensible default for a venture-backed startup and breaks down in flatter or
  non-startup organizations. Map to actual roles rather than titles.
- **The hedge examples** (credit line cost $5K/yr, retention bonus $90K) are
  illustrative figures from the source skill, not researched costs.
- **"3–4 scenarios per planning cycle"** is a judgment call about diminishing
  returns, not a validated finding.

**Low confidence / unverifiable.** The stage-specific scenarios (Seed / Series
A / Series B) are pattern observations, not data. The cascade chain in the
worked example is a plausible narrative, not a forecast.
