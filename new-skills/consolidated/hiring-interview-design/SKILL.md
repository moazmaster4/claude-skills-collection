---
name: hiring-interview-design
description: "Design role-specific interview loops, competency assessments, and hiring calibration systems. Generates calibrated interview loops by role and level, competency-based question banks with scoring rubrics, and statistical bias/calibration analysis of interview score data. Use when designing interview processes or hiring pipelines, calibrating interview loops, generating interview questions or question banks, designing competency matrices, analyzing interviewer bias or scoring variance, creating scoring rubrics, building debrief facilitation, or optimizing hiring systems."
license: MIT
metadata:
  version: 2.0.0
  author: consolidated from skills by Alireza Rezvani
  category: business
  domain: hiring-systems
  updated: 2026-09-17
  consolidated_from:
    - interview-system-designer
  references_count: 4
  scripts_count: 4
triggers:
  - design interview process
  - interview loop
  - interview panel design
  - hiring pipeline
  - calibrate interview loops
  - interview questions
  - question bank
  - competency matrix
  - interviewer bias
  - scoring rubric
  - hiring calibration
  - interview debrief
  - structured interview
  - hiring system
---

# Hiring Interview Design

Comprehensive interview loop planning and calibration support for role-based hiring systems: create
structured interview loops, standardize question quality, and keep hiring signal consistent across
interviewers.

**Bias and legal sensitivity.** Hiring is where well-meaning process design creates legal exposure.
The bias-mitigation and legal-compliance material in this skill is a prompt for process design, not
legal advice — review your process with counsel for your jurisdiction before relying on it.

---

## When to use

**Use this skill when:**

- Designing an interview loop for a role and level (junior → principal).
- Building a competency matrix or scoring rubric.
- Generating a standardized question bank with rubrics and calibration examples.
- Running an interview debrief, or fixing debriefs that drift into impressions.
- Analyzing interview score data for interviewer calibration or bias patterns.

**Do NOT use this skill when:**

- You need to actually interview a candidate (it designs the process; it does not conduct it).
- The question is compensation, leveling philosophy, or workforce planning.

---

## Tools

Four Python tools, all pure standard library (no dependencies). **Run from a working directory
where output files are wanted** — the three full-featured tools write reports into the current
directory.

```bash
# Lightweight loop plan (fastest, no files written)
python3 scripts/interview_planner.py --role "Senior Software Engineer" --level senior
python3 scripts/interview_planner.py --role "Product Manager" --level mid --json

# Full loop designer (writes .json/.txt reports to CWD)
python3 loop_designer.py --role "Senior Software Engineer" --level senior
python3 loop_designer.py --input assets/sample_role_definitions.json --output loops/
python3 loop_designer.py --role "Product Manager" --level mid --team growth \
  --competencies leadership,strategy,analytics --format json

# Question bank generator (writes to CWD)
python3 question_bank_generator.py --role "Frontend Engineer" --competencies react,typescript,system-design
python3 question_bank_generator.py --role "Product Manager" --question-types behavioral,leadership --num-questions 15
python3 question_bank_generator.py --role "DevOps Engineer" --levels junior,mid,senior --output questions/

# Calibration / bias analysis (writes to CWD)
python3 hiring_calibrator.py --input assets/sample_interview_results.json --analysis-type comprehensive
python3 hiring_calibrator.py --input interview_data.json --analysis-type bias --competencies technical,leadership
python3 hiring_calibrator.py --input historical_data.json --trend-analysis --period quarterly
# analysis types: comprehensive | bias | calibration | interviewer | scoring
```

Levels supported: junior, mid, senior, staff (also principal/lead, mapped to staff). Minimum 5
interviews are required for statistical analysis; below that the calibrator reports insufficient
data.

---

## Modes / Frameworks

### Mode 1 — Loop Design by Level (from `interview-system-designer`)

| Level | Loop shape |
|-------|-----------|
| Junior / Mid | Fundamentals, debugging, growth potential; concise loops with coding + behavioral validation |
| Senior | Add system design and leadership rounds; evaluate tradeoff quality, mentoring, cross-team collaboration |
| Staff+ | Architecture direction and organizational impact; strategy, influence, long-term technical judgment |

Competency areas: technical depth (implementation, design, quality); problem solving (ambiguity,
prioritization); collaboration (communication, stakeholder alignment); leadership (ownership,
mentoring, influence).

`loop_designer.py` produces total duration, round count, per-round objectives and focus areas,
formats, interviewer skill requirements, and standardized scorecards. A senior SWE loop comes out
to ~5 rounds / 300 minutes; a mid PM loop ~3 rounds / 180 minutes. `expected_outputs/` contains
reference examples of both.

### Mode 2 — Competency Matrices (from `interview-system-designer`; full matrices in `competency_matrix_templates.md`)

Level-by-level expectations for Software Engineering, Product Management, Design, Data Science,
DevOps, and Engineering Management — technical competencies plus behavioral/leadership competencies,
each across four level bands (e.g., junior / mid / senior / staff+). Use them to calibrate
expectations, select which competencies a loop must assess, and to keep level standards consistent
across roles. Customize by industry, company stage, and team need; validate quarterly with hiring
managers and recent hires.

Matrices also serve growth and promotion conversations — the level standard is the same object in
both directions, which is what makes a rubric durable.

### Mode 3 — Question Banks and Scoring (from `interview-system-designer`)

Question types: **technical** (coding problems, system design, domain challenges), **behavioral**
(STAR-method past experience), **situational** (hypothetical scenarios testing decision-making).
Banks are organized by competency with level-appropriate difficulty, follow-up probes, and
calibration examples of different-quality responses.

**Scoring rubric baseline (4-point):**
- `4` — exceeds level expectations with strong evidence
- `3` — meets expectations consistently
- `2` — partial signal with notable gaps
- `1` — does not meet baseline requirements

Every score requires written rationale, especially extremes (1s and 4s). Score **independently
before discussion**; never score by comparison to other candidates.

### Mode 4 — Debrief Facilitation (from `interview-system-designer`; full guide in `debrief_facilitation_guide.md`)

Structure: opening (purpose, agenda, bias reminders, confidentiality) → **individual score sharing,
no discussion** (10–15 min, record on a shared doc, flag 1s and 4s) → competency-by-competency
discussion (present distribution → evidence sharing → calibration; address discrepancies >1 point)
→ overall recommendation with weighted scoring → decision documentation → closing with next steps.

**Recommendation options:** Strong Hire / Hire / No Hire / Strong No Hire.

**Evidence standards — good:** direct quotes; specific behaviors ("they organized their approach
by first..."); observable outcomes ("code compiled on first run and handled edge cases"); process
descriptions; measurable results. **Poor:** gut feelings ("they just seemed off"); comparisons
("not as strong as our last hire"); assumptions ("probably wouldn't fit our culture"); vague
impressions ("didn't seem passionate").

**Bias interruption scripts** (the guide's most reusable asset): affinity → "let's focus on the
job-relevant skills they demonstrated"; halo/horn → "let's score each competency independently";
confirmation → "what evidence might suggest a different assessment?"; attribution → "what role did
the candidate play in achieving this outcome?"

**Recurring debrief challenges with solutions:** "I just don't think they'd fit our culture" (demand
job-relevant evidence; "culture fit" must be evidence-based); widely varying scores with no
explanation (check whether interviewers assessed different competencies or used different
questions); everyone loved/hated and cannot say why (push for evidence, check halo/horn); senior
interviewer dominating (hear from all levels first; assessment ability does not correlate with
seniority); team wants to hire but scores do not support it (check rubrics against actual job
requirements).

### Mode 5 — Calibration and Bias Analysis (from `interview-system-designer`)

Run quarterly. Track interviewer scoring variance, score distributions, pass rates, time-to-
decision, offer acceptance, and new-hire performance correlation.

Bias types to watch, with mitigations: **affinity** (favoring similarity — diversify panels, score
to competencies); **halo/horn** (one trait spreading — score each competency independently);
**confirmation** (seeking evidence for the first impression — standardized questions, alternative
interpretations); **attribution** (success = luck for some, skill for others — focus on the
candidate's specific role in outcomes); **cultural** (penalizing communication styles that differ
from the team norm — define job-relevant criteria); **educational** (over-weighting pedigree —
assess demonstrated skill); **experience** (discounting transferable skills).

Structural mitigations: blind resume review with standardized criteria and multiple independent
screeners; diverse rotating panels; standardized question sets per competency; identical protocols
and setup for all candidates; accommodation offered proactively without requiring disclosure;
independent scoring before any discussion; documented rationale for extreme scores.

**Emergency bias response:** pause the interview if significant bias is observed; address the
interviewer privately; document the incident; continue with fair assessment; flag for the debrief.
Post-interview: report immediately to the hiring manager/HR; consider an additional interviewer for
a second opinion; review whether the assessment was affected; coach, retrain, and remove from
rotation if the pattern persists.

**Legal compliance reminders:** protected characteristics (age, race, color, religion, sex,
national origin, disability, veteran status, pregnancy, genetic information, sexual orientation,
gender identity — plus anything protected by local law); prohibited questions (family planning,
marital status, age unless BFOQ, religion or politics, disability status absent voluntary
accommodation disclosure, arrest records without conviction relevance, financial status unless
job-relevant); documentation must be consistent across candidates and free of observations about
protected characteristics.

---

## Conflict resolutions (explicit decision rules)

### Conflict A — The documentation split-brain: which tool actually generates a loop?

The source SKILL.md documents only `scripts/interview_planner.py` and a 5-step workflow around it;
the README.md documents three larger tools (`loop_designer.py`, `question_bank_generator.py`,
`hiring_calibrator.py`) with extensive options. A user following the SKILL alone would never
discover the three main tools; a user following the README alone would never see the planner.

- Reading 1 (SKILL.md is authoritative): the three big scripts are legacy; `interview_planner.py`
  is the intended tool.
- Reading 2 (README is authoritative): the SKILL is a thin stub; the three scripts are the product.
- Reading 3 (both are live): they serve different fidelity needs.

**Resolution (high confidence — Reading 3, verified by execution).** All four scripts were run in
this environment and all four work, so none is dead code. `interview_planner.py` is a dependency-
free 130-line planner that prints instantly and writes no files — it is the right tool for a quick
answer in conversation. The three root-level tools are the full-featured versions: `loop_designer`
emits richer loops with formats and scorecards; `question_bank_generator` produces rubriced banks
the planner cannot; `hiring_calibrator` has no counterpart at all. Decision rule: **use
`interview_planner.py` for fast in-conversation loop sketches; use `loop_designer.py` when the loop
will be saved, shared, or put into an ATS; use the other two for their unique capabilities.** This
merged skill documents all four (repairing the split-brain) and notes that the three full tools
write files into the working directory.

**Known defect (observed, not inferred):** `interview_planner.py` assigns behavioral questions to
the "Screen" round, because its matcher keys on "coding/system/leadership" and falls through to
behavioral for anything else. The full `loop_designer.py` does not have this issue — another reason
to prefer it for anything saved or shared.

### Conflict B — Same tool, two invocation paths (`scripts/interview_planner.py` vs repo root)

The SKILL says `scripts/interview_planner.py`; the three other scripts sit at the repo root with no
`scripts/` prefix, as the README shows.

**Resolution (high confidence):** an artifact of the source's directory layout, not a deliberate
design. In this merged skill all four are documented with their actual relative paths
(`scripts/interview_planner.py`; the other three at the skill root). Paths are relative to the
skill directory; use the absolute path when invoking from elsewhere.

### Conflict C — "Culture fit" must be evidence-based vs. the competency matrix telling you to add company culture competencies

The bias checklist and debrief guide repeatedly attack "culture fit" as a bias vector; the matrix
customization guidance says to add company-specific values and cultural competencies.

**Resolution (high confidence — the two are different uses of the word):** the attacked version is
*interpersonal comfort* ("would I get a beer with them"), which is where affinity and cultural bias
hide. The permitted version is *values-based behavioral assessment* — defined, observable,
rubric-scored behaviors derived from documented company values. Decision rule: assess culture only
through pre-defined behavioral anchors tied to stated values, scored like any other competency with
evidence — never through rapport or similarity. Where a "culture" judgment cannot be stated as a
rubriced behavior, it does not belong in the decision. (This aligns with `culture-design`, which
defines values as observable behaviors with counter-examples — import those anchors here rather
than inventing new ones.)

### Conflict D — Weighted scoring vs. minimum thresholds vs. veto

The debrief guide prescribes a weighted score calculation, then "check minimum threshold
requirements," then "avoid veto power unless based on clear, documented evidence."

**Resolution (medium confidence — sequence them, don't choose):** they operate at different points.
Decision rule: thresholds act as gates on critical competencies (a candidate below the floor on a
critical competency is a No Hire regardless of the weighted average); the weighted score ranks
candidates who clear all gates; veto is reserved for documented, rubric-based critical-competency
failure and must be recorded with evidence and dissenting opinions. A veto that cannot cite a
specific competency and score is not a veto — it is a preference.

### Conflict E — Scoring scale: 4-point rubric vs. the calibrator's numeric scores (e.g., 3.5)

The rubric defines integers 1–4; the calibrator consumes continuous values like 3.5 from the sample
data.

**Resolution (high confidence):** the rubric integer is the *assessment*; decimals arise when scores
are averaged across interviewers or competencies, and the calibrator operates on aggregates. Decision
rule: interviewers score integers with written rationale; aggregation and analysis may produce
decimals. Do not instruct interviewers to record 3.5 — that is a hedge that defeats rubric
calibration.

---

## Step-by-step procedure

1. **Define the role and level.** Start from the competency matrices and confirm with the hiring
   manager which 4–6 competencies the loop must assess, and which are critical (gated).
2. **Generate the loop.** `interview_planner.py` for a quick sketch; `loop_designer.py` for a saved,
   shareable artifact. Verify each round has a distinct competency focus — overlapping rounds waste
   candidate and interviewer time.
3. **Build the question bank.** `question_bank_generator.py` per competency and level, with
   technical/behavioral/situational coverage, probes, and calibration examples. Confirm no question
   touches a protected characteristic (Mode 5 legal list).
4. **Assemble the panel** with diversity in seniority and background, rotation to prevent bias
   patterns, and interviewers whose bias training is current.
5. **Standardize the protocol** — identical questions per competency, consistent time allocations,
   same setup and background information for all interviewers, defined handoffs, and accommodation
   offered proactively.
6. **Conduct interviews** with independent scoring immediately afterward, evidence documented, no
   cross-interviewer discussion before the debrief.
7. **Facilitate the debrief** (Mode 4): scores first, then evidence per competency, then the
   recommendation. Apply the bias-interruption scripts as needed.
8. **Document the decision** — final scores, recommendation with rationale, key strengths and
   development areas with evidence, dissenting opinions, onboarding considerations.
9. **Analyze quarterly** with `hiring_calibrator.py`: interviewer calibration, score distributions,
   pass rates by demographic group, and correlation of interview scores with new-hire performance.
10. **Close the loop** — update the matrices, questions, and rubrics based on quality-of-hire
    outcomes and any bias patterns found. Track interview signal against new-hire outcomes; that
    validation is what makes the loop trustworthy over time.

---

## Common pitfalls

- Overweighting one round while ignoring other competency signals
- Using unstructured interviews without standardized scoring
- Skipping calibration sessions for interviewers
- Changing the hiring bar without documenting the rationale
- Questions that reveal protected characteristics or invite small talk that does
- Comparing candidates to each other instead of to the rubric
- Scoring after group discussion has started (anchoring destroys independence)
- Same question bank forever — update based on predictive validity

---

## References

- `references/interview-frameworks.md` — loop design by level, competency areas, the 4-point rubric
  baseline, calibration guidelines, and bias-reduction baseline.
- `references/competency_matrix_templates.md` — full competency matrices (technical + behavioral)
  for SWE, PM, Design, Data Science, DevOps, and Engineering Management across four level bands;
  customization and matrix-validation process.
- `references/bias_mitigation_checklist.md` — the complete phase-by-phase checklist (job
  description, sourcing, resume screening, panel composition, process design, during-interview
  behavior, scoring, debrief, post-interview monitoring), seven bias types with mitigations,
  emergency response protocol, and legal compliance reminders.
- `references/debrief_facilitation_guide.md` — facilitator preparation, meeting structure with
  timings, structured discussion questions, evidence quality standards, bias-interruption scripts,
  decision documentation framework, and the recurring-challenge solutions.
- `assets/sample_role_definitions.json`, `assets/sample_interview_results.json` — sample inputs for
  the tools.
- `expected_outputs/` — reference outputs for a senior SWE loop and a senior PM question bank, in
  both JSON and text.

---

## Confidence & unverified claims

- **High confidence:** all four scripts were executed successfully in this environment and produce
  the documented outputs. The loop-by-level guidance, 4-point rubric, debrief structure, evidence
  standards, and bias-type taxonomy are internally coherent and consistent with structured-hiring
  practice. The legal-compliance list of protected characteristics and prohibited question areas
  reflects US federal categories correctly.
- **Medium — `hiring_calibrator.py` output reliability.** On the shipped sample data the tool
  reports a Health Score of 1.000 ("Excellent"), Bias Score 0.000, and zero recommendations. That
  result is more plausibly an artifact of a small, near-uniform sample and coarse metrics than
  evidence of a perfectly calibrated panel. **Treat the calibrator's outputs as a prompt to
  investigate, never as proof that bias is absent.** Statistical bias detection on <30 interviews
  per cell has low power; a "no bias found" result from any tool is not a defensible legal or
  ethical position on its own.
- **Medium — statistical methods.** The tool's trend and variance analyses are reasonable, but the
  specific thresholds it uses for flagging outliers are not documented or validated against any
  external standard. Verify any flagged pattern manually with a domain expert before acting on it
  in an employment decision.
- **Medium — level-band expectations in the matrices.** Reasonable and internally consistent, but
  they are this skill's construction, not an industry standard. Calibrate them against your own
  organization's levels and your market.
- **Low — round durations and loop lengths** (e.g., 300 minutes for a senior loop, 180 for mid).
  Generated defaults, not validated benchmarks. Candidate experience and role reality should
  override; a 5-hour loop is a legitimate reason to lose good candidates.
- **Low — "performance correlation" guidance.** Tracking interview scores against new-hire
  performance is the right practice, but no tool here performs that analysis and no benchmark for
  what correlation is "good" is provided. Treat it as a process to build, not a result to expect.
- **Jurisdiction caveat.** The legal material reflects US federal employment categories. EU member
  states, the UK, Canada, and others have their own protected-class lists, data-retention rules for
  interview records, and restrictions on collecting demographic data at all — collecting the
  demographic fields this skill's calibrator consumes may itself be restricted in some
  jurisdictions. Review with local counsel before implementing demographic bias analytics.
