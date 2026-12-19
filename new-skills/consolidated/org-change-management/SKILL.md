---
name: org-change-management
description: "Rolling out organizational changes without chaos. The ADKAR model adapted for startup and scale-up speed, with change-type playbooks (process change, reorg, strategy pivot, culture change), communication sequences and templates, resistance diagnosis, change fatigue management, and adoption-vs-compliance measurement. Use when announcing a reorg, switching tools, migrating systems, pivoting strategy, killing a product, changing leadership, refreshing culture/values, managing resistance, or when the user mentions change management, change rollout, ADKAR, adoption, or change fatigue."
license: MIT
metadata:
  version: 2.0.0
  author: consolidated from skills by Alireza Rezvani
  category: business
  domain: change-management
  updated: 2026-09-17
  consolidated_from:
    - change-management
  references_count: 1
triggers:
  - change management
  - ADKAR
  - organizational change
  - reorg
  - reorganization
  - process change
  - tool migration
  - system migration
  - strategy pivot
  - change resistance
  - change fatigue
  - change communication
  - stakeholder management
  - adoption
  - change rollout
  - transition
---

# Org Change Management

Most changes fail at implementation, not design. The ADKAR model tells you why and how to fix it.
This skill is the startup-speed adaptation: same model, less ceremony.

**Companion skills.** `company-narrative-messaging` owns the *message* (what to say, to whom,
consistently); this skill owns the *rollout* (the sequence, the cadence, the resistance work).
`culture-design` owns the long-arc work of changing behavior itself; see Conflict D below for the
boundary.

---

## When to use

**Use this skill when:**

- You are announcing or planning a change: reorg, new leader, tool migration, process change,
  strategy pivot, product shutdown, culture/values refresh.
- People are resisting a change and you need to diagnose *which* ADKAR gap is causing it.
- The organization has change fatigue and you need to sequence or pause.
- You need to know whether you have compliance or adoption.

**Do NOT use this skill when:**

- The change is already complete and people are still hurting — that is a post-mortem
  (`executive-postmortem`).
- You are designing the values/behaviors themselves (`culture-design`).
- You only need the communication narrative for one audience (`company-narrative-messaging`).

---

## Modes / Frameworks

### Mode 1 — ADKAR Core Model (from `change-management`)

ADKAR is Prosci's change management model (Jeffrey Hiatt). The original is enterprise-paced; this is
the startup adaptation.

**A — Awareness: people understand WHY.**
- Mistake: communicating the WHAT before the WHY. "We're moving to a new CRM" before "here's why
  our current process is killing us."
- People need: what problem are we solving (honestly — if it is cost-cutting, say so); why now;
  what would happen if we did not change; who decided and how.
- Startup shortcut: a 5-minute plain-language video from the decision-maker beats a formal change
  announcement document every time.
- Informing vs explaining: "We're moving from Jira to Linear next month" is informing. "We lose ~4
  hours/week per engineer to Jira configuration and reporting; teams our size see a 40% reduction
  in that overhead with Linear, so here's the timeline" is explaining. **Explanation creates
  desire; announcement just creates work.**

**D — Desire: people want it, or at least do not actively resist.**
- Mistake: assuming communication creates desire. Awareness ≠ desire. People can understand a
  change and still hate it.
- What creates it: an honest "what's in it for me" per stakeholder group; involvement in the *how*
  even when the *what* is decided; fears addressed directly.
- What destroys it: pretending the change is better for everyone than it is; ignoring the real
  losses; announcing without consultation.
- Stakeholder questions differ: ICs ask "will my job change / is my role at risk"; managers ask
  "how do I explain this to my team"; senior leaders ask "what's the strategic posture and resource
  shift."
- Startup shortcut: run a "concerns and questions" session within 48 hours of announcement — not to
  reverse the decision, to address fears and show you are listening.

**K — Knowledge: people know HOW.**
- Mistake: announcing and assuming people will figure it out.
- People need: step-by-step docs of new processes; training before go-live; answers to "what do I do
  when [scenario]"; who to ask when stuck.

| Method | Best for | When |
|--------|---------|------|
| Live training | Skill-based changes, complex tools | Before go-live |
| Documentation | Process changes, reference | Always |
| Video walkthroughs | Tool migrations | 24/7, self-paced |
| Shadowing / peer learning | Behavior changes | Weeks 2–4 after launch |
| Office hours | Any change with many edge cases | First 4–6 weeks |

- Documentation that gets used: short (<2 pages), organized by role ("if you're in Sales, here's
  what changes for you"), answers specific scenarios, names a point person and channel.
- Documentation that does not: long rationale sections, "see the full policy document," no named
  contact, buried in email threads.

**A — Ability: people have the time, tools, and support to do it.**
- Mistake: "we trained everyone" ≠ "everyone can now do it." Training is knowledge. Ability is
  practice.

| Symptom | Knowledge gap | Ability gap |
|---------|--------------|-------------|
| People don't know what to do | ✅ | |
| People know but don't do it | | ✅ |
| People revert under pressure | | ✅ |
| Training scores high, behavior unchanged | | ✅ |

- Ability gaps are fixed by: practice time before measurement; reduced cognitive load during
  transition; peer (not just manager) support; fast, low-stakes feedback loops.
- What kills ability development: measuring performance on the new way in week 1; adding new work
  simultaneously; making it embarrassing to ask for help.

**R — Reinforcement: the change sticks.**
- Mistake: declaring victory at go-live. Go-live is the *beginning* of adoption.
- What creates it: visible adoption measurement; public recognition of early adopters; leader
  modeling (if the CEO uses the old way, everyone will); removing the old option where possible;
  stated and consistently applied consequences for non-adoption.
- **Compliance** = people do it when watched, revert when not. **Adoption** = people do it because
  they believe it is better. Only reinforcement creates adoption.
- Reinforcement calendar: Week 1 high-visibility support; Week 2 first adoption check + targeted
  help; Week 4 celebrate early adopters publicly; Week 6 adoption metric reported to leadership,
  old way decommissioned; Week 8 full adoption expected, non-adoption becomes a performance
  conversation; Month 3 retrospective.
- Adoption diagnostic: ask a random sample "why do you use [new way] instead of [old way]?"
  "Because I have to" = compliance. "Because it's faster/better" = adoption.

### Mode 2 — Change-Type Playbooks (from `change-management`)

**Process change (new tools, workflows)** — timeline 4–8 weeks for full adoption. Hardest phase:
Ability. Critical reinforcement: remove or deprecate the old tool.
Communication sequence: Week −2 announce why + go-live date → Week −1 training → Week 0 launch +
point person → Week 2 adoption check-in → Week 4 feedback + public wins → Week 8 old system
deprecated.

**Org change (reorg, new leader, splits/merges)** — timeline 3–6 months for stabilization.
Hardest phase: Desire (people fear for roles and relationships). Critical reinforcement: consistent
behavior from new leadership.
Sequence: Day 0 announce with the why, synchronous → Day 1 1:1s with most affected team members by
their manager → Week 1 FAQ with honest answers to the 10 most common concerns → Weeks 2–4 new
structure operating (do not delay implementation) → Month 2 first retrospective → Months 3–6
regular team-health check-ins.

**Strategy pivot (new direction, killed products)** — timeline 3–12 months for alignment. Hardest
phase: Awareness (people do not believe the pivot is real). Critical reinforcement: resource
reallocation that visibly proves it.
Sequence: internal first, always (employees should never hear about a pivot from a press release) →
all-hands with full context → each team leader runs a "what does this mean for us" conversation →
resource reallocation announced within 2 weeks → first milestone of the new direction celebrated
publicly.
**What kills pivots:** announcing a new direction while still funding the old one at the same
level. If the money does not move, people will not believe the pivot.

**Culture change (values refresh, behavior expectations)** — timeline 12–24 months for genuine
behavior change. Hardest phase: Reinforcement. Critical reinforcement: visible decisions that
reflect the new values.
Sequence: build with input (a representative sample of the company defines the change) → announce
with story → behavior anchors (each value stated in observable terms) → leaders model first →
behaviors appear in reviews within one cycle → celebrate the right behaviors by name.
Note: the deep design work for culture change lives in `culture-design`; this playbook covers the
rollout.

### Mode 3 — Resistance Diagnosis (from `change-management`)

Resistance is information, not defiance. Diagnose before responding.

| Resistance pattern | What it signals | Response |
|-------------------|-----------------|---------|
| "This won't work" | Awareness or credibility gap | Explain the evidence base for the change |
| "Why now?" | Awareness gap | Explain urgency — what happens if we don't change |
| "I wasn't consulted" | Desire gap | Acknowledge the gap; involve them in the how now |
| "I don't have time for this" | Ability gap | Reduce their load or push the timeline |
| "We tried this before" | Trust gap | Acknowledge what's different this time. Be specific. |
| Silent non-compliance | Could be any gap | 1:1 conversation to diagnose |

**The worst response to resistance:** dismissing it — "some people are resistant to change," as if
resistance were a personality flaw rather than a signal.

**Named resistor archetypes and counter-strategies:**

- **The vocal skeptic** — asks hard questions in all-hands, others follow their lead. Talk to them
  *before* the all-hands, to hear concerns and address what is valid, not to persuade. Script:
  "I know you have concerns about this change. I want to understand them before we go broader. What's
  your biggest worry?" Often becomes your best advocate once they feel respected.
- **The silent non-complier** — agrees in meetings, continues the old behavior. Direct 1:1: name the
  behavior, ask what is in the way, give a clear path. Script: "I've noticed you're still using [old
  way] two weeks after we launched [new way]. Is it a knowledge issue, a time issue, or something
  else?"
- **The grieving top performer** — excellent under the old system; the change makes their skills
  less relevant. Name the loss explicitly and build a specific development plan. Do not pretend the
  change does not affect them disproportionately.
- **The fearful middle manager** — their authority or scope is reduced. Individual conversation
  *before* the announcement; walk through what changes, what stays, and what their contribution
  looks like in the new world.
- **The "we've been here before" cynic** — long-tenured, has seen failed initiatives. Acknowledge
  the history with specifics about what is different, then prove it fast — momentum in the first
  30 days.

**The senior leader whose team is most affected:** supportive in the room, undermining outside it.
Fix: give them a role in the change — a named co-leader of the implementation. Invested people do
not undermine.

### Mode 4 — Change Fatigue Management (from `change-management`)

When organizations change too fast, people stop believing any change will stick.

**Signals:** eye-rolls during announcements ("here we go again"); low attendance at change
sessions; fast compliance on paper, slow adoption in practice; "last month we were doing X, now
we're doing Y."

**Fatigue progression:** Excitement (changes 1–2) → Skepticism (3–5, "let's see if this one
lasts") → Detachment (6+ without completion, surface-level compliance) → Cynicism (entrenched;
high performers leave).

**Prevention:**
- **Finish what you start.** Do not announce a new change while the last one is still being
  absorbed.
- **Space changes.** One significant change at a time; 2–3 months of stability between major
  changes.
- **Announce what is NOT changing.** People in change fatigue need to know what is stable.
- **Show results.** Publish what the previous change achieved before launching the next.

**Recovery (when already in fatigue):**
1. Declare a moratorium — "we're not starting anything new for 60 days; we're finishing what we
   started."
2. Ship the visible wins — complete the changes that are 80% done; demonstrate follow-through.
3. Run a change inventory audit:

| Change | Status | Started | Expected complete |
|--------|--------|---------|-------------------|
| [Change 1] | In progress / Complete / Stalled | | |

   Rules: if >2 significant changes are in progress, do not start a third; if any change is
   stalled, diagnose it before starting something new; define "complete" for every change in
   progress.
4. Communicate stability — "here's what is NOT changing this year."

### Mode 5 — Communication Templates (from `change-management`, full text in `change-playbook.md`)

Two ready-to-fill templates: **Tool migration communication plan** (audience, decision owner,
go-live date, point of contact, week-by-week timeline from Week −4 to Week 8 decommission, key
messages including "what doesn't change," and FAQ) and **Reorg announcement plan** (pre-announcement
1:1s with affected leaders, a 5-part announcement format, post-announcement team meetings, and an
explicit "things not to say" list).

**Things not to say in a reorg:**
- "We can't share why [person] is leaving" (if they are)
- "This affects everyone equally" (it doesn't)
- "No one's job is at risk" (unless this is 100% certain)

**What to say when a leader is leaving or being replaced:** be honest about what you can share.
Never "we can't share the reasons." Always either a truthful explanation or: "we're not able to
share the specifics, but I can tell you [what this means for you]."

---

## Conflict resolutions (explicit decision rules)

### Conflict A — Is ADKAR linear ( Awareness → Desire → Knowledge → Ability → Reinforcement ) or simultaneous?

- Reading 1 (textbook linear): each stage must precede the next; you cannot build Desire before
  Awareness.
- Reading 2 (practitioner): real rollouts overlap constantly — training (K) starts while Desire
  work is still underway, and R begins at go-live, not after Ability.
- Reading 3 (diagnostic-only): the real value of ADKAR is not a sequence but a *vocabulary for
  diagnosis* — the resistance table maps complaints to gaps.

**Resolution (high confidence — keep the linear model as the default, use it diagnostically, and
overlap deliberately):** the sequence is the correct default for *planning* (do not train people
before they know why), but the framework's highest-leverage use is *diagnosis of stuck changes* —
matching the resistance pattern to the gap. Decision rule: **use the linear order when planning a
new rollout; use the gap mapping when diagnosing one that is stuck; overlap K and R deliberately
once Awareness and Desire are secured.** The member's own material supports all three readings
(the model is presented linearly, the resistance table is diagnostic, and the reinforcement
calendar starts at go-live while Ability is still forming), so this is synthesis, not correction.

### Conflict B — "Announce Day 0 / implement Weeks 2–4" vs. "do not delay implementation"

The reorg sequence says announce Day 0 and have the new structure operating by Weeks 2–4; the same
section says "don't delay implementation."

**Resolution (high confidence):** these are the same instruction directed at different failure
modes. The 2–4 week window exists so that 1:1s, FAQs, and team-level conversations can happen
*before* the structure is live — announcing and implementing on the same day removes the Desire
work. "Don't delay implementation" targets the opposite failure: announcing a reorg that never
takes effect, leaving the org in limbo. Decision rule: announce → 48 hours of 1:1s and FAQ →
implement within 2–4 weeks. Earlier than 2 days is too fast for the Desire work; later than 4 weeks
is limbo.

### Conflict C — Consequences for non-adoption vs. "aim for adoption, not compliance"

The Reinforcement section says aim for adoption (intrinsic) *and* lists "consequences for
non-adoption, stated clearly, applied consistently."

**Resolution (medium confidence — both true, sequenced):** consequences are the floor, adoption is
the ceiling. A change that is genuinely better for people does not need enforcement; a change that
requires enforcement needs scrutiny — it may be a bad change, or an Ability gap disguised as a
motivation problem. Decision rule: apply consequences only *after* Week 8, only for changes that
survived the adoption diagnostic, and treat persistent non-adoption as diagnostic data (revisit the
change itself), not as a discipline problem. Applying consequences in week 2 converts a knowledge
gap into a trust problem.

### Conflict D — Where does culture change live: here or in `culture-design`?

This skill has a 12–24 month culture-change playbook; `culture-design` has the full
mission/vision/values workshop, values-to-behaviors translation, culture code, and health
assessment.

**Resolution (high confidence — split by artifact):** **use `culture-design` when** the deliverable
is the culture itself — values, behavioral anchors, culture code, survey. **Use this skill when**
the deliverable is the *rollout sequence* — announcement cadence, resistance handling, adoption
measurement for a culture change already defined. In a real engagement, `culture-design` produces
the artifact and this skill sequences its introduction. The two agree on substance (both say
12–24 months, both put reinforcement as the hardest phase), so there is no substantive conflict.

### Conflict E — "Internal first, always" vs. "change announced Friday afternoon is a red flag"

The skill flags Friday-afternoon announcements as a red flag and also says employees must hear
before anyone external.

**Resolution (high confidence):** compatible and both about the same underlying principle — people
need time and safety to process. Friday afternoon maximizes weekend rumination with no access to
answers. Decision rule: announce early in the week, synchronously, with the FAQ published the same
day and a named channel open immediately. Internal-first is about *who* hears first; timing is
about *when they can respond*.

---

## Step-by-step procedure

1. **Classify the change** (process / org / pivot / culture) — this selects the playbook, the
   timeline, and the hardest ADKAR phase.
2. **Write the "why" first** — the honest business reason. If it is cost-cutting, say so.
3. **Map stakeholder groups** and each group's "what's in it for me," fears, and likely resistance
   pattern.
4. **Identify the vocal skeptics and fearful middle managers.** Talk to them *before* the
   announcement.
5. **Build the communication plan** from the matching template, including "what does NOT change"
   and the FAQ.
6. **Sequence the announcement** early in the week, synchronously, internal first.
7. **Run the concerns session within 48 hours** of announcement; publish the FAQ.
8. **Deliver knowledge** (docs, training) in role-organized form, with a named point person.
9. **Protect ability** — no performance measurement on the new way in week 1; reduce load during
   transition.
10. **Measure adoption, not compliance** — run the diagnostic question on a random sample.
11. **Decommission the old way** on the schedule you published. Leaving it available is the single
    most common cause of failed tool/process changes.
12. **Run the reinforcement calendar** through Month 3, then retrospective.
13. **Check the change inventory** before announcing anything next — more than 2 significant changes
    in flight means finish before starting.

---

## Red flags

- Change announced on Friday afternoon (people stew over the weekend)
- "This is final, questions are not welcome" framing
- No published FAQ or safe way to ask questions
- Old system/process still running 6 weeks after "go-live"
- Leaders exempted from the change they are asking everyone else to make
- No measurement of adoption — assuming go-live = success
- Training scores high but behavior unchanged (an Ability gap being treated as a motivation
  problem)
- "Us vs. them" language forming between adopters and non-adopters

---

## Key questions

- "Who are the most skeptical people about this change? Have we talked to them directly?"
- "Do people understand why we're doing this, or just what we're doing?"
- "Have we given people time to practice before we measure performance on the new way?"
- "Is the old way still available? If so, people will use it."
- "Are leaders modeling the new behavior themselves?"
- "How many changes are we running simultaneously right now?"

---

## References

- `change-playbook.md` — ADKAR deep dive with worked examples (Jira→Linear migration, CS reporting-
  line reorg), the five resistor archetypes with scripts, the full tool-migration and reorg
  communication plan templates, change fatigue phases and recovery, and adoption metrics by change
  type (tool, process, org, culture).

---

## Confidence & unverified claims

- **High confidence:** ADKAR is a real, widely used model (Prosci / Jeffrey Hiatt) and the
  adaptation here is faithful to it. The resistance-gap mapping, fatigue progression, adoption vs
  compliance distinction, and communication templates are internally coherent and directly
  executable. No factual claim in the skill required external verification beyond ADKAR's
  attribution.
- **Medium — timelines.** 4–8 weeks (process), 3–6 months (org), 3–12 months (pivot), 12–24 months
  (culture) are the member's stated ranges, consistent with practice but not normative. Small
  organizations move faster; enterprises move slower. Use as default assumptions to adjust from,
  and state your own timeline in the plan.
- **Medium — the "40% overhead reduction" and "8 engineering leads" illustrative figures.** These
  appear inside worked examples and are *illustrative, not benchmarks*. They are written as example
  language, which is the right framing; do not cite them as data.
- **Low — adoption metric formulas.** "% of workflows completed in new tool vs old," "error rates
  should converge by week 4" are reasonable heuristics with no source. Use them as *what to
  measure*, and set your own thresholds from your baseline.
- **Ethical note (operational, not sourcing):** the Resistance and Reinforcement modes can be read
  as techniques for managing people toward a predetermined outcome. They are defensible only when
  the "why" is honest and the concerns session genuinely listens. Where the change is genuinely
  harmful to a group, the honest Desire work includes saying so. This skill should not be used to
  manufacture consent for a decision already known to be wrong — a practitioner would say that is
  what destroys trust long after the change is forgotten.
