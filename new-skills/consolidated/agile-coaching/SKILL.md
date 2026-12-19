---
name: agile-coaching
description: "Data-driven Scrum Master and agile coaching skill. Use when the user asks about sprint planning, velocity tracking or forecasting, Monte Carlo sprint forecasts, retrospectives or retro facilitation formats, daily standups, sprint reviews, backlog grooming/refinement, story points, burndown or burnup charts, blockers and impediment resolution, sprint health or team health checks, psychological safety, team maturity (Tuckman stages), commitment calibration, scope creep mid-sprint, or agile team coaching generally. Runs three Python analysis tools over a sprint JSON export (Jira-style) to produce probabilistic velocity forecasts, a weighted 6-dimension sprint health grade, and retrospective action-item/maturity analytics, then coaches stage-appropriate interventions."
license: MIT
metadata:
  version: 3.0.0
  author: Alireza Rezvani (consolidated from scrum-master)
  category: project-management
  domain: agile-development
  engineering-family: agile-coaching
  consolidated-from:
    - scrum-master
  updated: 2026-09-17
  python-tools: scripts/velocity_analyzer.py, scripts/sprint_health_scorer.py, scripts/retrospective_analyzer.py
  reference-docs: references/velocity-forecasting-guide.md, references/team-dynamics-framework.md, references/retro-formats.md
  template-assets: assets/sprint_report_template.md, assets/team_health_check_template.md, assets/sample_sprint_data.json
  tech-stack: scrum, agile-coaching, team-dynamics, data-analysis
---

# Agile Coaching & Scrum Mastery

Data-driven Scrum Master skill combining sprint analytics, probabilistic forecasting, and
team-development coaching. The load-bearing value is the three Python analysis scripts and the
workflows that consume their output; the `references/` and `assets/` directories carry the deeper
framework detail.

This skill consolidates the former `scrum-master` skill. It is fully self-contained — every
script, reference, template, and fixture it needs lives under this directory.

---

## Table of Contents

- [When to Use](#when-to-use)
- [Modes & Frameworks](#modes--frameworks)
- [Analysis Tools & Usage](#analysis-tools--usage)
- [Input Requirements](#input-requirements)
- [Sprint Execution Workflow](#sprint-execution-workflow)
- [Team Development Workflow](#team-development-workflow)
- [Conflict Resolutions & Decision Rules](#conflict-resolutions--decision-rules)
- [Key Metrics & Targets](#key-metrics--targets)
- [Output Formats](#output-formats)
- [Limitations](#limitations)
- [Confidence & Unverified Claims](#confidence--unverified-claims)
- [Related Skills](#related-skills)

---

## When to Use

Invoke this skill whenever the user is operating in a Scrum Master / agile coach capacity and any
of these apply:

- **Sprint planning** — they need a defensible commitment number, not a guess or a raw average.
- **Velocity questions** — trend is improving/declining/stable, predictability is bad, numbers
  swing sprint to sprint.
- **Forecasting** — "how much can we deliver by end of quarter?" / "when will this be done?"
- **Retrospectives** — designing a retro, picking a format, or diagnosing why retros spin without
  producing change.
- **Standup dysfunction** — low participation, hidden blockers, status-theft instead of
  help-seeking.
- **Sprint review** — presenting delivery context to stakeholders beyond the demo.
- **Team health / maturity** — scoring team health, assessing psychological safety, placing the
  team on Tuckman stages, deciding whether to push process or protect safety first.
- **Blocker / impediment triage** — aging blockers, escalation thresholds.
- **Backlog grooming / refinement** — sizing and readiness (see the *Related Skills* link to
  agile-product-owner for the story-writing side).

Do **not** use this skill for portfolio-level prioritization (that is senior-pm territory) or for
writing user stories and acceptance criteria (agile-product-owner). It is a team-execution and
team-development skill.

---

## Modes & Frameworks

The skill operates in three complementary modes. They are genuinely different methods for
different jobs, not redundant variants — pick the mode to the question.

### Mode 1 — Probabilistic Forecasting (source: `scrum-master`, `references/velocity-forecasting-guide.md`)

Monte Carlo simulation over historical velocity to produce confidence-interval forecasts rather
than point estimates. Core principle: **give stakeholders a range with a confidence level, never a
single number.**

- Samples from the historical velocity distribution, sums across the forecast horizon, and reads
  percentiles off the simulated totals.
- 10,000 iterations; confidence levels reported at 50 / 70 / 85 / 95%.
- Trend detection via linear regression; volatility via coefficient of variation (CV).

### Mode 2 — Multi-Dimension Health Scoring (source: `scrum-master`)

A weighted 0–100 grade across six dimensions that converts raw sprint data into a single
comparable number plus per-dimension drill-down. Use it to make "how is the team doing"
answerable in one sentence and actionable in three.

### Mode 3 — Team Development Coaching (source: `scrum-master`, `references/team-dynamics-framework.md`, `references/retro-formats.md`)

Tuckman stage assessment (forming / storming / norming / performing / adjourning), psychological
safety building, conflict facilitation, and a library of eight retrospective formats. This is the
human-systems mode — it decides *what to change about how the team works together*, which the
metrics modes cannot answer.

---

## Analysis Tools & Usage

All three scripts take one positional argument (a JSON data file) and accept `--format text`
(default) or `--format json`.

### 1. Velocity Analyzer — `scripts/velocity_analyzer.py`

Rolling averages, linear-regression trend detection, Monte Carlo simulation, and anomaly detection.

```bash
# Text report (human-readable)
python3 scripts/velocity_analyzer.py sprint_data.json --format text

# JSON for downstream processing
python3 scripts/velocity_analyzer.py sprint_data.json --format json > analysis.json
```

**Outputs:** velocity trend (`strong_improvement` / `improvement` / `stable` / `decline` /
`strong_decline`), coefficient of variation, 6-sprint Monte Carlo forecast at 50 / 70 / 85 / 95%
confidence, rolling averages (3 / 5 / 8 sprint windows), and anomaly flags (z-score based) with
deviation magnitude and expected range.

**Validation:** with fewer than 3 sprints the trend and forecast return `insufficient_data` /
`insufficient_historical_data` rather than fabricating a result. If you see that, stop and ask the
user: *"Velocity analysis needs at least 3 sprints. Please provide additional sprint data."*
6+ sprints are recommended before treating the Monte Carlo percentiles as statistically meaningful.

**Known behavior — the forecast is not byte-identical across runs.** The simulation is not seeded,
so the 95% interval wanders by roughly ±1 point between invocations on the same input. Treat the
intervals as approximate; do not report them to a precision finer than whole points, and never
diff two runs expecting agreement.

### 2. Sprint Health Scorer — `scripts/sprint_health_scorer.py`

Scores team health across 6 weighted dimensions into an overall 0–100 grade.

| Dimension | Weight | Target |
|---|---|---|
| Commitment Reliability | 25% | >85% sprint goals met |
| Scope Stability | 20% | <15% mid-sprint changes |
| Blocker Resolution | 15% | <3 days average |
| Ceremony Engagement | 15% | >90% participation |
| Story Completion Distribution | 15% | High ratio of fully done stories |
| Velocity Predictability | 10% | CV <20% |

```bash
python3 scripts/sprint_health_scorer.py sprint_data.json --format text
```

**Outputs:** overall health score + grade, per-dimension scores with recommendations, and detailed
counts (stories, blockers, team size, resolution times).

**Validation:** requires 2+ sprints. When ceremony or story-completion data is absent, the
affected dimensions score 0 with grade `insufficient_data` — report those gaps explicitly to the
user rather than letting the overall score silently absorb a zero.

### 3. Retrospective Analyzer — `scripts/retrospective_analyzer.py`

Action-item completion, recurring themes, sentiment trends, retrospective quality, and team
maturity.

```bash
python3 scripts/retrospective_analyzer.py sprint_data.json --format text
```

**Outputs:** action-item completion rate by priority and owner, overdue analysis, recurring-theme
persistence and trends, sentiment balance, retrospective quality trend, team maturity score with
level, and improvement velocity.

**Maturity levels the script actually emits:** `forming` (<55), `developing` (55–69), `performing`
(70–84), `high_performing` (≥85). The score is the mean of five indicators: action-item focus,
sentiment balance, theme consistency, participation, and follow-through.

**Validation:** requires 3+ retrospectives for trend analysis. With fewer, trend fields come back
empty or `insufficient_data` — say so and offer partial theme analysis only.

---

## Input Requirements

All scripts accept one JSON file following the schema in `assets/sample_sprint_data.json`:

```json
{
  "team_info": { "name": "string", "size": 5, "scrum_master": "string", "product_owner": "string" },
  "sprints": [
    {
      "sprint_number": 1,
      "sprint_name": "string",
      "start_date": "2024-01-08",
      "end_date": "2024-01-19",
      "planned_points": 22,
      "completed_points": 18,
      "added_points": 0,
      "removed_points": 0,
      "carry_over_points": 2,
      "team_capacity": 5,
      "working_days": 10,
      "team_size": 5,
      "stories": [
        { "id": "US-101", "title": "string", "points": 8, "status": "completed",
          "assigned_to": "string", "created_date": "2024-01-08",
          "completed_date": "2024-01-16", "blocked_days": 0, "priority": "high" }
      ],
      "blockers": [
        { "id": "B-001", "description": "string", "created_date": "2024-01-10",
          "resolved_date": "2024-01-12", "resolution_days": 2,
          "affected_stories": ["US-103"], "category": "external" }
      ],
      "ceremonies": {
        "daily_standup": { "attendance_rate": 0.92, "engagement_score": 0.85 },
        "sprint_planning": { "attendance_rate": 1.0, "engagement_score": 0.9 },
        "sprint_review": { "attendance_rate": 0.96, "engagement_score": 0.88 },
        "retrospective": { "attendance_rate": 1.0, "engagement_score": 0.95 }
      }
    }
  ],
  "retrospectives": [
    { "sprint_number": 1, "date": "2024-01-19", "facilitator": "string",
      "attendees": 5, "duration_minutes": 75,
      "went_well": ["string"], "to_improve": ["string"],
      "action_items": [
        { "id": "AI-001", "description": "string", "owner": "string", "priority": "high",
          "due_date": "2024-01-26", "status": "completed", "created_sprint": 1,
          "completed_sprint": 2, "category": "process", "effort_estimate": "medium" }
      ] }
  ]
}
```

Map exported Jira / Azure DevOps fields onto this schema before running the scripts. The sample
file contains a complete 6-sprint worked example.

**Reference fixtures:** `assets/sample_sprint_data.json` (6-sprint example),
`assets/expected_output.json` and `assets/expected_velocity_output.json` (the corresponding
expected results, regenerated from live script output). Against the sample the tools report:
velocity mean 20.2 pts, CV 13.1%, health score 78.3/100 (grade *good*), action-item completion
46.7%, maturity *high_performing*. Use these as a sanity check that the scripts are behaving.

---

## Sprint Execution Workflow

### Sprint Planning

1. Run velocity analysis:
   ```bash
   python3 scripts/velocity_analyzer.py sprint_data.json --format text
   ```
2. **Use the 70% confidence interval as the recommended commitment ceiling** for the sprint
   backlog. See the decision rule below on when to move off 70%.
3. Review the health scorer's Commitment Reliability and Scope Stability scores to calibrate how
   firmly to negotiate with the Product Owner — a team with poor Scope Stability needs a lower
   commitment, not a pep talk.
4. If CV >20%, surface volatility to stakeholders explicitly and quote a range, never a point.
5. Document capacity assumptions (leave, dependencies, hiring) so the retrospective can compare
   commitment against actual availability rather than against an unexamined guess.

### Daily Standup

1. Track participation and help-seeking — "who needs help?" rather than "any blockers?". Feed
   ceremony data into the health scorer at sprint end.
2. Log every blocker with the date opened; resolution time feeds the Blocker Resolution dimension.
3. Escalate proactively once a blocker passes **2 days unresolved**, and record it in the sprint
   data. Note the tension with the <3-day average target, resolved below.

### Sprint Review

1. Present the velocity trend and health score *alongside* the demo so stakeholders get delivery
   context, not just features.
2. Capture scope-change requests raised in the review as scope-change events for the next scoring
   cycle — otherwise Scope Stability will silently flatter the team.

### Sprint Retrospective

1. Run the health and retrospective analyzers before the session:
   ```bash
   python3 scripts/sprint_health_scorer.py sprint_data.json --format text > health.txt
   python3 scripts/retrospective_analyzer.py sprint_data.json --format text > retro.txt
   ```
2. Open with the health score and the lowest-scoring dimensions to focus discussion.
3. Use the action-item completion rate to decide how many new actions the team can realistically
   absorb: **≤3 new action items if completion rate is under 60%.** A team that completes 40% of
   its actions and takes on five more is manufacturing failure.
4. Assign every action item an owner and a measurable success criterion before closing. An action
   without an owner and a criterion is a wish.
5. Record new action items back into `sprint_data.json` so the next cycle can track them.

**Choosing a retro format:** `references/retro-formats.md` carries eight formats (Start/Stop/
Continue, Glad/Sad/Mad, 4Ls, Sailboat, Timeline, Starfish, Speed Dating, Three Little Pigs) with
facilitation scripts and timeboxes. Rotate every 2–3 sprints, let the team choose occasionally, and
match format to mood — Three Little Pigs for technical/architecture concerns, Glad/Sad/Mad when
morale is the real question, Timeline when a sprint was chaotic and the team needs to see the
shape of it.

---

## Team Development Workflow

### Assessment

```bash
python3 scripts/sprint_health_scorer.py team_data.json --format text > health_assessment.txt
python3 scripts/retrospective_analyzer.py team_data.json --format text > retro_insights.txt
```

- Map the retrospective analyzer's maturity level to a development stage (see the mapping rule
  below).
- Supplement with an anonymous psychological safety pulse survey and individual 1:1 observations.
  The metrics are a hypothesis; the conversations are the evidence.
- **If maturity is `forming` or `developing`, prioritize safety and conflict facilitation before
  process optimization.** Process tuning on an unsafe team is cosplaying agility.

### Intervention

Stage-specific facilitation (full detail in `references/team-dynamics-framework.md`):

| Stage | Focus |
|---|---|
| Forming | Structure, process education, trust building |
| Storming | Conflict facilitation, psychological safety maintenance |
| Norming | Autonomy building, process ownership transfer |
| Performing | Challenge introduction, innovation support |
| Adjourning | Knowledge transfer, legacy, closure |

### Progress Measurement

- **Each sprint:** re-run the health scorer; target ≥5 points of overall improvement per quarter.
- **Monthly:** psychological safety pulse; target >4.0/5.0.
- **Quarterly:** full maturity re-assessment via the retrospective analyzer.
- If scores plateau or regress for 2 consecutive sprints, escalate the intervention strategy — a
  plateau is data, not a rest period.

---

## Conflict Resolutions & Decision Rules

These are the points where the source material gave inconsistent or contradictory advice, and the
resolution that was adopted.

### 1. Maturity levels vs Tuckman stages — *resolved, high confidence*

The retrospective analyzer emits `forming` / `developing` / `performing` / `high_performing`, but
the team-dynamics framework and the coaching workflow talk in Tuckman's
forming / storming / norming / performing. Naively comparing the two yields nonsense.

**Rule:** map by score band, not by name:

| Script level | Score | Treat as Tuckman stage |
|---|---|---|
| `forming` | <55 | Forming |
| `developing` | 55–69 | Storming → Norming transition |
| `performing` | 70–84 | Norming → Performing |
| `high_performing` | ≥85 | Performing |

A `developing` team is doing the storming work — that is the moment for conflict facilitation and
safety maintenance, not for autonomy push. The original skill told you to intervene on `storming`,
a level the script never emits; the mapping above is what makes that instruction executable.

### 2. Blocker escalation at 2 days vs <3-day average target — *resolved, both true, high confidence*

The standup workflow says escalate at 2 days unresolved; the health target is an *average* under
3 days.

**Rule:** both hold. Escalate individual blockers at 2 days *because* the target is a 3-day
average — a 3-day average is only achievable if the outliers get escalated early. If you wait for
the average to degrade, the metric is already broken.

### 3. Sample-size thresholds: 3 vs 6 vs 6–8 sprints — *resolved, high confidence*

The scripts hard-stop forecasting below 3 sprints; the skill text says 6+ for statistically
significant Monte Carlo; the forecasting guide says 6–8.

**Rule:** treat 3 sprints as the *floor* (below it, no forecast is offered at all) and 6 as the
*threshold of trust* (below it, report the interval but label it low-confidence and say so to the
user). The guide's 6–8 range is the conservative end; 6 is a reasonable working line. Never let a
3-sprint forecast be presented as a 6-sprint forecast's equal.

### 4. Which confidence level to commit to — *resolved, high confidence*

The planning workflow fixes the 70% interval as the commitment ceiling, which reads as universal.
It is not.

**Rule:** 70% is the default for a reasonably stable team (CV <20%). Move deliberately:
- **High volatility (CV >20%):** commit at the 85% interval or quote a range; the 70% number is
  borrowed optimism.
- **Consistent over-delivery (commitment ratio persistently >100%):** the team is under-committing;
  move toward the 50% interval and investigate why estimates are padded.
- **Regulatory / hard-deadline work:** use 85–95% and say the probability out loud.

### 5. "Normal distribution" assumption for velocity — *flagged, medium confidence*

The forecasting guide states most teams' velocity is roughly normal after stabilization. Real
velocity series are often right-skewed (disruptions truncate the upside, disasters extend the
downside) and can be bimodal when a team runs two distinct work types.

**Rule:** the analyzer does not assume normality — it samples the empirical distribution, which is
the safer choice, and this is what you should rely on. Treat the guide's normal-distribution
material (Z-score tables, μ ± Zσ formulas) as explanatory background for *interpreting* intervals,
not as the method the scripts use. If a team's series is visibly skewed or bimodal, say so and
widen the interval you quote.

### 6. Health score with missing dimensions — *resolved, high confidence*

Absent data scores 0 and drags the overall grade down silently.

**Rule:** always read the per-dimension grades. If any dimension reports `insufficient_data`,
report the overall score as *partial* and tell the user exactly which fields to supply. Never
present a 0-weighted-into-the-total as if it were a measured weakness.

---

## Key Metrics & Targets

| Metric | Target |
|---|---|
| Overall Health Score | >80/100 |
| Psychological Safety Index | >4.0/5.0 |
| Velocity CV (predictability) | <20% |
| Commitment Reliability | >85% |
| Scope Stability | <15% mid-sprint changes |
| Blocker Resolution Time | <3 days |
| Ceremony Engagement | >90% |
| Retrospective Action Completion | >70% |

Targets are calibrated for **5–9 member teams**. Outside that range they need adaptation, and a
10-person "team" is usually two teams sharing a standup.

---

## Output Formats

### Sprint report

Use `assets/sprint_report_template.md` — a full fill-in-the-blank report covering executive
summary, delivery/process/quality dashboards, story and blocker tables, velocity trend,
retrospective insights, risks, and next-sprint planning. This is the artifact to hand a
stakeholder who wants more than the demo.

### Team health check

Use `assets/team_health_check_template.md` — a Spotify-style squad health check across nine
dimensions (delivering value, learning, fun, health of codebase, mission clarity, suitable
process, support, speed, pawns-or-players) on a green/yellow/red traffic-light scale, plus a
psychological safety section and a follow-up plan. Use it when the quantitative scores and the
team's mood disagree — the traffic-light format surfaces morale that a 0–100 score averages away.

### Script output

Text reports are print-formatted and human-readable; JSON mirrors the same structure for
downstream processing. Prefer `--format json` when chaining into another tool or generating a
report, `--format text` when showing a human.

---

## Limitations

- **Sample size:** fewer than 6 sprints reduces Monte Carlo confidence; always state confidence
  intervals, never point estimates.
- **Unseeded simulation:** forecasts vary slightly run to run; report whole points only.
- **Data completeness:** missing ceremony or story-completion fields suppress affected scoring
  dimensions — report gaps explicitly, never silently.
- **Context sensitivity:** script recommendations must be interpreted alongside organizational
  context the JSON cannot capture.
- **Quantitative bias:** metrics do not replace qualitative observation; combine scores with
  direct team interaction. A green dashboard and a miserable team coexist easily.
- **Team size:** techniques are optimized for 5–9 member teams.
- **External factors:** cross-team dependencies and organizational constraints are not modeled by
  single-team metrics.
- **Velocity is a lagging, local measure:** it says nothing about whether the team built the right
  thing. That question belongs to the Product Owner.

---

## Confidence & Unverified Claims

- **High confidence:** the three scripts run correctly against the sample fixture and reproduce
  the numbers quoted here (verified by execution). Dimension weights, thresholds, maturity score
  bands, and the maturity-level vocabulary are read directly from the source, not inferred. The
  conflicts in the section above are real contradictions in the source material, not artifacts of
  this consolidation.
- **Medium confidence:** the Tuckman mapping table. It is the most defensible reading of how the
  analyzer's four levels correspond to Tuckman's five stages, but the source never states the
  mapping — it is constructed here to make the coaching workflow executable. If a team's observed
  behavior contradicts its assigned stage, trust the behavior.
- **Low confidence / unverified:** the claim that "most teams' velocity follows a roughly normal
  distribution after stabilization." It is plausible and widely repeated, but this consolidation
  could not verify it against a primary source, and it is not required by the scripts — see
  conflict resolution 5. The case studies in the forecasting guide (stabilizing team, seasonal
  e-commerce team, platform team) are illustrative; their specific accuracy figures (60%→85%,
  40%→80%) are not independently verified and should not be quoted as benchmark expectations.
- **Unverified:** attribution of the psychological safety material to Google's "four components"
  and the specific framing of Edmondson's instrument. The team-dynamics reference describes a
  "7-point scale"; Edmondson's published scale is seven *items* on a five-point Likert response
  format, which is what the health-check template actually uses. This consolidation treats the
  seven-item, five-point reading as correct and the "7-point" label as a naming error; verify
  against the original (Edmondson, *Administrative Science Quarterly* 44(2), 1999) before quoting
  the instrument's format in a formal document.

---

## Related Skills

- **Agile Product Owner** (`product-team/agile-product-owner/`, also mirrored at
  `agile-product-owner/`) — user stories and backlog health feed sprint planning.
- **Senior PM** (`project-management/senior-pm/`, also mirrored at `senior-pm/`) — portfolio health
  context informs sprint priorities.

---

*For deep framework reference see `references/velocity-forecasting-guide.md`,
`references/team-dynamics-framework.md`, and `references/retro-formats.md`. For templates and
worked data see the `assets/` directory.*
