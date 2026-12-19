---
name: backlog-sprint-management
description: "Product Owner toolkit for backlog management and sprint execution in Scrum. Use when the user asks to write or review user stories, write acceptance criteria (Given-When-Then), apply or validate INVEST criteria, break down epics into sprint-sized stories, split oversized stories, estimate story points, prioritize or order a backlog, plan a sprint, calculate sprint capacity or velocity-adjusted commitment, decide committed vs stretch vs buffer, run backlog refinement/grooming, track velocity, commitment reliability, carryover or burndown, define a Definition of Done, or act as product owner on a Scrum team. Includes a Python user-story generator and sprint loader."
license: MIT
metadata:
  version: 3.0.0
  author: Alireza Rezvani (consolidated from agile-product-owner)
  category: product
  domain: product-management
  engineering-family: backlog-sprint-management
  consolidated-from:
    - agile-product-owner
  updated: 2026-09-19
  python-tools: scripts/user_story_generator.py
  reference-docs: references/user-story-templates.md, references/sprint-planning-guide.md
  template-assets: assets/user_story_template.md, assets/sprint_planning_template.md, assets/sample_backlog.json
  tech-stack: scrum, product-ownership, user-stories, INVEST, story-points, given-when-then, WSJF
---

# Backlog & Sprint Management

Product Owner skill for the Scrum backlog: writing user stories, acceptance
criteria, epic breakdown, prioritization, and sprint loading. The load-bearing
value is the commitment math and the INVEST/Given-When-Then discipline applied
*inside* the workflows rather than offered as advice; the `references/` directory
carries the template library and ceremony detail, and `scripts/user_story_generator.py`
turns an epic JSON fixture into INVEST-checked stories plus a capacity-bounded
sprint plan.

This skill consolidates the former `agile-product-owner` skill (single-member
family). It is fully self-contained — every script, reference, template, and
fixture it needs lives under this directory.

---

## Scope boundary with the sibling skill

The adjacent `agile-coaching` skill (consolidated from `scrum-master`) owns the
**Scrum Master** side: probabilistic velocity forecasting, sprint health scoring,
retrospective facilitation, team maturity, psychological safety, impediment
resolution. This skill owns the **Product Owner** side: what goes in the backlog,
how it is written, how it is ordered, and how much of it enters the sprint.

| Question | Owner |
|----------|-------|
| Is this story well written and small enough? | backlog-sprint-management |
| What is the sprint goal and which stories serve it? | backlog-sprint-management |
| How much can we safely commit to? | backlog-sprint-management (this skill's capacity math) |
| Will we actually finish what we committed to, probabilistically? | agile-coaching |
| How do we run the retrospective well? | agile-coaching |
| Is the team healthy / mature enough for this commitment? | agile-coaching |

Both skills compute capacity. Use this one when ordering the backlog and
selecting stories; use `agile-coaching` when forecasting whether a commitment is
deliverable from historical flow data. When the two disagree, treat
`agile-coaching`'s forecast as the check on this skill's plan.

**Not for:** Kanban-only workflows, waterfall project planning, general task
management, and scaled frameworks (SAFe, LeSS) without adaptation. WSJF is
included for epic-level ordering and is the one technique here that transfers
most readily to scaled contexts.

---

## When to use

Trigger on any of these:

- Writing or reviewing a user story (any type: feature, improvement, bug fix,
  integration, enabler)
- Writing acceptance criteria, or being handed criteria that are vague or
  implementation-bound
- Checking INVEST compliance, or a story that fails one of the six criteria
- Breaking down an epic; splitting a story that is too large
- Estimating in story points; explaining or calibrating the Fibonacci scale
- Ordering or prioritizing a backlog; deciding priority levels
- Planning a sprint: capacity, commitment, stretch, buffer
- Calculating velocity and turning it into a safe commitment
- Backlog refinement / grooming readiness checks
- Tracking sprint health: commitment reliability, carryover, scope change,
  burndown patterns
- Defining or tightening a Definition of Done

---

## What makes this skill different

- **Commitment math that is internally consistent.** Buffer is deducted first,
  then the 80-85% commitment band is applied to what remains. The parent skill
  taught 80-85% committed, 80-90% committed, and "plan to 26-29 points" off a
  28.8 average (90-100%) in three different places; all three are now one rule.
- **Acceptance criteria scaled by story size.** Minimum AC counts map to story
  points, so large items cannot slip through under-specified.
- **Weighted prioritization that is actually runnable.** The 40/30/15/15 weights
  plus a stated 1-5 scale and combination formula, instead of weights alone.
- **Six systematic split techniques** (the parent skill's summary said five while
  its own table listed six).
- **INVEST validation as a workflow step**, not a side note — every story and
  every sprint load ends with a validation gate.
- **A generator that flags its own drafts.** Generated acceptance criteria are
  marked DRAFT with placeholders where a measured target is required, so output
  is never mistaken for finished specification.

---

## Modes / Frameworks

Five modes. Each is credited to its source in the parent skill and is selected by
the job at hand; they are sequential in the normal PO cycle but each can be
entered independently.

### Mode 1 — Story Authoring (INVEST + Given-When-Then)

*Source: agile-product-owner, "User Story Generation Workflow" and
"Acceptance Criteria Patterns".*

Produces INVEST-compliant stories with testable acceptance criteria. Use for any
new or rewritten story.

### Mode 2 — Epic Breakdown

*Source: agile-product-owner, "Epic Breakdown Workflow" and "Splitting
Techniques".*

Turns one epic into sprint-sized stories via six named split patterns, then
checks that every result delivers standalone value.

### Mode 3 — Sprint Loading

*Source: agile-product-owner, "Sprint Planning Workflow" and "Capacity
Calculation".*

Converts average velocity and team availability into an adjusted capacity, then a
committed / stretch / deferred split that never exceeds capacity minus buffer.

### Mode 4 — Backlog Prioritization

*Source: agile-product-owner, "Backlog Prioritization" (weighted factors) and
"WSJF" from `references/sprint-planning-guide.md`.*

Two complementary methods — see the conflict resolution below for which to use
when.

### Mode 5 — Sprint Health & Metrics

*Source: agile-product-owner, "Sprint Metrics", "Velocity Tracking", "Burndown
Chart", and "Definition of Done".*

Diagnoses a sprint already in flight or just closed: velocity stability,
commitment reliability, carryover, scope change, burndown shape.

---

## Conflict resolutions

Found during consolidation within the single parent skill (the family has one
member, so all conflicts are internal inconsistencies). Each resolution is
labelled with confidence.

| # | Conflict | Resolution | Confidence |
|---|----------|------------|------------|
| C1 | Commitment band stated three ways: 80-85% (SKILL.md + planning guide), 80-90% with 10-20% stretch (user-story-templates.md), and "plan for 26-29 points committed" off a 28.8 average (planning guide velocity example, i.e. 90-100%). | One band: buffer 5-10% deducted first (0% for greenfield with no support load); committed = 80-85% of what remains; stretch fills the remainder of committable. The 26-29 point example is corrected to 23-25 committed + 3-4 stretch. The 80-85% figure is authoritative because it is the one the skill's own antipattern table enforces ("100% capacity: no buffer for unknowns → plan 80-85%"). | **High** |
| C2 | "Five concrete split patterns" in the summary vs six rows in the splitting table. | Six retained (`by platform` was silently dropped from the summary). Superset wins; a summary undercounting its own table is a defect, not a preference. | **High** |
| C3 | Two capacity formulas given without a selection rule: full `(members × days × hours × focus) ÷ hours-per-point`, and simplified `velocity × availability`. | Both kept with an explicit rule: use the full formula only when the team has **no** velocity history (fewer than 3 sprints) *and* can defend a hours-per-story-point figure; otherwise use the simplified formula. Rationale: an undefended hours-per-point constant produces false precision worse than a blunt availability factor. | **Medium** |
| C4 | Weighted factors (40/30/15/15) vs WSJF presented side by side as competing prioritization methods. | Both kept as conditionally true: weighted factors for **individual stories within a 1-3 sprint horizon**; WSJF for **epics and features** where cost of delay and duration dominate. Also fixed: the weighted model had no scale or combination rule, so it could not produce comparable scores — added a 1-5 scale and `Score = 0.40V + 0.30I + 0.15R + 0.15E`. | **Medium** |
| C5 | Buffer rules listed as three parallel percentages (80-85% + 10-15% + 5-10% = 95-110% of capacity). | Buffer is deducted from adjusted capacity *first*; the commitment band applies to the remainder. This makes the three levels arithmetically coherent and matches the skill's own worked example (capacity 27 → 23 committed + 4 stretch + 0 buffer). | **High** |
| C6 | `not_for` excludes Kanban-only workflows, but the skill carries lead time, cycle time, and throughput — Kanban flow metrics. | Scope kept: the skill remains Scrum-oriented. Flow metrics are retained as **diagnostics only** (they measure delivery health in any framework) and are explicitly labelled as such, not as a bridge to Kanban practice. | **Medium** |
| C7 | Generator emitted blanket "Should complete within 2 seconds" for every story and "As a End User" grammar, and its sprint mode filled to 100% of capacity with no buffer while placing the same story in both committed and stretch. | All four defects fixed in the consolidated script (see "Tool fixes" below). The skill's teaching is authoritative over the tool; the tool now matches the teaching. | **High** |

---

## Step-by-step procedure

### Mode 1 — Story Authoring

1. Identify the persona (who benefits). Pull from the persona library in
   `references/user-story-templates.md` if none is given.
2. Define the action or capability needed.
3. Articulate the benefit or value in the "so that" clause.
4. Select the story type and its template (feature, improvement, bug fix,
   integration, enabler).
5. Write acceptance criteria in Given-When-Then, scaled to story size per the
   minimum-AC table. Include at least one unhappy path.
6. Estimate story points on the Fibonacci scale (1, 2, 3, 5, 8, 13, 21).
7. Validate against all six INVEST criteria; fix failures using the
   INVEST failure-pattern table.
8. **Gate:** story passes all six INVEST criteria, every acceptance criterion is
   testable, and the "so that" clause names a benefit, not a feature.

### Mode 2 — Epic Breakdown

1. Define the epic's scope and success criteria.
2. Identify every persona affected by the epic.
3. List the capabilities needed by each persona.
4. Group capabilities into logical stories.
5. Validate each story is ≤8 points; if not, split using one of the six
   techniques (workflow step, persona, data type, operation, platform,
   happy-path-first).
6. Identify dependencies between the resulting stories.
7. Sequence stories for incremental delivery.
8. **Gate:** each story delivers standalone value; the story set covers the
   epic scope; no story exceeds 8 points without an approved reason.

### Mode 3 — Sprint Loading

1. Compute average velocity from the last 3-5 sprints.
2. Determine the availability factor from PTO, holidays, on-call, and release
   load.
3. Compute **adjusted capacity = average velocity × availability factor**.
4. Deduct the buffer: 5-10% for teams carrying support load, 0% for greenfield
   teams with none.
5. Compute the committed ceiling = 80-85% of committable capacity. Use 85% only
   if the last three sprints delivered >85% of commitment.
6. Select stories from the prioritized backlog in priority order until the
   committed ceiling is reached.
7. Fill stretch to the remainder of committable capacity. Stretch must be
   genuinely optional — dropping it is not a failure.
8. Record deferred items for the next refinement.
9. Identify dependencies and risks; break complex stories into tasks.
10. **Gate:** committed points ≤ committed ceiling; every committed story has
    acceptance criteria; committed + stretch ≤ capacity − buffer.

### Mode 4 — Backlog Prioritization

1. Assign a priority level (Critical / High / Medium / Low) using the
   definitions and SLAs in `references/sprint-planning-guide.md`.
2. For story-level ordering, score each item on the 1-5 scale across business
   value, user impact, risk, and effort, then apply the 40/30/15/15 weights.
3. For epic-level ordering, compute WSJF = Cost of Delay ÷ Job Duration, where
   Cost of Delay = user-business value + time criticality + risk reduction.
4. Place items into the backlog sections (Sprint Backlog, Ready, Grooming,
   Icebox, Archive) and apply the matching review frequency.
5. **Gate:** the ordering is reproducible — a second rater given the same inputs
   reaches a close score. If not, the criteria were too vague.

### Mode 5 — Sprint Health & Metrics

1. Compute velocity and check stability (target ±10%).
2. Compute commitment reliability (target >85%), scope change (<10%), carryover
   (<15%), and bug ratio (<20%).
3. Read the burndown shape against the pattern table and take the matching
   action.
4. If commitment reliability is consistently below 85%, the commitment band was
   violated — return to Mode 3 with a lower availability factor.
5. **Gate:** at most 2-3 improvement actions result, each with an owner and a due
   date.

---

## Output format

Two fill-in templates are provided; use them verbatim so downstream tooling can
parse the result.

- **`assets/user_story_template.md`** — one story: story info table, narrative,
  three acceptance-criteria scenarios (happy path, alternative path, edge/error),
  notes, Definition of Done checklist.
- **`assets/sprint_planning_template.md`** — one sprint: sprint info, sprint goal,
  team capacity table, selected stories with priorities, dependencies, risks,
  Definition of Done, ceremonies.

Story priority in both templates uses **Must Have / Should Have / Nice to Have**
(MoSCoW) at the sprint-document level, while the backlog and the generator use
**Critical / High / Medium / Low**. The two vocabularies are intentional and
non-conflicting: MoSCoW expresses commitment intent inside a signed sprint plan;
Critical/High/Medium/Low expresses backlog ordering across sprints. Map
Critical→Must Have, High→Must Have, Medium→Should Have, Low→Nice to Have.

### Generator sample output

```
USER STORY: USE-END-001
========================================
Title: View Key Metrics And Kpis
Type: story
Priority: LOW
Points: 2

Story:
As an End User, I want to view key metrics and kpis so that I can make data-driven decisions

Acceptance Criteria (DRAFT - confirm each with the team):
  1. Given the user has access, When they view key metrics and kpis, Then the view key metrics and kpis is successfully completed
  2. Should validate input before processing and reject invalid input inline
  3. Must show a clear, actionable error message when the action fails
  4. Should complete within the agreed performance budget [DRAFT: set a measured target]
  5. Must be operable via keyboard navigation [DRAFT: confirm with a11y requirements]
  6. Should not expose sensitive data in URLs, logs, or responses
  7. Given an unsupported or edge-case input, When the user submits it, Then the system degrades gracefully with a stated message

INVEST Checklist:
  PASS  Independent
  PASS  Negotiable
  PASS  Valuable
  PASS  Estimable
  PASS  Small
  PASS  Testable
```

```
============================================================
SPRINT LOADING
============================================================
Sprint Capacity:        27 points
Buffer (unplanned):     3 points
Committed ceiling:      20 points (85% of committable)
Stretch ceiling:        4 points
Committed:              19 points (70.4% of capacity)
Stories:                6 committed + 1 stretch + 13 deferred
```

Committed utilization lands below the ceiling whenever the greedy fill cannot
place the next story without exceeding it — that is correct behaviour, not a bug:
report the shortfall and either split a deferred story to fit or accept the
slack.

---

## Tools

### `scripts/user_story_generator.py`

```bash
# Break the sample epic into INVEST-checked stories
python3 scripts/user_story_generator.py

# Break your own epic fixture
python3 scripts/user_story_generator.py --epic path/to/epic.json

# Load a sprint at a given adjusted capacity
python3 scripts/user_story_generator.py sprint 27

# Greenfield team: no support buffer
python3 scripts/user_story_generator.py sprint 27 --buffer-pct 0

# Machine-readable output for downstream tooling
python3 scripts/user_story_generator.py sprint 27 --json
```

The fixture format (see `assets/sample_backlog.json`):

```json
{
  "name": "User Dashboard",
  "description": "...",
  "personas": ["end_user", "power_user", "admin"],
  "scope": ["View key metrics and KPIs", "..."],
  "technical_requirements": ["Implement caching for dashboard performance"]
}
```

### Tool fixes applied during consolidation

The parent skill's generator was a demo artifact with four defects that
contradicted the skill's own teaching. All are fixed:

1. **Duplicate-looking stories.** Two personas given the same capability received
   colliding IDs (`USE-001` twice) and identical titles, so the backlog appeared
   to contain duplicates. IDs are now persona-scoped (`USE-END-001`,
   `USE-PWR-001`).
2. **100% utilization.** Sprint mode filled to full capacity with no buffer,
   violating the 80-85% band the skill teaches. Loading now reserves the buffer
   first and caps committed and stretch separately.
3. **Same story in two buckets.** Stretch selection could admit a story already
   committed (the two copies of each persona-collided story split across
   buckets). Committed, stretch, and deferred are now disjoint, with leftovers
   surfaced as deferred.
4. **Junk in generated detail.** Enabler IDs used the character length of the
   requirement string (`USE-E33`); estimates skipped 2 and 5 on a Fibonacci
   scale; the article was wrong ("As a End User"); performance criteria were a
   blanket "within 2 seconds". Fixed to sequential enabler IDs, Fibonacci
   snapping, correct articles, and DRAFT-marked performance and accessibility
   placeholders.

Generated acceptance criteria are drafts. The performance and accessibility lines
carry explicit `[DRAFT]` markers because no generator can know a story's real
performance budget or accessibility obligations — always replace them with
measured, agreed targets before the story enters a sprint.

### Known tool limitations

- **Priority assignment is keyword heuristic only.** On the sample fixture it
  classifies 18 of 20 stories as LOW, because the keywords that would mark a
  story High or Critical are absent. Treat generated priorities as a placeholder
  ordering, then apply Mode 4's weighted scoring before the story is committed.
- **Estimates are keyword heuristic only.** They snap to Fibonacci but carry no
  knowledge of the actual codebase. Use them to start a planning-poker
  conversation, never to replace it.
- **Narratives are generic.** The benefit clause is selected from a small
  keyword-to-benefit map. A PO should rewrite "so that" clauses in the domain
  language of the actual users.
- **Capacity fill is greedy by priority then ascending size.** That maximizes
  story count within the ceiling but can leave a gap no remaining story fits.
  When the shortfall matters, split a deferred story to fill it.

---

## Confidence & unverified claims

- **High confidence:** the commitment band, buffer ordering, INVEST framework,
  Given-When-Then patterns, minimum-AC-by-size table, Fibonacci scale, six split
  techniques, readiness criteria, and sprint metric targets. All are standard,
  long-established Scrum practice, internally coherent after the corrections in
  C1, C2, and C5, and not contradicted by the sibling `agile-coaching` skill.
- **Medium confidence:** the capacity formula selection rule (C3) and the
  weighted-vs-WSJF division of labour (C4). Both are reasonable operating rules,
  but neither is a canonical industry standard — treat them as this skill's
  stated convention rather than received wisdom.
- **Medium confidence, verify before external quoting:** WSJF provenance. The
  parent guide called it "SAFe's WSJF"; the method was popularized by Don
  Reinertsen (*The Principles of Product Development Flow*, 2009) and SAFe
  subsequently adopted and simplified it. A web search during consolidation
  returned no citable sources, so this rests on background knowledge — confirm
  against Reinertsen's book or scaledagileframework.com before citing it.
- **Convention, not fact:** the ≤8 point threshold for "Small" in INVEST, the
  ±10% velocity stability band, the 85% commitment-reliability target, and the
  availability factors (1.0 / 0.9 / 0.8 / 0.75 / 0.7). These are widely used
  defaults, not measured constants. Teams with their own history should calibrate
  against it.
- **Unverified and deliberately excluded:** any claim that a specific
  prioritization weight set or commitment percentage is optimal. None is; they
  are heuristics whose value is consistency, and the skill says so.

---

## Related skills

- **`agile-coaching`** (consolidated from `scrum-master`) — Scrum Master side:
  probabilistic velocity forecasting, sprint health scoring, retrospective
  facilitation, team maturity, psychological safety. Its forecast is the check on
  this skill's sprint plan.
- **Product prioritization toolkits** (e.g. RICE-based skills) — feed ordered
  candidate items into the backlog this skill orders and loads.
