---
name: company-operating-system
description: "The meta-framework for how a company runs — the connective tissue between every function. Covers operating-system selection (EOS / Traction, Scaling Up / Rockefeller Habits, OKR-native, Holacracy, hybrid), accountability charts, weekly scorecards, the L10 meeting pulse, IDS issue resolution, 90-day rocks, and communication cadence. Use when setting up company operations, selecting a management framework, designing meeting rhythms, building accountability or scorecard systems, implementing OKRs or rocks, or when the user mentions EOS, Scaling Up, L10 meetings, rocks, scorecard, accountability chart, IDS, meeting pulse, or quarterly planning."
license: MIT
metadata:
  version: 2.0.0
  author: consolidated from skills by Alireza Rezvani
  category: business
  domain: company-operations
  updated: 2026-09-17
  consolidated_from:
    - company-os
  references_count: 2
triggers:
  - operating system
  - EOS
  - Entrepreneurial Operating System
  - Traction
  - Scaling Up
  - Rockefeller Habits
  - OKR
  - Holacracy
  - L10 meeting
  - rocks
  - scorecard
  - accountability chart
  - issues list
  - IDS
  - meeting pulse
  - quarterly planning
  - Gino Wickman
  - Verne Harnish
---

# Company Operating System

The operating system is the collection of tools, rhythms, and agreements that determines how the
company functions. Every company has one — most just do not know what it is. Making it explicit
makes it improvable.

Most operational dysfunction is not a people problem; it is a system problem. Same issues recur
every week → no issue resolution system. Meetings feel pointless → no structured pulse. Nobody knows
who owns what → no accountability chart. Quarterly goals slip → rocks are not real commitments.
Fix the system. The people operate better inside it.

---

## When to use

**Use this skill when:**

- The company has operational chaos and needs its first real operating system (start with the
  30-day quick start below).
- Leadership cannot agree on the top 3 priorities for the quarter.
- The same issues recur meeting after meeting without resolution.
- You need to choose between EOS, Scaling Up, OKRs, Holacracy, or a hybrid.
- You are designing meeting rhythm, scorecard, or accountability structure from scratch.

**Do NOT use this skill when:**

- The question is a single executive function's strategy (use the domain-specific advisory skill).
- The problem is *which* change to make (use `org-change-management` to roll it) — this skill is
  the *system being rolled out*.

---

## Modes / Frameworks

### Mode 1 — The Six Core Components (from `company-os`)

Every effective operating system has these six, regardless of which framework you choose.

**1. Accountability chart.** Not an org chart. It answers "who owns this outcome?" One person owns
each function — multiple people may work in it, but the buck stops with one name. No shared
ownership: "Alice and Bob both own it" means nobody owns it. One person can own multiple seats at
early stages; be explicit about it. Revisit quarterly.

```
CEO
├── Sales (CRO/VP Sales)
│   ├── Inbound pipeline
│   └── Outbound pipeline
├── Product & Engineering (CTO/CPO)
│   ├── Product roadmap
│   └── Engineering delivery
├── Operations (COO)
│   ├── Customer success
│   └── Finance & Legal
└── People (CHRO/VP People)
    ├── Recruiting
    └── People operations
```

Build it in a workshop: list all functions → assign one owner each (no exceptions) → surface gaps
(functions nobody owns) and overlaps (two people think they own it) → publish and maintain.

**2. Scorecard.** Weekly metrics telling you whether the company is on track. Not monthly. Not
quarterly. Weekly. Rules: 5–15 metrics maximum (more than 15 and nothing gets attention); each has
one owner and a weekly *number*, not a range; red/yellow/green status, not paragraphs; discussed at
the weekly leadership meeting where only red metrics get discussion time.

| Metric | Owner | Target | This Week | Status |
|--------|-------|--------|-----------|--------|
| New MRR | CRO | €50K | €43K | 🔴 |
| Churn | CS Lead | < 1% | 0.8% | 🟢 |
| Active users | CPO | 2,000 | 2,150 | 🟢 |
| Deployments | CTO | 3/week | 3 | 🟢 |
| Open critical bugs | CTO | 0 | 2 | 🔴 |
| Runway | CFO | > 18mo | 16mo | 🟡 |

Anti-pattern: measuring everything. If you track 40 KPIs you are watching, not managing.

**3. Meeting pulse.** Not optional — the pulse is what keeps the company alive.

| Meeting | Frequency | Duration | Who | Purpose |
|---------|-----------|----------|-----|---------|
| Daily standup | Daily | 15 min | Each team | Blockers only |
| L10 / leadership sync | Weekly | 90 min | Leadership | Scorecard + issues |
| Department review | Monthly | 60 min | Dept + leadership | OKR progress |
| Quarterly planning | Quarterly | 1–2 days | Leadership | Set rocks, review strategy |
| Annual planning | Annual | 2–3 days | Leadership | 1-year + 3-year vision |

**The L10 meeting** (named for the goal of a 10/10 meeting). Fixed agenda:
1. Good news (5 min) — one personal, one business, from each person; no skipping
2. Scorecard review (5 min) — traffic light only; red items go to the issues list
3. Rock review (5 min) — on track / off track per rock; no justification at this step
4. Customer/employee headlines (5 min) — one sentence each, no reports
5. Issues list (60 min) — IDS
6. To-dos review (5 min) — last week's commitments, done/not done, no excuses
7. Conclude (5 min) — rate the meeting 1–10; what would make it a 10 next week

**4. Issue resolution (IDS).** The core problem-solving loop. Maximum 15 minutes per issue.
- **Identify** — what is the actual issue, not the symptom? State it in one sentence.
- **Discuss** — relevant facts and perspectives, time-boxed. When discussion starts repeating, stop.
- **Solve** — one owner, one action, one due date, written on the to-do list.

Anti-patterns: "let's take this offline" (most things taken offline never get resolved);
discussing without deciding; revisiting decided issues (reopen only with new information).
The **issues list** is a running, prioritized list of all unresolved issues, owned by the leadership
team, reviewed and pruned weekly. If an issue has been on the list for 3+ meetings without being
discussed, it is either not real or too scary to address — both deserve attention.

**5. Rocks (90-day priorities).** The 3–7 most important things each person must accomplish in the
next 90 days — not the job description, the things that move the company forward. Why 90 days: long
enough for meaningful progress, short enough to stay real.
Rules: 3–7 per person, hard limit 7; 3–7 company-level rocks for the leadership team; each rock is
binary — done or not done, no "60% complete"; set at quarterly planning, reviewed weekly.
Bad rock: "Improve our sales process." Good rock: "Implement Salesforce CRM with full pipeline
stages and weekly reporting by March 31."
Rock vs. to-do: a to-do takes one action; a rock takes 90 days of consistent work.

**6. Communication cadence.**

| Audience | What | When | Format |
|----------|------|------|--------|
| All employees | Company update | Monthly | Written + Q&A |
| All employees | Quarterly results + next priorities | Quarterly | All-hands |
| Leadership team | Scorecard | Weekly | Dashboard |
| Board | Company performance | Monthly | Board memo |
| Investors | Key metrics + narrative | Monthly or quarterly | Investor update |
| Customers | Product updates | Per release | Release notes |

Default rule: if you are deciding whether to share something internally, share it. The cost of
under-communication inside a company always exceeds the cost of over-communication.

### Mode 2 — Operating System Selection (from `company-os`, full comparison in `os-comparison.md`)

| If you are... | Consider... |
|---------------|-------------|
| 10–250 person company, founder-led, operational chaos | EOS / Traction |
| Ambitious growth company, need rigorous strategy cascade | Scaling Up |
| Tech company, engineering culture, hypothesis-driven | OKR-native |
| Decentralized, flat, high autonomy | Holacracy (only if you are patient) |
| None of the above quite fit | Custom hybrid |

**Selection decision tree:**
```
< 50 people and in operational chaos?
  YES → EOS (simplest path to order)
Does strategic positioning and cash flow need significant work?
  YES → Scaling Up
Tech-native with strong product/engineering culture?
  YES → OKR-native with a custom meeting rhythm
2+ years and full leadership commitment to radical organizational change?
  YES → Holacracy (with caution)
Otherwise → Custom hybrid from EOS + OKRs
```

**Framework-by-framework:** EOS (Traction, Wickman) — six components, V/TO, accountability chart,
L10, rocks, IDS; operationally focused, DIY-able, simple enough to actually use; but strategically
shallow and does not scale past ~250. Scaling Up (Harnish) — four Decisions (People, Strategy,
Execution, Cash), OPSP, 7 Strata of Strategy, critical number, cash acceleration; stronger strategy
and cash focus, scales further; but harder to DIY and easy to partially implement. OKR-native
(Grove/Google, Doerr/Wodtke) — objectives + key results, quarterly cycles, 0.7 target, cascade;
aligns the whole company and is free; but it is a goal-setting system, not an operating system —
"missing the HOW," and most companies run "OKR theater" (tasks dressed as key results). Holacracy
(Robertson) — circles, roles, governance/tactical meetings, a ratified constitution; maximum
autonomy; but a 2–4 year learning curve, high meeting overhead, and partial implementation does not
work.

**Hybrid design principles:** pick ONE goal-setting system (do not mix OKRs and rocks — both are
90-day priority systems and mixing them creates confusion); be explicit about what you take from
where; document your version with a name and a one-page description; evolve one component at a
time.

### Mode 3 — Implementation Roadmap (from `company-os`, full 90-day plan in `implementation-guide.md`)

**Prerequisites (non-negotiable):** leadership alignment — every member of the leadership team
commits to running the system; one holdout destroys the model (if the CFO skips the L10, it does not
work). A current-state audit (what meetings exist and can be replaced; who owns what today; what is
already being tracked). And one named **OS owner** — usually the COO or CEO at smaller companies.
This is not a committee job.

**Quick start (first 30 days):** build the accountability chart (one 2-hour workshop) → define 5–10
weekly scorecard metrics (1 hour of leadership alignment) → start the weekly L10 with no prep, just
start. These three alone improve coordination more than most companies achieve in a year.

**Week 1–2:** accountability chart workshop (list functions → one owner each → gaps and overlaps →
publish) and scorecard design (list candidate metrics → filter to 5–15 by "measurable weekly,
healthy-company signal, one owner" → set numeric targets → assign owners).

**Week 3–4:** start the L10. Same day, same time, every week, non-negotiable attendance, 90 minutes,
facilitator keeps time. Replace existing leadership syncs — do not add on top. Seed the issues list
at the first L10 by asking "what's getting in our way right now?" (expect 10–20 items).

**Week 5–8:** quarterly planning session (4–8 hours): review previous quarter → confirm direction →
set 3–7 company rocks → set individual rocks → communicate within a week and cascade to teams.

**Week 9–12:** IDS calibration ("is this actually solved, or are we postponing it?") and full
communication cadence setup.

**Post-90 days:** month-4 retrospective on the OS itself; scorecard evolution; L10 health check
(average rating <7 diagnose, 7–8 normal, >8 extend to department level); department L10s cascade;
year-1 full-day annual planning.

**Implementation anti-patterns:** skipping the accountability chart; building a perfect scorecard
before starting (start with 5 imperfect metrics); not replacing existing meetings; leader
non-participation (address directly — it is a culture issue, not a calendar issue); changing the L10
agenda in the first 6 months (it works because of repetition); rocks without the weekly review (they
become wish lists).

### Mode 4 — C-Suite Integration (from `company-os`)

The OS is connective tissue: CEO sets the vision feeding the 1-year plan and rocks; COO owns the
meeting pulse and issue resolution cadence; CFO owns financial scorecard metrics; CTO owns
engineering rocks and tech metrics; CHRO owns people metrics; the culture function's rituals plug
into the meeting pulse; alignment validation confirms team rocks cascade from company rocks.

---

## Conflict resolutions (explicit decision rules)

### Conflict A — Rocks or OKRs? The skill says "pick one," but also recommends both frameworks

The comparison section presents OKRs and rocks as alternatives ("don't mix OKRs and Rocks"), then
the hybrid patterns describe "EOS backbone + OKR goal-setting" as a common, working pattern.

**Resolution (high confidence):** the prohibition is narrower than it reads. It forbids running
*two competing 90-day priority systems in parallel* — rocks and OKRs both answering "what are your
top priorities this quarter," which produces two lists and accountability dissolves. The hybrid is
legitimate because it assigns each system a *different* job: EOS supplies the operating machinery
(accountability chart, L10, IDS, meeting pulse) and OKRs supply the goal-setting layer. Decision
rule: **use A when** you want one system and no framework overhead — pick rocks (simpler, binary)
or OKRs (richer, scored 0.7 target) and run only that. **Use B when** you adopt a hybrid — then the
*only* place priorities are set is the OKR layer, and rocks are used solely as EOS-style 90-day
execution commitments *derived from* those OKRs, never as an independent second list. Never have
both a rock list and an OKR list for the same person in the same quarter.

### Conflict B — "5–15 metrics" vs. "start with 5" vs. "5–10 in the quick start"

Three different scorecard-size guidance numbers appear across the skill and its references.

**Resolution (high confidence — they are a sequence, not a contradiction):** the ceiling (15) is the
never-exceed limit; the quick-start number (5–10) is what to design in week 2; "start with 5" is the
advice when the cadence is not yet established. Decision rule: start at 5, add only when the weekly
review habit is real, never exceed 15, and remove any metric nobody uses for decisions.

### Conflict C — Is the L10 agenda fixed or adaptable?

"Resist the urge to customize it for the first 6 months" (implementation guide) vs. the framework
comparison noting Scaling Up's less prescriptive meeting rhythm and hybrids using custom cadences.

**Resolution (high confidence):** the L10's value is the repetition, so it must be fixed *while the
habit is forming*. Decision rule: run the exact agenda for the first 6 months (or until the average
meeting rating is consistently ≥7); only then adjust one element at a time, and keep the issues
segment at its full time allocation. A team that has never run a disciplined meeting cannot
productively customize one.

### Conflict D — "Replace existing meetings" vs. the full pulse adding daily standups

The skill says start by replacing meetings, not adding them, then prescribes a five-meeting rhythm.

**Resolution (medium confidence):** the replacement rule applies to the leadership layer; the daily
standup is a team-level ritual that usually replaces a different team meeting or async status
channel rather than adding net time. Decision rule: for every meeting in the pulse, name the meeting
or status practice it replaces before scheduling it. If nothing is being replaced, you are adding
overhead, and meeting fatigue becomes the failure mode.

---

## Step-by-step procedure

1. **Confirm the prerequisites.** Does every leadership-team member commit? Is there a named OS
   owner? If either answer is no, address it first — the system will not survive a holdout or an
   ownerless rollout.
2. **Run the current-state audit.** Existing meetings (which can be replaced), current ownership
   (even informal), current metrics (even inconsistent).
3. **Select the framework** using the decision tree; if none fits, design a named hybrid with
   explicit components and one goal-setting system.
4. **Build the accountability chart** (Week 1 workshop). Resolve gaps and overlaps in the room.
5. **Design the scorecard** (Week 2): 5–15 metrics, one owner each, numeric weekly targets, R/Y/G.
6. **Start the L10** (Week 3): fixed agenda, 90 minutes, weekly, same time. Seed the issues list.
7. **Run IDS in the L10** with the 15-minute cap; write every solution as an owner + action + due
   date on the to-do list.
8. **Run the first quarterly planning session** (Weeks 5–6): set 3–7 company rocks and 3–7 per
   leader, each binary with a definition of done.
9. **Communicate outward** (Week 6): company rocks to the whole org within a week; teams cascade
   their own rocks from company rocks.
10. **Establish the communication cadence** (Weeks 9–12), replacing what it supersedes.
11. **Run the month-4 OS retrospective** and the L10 health check; extend to department L10s when
    the leadership L10 is rated ≥7 consistently.
12. **Annual planning** at end of year 1: review the year, update the 3-year vision, set annual
    goals and Q1 rocks, and mark the milestone.

---

## Key questions

- "If I asked five different team leads what the company's top 3 priorities are this quarter, would
  they give the same answers?"
- "What was the most important issue raised in last week's leadership meeting? Was it resolved or
  is it still open?"
- "Name a metric that would tell us by Friday whether this week was a good week. Do we track it?"
- "Who owns customer churn? Can you name that person without hesitation?"
- "When was the last time we updated the accountability chart?"

---

## References

- `os-comparison.md` — full side-by-side of EOS, Scaling Up, OKR-native, Holacracy, and hybrid
  patterns: origins, best fit, implementation time and cost, strengths, limitations, signature
  tools, the selection decision tree, and hybrid design principles.
- `implementation-guide.md` — the complete 90-day plan: prerequisites, accountability chart
  workshop script, scorecard design session, L10 setup and first-meeting guidance, the quarterly
  planning session structure, the rock template, IDS calibration exercises, communication cadence
  table, all-hands template, and post-90-day refinement.

---

## Confidence & unverified claims

- **High confidence:** the six components, L10 agenda, IDS loop, rock rules, scorecard design, and
  failure-mode list are internally coherent and directly executable. Framework attribution is
  accurate: EOS/Traction is Gino Wickman; Scaling Up is Verne Harnish (originating in *Mastering
  the Rockefeller Habits*, 2002); OKRs trace to Andy Grove and were popularized by John Doerr
  (*Measure What Matters*) and Christina Wodtke (*Radical Focus*); Holacracy is Brian Robertson.
- **Medium — "Scaling Up, Verne Harnish, 2002."** The book titled *Scaling Up* was published in
  2014; 2002 is *Mastering the Rockefeller Habits*. The reference is defensible as an origin date
  (the comparison labels it "Rockefeller Habits 2.0") but the title/year pairing is loose. If you
  cite the book, cite *Scaling Up* (2014) and note the 2002 lineage.
- **Medium — implementation times and costs.** "2–3 years full adoption," "$25K+/year
  implementer," "$5K–$50K+ Holacracy certification" are the member's figures; they are
  directionally right and order-of-magnitude right, but prices and timelines vary by region,
  company size, and implementer. Treat as rough priors, not quotes.
- **Medium — employee-count fit bands** (EOS 10–250, Scaling Up 100–1000). Useful defaults, not
  thresholds; company maturity and leadership cohesion matter more than headcount.
- **Low — "these three alone will improve coordination more than most companies achieve in a
  year."** A claim about typical outcomes with no source. It is motivating and probably
  directionally true; do not present it as evidence.
- **Low — the eNPS/scorecard target values in examples** (€50K MRR, <1% churn, >18mo runway) are
  illustrative placeholders, not benchmarks.
