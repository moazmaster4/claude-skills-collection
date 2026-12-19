---
name: plan-premortem
description: "Pre-mortem analysis of any plan before resources are committed. Extracts and rates the plan's core assumptions, maps low-confidence/high-impact vulnerabilities, traces dependency chains, tests reversibility, and sets 30/60/90-day kill switches. Use when stress-testing a plan, before committing budget or headcount, before a board or investor presentation, when a plan has multiple external dependencies, when everyone is enthusiastic about the plan, or when there is pressure to move fast and figure it out later."
license: MIT
metadata:
  version: 2.0.0
  author: consolidated from skills by Alireza Rezvani
  category: business
  domain: plan-premortem
  updated: 2026-09-17
  consolidated_from:
    - challenge
  original_command: "/em:challenge"
triggers:
  - pre-mortem
  - premortem
  - challenge this plan
  - stress test the plan
  - what's wrong with this plan
  - assumption analysis
  - vulnerability map
  - kill switch
  - plan review before committing
  - red team the plan
  - devil's advocate
---

# Plan Pre-Mortem

Systematically finds weaknesses in a plan *before reality does*. The purpose is not to kill the
plan — it is to make the plan survive contact with reality.

**Companion skill.** `executive-postmortem` runs the same discipline *after* a failure. Use this
skill before you commit; use that one after you know. The two share a 5-Whys lineage but differ in
direction: this one reasons forward from assumptions, that one backward from an outcome.

## The Core Idea

Most plans fail for predictable reasons. Not bad luck — bad assumptions. Overestimated demand.
Underestimated complexity. Dependencies nobody questioned. Timing that made sense in a spreadsheet
but not in the real world.

The pre-mortem technique: **imagine it is 12 months from now and this plan failed spectacularly.
Now work backwards. Why?**

That is not pessimism. It is how you build something that does not collapse.

---

## When to use

- Before committing significant resources to a plan.
- Before presenting to the board or investors.
- When you notice you are only hearing positive feedback about the plan.
- When the plan requires multiple external dependencies to align.
- When there is pressure to move fast and "figure it out later."
- When you feel excited about the plan. **Excitement is a signal to scrutinize harder, not less.**
  (This is the member's signature trigger and it travels with the skill.)

**Do NOT use this skill when:**

- The plan is already failing — you need a post-mortem, not a pre-mortem.
- The decision is trivially reversible and cheap. Pre-mortems have a cost; spend it where the
  commitment is real.

---

## Modes / Frameworks

One member, one framework — the modes below are the five distinct moves inside it. They are run in
order; skipping step 1 (assumption extraction) is what makes most plan reviews useless.

### Mode 1 — Assumption Extraction (from `challenge`)

Before you can test a plan, surface everything it assumes to be true. For each section of the plan:

- What has to be true for this to work?
- What are we assuming about customer behavior?
- What are we assuming about competitor response?
- What are we assuming about our own execution capability?
- What external factors does this depend on?

**Assumption categories:**

- **Market** — size, growth rate, willingness to pay, buying cycle
- **Execution** — team capacity, velocity, "no major hires needed"
- **Customer** — they have the problem, they know they have it, they will pay to solve it
- **Competitive** — incumbents will not respond, no new entrant, the moat holds
- **Financial** — burn rate, revenue timing, CAC, LTV ratios
- **Dependency** — partner will deliver, API will not change, regulations will not shift

### Mode 2 — Two-Dimensional Rating (from `challenge`)

Rate every extracted assumption on both axes. The rating is the analysis.

**Confidence (how sure are you this is true):**
- **High** — verified with data, customer conversations, market research
- **Medium** — directionally right but not validated
- **Low** — plausible but untested
- **Unknown** — we simply do not know

**Impact if wrong:**
- **Critical** — plan fails entirely
- **High** — major delay or cost overrun
- **Medium** — significant rework required
- **Low** — manageable adjustment

**Vulnerability = Low confidence × High impact.** These are not problems to ignore. They are the
bets you are making. The question is whether you are making them consciously.

### Mode 3 — Dependency Chain Mapping (from `challenge`)

Many plans fail not because any single assumption is wrong, but because several have to be right
simultaneously. Map the chain:

- Does assumption B depend on assumption A being true first?
- If the first thing goes wrong, how many downstream things break?
- What is the critical path? What has zero slack?

Identify the **weakest link** — the single assumption whose failure cascades furthest.

### Mode 4 — Reversibility Test (from `challenge`)

For each critical vulnerability: if this assumption proves wrong at month 3, what do you do?

- Can you pivot?
- Can you cut scope?
- Is money already spent?
- Are commitments already made?

**The less reversible, the more rigorously it must be validated before committing.** This is the
operational core of the skill: it converts a risk list into a pre-commitment to-do list.

### Mode 5 — Kill Switches and Hardening (from `challenge`)

Define, in advance: what would have to be true at 30/60/90 days to continue, versus kill or pivot?
Then harden — specific validations to run before proceeding, alternative approaches to consider,
and contingencies to build into the plan.

---

## Step-by-step procedure

1. **Restate the plan** in one paragraph, and the decision being asked for (approve budget? hire?
   commit to a date?). A pre-mortem without a named decision is an exercise.
2. **Extract assumptions** section by section, across the six categories. Aim for 10–25; fewer than
   10 means the plan has not been examined, more than 25 means you are listing tasks, not
   assumptions.
3. **Rate each assumption** on confidence and impact. Do it individually before discussing —
   group rating collapses to the loudest voice.
4. **Map the vulnerability matrix.** Critical risks = Low/Unknown confidence × Critical/High
   impact. These are the "act before proceeding" set.
5. **Trace the dependency chain.** Find the weakest link and the blast radius of its failure.
6. **Test reversibility** for each critical vulnerability. Classify bets as reversible or
   irreversible.
7. **Set kill switches** at 30/60/90 days: continue-if and kill/pivot-if conditions, with the
   metric each will be measured on.
8. **List hardening actions** — validations to run, alternatives to consider, contingencies to add.
9. **Deliver the report** (format below). State explicitly: which bets are being accepted
   knowingly.

---

## Output format

```
CHALLENGE REPORT: [Plan Name]

CORE ASSUMPTIONS (extracted)
1. [Assumption] — Confidence: [H/M/L/?] — Impact if wrong: [Critical/High/Medium/Low]
2. ...

VULNERABILITY MAP
Critical risks (act before proceeding):
• [#N] [Assumption] — WHY it might be wrong — WHAT breaks if it is
High risks (validate before scaling):
• ...

DEPENDENCY CHAIN
[Assumption A] → depends on → [Assumption B] → which enables → [Assumption C]
Weakest link: [X] — if this breaks, [Y] and [Z] also fail

REVERSIBILITY ASSESSMENT
• Reversible bets: [list]
• Irreversible commitments: [list — treat with extreme care]

KILL SWITCHES
What would have to be true at [30/60/90 days] to continue vs. kill/pivot?
• Continue if: ...
• Kill/pivot if: ...

HARDENING ACTIONS
1. [Specific validation to do before proceeding]
2. [Alternative approach to consider]
3. [Contingency to build into the plan]
```

---

## Challenge patterns by plan type

Use these as primers — the questions that most often go unasked for each plan shape.

**Product roadmap:** Are we building what customers will pay for, or what they said they wanted?
Does the velocity estimate reflect real team capacity or theoretical capacity? What if the anchor
feature takes 3× longer? Who owns decisions when requirements conflict?

**Go-to-market:** What is the *actual* ICP conversion rate, not the hoped-for one? How many touches
to close, and do we have the sales capacity for that? What if the first 10 deals take 3 months
instead of 1? Is "land and expand" a real motion or a hope?

**Hiring plan:** What if the key hire takes 4 months, not 6 weeks? Is the plan dependent on
retaining specific people who might leave? Does it account for ramp time (3–6 months before full
productivity)? What is the burn impact if headcount leads revenue by 6 months?

**Fundraising:** What is the fallback if the lead investor passes? Have we modeled the timeline at
6 months, not 3? What is runway at current burn if the round closes at the low end? Which
assumptions break if we raise 50% of target?

---

## The hardest questions

These are the ones people skip. Ask them last, when the room is tired of agreeing.

- "What is the bear case, not the base case?"
- "If this exact plan were run by a team we do not trust, would it work?"
- "What are we not saying out loud because it is uncomfortable?"
- "Who has incentives to make this plan sound better than it is?"
- "What would an enemy of this plan attack first?"

---

## Conflict resolutions (explicit decision rules)

Single-member family; the conflicts below are the internal tensions and corpus-boundary questions
that surfaced during consolidation.

### Conflict A — Pre-mortem here vs pre-mortem inside `executive-advisory`

The consolidated `executive-advisory` skill carries the same pre-mortem technique as one reference
mode among many (it absorbed the same source member). Two skills offering the same technique is a
real duplication risk.

**Resolution (high confidence — different jobs, keep both):** the skills serve different invocation
contexts. **Use this skill when** the task *is* the pre-mortem — the user asked for a plan
challenge, a red team, or kill switches. **Use `executive-advisory` when** the pre-mortem is one
input among several executive lenses (fundraising + hiring + board dynamics). The dedicated skill is
the deep version; the advisory skill is the routing layer. Content is aligned — both descend from
the same source — so there is no substantive contradiction to reconcile.

### Conflict B — Should the pre-mortem include the "12 months from now it failed" imaginative step?

The member's framing *is* the pre-mortem (future failure, work backwards), but the actual 5-step
framework is an assumption-audit that never explicitly requires the imaginative exercise.

**Resolution (medium confidence — use both, in this order):** the imaginative framing is the
cheap psychological trick that makes people willing to voice doubts ("we're just hypothesizing"),
and the assumption audit is the disciplined part that produces output. Start with the failure
scenario as a warm-up to unlock criticism, then run the audit. A pure assumption audit without the
framing tends to be too polite; pure storytelling without the audit produces no kill switches.

### Conflict C — "Not to kill the plan" vs. the kill-switch section

The skill says its purpose is not to kill plans, then asks for kill switches.

**Resolution (high confidence — no real conflict, but worth stating):** a kill switch is a
*conditional* exit defined in advance, which is exactly what makes the plan safe to start. Killing
a plan at the outset is a failure mode; having no way out is the other failure mode. The decision
rule: the pre-mortem should make a go decision *better informed*, and should recommend "do not
start" only when an irreversible commitment rests on a Low/Unknown-confidence assumption with
Critical impact.

---

## Confidence & unverified claims

- **High confidence:** the framework is self-contained, internally coherent, and operationally
  executable by a single advisor in one session. It makes no factual claims requiring external
  sourcing — it is a reasoning procedure.
- **Medium — "12 months" as the pre-mortem horizon.** A convention, not a rule. The right horizon
  is however long the plan takes to either prove or break its critical assumptions; for a quarterly
  plan, 12 months is too long. State the horizon explicitly in the report.
- **Medium — plan-type question sets.** The ramp-time (3–6 months), touch-count, and fundraising
  figures are practitioner heuristics from the source member, not benchmarks from any dataset. Use
  them as prompts to demand the plan's own numbers, not as substitutes.
- **Low — nothing in this skill is citable as fact.** All quantitative content is either plan-
  specific (supplied at run time) or heuristic. That is a strength for an advisory technique; do
  not present its outputs as researched findings.
