---
name: tech-stack-evaluation
description: >
  Evaluate and compare technologies, frameworks, and cloud providers with weighted scoring,
  5-year TCO, ecosystem health, security/compliance, and migration-risk analysis.
  Use when comparing frameworks or libraries (React vs Vue vs Angular), choosing a database
  (PostgreSQL vs MongoDB), calculating total cost of ownership, assessing ecosystem viability
  or library health, checking security posture and compliance readiness, or planning a
  migration with effort and risk estimates.
version: 2.0.0
metadata:
  family: tech-stack-evaluation
  source_members:
    - tech-stack-evaluator
  domains: [engineering, architecture, platform, finops]
  outputs: [json, markdown, decision-matrix]
  requires_network: false
---

# Technology Stack Evaluation

Data-driven evaluation and comparison of technologies, frameworks, and cloud services,
producing weighted decision matrices, cost projections, and risk-rated recommendations.

---

## When to Use

- Comparing 2+ frontend/backend frameworks or libraries for a new project or rewrite
- Choosing a database, message broker, cache, or runtime for a specific workload
- Calculating build-vs-buy or multi-year total cost of ownership (TCO)
- Assessing whether an open-source library is safe to adopt (ecosystem health / bus factor)
- Checking a dependency's security posture and compliance readiness (SOC2, GDPR, HIPAA, PCI-DSS)
- Planning a migration: complexity, effort, phasing, rollback, and risk

## When NOT to Use

- Trivial choices between near-identical tools — let team preference decide
- Decisions already mandated by policy, an existing contract, or a platform standard
- Production emergencies — reach for monitoring and incident tooling instead
- Evaluating people, vendors-as-organizations, or business partnerships (this scores *technology*)

---

## Modes

Each mode is a named analysis backed by a validated engine. All engines are pure Python and
run offline; they perform no network calls and contain no built-in metric database.

| Mode | Engine | Answers |
|------|--------|---------|
| **Comparison** | `stack_comparator.py` | Which option wins under *our* weighted priorities? |
| **TCO** | `tco_calculator.py` | What does it really cost over N years, including hidden costs? |
| **Ecosystem** | `ecosystem_analyzer.py` | Is this project healthy and safe to depend on? |
| **Security** | `security_assessor.py` | What is its vulnerability track record and compliance readiness? |
| **Migration** | `migration_analyzer.py` | How big a move is this, how long, and what breaks? |
| **Reporting** | `report_generator.py` | Wrap any of the above into an executive or full report |

**Cloud provider comparison (AWS vs Azure vs GCP) has no engine.** The original skill advertised
a "Cloud Comparison" capability and a full provider-selection workflow, but no provider data,
pricing table, or provider code exists anywhere in the library. Treat cloud selection as a
*manual* mode: run TCO per provider using that provider's own pricing, then apply the
weighting rubric in `references/workflows.md` by hand. Do not claim scripted provider output.

---

## Score Provenance — read before any comparison

`stack_comparator` is a **scoring and ranking engine, not a knowledge base.** It contains no
database of framework scores. For each technology it reads per-category scores from the input
(`tech_data.get(category, {}).get('score', 50.0)`) and **defaults to 50.0 for any category you
do not supply.**

This means "Compare React vs Vue" with no scores produces a meaningless 50-vs-50 tie. The
analyst — you — must supply the scores, from current benchmarks, release notes, surveys, and
hands-on experience, and record where each came from. The engine then handles weighting,
aggregation, sensitivity, confidence, and formatting.

Default category weights (must sum to 100):

```
performance 15  scalability 15  developer_experience 20  ecosystem 15
learning_curve 10  documentation 10  community_support 10  enterprise_readiness 5
```

Use-case adjustments fire only when the `use_case` string contains `real-time`, `enterprise`,
or `startup` (e.g. "enterprise-saas" matches; "SaaS dashboard" matches nothing). Set the use-case
string deliberately to engage them, or leave it generic to disable.

---

## Procedure

### 1. Frame the decision

State the use case, scale (users / RPS / data volume), team size and skill mix, hard
constraints (budget, deadline, compliance, existing infra), and the weights — which must sum
to 100. Make assumptions explicit; the report should let a reviewer contest them.

### 2. Gather scores and metrics

Collect the raw inputs per mode. Prefer primary sources: project release pages, security
advisories, package registries, and cloud price lists. Where a number is estimated, mark it.

| Mode | Inputs needed |
|------|---------------|
| Comparison | per-category 0-100 score per technology, weights, use case |
| TCO | team size, hourly rate, training hours, hosting, support, maintenance hours, growth rate, productivity factors |
| Ecosystem | GitHub (stars, forks, contributors, commits/mo, issue response, resolution rate, maintainers), npm (downloads, version, deps, days since publish), community (SO questions, jobs, tutorials, forum), backing type |
| Security | CVE counts (12mo / 36mo), severity split, avg patch days, security features, compliance standards |
| Migration | source and target, LOC, components, team size, devs already skilled in target, deadline |

### 3. Run the analysis

**Every command goes through the single entry point `scripts/evaluate.py`.** The analyzer
modules themselves are import-only libraries with no CLI — running them directly does nothing.

```bash
# Comparison (weighted decision matrix)
python3 scripts/evaluate.py compare --input assets/sample_input_structured.json
python3 scripts/evaluate.py compare --text "Compare React vs Vue for an enterprise SaaS dashboard"

# TCO (multi-year cost projection)
python3 scripts/evaluate.py tco --input assets/sample_input_tco.json --years 5

# Ecosystem health and viability
python3 scripts/evaluate.py ecosystem --input assets/sample_input_ecosystem.json

# Security posture and compliance readiness
python3 scripts/evaluate.py security --input assets/sample_input_security.json --compliance SOC2,GDPR

# Migration complexity, effort, risk, and phased plan
python3 scripts/evaluate.py migration --input assets/sample_input_migration.json
python3 scripts/evaluate.py migration --from angular-1.x --to react --loc 50000 --components 200 --team 6

# Report: pipe any analyzer output into the report generator
python3 scripts/evaluate.py compare --input assets/sample_input_structured.json --output /tmp/cmp.json
python3 scripts/evaluate.py report  --input /tmp/cmp.json --exec-only
python3 scripts/evaluate.py report  --input /tmp/cmp.json --context cli
```

Every subcommand accepts `--output path.json` to write instead of printing, and `--input -`
for stdin. Inputs may be JSON, the simplified YAML dialect understood by `format_detector.py`,
or natural language (natural language yields names and priorities only — scores still default
to 50 unless supplied, per Score Provenance above).

### 4. Sanity-check the numbers

Before trusting a recommendation, verify against the input: does the winner actually lead in the
highest-weighted categories? Is the confidence consistent with the score gap? Is any cost driver
implausibly large or small? Cross-check any score you cannot source.

### 5. Report and record the decision

Emit the executive summary for the decision-maker and the full report for the record. Capture
the final selection, the trade-offs accepted, the risks identified with mitigations, and the
assumptions the whole analysis rested on.

---

## Output Format

All engines return JSON; `report_generator` renders Markdown.

**Comparison** — `technologies` (per-tech category scores, weighted total, strengths, weaknesses),
`recommendation`, `confidence` (0-100), `decision_factors`, `comparison_matrix`.

**TCO** — initial / operational / scaling / hidden costs, year-by-year projection, productivity
impact and net TCO, cost per user, key cost drivers, optimization opportunities.

**Ecosystem** — GitHub / npm / community / corporate-backing / maintenance sub-scores and an
overall 0-100 health score, viability assessment with strengths and risks, adoption recommendation.

**Security** — overall score and grade, vulnerability and patch-responsiveness scores, per-standard
compliance readiness, identified vulnerabilities.

**Migration** — complexity score (1-10) with factor breakdown, per-phase effort and duration,
timeline feasibility against the deadline, technical / business / team risks, phased plan.

**Confidence** is derived from the score gap between the top two options: `<5` points = Low
(40-50%), `5-15` = Medium (50-70%), `>15` = High (70-100%).

---

## Conflict Resolutions and Known Defects

These were found while consolidating the family. The resolutions are binding for this skill.

1. **Documented CLI invocations were no-ops.** `SKILL.md` and `references/workflows.md` showed
   `python scripts/stack_comparator.py --technologies ...`, but the seven analyzer modules have
   no `__main__` block and no argument parser — they imported, printed nothing, and exited 0.
   *Resolution:* all invocations now go through `scripts/evaluate.py`. The old per-module command
   lines in `references/workflows.md` are historical; use the commands in this file. **High confidence.**

2. **`report_generator` could not consume `stack_comparator` output.** The comparator emits
   `technologies` as a dict and `recommendation` as a bare string; the report generator expects a
   list of names and a `{'text', 'confidence', 'pros', 'cons'}` dict. The two halves of the library
   disagreed on schema, so the pipeline crashed with a `KeyError`.
   *Resolution:* `evaluate.py` now adapts the schema in `report --input`. **High confidence.**

3. **`security_assessor` crashed on documented input.** `_score_security_features` calls
   `.get(feature)`, requiring a dict, but `workflows.md` instructs gathering a "security features
   list". A list raised `AttributeError`.
   *Resolution:* the assessor now accepts either form — a list means "these features are present".
   Both `["authentication"]` and `{"authentication": true}` work. **High confidence.**

4. **Confidence figures in the shipped fixtures are stale.** `assets/expected_output_comparison.json`
   records confidence `52.0` for a 1.0-point gap; the engine returns `42.0`, and `references/metrics.md`
   maps a sub-5 gap to 40-50%. The fixture predates the current thresholds.
   *Resolution:* trust the live engine and `metrics.md`, not the fixture's `52.0`. **High confidence** the
   fixture is wrong; the 40-50% band itself is *low* confidence as a calibration — treat confidence as
   advisory, not statistical.

5. **Example outputs in `references/examples.md` do not reproduce.** The documented Svelte ecosystem
   run shows overall `71.5`; the current engine returns `70.82` from identical inputs (GitHub 82 vs 78,
   npm 85 vs 72). The examples were generated by an earlier scoring version.
   *Resolution:* examples are retained as illustrative *formats*, not reference values. Regenerate with
   `evaluate.py` before quoting a number. **High confidence** the numbers drifted.

6. **Cloud provider comparison is unimplemented** (see Modes). Do not present scripted AWS/Azure/GCP
   output; run TCO per provider from real pricing and apply the rubric manually. **High confidence** —
   zero provider code exists.

7. **`--providers "aws,azure,gcp"` does not exist.** The command in the TCO workflow references a flag
   that `tco_calculator.py` never supported. *Resolution:* removed from the live procedure; supply a
   per-provider TCO input instead. **High confidence.**

8. **`tco_calculator --input ... --years 5` re-interpreted.** The original text implied the flag
   overrides a file's timeline; `evaluate.py tco --years` genuinely overrides `timeline_years`. **High confidence.**

---

## Confidence and Unverified Claims

- **High confidence:** the five engines execute correctly end-to-end and their math is internally
  consistent — all six `evaluate.py` commands were run against the bundled sample assets and produce
  well-formed output. The eight defects above are verified, not suspected.
- **Medium confidence:** the scoring rubrics (GitHub/npm/community thresholds in `metrics.md`,
  complexity weights, compliance readiness bands) are reasonable heuristics but are *not* empirically
  validated. They are the original author's judgement calls. Use them as a consistent framework, and
  state them as such — never as industry-standard benchmarks.
- **Low confidence:** every concrete score a user does not explicitly source. The engines hold no
  authoritative data; their quality is entirely determined by the inputs. Confidence percentages from a
  narrow score gap should be reported as "close call, verify" rather than as a probability.
- **Unverified, do not assert:** any claim that a specific framework currently holds specific scores,
  that TCO dollar figures match any real provider's pricing, or that compliance readiness reflects the
  current text of a regulation. Verify against primary sources before putting a number in a decision.

---

## Bundled Files

| Path | Purpose |
|------|---------|
| `scripts/evaluate.py` | **Single CLI entry point** for every mode |
| `scripts/stack_comparator.py` | Weighted comparison engine |
| `scripts/tco_calculator.py` | TCO, hidden costs, productivity impact |
| `scripts/ecosystem_analyzer.py` | Ecosystem health and viability |
| `scripts/security_assessor.py` | Security scoring and compliance |
| `scripts/migration_analyzer.py` | Complexity, effort, risk, phasing |
| `scripts/format_detector.py` | Text / YAML / JSON input parsing |
| `scripts/report_generator.py` | Executive and full report rendering |
| `assets/sample_input_structured.json` | Comparison sample (PostgreSQL vs MongoDB) |
| `assets/sample_input_tco.json` | TCO sample (AWS, 5-year, 10 devs) |
| `assets/sample_input_ecosystem.json` | Ecosystem sample (Svelte) |
| `assets/sample_input_security.json` | Security sample (Express, SOC2+GDPR) |
| `assets/sample_input_migration.json` | Migration sample (AngularJS to React) |
| `assets/sample_input_text.json` | Natural-language input sample |
| `assets/expected_output_comparison.json` | Fixture — confidence figure stale, see defect 4 |
| `references/metrics.md` | Scoring algorithms and thresholds |
| `references/workflows.md` | Step-by-step workflows — commands superseded by this file |
| `references/examples.md` | I/O examples — numbers stale, see defect 5 |

This skill is self-contained and reads nothing outside its own directory.
