---
name: tech-debt-analysis
description: Identify, prioritise, and track technical debt across a codebase. Scans for debt signals (large functions, high complexity, duplicates, security risks, missing tests, outdated dependencies), scores severity and cost-of-delay, ranks a remediation backlog with CoD/WSJF/RICE, and tracks health-score trends over time. Use when the user mentions tech debt, code quality, refactoring priority, debt scoring, cleanup sprint, code health, legacy modernisation, maintenance cost, "what should we refactor first", "is the codebase getting worse", or needs a prioritised remediation plan or executive debt report.
version: 2.0.0
metadata:
  source_family: tech-debt-analysis
  domain: engineering
  members_consolidated:
    - tech-debt-tracker
  replaces: tech-debt-tracker
  tools:
    - scripts/debt_scanner.py
    - scripts/debt_prioritizer.py
    - scripts/debt_dashboard.py
    - scripts/debt_categories.py
  references:
    - references/debt-taxonomy.md
    - references/prioritization-frameworks.md
    - references/stakeholder-communication.md
  fixed_in_this_version:
    - "debt_scanner.py: duplicate detection emitted one item per overlapping 3-line window, producing 68 duplicate items from a 3-file sample where zero genuine cross-file duplicates existed. Now emits one item per distinct block and requires duplication across distinct files."
    - "debt_scanner.py: priority scores used int() truncation, so high-severity high-complexity items (7 x 1.4 = 9.8) were floored to 9 and demoted to medium. Now rounds."
    - "debt_scanner.py: health score was 100 - (items/file x 10), which pegged at 0 for any small codebase with > 10 items per file. Now scored against debt per 1000 lines and floored at 5."
    - "debt_scanner.py: the commented_code pattern was configured but never invoked; magic_numbers and long_strings remain deliberately disabled (they flood inventories)."
    - "debt_prioritizer.py: impact tags read effort from the raw input item, which never carries an effort_estimate, so every single item was tagged 'quick-win'. Now reads the enriched item."
    - "debt_prioritizer.py and debt_dashboard.py: category mapping and effort tables had drifted apart (sql_injection_risk was 'security' in one tool and 'other' in the other). Both now import scripts/debt_categories.py."
    - "debt_dashboard.py: debt velocity attributed the entire net change to one side, so any decline read as 'good progress' even when new debt was being introduced faster than it was fixed. Now matches items across snapshots on (type, file_path)."
    - "debt_dashboard.py: unbounded metric forecasts could go negative (a technical-risk forecast of -9.3). Bounded metrics are now clamped to 0-100."
---

# Tech Debt Analysis

Identify, prioritise, and track technical debt across a codebase. Three tools form one
pipeline — scan for debt signals, rank the backlog by business impact, then track
health-score trends over time.

Consolidated from the `tech-debt-tracker` skill. Everything needed to run is in this
directory: the four scripts, the reference guides, and sample data. Nothing is read from
the original skill files.

---

## When to use

Invoke this skill when the user asks any of:

- "Scan this codebase for tech debt" / "what's the code quality here?" / "how healthy is
  this project?"
- "What should we refactor first?" / "prioritise our tech debt" / "what's the cleanup
  priority?"
- "Is the codebase getting better or worse?" / "show me the debt trend" / "are we
  paying down debt or accumulating it?"
- "How much effort is our debt?" / "estimate the maintenance burden" / "what does this
  debt cost us per sprint?"
- "Plan a cleanup sprint" / "how much capacity should go to debt?" / "build a debt
  remediation backlog"
- Legacy modernisation planning, refactoring priority, code health assessment, executive
  reporting on engineering health.

**When NOT to use:**

- A single suspected bug or security hole — use a dedicated review or security skill.
  This skill inventories systemic debt, not individual defects.
- The user wants actual test coverage numbers — the scanner has no coverage tool; it only
  flags test debt that has been classified by hand or by a coverage tool elsewhere.
- Dependency or licence auditing as the primary goal — the scanner does not read
  `package-lock.json` or run `npm audit`. Run the ecosystem's own auditor and merge its
  findings into the inventory.

---

## Modes

Three executable modes, run in order, plus a classification framework that underpins
them. Each mode is credited to the tool it came from.

### Mode 1 — SCAN (`scripts/debt_scanner.py`)

Detects debt signals in a directory: AST analysis for Python (function length,
cyclomatic complexity, parameter count, class size, missing docstrings, syntax errors)
and regex patterns for every language (long lines, TODO/FIXME, empty catch, commented
code, hardcoded paths, deep nesting, large files, cross-file duplicate blocks).

```bash
python3 scripts/debt_scanner.py /path/to/codebase --output scan.json --format both
python3 scripts/debt_scanner.py /path/to/codebase --config config.json  # custom thresholds
python3 scripts/debt_scanner.py assets/sample_codebase                  # try it on samples
```

Output: JSON inventory (`debt_items` with id, type, description, file, line, severity,
priority_score) plus a text report with summary, priority breakdown, top items, and
recommendations.

### Mode 2 — PRIORITISE (`scripts/debt_prioritizer.py`)

Takes an inventory (scanner output or hand-written JSON) and produces a ranked backlog
with effort estimates, business-impact assessment, interest rate, cost of delay, impact
tags, and a packed sprint plan.

```bash
python3 scripts/debt_prioritizer.py scan.json --framework cost_of_delay --output backlog.json
python3 scripts/debt_prioritizer.py scan.json --framework wsjf --team-size 8 --sprint-capacity 160
```

Frameworks: `cost_of_delay` (default), `wsjf`, `rice`. Accepts a bare JSON array, a scanner
report (`debt_items` key), or a prior prioritizer output.

### Mode 3 — DASHBOARD (`scripts/debt_dashboard.py`)

Takes two or more snapshots over time and produces trend analysis, debt velocity (new vs
resolved), health metrics, forecasts, and an executive summary.

```bash
python3 scripts/debt_dashboard.py scan_jan.json scan_feb.json scan_mar.json
python3 scripts/debt_dashboard.py --input-dir ./debt_scans/ --period quarterly --team-size 8
```

Accepts scanner output, prioritizer output, or bare arrays. Dates come from the scan
metadata, the filename (`YYYY-MM-DD`, `YYYYMMDD`), or the file mtime, in that order. Needs
at least two snapshots for trends and velocity.

### Mode 4 — CLASSIFY (framework, no script)

The taxonomy in `references/debt-taxonomy.md`: six primary categories (code, architecture,
test, documentation, dependency, infrastructure), severity bands, impact dimensions,
effort sizing, and the interest-rate / cost-of-delay formulas. Use it when classifying
findings from tools this skill does not run itself — coverage reports, dependency audits,
security scans, infrastructure checklists.

---

## Conflict resolutions

Decisions made when the source material contradicted itself. Each is a rule to apply, not
a preference.

### 1. Scan health score vs portfolio health score — do not compare them

The scanner computes `100 - (debt_per_kloc * 1.1)`; the dashboard computes a weighted
six-component score (density, complexity, test-coverage proxy, documentation proxy,
security, maintainability). They are different numbers for the same concept.

**Rule**: the scan score is a triage signal for one point in time; the portfolio score is
the reporting number for trends. Trend reports always use the dashboard score, because it
is the only one that is stable across snapshots and decomposed by component. Never quote
the two side by side as though they were on the same scale, and never compare a scan
score from one repo against a portfolio score from another.

**Why**: the original scanner scored `100 - (items/file * 10)`, which measured small
repositories as catastrophes (a 3-file sample with 40 items per file scored 0). The
dashboard's model had no such failure but used a different density scale (`x20`).
Fixing them to share one formula would have broken the dashboard's trend continuity for
existing users, so they were kept distinct and named explicitly instead. *Confidence:
medium* — the intent is inferred from the code; no source document states it.

### 2. Reference formulas vs script formulas — trust the script for ranking, the
   reference for scoring by hand

`references/prioritization-frameworks.md` gives textbook CoD/WSJF/RICE; the prioritizer
implements normalised variants (RICE impact on 1-10 rather than 0.25-3; WSJF components
derived from impact scores rather than scored 1-20).

**Rule**: when running the tool, use the script's output and compare ranks within that
run. When scoring a backlog by hand in a workshop, use the reference rubrics. The two
number scales are not convertible, and the reference's WSJF bands (>10 highest, 5-10
high...) must not be applied to script output — the script's scale runs roughly half.

**Why**: the reference and the script were written as separate artifacts and never
reconciled; both are internally consistent. *Confidence: high.*

### 3. Sprint allocation — 20% default, velocity-band override

The prioritizer hardcodes 20% of sprint capacity for debt. The reference gives a
velocity-conditional table (60% debt below 70% velocity, 30% at 70-85%, 15% above 85%).
README best practice says "15-20%".

**Rule**: start at the 20% default — that is what the sprint-plan packing uses. Move to
the velocity-band table once you have real velocity data. If the two disagree, the table
wins, because it accounts for the actual capacity situation.

**Why**: the 20% is a planning default for a tool that has to produce a schedule without
velocity data; the table is the strategic recommendation. Both are conditionally true.
*Confidence: medium.*

### 4. Category mapping — one table, in code

The prioritizer and dashboard previously carried separate category tables that had
drifted apart: `sql_injection_risk` was `security` in one and `other` in the other;
`outdated_dependency` was recognised by neither; `missing_docstring` was listed under both
`code_quality` and `documentation`, and since lookup was first-match it always landed in
`code_quality`, leaving `documentation` empty.

**Rule**: `scripts/debt_categories.py` is now the single table. Unknown types fall
through to `other` rather than being guessed. `missing_docstring` is classified as
`documentation`. Add domain-specific types there, not in a local copy.

**Why**: duplicated lookup tables drift; a shared module does not. *Confidence: high.*

### 5. New vs resolved debt — match on (type, file_path), never on id

The dashboard now distinguishes new from resolved debt by matching items across snapshots
on `(type, file_path)`. The scanner assigns positional ids (`DEBT-0001..N`) that renumber
from 1 on every scan, so ids are NOT stable across scans and cannot be used as keys.

**Rule**: when writing your own snapshots or tooling, assume ids are per-scan labels only.
If you need stable identity, key on type plus location.

**Why**: the original velocity model attributed an entire net change to one side — a drop
from 28 to 22 items read as "6 resolved, 0 new, good progress" even when 20 items had been
fixed and 14 introduced. *Confidence: high* that the old model was wrong; *medium* that
(type, file_path) is the best possible key — a renamed file or a moved function will
misclassify, so treat velocity numbers as indicative, not audited.

### 6. Sample-data vocabulary vs scanner vocabulary

The shipped sample inventory and historical snapshots use a far wider type vocabulary
(`broad_exception`, `circular_dependency`, `deprecated_api`, `accessibility_issue`, ...)
than the scanner can detect. The scanner emits roughly 16 types.

**Rule**: the inventory format is the canonical interchange; the scanner is one producer
among several. An absence of `vulnerable_dependencies` items in a scan means the scanner
does not look for them, not that there is no dependency debt.

**Why**: confirmed by running the scanner against the sample codebase — types the scanner
cannot detect are simply absent from its output. *Confidence: high.*

### 7. Success metrics — illustrative, not validated

The source skill claimed fixed outcomes: 25% reduction in debt interest rate within 6
months, 15% velocity improvement, 30% fewer production defects, 20% faster code reviews.

**Rule**: treat these as *targets to set*, not results to expect. They are retained in
the reference material as examples of what a good success criterion looks like
(specific, time-bound, measurable), not as benchmarks.

**Why**: no evidence supports them as typical outcomes, and presenting them as expected
results would be an unsupported factual claim. *Confidence: high* that they are
unvalidated.

---

## Procedure

### One-off assessment

1. **Scan.** Run the scanner on the target directory with `--format both`. Check the
   health score and priority breakdown first, then read the top items.
2. **Sanity-check the findings.** Read the top 10 items against the actual code. Scanner
   heuristics produce false positives — a "large function" may be a legitimately long
   test-case list. Adjust or delete wrong items from the JSON before prioritising; ranking
   noise just reorders the noise.
3. **Add hand-classified debt.** Merge findings the scanner cannot see: coverage gaps,
   dependency vulnerabilities, missing ADRs, manual deployments. Use the taxonomy in
   `references/debt-taxonomy.md` for the `type` and `severity` values.
4. **Prioritise.** Run the prioritizer. Defaults (`cost_of_delay`, team of 5, 80-hour
   sprint) are fine for a first pass; pass `--team-size` and `--sprint-capacity` for real
   capacity.
5. **Report.** Hand the JSON to stakeholders with the matching template from
   `references/stakeholder-communication.md`. Convert the prioritizer's "cost of delay"
   figures into developer-days or cost points when presenting — the script prints a `$`
   that the number does not actually carry.

### Ongoing programme

6. **Scan on a cadence** — weekly in CI, or at minimum once per sprint — writing each
   snapshot to a dated file (`debt_YYYY-MM-DD.json`). The dashboard reads dates from
   filenames, so date the filenames.
7. **Track monthly.** Run the dashboard over the accumulated snapshots. Watch debt
   velocity (new vs resolved) more than the absolute count — a stable count with velocity
   ratio below 0.5 means debt is being created faster than it is being removed.
8. **Report quarterly** with the board-level template, and adjust the debt-to-feature
   ratio per the velocity-band table.
9. **Review the taxonomy quarterly** and prune categories nobody uses; add new ones to
   `debt_categories.py` so both tools stay in sync.

### CI integration

```bash
# Fail the build on critical findings
python3 scripts/debt_scanner.py . --output ci_scan.json
python3 -c "import json,sys; r=json.load(open('ci_scan.json')); sys.exit(1 if [i for i in r['debt_items'] if i['priority']=='critical'] else 0)"
```

Baseline against a known-good scan rather than thresholding absolute counts, otherwise
improvements to the heuristics will look like regressions.

---

## Output format

All three tools emit `json`, `text`, or `both` (default), and write to `--output` when
given. The JSON shapes chain: scanner -> prioritizer -> dashboard, and the dashboard also
accepts bare arrays.

Key fields by stage:

- **Scan**: `summary` (health_score, debt_density, debt_per_kloc, priority_breakdown,
  type_breakdown), `debt_items[]` (id, type, description, file_path, line_number,
  severity, priority, priority_score), `file_statistics`, `recommendations`.
- **Prioritised**: `prioritized_backlog[]` (+ effort_estimate, business_impact,
  interest_rate, cost_of_delay, category, impact_tags, priority_score),
  `sprint_allocation` (packed sprint plan), `insights` (category/priority distributions,
  quick wins, high-risk count), `recommendations`.
- **Dashboard**: `executive_summary` (overall_status, health_score, key_insights),
  `current_health` (six component scores), `trend_analysis` (direction, change rate,
  forecast), `debt_velocity[]` (new/resolved/ratio per period), `forecasts`,
  `recommendations`, `visualizations`.

Health-score bands, identical in the reference material and the dashboard thresholds:
85-100 excellent, 70-84 good, 55-69 fair, 40-54 poor, 0-39 critical.

---

## Known weaknesses

Honest limits of these tools. Do not present outputs as more precise than they are.

- **Python-heavy detection.** Only Python gets real AST analysis; every other language
  gets regex heuristics. The brace-based nesting detector for C-family languages is
  approximate and O(n^2) on file size; treat its `deep_nesting` findings as leads.
- **No coverage, dependency, or licence analysis.** Test debt, dependency debt, and
  infrastructure debt must come from the tools that actually measure them and be merged
  into the inventory by hand.
- **Impact scores are heuristics, not measurements.** The prioritizer derives business
  impact from debt type and severity through a fixed profile table. Nothing measures real
  user or revenue impact. Score spread compresses as a result — rely on the ordering.
- **Effort estimates are type defaults.** They know nothing about your codebase. Recalibrate
  after the first few items are actually fixed; the confidence field tells you which types
  the defaults are weakest for (architecture debt 0.3, security risk 0.4).
- **Interest-rate math is illustrative.** The compound rates are per-type constants, not
  measured. Use them to rank; do not quote the resulting "cost of delay" as money.
- **Duplicate detection is exact-match only.** Three identical lines count; the same logic
  rewritten twice does not. Token-level or AST-level clone detection is out of scope.
- **Velocity is indicative.** Matching on (type, file_path) misclassifies renamed files
  and moved functions.
- **Single-repo, single-pass.** No cross-repo or monorepo-package scoping; use
  `ignore_patterns` in the config to scope a run.

---

## Configuration

Scanner config (pass with `--config`), all fields optional:

```json
{
  "max_function_length": 50,
  "max_complexity": 10,
  "max_nesting_depth": 4,
  "max_file_size_lines": 500,
  "min_duplicate_lines": 3,
  "ignore_patterns": ["*.pyc", "__pycache__", ".git", "node_modules", "build", "dist"],
  "file_extensions": { "python": [".py"], "javascript": [".js", ".jsx", ".ts", ".tsx"] }
}
```

Note: `magic_numbers` and `long_strings` appear in the default `comment_patterns` but are
deliberately never applied — `\b\d{2,}\b` matches every literal of 10 or greater and
floods the inventory. `commented_code` is applied to Python files only, since the pattern
matches `#` syntax.

---

## Confidence and unverified claims

- **High confidence**: the bugs listed in `fixed_in_this_version` were reproduced by
  running the original scripts against the shipped sample data and are fixed in this
  version. The taxonomy, severity bands, health-score bands, and the three framework
  formulas are internally consistent across all files. The type-vocabulary mismatch
  between the scanner and the sample data was verified directly.
- **Medium confidence**: the scan-vs-portfolio health-score split is the right resolution
  but reflects inferred intent, not a documented design decision. The (type, file_path)
  velocity key is a pragmatic choice, not a validated identity model. The sprint
  allocation resolution (20% default, velocity-band override) is a reasonable reading of
  two sources that were never reconciled.
- **Low confidence / unverified — do not present as fact**: the success metrics from the
  source skill (25% interest-rate reduction in 6 months, 15% velocity improvement, 30%
  defect reduction, 20% faster reviews) have no supporting evidence and are retained
  only as illustrative target-setting examples. The interest-rate and cost-of-delay
  formulas are ranking heuristics with invented constants, not financial models. The
  dashboard's forecasts are linear extrapolations with wide confidence intervals from
  few data points — with two snapshots the "trend" is one difference, and the confidence
  interval is degenerate.
- **Not verified at all, deliberately**: no claim is made about typical debt-reduction
  outcomes, industry benchmark health scores, or the accuracy of the heuristic effort
  tables against real refactoring times. If a stakeholder asks whether the health score
  matches industry norms, the honest answer is that it is an internal relative measure
  with no external calibration.

---

## Files

```
SKILL.md
scripts/debt_scanner.py        # Mode 1: detection
scripts/debt_prioritizer.py    # Mode 2: ranking and sprint packing
scripts/debt_dashboard.py      # Mode 3: trends and velocity
scripts/debt_categories.py     # shared category + effort tables
references/debt-taxonomy.md            # categories, severity, scoring, inventory model
references/prioritization-frameworks.md # CoD/WSJF/RICE/quadrants/risk-impact, allocation, refactoring
references/stakeholder-communication.md # report templates by audience
assets/sample_codebase/        # deliberately debt-ridden sample (3 files)
assets/sample_debt_inventory.json      # 20-item hand-classified inventory
assets/historical_debt_2024-01-15.json # snapshot pair for dashboard testing
assets/historical_debt_2024-02-01.json
```

Run the tools from this skill's parent directory so the `scripts/` import of
`debt_categories.py` resolves: `python3 scripts/debt_scanner.py ...`.
