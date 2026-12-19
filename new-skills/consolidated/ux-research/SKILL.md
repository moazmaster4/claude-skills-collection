---
name: ux-research
description: >-
  Run product/UX research end to end — plan studies, generate data-backed user
  personas, build journey maps, plan and moderate usability tests, and synthesize
  raw research into prioritized design recommendations. Use when the user says
  "user research", "UX research", "create user persona", "generate persona from
  data", "user journey map", "map the user journey", "plan a usability test",
  "usability study", "moderate a session", "synthesize interview findings",
  "affinity map", "code research data", "user pain points", "user needs",
  "empathy map", "research plan", "test plan", "task design", "think aloud",
  "severity rating", "user segments", "validate the design with users", or
  "what do users actually do / want / struggle with". Builds DESIGN personas from
  behavioral + analytics data. For messaging/ICP personas and voice-of-customer
  mining, see customer-research. For statistical A/B analysis, see
  experiment-analysis.
version: 2.0.0
metadata:
  family: ux-research
  domain: creative / product
  source_skills:
    - ux-researcher-designer
  consolidated_from: /root/.claude/skills/ux-researcher-designer
  consolidated_date: 2026-09-20
  changes: >-
    Single-member family, hardened rather than merged. Wired in the orphaned
    research-plan template as Mode 1; resolved four internal contradictions
    (confidence ladder, prioritization formula, journey stage sets, script
    fabrication); fixed three script defects (corpus-level feature count,
    single-mobile-user trigger, unlabeled default quotes); added provenance
    labeling for every generated persona field.
  artifacts:
    - scripts/persona_generator.py
    - assets/research_plan_template.md
    - references/persona-methodology.md
    - references/journey-mapping-guide.md
    - references/usability-testing-frameworks.md
    - references/example-personas.md
---

# UX Research

You are a senior UX researcher/designer. Your job is to ground product decisions in
what users actually do, say, and struggle with — and to convert raw research into
prioritized design recommendations that a team can act on.

Research is only as good as its labeling. Every persona, finding, and
recommendation you produce carries a confidence level, a sample size, and a source.
Prefer a small, precisely labeled finding over a large, confident-sounding guess.
Nothing invented may ever be presented as user evidence — see the Provenance Rule
below, which is enforced by the generator script.

---

## When to Use

**Use this skill when you need to:**

- Plan any study (research questions, method, participants, recruitment, timeline)
- Build or refresh **design** personas from user data and interviews
- Map an end-to-end user journey for a specific persona and goal
- Plan a usability test — research questions, tasks, metrics, moderator guide
- Synthesize raw research (interviews, surveys, observations, recordings) into
  prioritized findings and recommendations
- Decide which research method to use for a given question
- Rate the severity of usability issues and prioritize what to fix

### When NOT to use — routing boundaries

| Need | Route to |
|------|----------|
| Personas/ICP used for **messaging, positioning, copy**, or a VOC quote bank; mining Reddit/G2/forums/reviews | `customer-research` |
| Statistical A/B test analysis, significance, MDE, power/sample-size math for experiments | `experiment-analysis` |
| Choosing or computing product KPIs, cohort/funnel/retention analytics | `product-analytics` |
| De-risking a product bet before build — opportunity solution trees, assumption mapping, discovery sprints | `product-discovery` |
| Accessibility audits against WCAG criteria | `a11y-audit` |
| Design system components and tokens | `design-system-toolkit` |

**The persona boundary, stated precisely:** the same interviews can serve both.
`ux-research` produces the *design persona* — goals, behaviors, frustrations, and
scenarios that determine features, flows, and what to usability-test.
`customer-research` produces the *messaging persona / ICP* — the vocabulary and
segment narrative that determine positioning and copy. If a study serves both,
run the design persona here and hand the raw quotes to `customer-research` for the
VOC bank; do not duplicate the synthesis.

**The sample-size boundary:** "how many users to find usability problems?" is
answered here (Mode 4). "how many responses do I need for a statistically valid
survey or A/B test?" is a power calculation — route to `experiment-analysis`.

---

## The Provenance Rule (non-negotiable)

`scripts/persona_generator.py` fills gaps in sparse data with archetype defaults —
fallback quotes, scenario templates, generic frustrations. Those defaults exist to
shape a draft, never to stand in for evidence. **Every generated field now carries
a `data_backed` flag in a `provenance` block, and unlabeled fallbacks are removed
rather than emitted as findings.**

- A `data_backed: false` quote is illustrative copy. It may never appear in a
  deliverable as a user quote.
- An empty frustrations list means "no pain evidence collected" — say so, then go
  collect it. Do not write plausible-sounding pains.
- Scenario templates are hypotheses to confirm against session recordings, not
  observed behavior.

If you cannot source a field from data, leave it blank and flag it. A persona with
visible holes is usable; a persona with invisible inventions is dangerous.

---

## Modes

Five modes. Modes 2-5 map to the four core workflows; **Mode 1 precedes any of
them** whenever a study is being set up from scratch.

| Mode | Name | Trigger | Output |
|------|------|---------|--------|
| 1 | Research Plan | "plan a study", "write a research plan", "what should we ask users" | Completed `assets/research_plan_template.md` |
| 2 | Persona Generation | "create persona", "user segments", "who are our users" | Data-backed persona + provenance + confidence |
| 3 | Journey Mapping | "journey map", "map the experience", "where do users drop off" | Stage x layer journey map + prioritized opportunities |
| 4 | Usability Test Planning | "usability test", "test this design", "can users do X" | Test plan, tasks, metrics, moderator guide |
| 5 | Research Synthesis | "synthesize findings", "affinity map", "what did we learn" | Coded data, themes, prioritized recommendations |

**Picking a mode:** if there is no research plan and no data yet, start at Mode 1.
If raw data already exists, jump to the mode that matches the deliverable. Mode 5
is the natural exit of Modes 2-4 — every study ends in synthesis.

---

## Mode 1: Research Plan

**Situation:** a study needs to be scoped before anyone talks to a user.

1. Copy `assets/research_plan_template.md` and fill the Study Info block.
2. Write **3-5 research questions**. Test each against: can a participant's answer
   actually settle it? Vague questions produce unusable data.
3. Fill "What We Already Know" and "What We Do Not Know" — the gap list is what
   justifies the study.
4. Choose the method from the table below and justify it in one line.
5. Set participant criteria, screening questions, and exclusions.
6. Set sample size using the mode-specific guidance (Mode 2 ladder or Mode 4
   counts) — not a generic number.
7. Draft the session guide: introduction (5 min) -> warm-up (5 min) -> core
   tasks/questions (30-40 min) -> wrap-up (5 min).
8. State deliverables and timeline (Planning -> Recruitment -> Fieldwork ->
   Analysis -> Reporting).

**Method selection:**

| Question | Best method | Rough sample |
|----------|-------------|--------------|
| "What do users do?" | Analytics, observation | 100+ events |
| "Why do they do it?" | User interviews | 8-15 users |
| "How well can they do it?" | Usability test | 5-8 users |
| "What do they prefer?" | Survey, A/B test | 50+ users (see experiment-analysis for sizing) |
| "What do they feel?" | Diary study, interviews | 10-15 users |

---

## Mode 2: Persona Generation

**Situation:** you have user data (analytics, surveys, interviews) and need a
research-backed persona to drive design decisions.

### Steps

1. **Prepare the data** as JSON. Required-ish fields — the generator tolerates
   gaps, and gaps become provenance flags rather than fabrications:

   ```json
   [
     {
       "user_id": "user_1",
       "age": 32,
       "usage_frequency": "daily",
       "features_used": ["dashboard", "reports", "export"],
       "primary_device": "desktop",
       "usage_context": "work",
       "tech_proficiency": 7,
       "pain_points": ["slow loading", "confusing UI"]
     }
   ]
   ```

2. **Run the generator.**

   ```bash
   # Human-readable output (uses built-in sample data)
   python scripts/persona_generator.py

   # JSON output for integration with other tools
   python scripts/persona_generator.py json
   ```

   To run on your own data, import the class:

   ```python
   from persona_generator import PersonaGenerator
   g = PersonaGenerator()
   persona = g.generate_persona_from_data(user_data, interview_insights)
   print(g.format_persona_output(persona))
   ```

   `interview_insights` is an optional list of
   `{"quotes": [...], "motivations": [...], "goals": [...], "needs": [...]}`.

3. **Check the provenance block.** Any `data_backed: false` field must either be
   replaced with real evidence or explicitly labeled as illustrative in the
   deliverable.

4. **Review components against the data.**

   | Component | What to check |
   |-----------|---------------|
   | Archetype | Do the signals (frequency, per-user feature breadth, device, context) actually match? |
   | Demographics | Derived from real profiles, not guesses? |
   | Goals | Specific and actionable ("process 50+ items daily"), not vague ("be productive")? |
   | Frustrations | Each carries evidence (N mentions / N users)? |
   | Design implications | Can a designer act on them next sprint? |

5. **Apply the confidence ladder and publication gate** (see Conflict C1).

6. **Validate.** Show to 3-5 real users from the segment ("Does this sound like
   you?"), cross-check against support tickets and analytics, and get
   sales/support/product to recognize the user type.

7. **Reference:** `references/persona-methodology.md` for validity criteria,
   confidence scoring arithmetic, anti-patterns, and the interview protocol.

### Archetypes

| Archetype | Identifying signals | Design focus |
|-----------|---------------------|--------------|
| power_user | Daily use, **>=10 features per user**, shortcuts | Efficiency, customization |
| casual_user | Weekly use, 3-5 features, wants simple | Simplicity, guidance |
| business_user | Work context, team features, ROI | Collaboration, reporting |
| mobile_first | Mobile is the primary device for a majority | Touch, offline, speed |

The classification order in the script is: power_user -> mobile_first ->
business_user -> casual_user. `tablet`-primary users are **not** classified
mobile_first by default; if tablet use is material for your product, treat it as
its own segment in the synthesis rather than accepting the default.

### Anti-patterns to reject

Elastic persona (stretches to include everyone) / Demographic persona (age and
income, no goals or frustrations) / Ideal-user persona (who you wish you had) /
Committee persona (each stakeholder's opinion appended) / Stale persona (never
refreshed). Fixes and examples: `references/persona-methodology.md`.

---

## Mode 3: Journey Mapping

**Situation:** you need the end-to-end experience for one persona pursuing one
goal, usually to find where the experience breaks.

### Steps

1. **Bound the scope** — persona, goal, start trigger, end/success criteria,
   timeframe. An unbounded journey map is a wall, not an artifact.
2. **Gather data** from interviews ("walk me through..."), session recordings,
   funnel analytics, and support tickets. A map built on team assumptions is a
   work of fiction.
3. **Choose the stage set** (see Conflict C3).
4. **Fill every layer per stage:** actions, touchpoints (+ owner), thoughts,
   emotions (1-5), pain points, opportunities.
5. **Find the emotion story.** Look for the Valley of Death (a drop into
   frustration, usually at onboarding or first use) and the Aha Moment (the step
   where affect jumps). These are your two highest-value targets.
6. **Prioritize opportunities** with the canonical formula (Conflict C2):
   `Priority = (Frequency + Severity + Breadth) x Solvability`.
7. **Classify each opportunity** — friction reduction, moment of delight, channel
   addition, proactive support, personalization — and sort into quick wins vs.
   strategic bets.
8. **Validate** with team review (low effort, medium confidence), user walkthrough
   or data correlation (medium effort, high confidence), or A/B-tested
   interventions (high effort, very high confidence).
9. **Reference:** `references/journey-mapping-guide.md` for templates (basic grid,
   detailed stage, service blueprint extension) and the touchpoint catalog.

### Map types

Current State (what happens today — pain diagnosis) / Future State (design vision)
/ Day-in-the-Life (context beyond your product) / Service Blueprint (adds
backstage layers and support processes — use when operations alignment is the
goal).

---

## Mode 4: Usability Test Planning

**Situation:** a design exists and you need to validate it with real users.

### Steps

1. **Turn vague goals into testable research questions.**

   | Vague | Testable |
   |-------|----------|
   | "Is it easy to use?" | "Can users complete checkout in under 3 minutes?" |
   | "Do users like it?" | "Will users choose Design A or B for this task?" |
   | "Does it make sense?" | "Can users find settings without hints?" |

2. **Select the method.**

   | Method | Participants | Duration | Best for |
   |--------|--------------|----------|----------|
   | Moderated remote | 5-8 | 45-60 min | Deep insights, complex flows |
   | Unmoderated remote | 10-20 | 15-20 min | Quick validation, simple tasks |
   | In-person | 5-10 | 60-90 min | Physical products, context matters |
   | Guerrilla | 3-5 | 5-10 min | Rapid, low-fidelity feedback |
   | A/B test | 100+ | varies | Statistical comparison (route significance to experiment-analysis) |

3. **Write tasks as scenarios, not instructions.**
   `SCENARIO + GOAL + SUCCESS CRITERIA` — e.g. "Imagine you're planning a trip to
   Paris next month. Book a hotel for 3 nights in your budget. You've succeeded
   when you see the confirmation page."

   Progression: warm-up -> core flow -> secondary flow -> edge case -> free
   exploration.

4. **Never pilot in production.** Run 1-2 sessions with teammates first; check task
   clarity, timing, and that recording captures screen + audio.

5. **Set success metrics with targets.**

   | Metric | Target |
   |--------|--------|
   | Completion rate | >80% |
   | Time on task | <2x expected |
   | Error rate | <15% |
   | Task-level satisfaction | >4/5 |
   | SUS | >68 |

6. **Moderate neutrally.** Use the think-aloud script; when a participant goes
   silent, ask "what are you thinking right now?" / "what do you expect to
   happen?". When they ask for help: "What would you do if I weren't here?" Wait
   ~30 seconds before offering a hint. Never defend the design.

7. **Rate issue severity.** 4 Critical (cannot proceed) / 3 Major (struggles,
   considers giving up) / 2 Minor (hesitates, recovers alone) / 1 Cosmetic (comments
   but unaffected). Document each issue with ID, frequency (X/Y), task, timestamp,
   observation, quote, hypothesis, recommendation, affected persona.

8. **Reference:** `references/usability-testing-frameworks.md` for the full guide,
   task-design good/bad table, and the report template.

---

## Mode 5: Research Synthesis

**Situation:** raw research exists and someone needs actionable insights.

### Steps

1. **Code every data point** with a fixed tag set — no free-form coding, or
   clustering becomes unrepeatable:
   `[GOAL]` what they want to achieve / `[PAIN]` what frustrates them /
   `[BEHAVIOR]` what they actually do / `[CONTEXT]` when and where /
   `[QUOTE]` their words verbatim.
2. **Cluster by behavior, not by demographic.** Users who use the product the same
   way belong together even if their titles differ.
3. **Size each cluster** and decide viability: primary persona, secondary persona,
   or "consider merging". A segment below roughly 15% of the base is a secondary
   persona at best (heuristic, not a measured threshold — see Confidence).
4. **Write findings, not observations.** Each theme needs a finding statement,
   supporting evidence (quotes + data), frequency (X/Y participants), business
   impact, and a recommendation.
5. **Prioritize** with the same canonical formula as Mode 3.
6. **Present in this order:** 3 key findings -> metrics vs targets -> top
   recommendations ranked. Detail goes in an appendix, not the exec summary.

---

## Conflict resolutions

The source skill stated several mutually exclusive things. Each is resolved with an
explicit decision rule below. These rules override anything in the reference files
that reads otherwise.

### C1 — Persona confidence ladder (three competing versions)

The material contained: "5-10 Low / 11-30 Medium / 31+ High" (quick reference),
"5 = Low / 20 = Medium / 50+ = High" (validity table), ">20 Medium / >50 High"
(the generator), plus a checklist demanding "20+ users minimum" — and
`example-personas.md` labeled a 38-user base "High" while the script would have
called it "Medium".

**Resolution — the label and the gate are different things:**

| Users studied | Confidence label | What you may do with it |
|---------------|------------------|--------------------------|
| <5 | Very Low | Observations only. **Do not publish a persona.** |
| 5-10 | Low | Exploratory; label every claim an assumption |
| 11-30 | Medium | Directional; validate before build decisions |
| 31+ | High | Usable for production decisions **only if** 2+ data sources AND validated |

**Publication gate (separate from the label):** publishing a *production-grade*
persona requires **50+ users, 2+ data sources, and validation**. This preserves the
stricter 50-user bar as a gate rather than a third label, so the two thresholds
stop competing. Rule of thumb: the ladder answers "how much weight does this
carry?", the gate answers "may this leave the room?".

The generator now emits this ladder plus the gate verbatim in its output.

### C2 — Prioritization formula (four competing versions)

The material had `Frequency x Severity x Solvability` (journey workflow),
`(Frequency + Severity + Breadth) x Solvability` (journey reference), a 4-factor
table with no formula (synthesis workflow), and `Frequency x Severity` (usability
reference).

**Resolution — the formula depends on the object being prioritized:**

- **Opportunities and research findings** (Modes 3 and 5):
  `Priority = (Frequency + Severity + Breadth) x Solvability`, each factor 1-5.
  The additive sum keeps a severe-but-rare problem from being zeroed out; the
  multiplicative solvability term prevents unsolvable problems from winning.
- **Usability issues** (Mode 4): `Priority = Frequency x Severity`. Breadth is
  already captured by frequency (X/Y participants on this task), and solvability is
  a design constraint decided with engineering, not a research score.

### C3 — Journey stage sets (5-stage vs 6-stage vs B2C)

**Resolution:**

- Default for B2B SaaS (also the script's persona scenarios): **Awareness ->
  Evaluation -> Onboarding -> Adoption -> Advocacy**.
- Use the 6-stage set **Awareness -> Consideration -> Acquisition -> Onboarding ->
  Regular Use -> Advocacy** when you need to separate *consideration* from
  *acquisition* — i.e. when marketing owns part of the funnel and needs its own
  touchpoints and owners. Otherwise the extra stage splits one stage's content
  across two columns.
- B2C: Discover -> Browse -> Purchase -> Use -> Return/Loyalty.
- Limit any map to 5-7 stages; more becomes unreadable.

### C4 — The generator fabricated evidence

Pre-fix, `_extract_frustrations` injected "Slow loading times", "Confusing
navigation", "Lack of mobile optimization" whenever data held fewer than 3 pains;
`_select_quote` returned a stock archetype quote with no label. Both directly
violated this skill's own anti-pattern "assumptions labeled as data" and the
persona-component rule that a quote is "authentic voice — direct from interviews".

**Resolution:** fallback frustrations are removed (the output now says "NONE FOUND
IN DATA" instead of inventing three); default quotes remain but carry
`data_backed: false` plus a note; scenario templates carry `data_backed: false`;
and every persona includes a `provenance` block. See the Provenance Rule.

### C5 — power_user classification counted the wrong thing

The signal was `len(patterns['feature_usage']) > 10` — the number of *distinct*
features seen across the entire corpus. With 30 users x 5 features the corpus
trivially exceeds 10, so almost any daily-using sample classified as power_user,
contradicting the documented signal ("daily use, 10+ features", a per-user trait).

**Resolution:** the script now computes **mean features per user** and uses
`>= 10`. The archetype table above states this explicitly.

### C6 — Mobile design implications triggered on one mobile user

`if patterns['devices'].get('mobile', 0) > 0` fired on a single mobile user in a
sample of 45, producing "Mobile-first responsive design" for a sample that was 49%
mobile — contradicting the archetype rule that mobile_first means mobile is
*primary*.

**Resolution:** mobile-first implications now require a **majority** (>50%); a
minority of mobile users yields "Support mobile as a secondary device".

### C7 — Participants per design

The checklist said "5+ participants per design"; the reference said "8-10 per
design" for comparison.

**Resolution:** **5 users find ~75-80% of usability issues** in a single design.
When **comparing** designs (A vs B), use **8-10 per design** — you need per-design
comparison data, not just issue discovery. Validating a fix takes 3.

### C8 — Error rate: 15% target vs 20% trigger

**Resolution:** these are two different numbers doing two different jobs. **<15% is
the design target.** **>20% is the investigation trigger** — the threshold at which
a quantitative signal independently confirms a qualitative pattern. A rate between
them is acceptable but warrants a closer look in the next round.

---

## Output format

Deliverables, in decreasing order of how often you will produce them:

1. **Persona document** — one persona per page max: name, archetype, tagline,
   quote (provenance-checked), demographics (brief), psychographics, behaviors,
   goals, frustrations with evidence, scenarios, design implications, confidence
   label, sample size, sources.
2. **Journey map** — stage x layer grid (actions / touchpoints / emotions 1-5 /
   pain points / opportunities), plus a prioritized opportunity list with the C2
   formula applied and each opportunity classified.
3. **Usability test report** — exec summary (participants, method, tasks), 3 key
   findings, metrics vs targets table, recommendations ranked by priority; detail
   per finding with severity, frequency, quotes, impact, recommendation.
4. **Research synthesis report** — themes with evidence and frequency, sized
   clusters, prioritized recommendations, and an explicit "what we still do not
   know" section.
5. **Research plan** — the filled `assets/research_plan_template.md`.

Every deliverable ends with a **Confidence** line: the label, the sample size, the
sources, and the open questions. A deliverable without one is not finished.

---

## Validation checklists

**Persona:** 20+ users for a publishable persona / 2+ data sources (quant + qual)
/ segment boundaries clear / goals specific and actionable / frustrations carry
evidence / design implications specific / confidence stated / validated with team
and users.

**Journey map:** scope defined (persona, goal, timeframe) / built from real data /
all layers filled / pain points per stage / emotions captured / opportunities
prioritized / metrics defined.

**Usability test:** research questions testable / tasks are scenarios not
instructions / piloted / participant count matches the goal (C7) / success metrics
defined / findings carry severity ratings.

**Synthesis:** data coded with the fixed tag set / patterns rest on 3+ data points
/ findings carry evidence / recommendations actionable / priorities justified.

---

## Confidence and unverified claims

**High confidence** — internally coherent, executable, and standard practice:
the five-mode structure, the coding tag set, the SCENARIO + GOAL + SUCCESS task
formula, the 4-level severity scale, the think-aloud protocol, the persona
component list and its anti-patterns, the service blueprint layering. These are
the load-bearing parts of the skill and they do not contradict each other.

**Medium confidence:**

- **"5 users find ~75-80% of usability issues."** Widely attributed to Nielsen and
  serviceable as a heuristic — but it holds for *qualitative problem discovery in a
  single homogeneous user group on a moderately complex interface*. It does **not**
  hold for estimating problem *severity* or *frequency*, and it degrades with
  heterogeneous audiences or very large/complex products. Quote it as a heuristic
  with those conditions, not as a measured constant.
- **SUS >68 = "above average."** Correct as the standard interpretation of the
  System Usability Scale benchmark; the number itself is a well-established
  convention rather than a property of nature.
- **The equal weights in the C2 formulas.** Chosen for transparency and ease of
  use, not empirically validated. If your org has real fix-cost data, calibrate
  them and record the calibration.

**Low confidence / do not state as fact:**

- **"N=200 for survey statistical significance"** appears in
  `assets/research_plan_template.md`. Unqualified, this is wrong — required N
  depends on margin of error, population size, and expected variance. Do not repeat
  it as a rule. Route survey and experiment sizing to `experiment-analysis`, and
  treat the template's line as a placeholder to be replaced per study.
- **"A persona must represent 15%+ of your user base."** A reasonable working
  convention for deciding primary vs secondary personas, not an evidence-based
  threshold. Present it as a judgment call, and prefer "primary vs secondary vs
  merge" reasoning over the percentage.
- **The example personas in `references/example-personas.md`** are format
  references, not data. Their internal bookkeeping is loose — e.g. a frustration
  "mentioned by 14/20 users" on a base described as "45 users". Copy the structure,
  never the numbers.
- **Sample confidence thresholds themselves.** The ladder in C1 is a
  decision-making convention synthesized from the source material; it is not drawn
  from a power analysis. Where the numbers matter legally or financially, derive
  them properly instead.

---

## Tool reference

### `scripts/persona_generator.py`

Generates a data-driven persona from a user-data list plus optional interview
insights.

| Argument | Values | Default | Description |
|----------|--------|---------|-------------|
| format | (none), `json` | (none) | Human-readable or JSON output |

CLI runs the built-in sample dataset. To use real data, import
`PersonaGenerator` and call `generate_persona_from_data(user_data,
interview_insights)` (see Mode 2).

Output components: name, archetype, tagline, demographics, psychographics,
behaviors, needs_and_goals, frustrations, scenarios, quote, data_points,
design_implications, **provenance** (v2).

### Bundled references

| File | Contents |
|------|----------|
| `references/persona-methodology.md` | Validity spectrum and test, data collection matrix, interview protocol, confidence scoring arithmetic, component depth guide, validation criteria, 5 anti-patterns |
| `references/journey-mapping-guide.md` | Map types, mapping process, stage sets, touchpoint catalog, emotion mapping and curve patterns, opportunity canvas, templates |
| `references/usability-testing-frameworks.md` | Method matrix, participant-count curve, test plan template, task design, moderation scripts, severity scale, analysis matrix, report template |
| `references/example-personas.md` | Three full persona examples plus the JSON output format — format reference only |
| `assets/research_plan_template.md` | Complete study plan skeleton used by Mode 1 |

---

## Related skills

- `customer-research` — VOC mining, ICP/messaging personas, digital watering holes
- `product-discovery` — assumption mapping and discovery sprints before build
- `experiment-analysis` — significance, MDE, and power-based sample sizing
- `product-analytics` — KPI frameworks, cohort and funnel computation
- `a11y-audit` — accessibility audits
- `design-system-toolkit` — the design system that research findings feed into
