---
name: strategy-cascade-alignment
description: Cascades strategy from the boardroom to the individual contributor and detects and fixes misalignment between company goals and team execution. Covers strategy articulation testing, cascade mapping, orphan-goal detection, conflicting-goal detection, coverage-gap detection, silo identification, communication-gap analysis, and a fear-free realignment protocol. Use when teams are pulling in different directions, OKRs do not connect, departments optimize locally at company expense, strategy cannot be stated in one sentence, or the user mentions alignment, strategy cascade, silo, conflicting OKRs, orphan OKRs, or strategy communication. Triggers on strategic alignment, strategy cascade, OKR alignment, orphan OKRs, conflicting goals, silos, communication gap, department alignment, alignment checker, strategy articulation, goal cascade, misalignment, alignment score.
version: 2.0.0
category: business
domain: strategic-alignment
source-members:
  - strategic-alignment
license: MIT
---

# Strategic Alignment

Strategy fails at the cascade, not the boardroom. This skill detects
misalignment before it becomes dysfunction and builds systems that keep
strategy connected from CEO to individual contributor.

## When to Use

- Teams are pulling in different directions, or departments hit their goals
  while the company misses
- OKRs do not connect — team goals have no visible parent
- A strategy cannot be stated in one sentence, or five people give five
  different answers to "what is the company's priority?"
- Cross-functional work takes far longer than it should
- After a strategy change, M&A, or reorg, goals need re-cascading
- Installing a recurring alignment check to prevent recurrence

**Boundary with `project-management`.** That skill decides *which work* gets
done and tracks delivery risk. This skill decides whether the goals themselves
connect to strategy. The two compose: this skill validates the company
objectives that WSJF/RICE prioritization consumes.

## The Core Problem

**The further a goal gets from the strategy that created it, the less likely it
reflects the original intent.** It is the organizational telephone game, and it
happens at every level. The question is how bad it is and how to fix it.

---

## Modes / Frameworks

| Mode | Origin | Use it when |
|------|--------|-------------|
| **Six-step cascade mode** | strategic-alignment (core) | Full diagnosis: articulation → cascade → detection → silos → comms → realignment |
| **Alignment-score mode** | strategic-alignment | Quick 5-question health check on a 0–50 scale |
| **Checker mode** | `scripts/alignment_checker.py` | Automated orphan/conflict/coverage detection against JSON OKRs |
| **Playbook mode** | `references/alignment-playbook.md` | Re-cascade workshops, cross-functional OKR design, cadence by company stage |

---

## The Six-Step Cascade

### Step 1: Strategy articulation test

Before checking the cascade, check the source. Ask five people from five
different teams: **"What is the company's most important strategic priority
right now?"**

- All five give the same answer → ✅ articulation is clear
- 3–4 give similar answers → 🟡 loose alignment; clarify and communicate
- < 3 agree → 🔴 the strategy is not clear enough to cascade. **Fix this
  before fixing the cascade** — cascading an unclear strategy just distributes
  the confusion.

**Format test:** the strategy must be statable in one sentence. If leadership
needs a paragraph, teams will not internalize it.

- ❌ "We focus on product-led growth while maintaining enterprise relationships
  and expanding our international presence and investing in platform
  capabilities"
- ✅ "Win the mid-market healthcare segment in DACH before Series B"

### Step 2: Cascade mapping

Map the flow from company strategy down through every level:

```
Company level:  OKR-1, OKR-2, OKR-3
    ↓
Dept level:     Sales OKRs, Eng OKRs, Product OKRs, CS OKRs
    ↓
Team level:     Team A OKRs, Team B OKRs...
    ↓
Individual:     Personal goals / rocks
```

For each goal at every level ask: which company-level goal does this support?
If this goal is 100% achieved, how much does it move the company goal? Is the
connection direct or theoretical?

### Step 3: Alignment detection — three failure patterns

**Orphan goals** — team or individual goals that connect to no company goal.
- Symptom: "We've been working on this for a quarter and nobody above us seems
  to care."
- Root cause: goals set bottom-up or carried from last quarter without
  reconciling to current company OKRs.
- Fix: connect or cut. Every goal needs a parent.

**Conflicting goals** — two teams' goals, when both succeed, create a worse
outcome.
- Classic: Sales is measured on volume contracts, CS on satisfaction scores.
  Sales closes bad-fit customers; CS scores tank.
- Fix: cross-functional OKR review *before* the quarter begins; shared metrics
  where teams interact.

**Coverage gaps** — the company has 3 OKRs; 5 teams support OKR-1, 2 support
OKR-2, 0 support OKR-3.
- Symptom: company OKR-3 consistently misses because nobody owns it.
- Fix: explicit ownership assignment. If no team owns a company OKR, it will
  not happen.

`scripts/alignment_checker.py` detects all three automatically against
JSON-formatted OKRs (`--sample` shows the expected input shape).

### Step 4: Silo identification

Silos exist when teams optimize local metrics at company expense.

**Signals:** a department consistently hits its goals while the company misses ·
teams do not know what other teams are working on · "that's not our problem" is
common · escalations only flow up while coordination never flows sideways ·
data is not shared between dependent teams.

**Root causes:** incentive misalignment (rewarded for local metrics) · no shared
goals (teams that share a goal coordinate; teams that don't, drift) · no shared
language (engineering does not understand sales metrics, sales does not
understand technical debt) · geography and time zones.

**Measurement:** how often do teams request from each other vs proceed
independently? How long does a cross-functional issue take to resolve? Can a
team member describe an adjacent team's current priorities?

### Step 5: Communication gap analysis

What the CEO says is not what teams hear, and the gap grows with company size.

**Message decay model:** CEO communicates at an all-hands → managers filter
through their lens → teams receive a modified version → individuals interpret
further.

**Gap sources:** ambiguity (strategy stated too high to constrain
interpretation) · frequency (one all-hands a quarter is not enough repetition to
change behavior) · medium mismatch (a long written doc for teams that respond to
visual communication) · trust deficit ("we've heard this before").

**Detection:** run the Step 1 articulation test at all levels; compare what
leadership thinks it communicated against what teams say they heard; survey
"What changed about how you work since the last strategy update?"

### Step 6: Realignment protocol

How to fix misalignment without calling it a "realignment" — that word creates
fear.

**6a — Don't start with what's wrong.** Starting with "here's our misalignment"
creates defensiveness. Start with "here's where we're heading and I want to
make sure we're connected."

**6b — Re-cascade in a workshop, not a memo.** Get company-level OKR owners and
department leads in a room and map the connections together. Documents do not
create alignment; shared construction does.

**6c — Fix incentives before fixing goals.** If department heads are rewarded
for local metrics that conflict with company goals, no amount of goal-setting
helps. The incentive structure must change first.

**6d — Install a quarterly alignment check** to prevent recurrence — the cadence
is in `references/alignment-playbook.md`.

---

## Alignment Score

Quick health check. Score each area 0–10:

| Area | Question |
|------|----------|
| Strategy clarity | Can 5 people from different teams state the strategy consistently? |
| Cascade completeness | Do all team goals connect to company goals? |
| Conflict detection | Have cross-team OKR conflicts been reviewed and resolved? |
| Coverage | Does each company OKR have explicit team ownership? |
| Communication | Do teams' behaviors reflect the strategy, not just stated understanding? |

**Total: __ / 50** — 45–50 Excellent, maintain the system · 35–44 Good, address
specific weak areas · 20–34 Misalignment is costing you, immediate attention ·
< 20 Strategic drift, treat as a crisis.

---

## Key Questions and Red Flags

**Questions:** Ask the newest team member what the company's most important
goal is. Which company OKR does your team's top priority support — can you
trace the connection? When Team A and Team B both hit their goals, does the
company always win? What changed in how your team works since the last strategy
update? Name a decision made last week that was influenced by the company
strategy.

**Red flags:** teams consistently hit goals while the company misses targets ·
cross-functional projects take 3× longer than expected · strategy updates
quarterly but team priorities don't change · "that's a leadership problem, not
our problem" · new initiatives announced without connecting them to existing
OKRs · department heads optimizing for headcount or budget rather than company
outcomes.

---

## Integration with Other Roles

| When... | Work with... | To... |
|---------|-------------|-------|
| New strategy is set | CEO + COO | Cascade into quarterly rocks before announcing |
| OKR cycle starts | COO | Run the cross-team conflict check before finalizing |
| A team consistently misses goals | CHRO | Diagnose: capability gap or alignment gap? |
| A silo is identified | COO | Design shared metrics or cross-functional OKRs |
| Post-M&A | CEO + culture lead | Detect strategy conflicts between merged entities |

---

## Tools

```bash
python scripts/alignment_checker.py                  # Run with sample data
python scripts/alignment_checker.py --file my_okrs.json
python scripts/alignment_checker.py --sample         # Print the expected JSON format
```

`references/alignment-playbook.md` covers the one-page strategy filter, the
cascade workshop format and cascade rules, the telephone-game problem and how to
beat it, cross-functional OKR design with shared ownership, the alignment check
cadence (quarterly / monthly / weekly), and common misalignment patterns broken
down by company stage (Seed < 20 people, early growth 20–60, scaling 60–200,
large 200+).

---

## Conflict Resolutions

This family has a single member, so there were no member-vs-member conflicts.
Two internal tensions were identified and resolved:

1. **Step 6a vs Step 6c ordering.** Step 6a says don't start with what's wrong;
   Step 6c says fix incentives before goals — but incentive problems *are* a
   form of "what's wrong." **Resolution (high confidence):** keep both, with the
   sequencing explicit. 6a governs *messaging* (open with the destination, not
   the accusation) while 6c governs *sequence of intervention* (structural
   incentive change precedes goal re-setting). They operate on different axes —
   how you open the conversation vs what you change first — so both are
   conditionally true and are now labelled accordingly.
2. **Communication vs behavior as the evidence.** The articulation test scores
   *stated understanding*, while Step 5's detection asks whether *behaviour*
   changed, and the scorecard carries both as separate rows.
   **Resolution (high confidence):** keep both, because stated understanding
   and actual behaviour genuinely diverge — teams can parrot a strategy and
   still make locally-optimized decisions. The scorecard keeps them as distinct
   measurements rather than averaging them, which preserves the diagnostic
   signal.

---

## Confidence & Unverified Claims

**High confidence.** The failure taxonomy (orphan / conflicting / coverage
gap), the silo signals, the message-decay model, and the realignment protocol
form a coherent, executable diagnostic. The alignment checker was run during
consolidation and produces a sample OKR structure plus orphan/conflict/coverage
analysis. The advice is ethical: it is transparent about its methods and does
not rely on manipulation.

**Medium confidence.**

- **The alignment score bands** (45–50 / 35–44 / 20–34 / < 20) are judgment
  calls about what constitutes a crisis, not validated thresholds. Treat the
  number as a conversation starter and trend it over time rather than reading
  any single score as definitive.
- **"Ask five people from five teams"** is a sound qualitative method, but five
  responses is a thin sample in a large organization — supplement with a
  broader survey before declaring a strategy unclear.
- **Stage-specific patterns** in the playbook are pattern observations, not
  data; a 60-person company and a 200-person company can have very different
  failure modes than the playbook suggests.

**Low confidence / unverifiable.** The claim that "strategy fails at the
cascade, not the boardroom" is a thesis, not a finding — it is a useful
framing, but strategy failure has many origins (bad strategy, no strategy,
wrong market) that this skill does not diagnose. If the articulation test
returns < 3 agreeing, consider that the strategy itself may be wrong before
assuming it is merely poorly communicated.
