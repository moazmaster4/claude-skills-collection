---
name: skill-testing
description: "Validate, test, and score the quality of Claude Code skills. Use when checking a skill's directory structure and SKILL.md/README against a spec, testing a skill's Python scripts for syntax/stdlib-only imports/argparse/runtime behaviour, scoring skill quality with letter grades and tier recommendations, auditing a skill's Python code for hardcoded secrets, path traversal, and command injection, or wiring any of the above into a pre-commit hook or CI quality gate. Ships four stdlib-only CLI tools plus a 53-test unit suite."
license: MIT
metadata:
  version: 2.1.0
  author: Alireza Rezvani (merged & corrected)
  category: engineering
  updated: 2026-09-18
  source_members:
    - skill-tester (v1.0.0 SKILL.md / scripts v1.0.0-2.0.0)
---

# Skill Testing — Validate, Test, Score, and Gate-Keep Skills

A four-tool quality-assurance pipeline for skills themselves (a *meta-skill*). It answers
four different questions about any skill directory, and each question is answered by a
separate tool rather than one omnibus checker — because structure faults, runtime faults,
quality judgements, and security faults have genuinely different failure modes and
different audiences.

```
skill_validator.py  →  "Is this skill shaped correctly?"     (structure + docs gate)
script_tester.py    →  "Do its scripts actually run?"        (runtime gate)
quality_scorer.py   →  "How good is it, overall?"            (score + grade + tier)
security_scorer.py  →  "Does its code leak or inject?"       (opt-in security audit)
```

All four are **Python standard library only** (no `pip` installs), run offline, and emit
both human-readable and JSON output.

## When to Use

Reach for this skill when you are doing any of the following:

- **Authoring or revising a skill** and wanting an objective check before shipping it —
  run the validator and the tester, fix what they flag, then score.
- **Reviewing someone else's skill** and needing a defensible, numeric quality verdict
  rather than a gut reaction.
- **Auditing a skill's Python code for security risk** — hardcoded credentials, path
  traversal, `shell=True`, `eval`/`exec`, missing input validation.
- **Classifying a skill** as BASIC / STANDARD / POWERFUL against a published requirements
  matrix, or deciding whether a skill deserves to be promoted or demoted.
- **Building a quality gate** — a pre-commit hook or a CI job that blocks merges of
  substandard skills.
- **Bulk-assessing a whole repository of skills** to find the weakest ones.

Do **not** use this skill to test ordinary application code that is not packaged as a
skill; the validators assume the skill directory layout (`SKILL.md`, `README.md`,
`scripts/`, `assets/`, `references/`, `expected_outputs/`).

## Tools at a Glance

| Tool | Purpose | Key flags | Exit codes |
|------|---------|-----------|------------|
| `scripts/skill_validator.py` | Structure + documentation compliance | `--tier {BASIC,STANDARD,POWERFUL}` `--json` `--verbose` | 0 pass / 1 errors or score < 60 / 130 interrupted |
| `scripts/script_tester.py` | Runtime testing of every `*.py` in `scripts/` | `--timeout N` (default 30) `--json` `--verbose` | 0 pass / 1 FAIL or global errors / 2 PARTIAL / 130 interrupted |
| `scripts/quality_scorer.py` | Multi-dimensional quality score, grade, tier | `--detailed` `--minimum-score N` `--include-security` `--json` | 0 grade A–…C- / 2 grade D / 1 grade F or below `--minimum-score` |
| `scripts/security_scorer.py` | Standalone security scoring module (imported by the scorer; also usable directly) | programmatic API | n/a |

> **Path note.** `quality_scorer.py` does `from security_scorer import SecurityScorer`, a
> *sibling* import. Invoking it as `python scripts/quality_scorer.py <skill>` works because
> Python puts the script's own directory on `sys.path`. Importing `quality_scorer` as a
> module from elsewhere will fail unless `scripts/` is on `sys.path`. Prefer direct
> invocation.

## Modes / Frameworks

Each mode is credited to the component it comes from. They are complementary, not
competing — use them in sequence for a full assessment.

### Mode 1 — Structure Gate *(from `skill_validator.py`)*

Checks, in order: `SKILL.md` exists and starts with parseable YAML frontmatter; all
**required frontmatter fields** are present (`Name`, `Tier`, `Category`, `Dependencies`,
`Author`, `Version`); all **required sections** exist as Markdown headings (`Name`,
`Description`, `Features`, `Usage`, `Examples`); `README.md` exists and has ≥ 200
characters of content; `scripts/` exists with at least one `.py`; each script has valid
syntax (AST compile), implements argparse, has a `if __name__ == "__main__":` guard, and
imports nothing outside the standard library; and, when `--tier` is given, that the tier's
quantitative requirements are met (SKILL.md line count, script count, per-script LOC
band, required directories).

Use it as the cheapest possible first filter: it is pure static analysis, executes in
well under a second, and never runs the code under test.

```bash
python scripts/skill_validator.py path/to/skill --tier STANDARD --json
```

### Mode 2 — Runtime Test *(from `script_tester.py`)*

Actually executes each script in `scripts/` under a subprocess with timeout protection,
and checks: file readable; valid Python syntax; standard-library-only imports; a complete
argparse implementation; a main guard; that the script does not crash when invoked bare
(accepting exit codes 0, 1, or 2 as "did not crash"); that `--help` produces substantive
help text; that it can process sample data files found under `assets/`; and that it
supports both JSON and human-readable output.

```bash
python scripts/script_tester.py path/to/skill --timeout 30 --json
```

### Mode 3 — Quality Score *(from `quality_scorer.py`)*

Scores the skill on four equally weighted dimensions (25% each by default), each
computed from named sub-components:

- **Documentation (25%)** — SKILL.md quality (length, frontmatter, section coverage,
  depth), README quality, reference documentation, examples and usage clarity.
- **Code Quality (25%)** — script complexity vs tier expectation, error handling quality,
  code structure and organisation, output format support.
- **Completeness (25%)** — directory structure compliance, asset availability and quality,
  expected output coverage, test coverage and validation.
- **Usability (25%)** — installation and setup simplicity, usage clarity and help quality,
  documentation accessibility, practical example quality.

The overall score maps to a letter grade: A+ (95+), A (90+), A- (85+), B+ (80+), B (75+),
B- (70+), C+ (65+), C (60+), C- (55+), D (50+), F (< 50). The tool also emits a
prioritised improvement roadmap drawn from the lowest-scoring dimensions.

```bash
python scripts/quality_scorer.py path/to/skill --detailed --json
python scripts/quality_scorer.py path/to/skill --minimum-score 75   # fails the gate below 75
```

### Mode 4 — Security Review *(from `security_scorer.py`, v2.0.0)*

Opt-in. Either pass `--include-security` to `quality_scorer.py` (which rebalances all
dimensions to 20% each and folds Security into the report) or use `SecurityScorer`
directly. It scores four components, each on a 0–25 scale (25 = full marks):

- **Sensitive data exposure** — hardcoded passwords, API keys, AWS credentials, private
  keys, JWT tokens; rewards `os.environ` usage.
- **Safe file operations** — path traversal (`../`, URL-encoded, Unicode, null-byte),
  string-concatenated paths; rewards `pathlib.Path` / `os.path.basename`.
- **Command injection prevention** — `os.system`, `eval`, `exec`, `subprocess(...,
  shell=True)`; rewards `subprocess.run([...])` and `shlex.quote`.
- **Input validation quality** — argparse usage, type checking, error handling,
  sanitisation.

```bash
python scripts/quality_scorer.py path/to/skill --include-security --detailed
```

When Security is enabled, tier recommendations additionally require Security ≥ 50 for
STANDARD and ≥ 70 for POWERFUL (BASIC has no minimum).

### Mode 5 — CI/CD Quality Gate *(composition of all three CLIs)*

The tools are designed to be composed. A pre-commit hook runs the validator; a CI job
runs validator → tester → scorer in sequence and fails the build on a non-zero exit or a
score below a threshold. See "Step-by-Step Procedure" below and the ready-made hook and
workflow examples in `references/`.

## Conflict Resolutions (Decision Rules)

The source material contained several internal contradictions. Each was resolved
explicitly; the resolution is recorded here so it is not relitigated.

### Rule 1 — Dimension weights: 25% × 4 by default, 20% × 5 with security

The rubric's dimension headings originally read "(20% Weight)" while its own overview
section stated the default is 4 × 25%. **Resolution:** the code is authoritative —
`quality_scorer.py` uses 25% per dimension by default and rebalances to 20% each only
when `--include-security` is passed. The copied `references/quality-scoring-rubric.md`
and `references/tier-requirements-matrix.md` have been corrected to say so. *Confidence:
high* (verified by reading `QualityScorer.__init__` and by running both modes).

### Rule 2 — Security component scale is 0–25, dimension score is 0–100

The rubric describes each security component on a 0–100 scale, but
`security_scorer.py` caps components at 25 points and returns `overall_score` as a 0–25
average. **Resolution:** keep the implementation; document the scale explicitly (a note
was added to the rubric). Never compare
`SecurityScorer.get_overall_score()["overall_score"]` against the /100 tier thresholds —
use the normalised Security dimension score from `quality_scorer.py`. *Confidence: high*
(verified by direct API call and by reading `MAX_COMPONENT_SCORE`).

### Rule 3 — Frontmatter schema: legacy `Name/Tier/...` vs lowercase `name/description`

`skill_validator.py` requires frontmatter fields `Name, Tier, Category, Dependencies,
Author, Version` (capitalised). Modern merged skills use lowercase `name` / `description`
frontmatter. **Resolution:** both are conditionally correct. Use the validator's legacy
schema when validating skills authored against the original claude-skills spec; treat
`frontmatter_complete` as *advisory, not a blocker* for merged-format skills, or add the
legacy fields alongside the lowercase ones. The bundled `assets/sample-skill/` carries
the legacy schema deliberately, so it exercises the validator's real checks. *Confidence:
high* (verified: the sample skill now passes 100/100).

### Rule 4 — Batch processing: shell loop, not a `--batch` flag

The original docs advertised `quality_scorer.py engineering/ --batch --json`. **No such
flag exists** — argparse rejects it (exit 2), and no `trend_analyzer.py` script exists
either. **Resolution:** those commands were dropped from this document. For repository-wide
assessment, loop the single-skill invocation over directories, which is what the
original README's own "Batch Validation" example did:

```bash
find engineering/ -maxdepth 1 -mindepth 1 -type d | while read -r skill; do
  python scripts/quality_scorer.py "$skill" --json
done
```

*Confidence: high* (verified by invoking the non-existent flag and by listing `scripts/`).

### Rule 5 — Subcommand-based scripts cannot be sample-tested by the tester

`script_tester.py`'s sample-data probe runs `python script.py <sample_file>` — with **no
subcommand**. Any script whose CLI is subcommand-based (exactly what the POWERFUL tier
*requires*: "complex argparse with multiple modes") fails this check. **Resolution:** both
are conditionally true and the conflict is real in the source material. Treat a failed
`sample_data_processing` check as **inconclusive, not a failure** for subcommand-based
scripts, and verify those by hand with the correct argument order. Note also that
`--format` style options may be *top-level* (before the subcommand) rather than
subcommand-local — check `--help` before assuming an invocation is wrong.
*Confidence: high* (verified against the bundled sample skill, whose `analyze` subcommand
the tester could not exercise).

### Rule 6 — Exit-code semantics differ per tool; `--minimum-score` is the reliable gate

`script_tester.py` can report `Overall Status: PASS` with an exit code 0 even when an
individual test failed and the script's status is `PARTIAL`. `quality_scorer.py` maps
grades A+…C- to exit 0, D to 2, F to 1. The original README's claim "0 = passed,
1 = failed, 2 = needs improvement" is only approximately true. **Resolution:** in CI, do
not rely on exit codes alone — use `--minimum-score N` on the scorer and parse the JSON
for `overall_status` / `overall_score` when you need certainty. *Confidence: high*
(verified by observing a 0 exit alongside a failed test).

## Step-by-Step Procedure

A full assessment of one skill, cheapest check first so you fail fast:

1. **Inventory the target.** Confirm the directory contains at least `SKILL.md`,
   `README.md`, and `scripts/*.py`. If not, stop and report the missing mandatory
   components — everything downstream is noise without them.

2. **Structure-gate it.**
   ```bash
   python scripts/skill_validator.py <skill> --tier <BASIC|STANDARD|POWERFUL> --json
   ```
   Read `checks` for per-check pass/fail and `errors` for blockers. Fix all errors before
   continuing — a skill that fails structure validation is not worth scoring yet.

3. **Runtime-test it.**
   ```bash
   python scripts/script_tester.py <skill> --timeout 30 --json
   ```
   Treat any `errors` entry as a blocker. Apply Rule 5 if the script is subcommand-based.

4. **Score it.**
   ```bash
   python scripts/quality_scorer.py <skill> --detailed --include-security
   ```
   Read the overall score, letter grade, recommended tier, and the prioritised improvement
   roadmap. `--include-security` is recommended whenever the skill touches files, paths,
   subprocesses, or credentials.

5. **Interpret against intent.** Compare the *recommended* tier against the tier the
   author claims. A mismatch in either direction is the finding that matters: a skill
   claiming POWERFUL while scoring STANDARD is over-reaching; one scoring POWERFUL while
   claiming BASIC may be over-built for its purpose.

6. **Report.** Emit the human-readable report for the author and the JSON for the gate.
   If acting as a gate, use `--minimum-score` (e.g. 75) rather than eyeballing the grade.

7. **For a whole repository,** loop step 2–4 per skill directory (Rule 4) and aggregate
   the JSON artifacts yourself.

### Ready-Made Gates

Pre-commit hook (blocks the commit on validation failure):

```bash
#!/bin/bash
# .git/hooks/pre-commit
echo "Running skill validation..."
python scripts/skill_validator.py path/to/new-skill --tier STANDARD
if [ $? -ne 0 ]; then
    echo "Skill validation failed. Commit blocked."
    exit 1
fi
echo "Validation passed. Proceeding with commit."
```

CI quality gate (validate → test → score the skills that changed):

```yaml
name: "skill-quality-gate"
on:
  pull_request:
    paths: ['skills/**']

jobs:
  validate-skills:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - name: "validate-changed-skills"
        run: |
          changed_skills=$(git diff --name-only ${{ github.event.before }} \
            | grep -E '^skills/[^/]+/' | cut -d'/' -f1-2 | sort -u)
          for skill in $changed_skills; do
            echo "Validating $skill..."
            python skills/skill-testing/scripts/skill_validator.py "$skill" --json
            python skills/skill-testing/scripts/script_tester.py "$skill"
            python skills/skill-testing/scripts/quality_scorer.py "$skill" \
              --minimum-score 75 --include-security
          done
```

## Output Format

Every tool emits a human-readable report by default and structured JSON with `--json`.
The JSON envelope is consistent across tools:

```json
{
  "skill_path": "assets/sample-skill",
  "timestamp": "2026-09-18T21:51:03.596579Z",
  "overall_score": 100.0,
  "compliance_level": "GOOD",
  "checks": {
    "skill_md_exists": { "passed": true, "message": "SKILL.md found", "score": 1.0 },
    "frontmatter_complete": { "passed": true, "message": "All required frontmatter fields present", "score": 1.0 }
  },
  "warnings": [],
  "errors": [],
  "suggestions": ["Consider adding optional directories: references, expected_outputs"]
}
```

A regenerated, truthful copy of the sample-skill validation report ships at
`expected_outputs/sample_validation_report.json` (14 checks, 100.0/100, zero errors) —
regenerate it with `python scripts/skill_validator.py assets/sample-skill --json` whenever
the bundled sample changes.

## Bundled Reference Material

- `references/skill-structure-specification.md` — mandatory/recommended/optional
  directory layout, per-file content requirements, naming conventions, compliance levels.
- `references/tier-requirements-matrix.md` — the full BASIC/STANDARD/POWERFUL requirements
  matrix, tier classification logic, promotion/demotion criteria, per-tier quality
  profiles.
- `references/quality-scoring-rubric.md` — full scoring criteria tables for every
  dimension and sub-component, plus the letter-grade assignment function.
- `assets/sample-skill/` — a complete BASIC-tier reference skill the tools can be run
  against end to end (it passes its own validation 100/100).
- `tests/test_security_scorer.py` — 53 unit tests covering the security scorer's detection
  logic (hardcoded secrets, path traversal, command injection, input validation).
  Run with `python tests/test_security_scorer.py`.

## Corrections Made in This Merge

The source skill was coherent in intent but shipped defects that its own documentation
contradicted. The following were fixed; everything else is preserved as-is.

1. **Security dimension always scored 0.0/100** *(fixed, high confidence)*.
   `quality_scorer.py._score_security()` read component scores as
   `result["sensitive_data_exposure"]["score"]`. `SecurityScorer.get_overall_score()`
   actually returns them nested under `"components"` as plain floats on a 0–25 scale.
   The wrong path meant every component defaulted to 0, so `--include-security` produced
   a hard 0.0 Security score for *every* skill — and, since POWERFUL requires Security
   ≥ 70, made that tier unreachable whenever security was enabled. Verified before/after
   on the bundled sample skill: Security 0.0 → **82.0**; on this skill's own scripts:
   0.0 → **74.4**. The suggestions loop also read the non-existent `"issues"` key; it now
   reads `"findings"` + `"suggestions"`.

2. **Stale expected outputs** *(fixed, high confidence)*. The shipped
   `expected_outputs/sample_validation_report.json` claimed `frontmatter_complete: true`
   and "145 lines" for a sample skill whose SKILL.md had *no* frontmatter and 125 lines.
   The bundled sample skill was given the required frontmatter and a `Name` heading (it
   is a reference implementation and should pass its own spec), and both expected outputs
   were regenerated from real tool output. The sample's own
   `expected_outputs/sample_text_analysis.json` also reported 116 words / 19 lines where
   the actual file yields 130 / 23 — regenerated.

3. **Weight contradiction in the rubrics** *(fixed, high confidence)*. See Rule 1 and
   Rule 2: dimension headings corrected, and a scale note added to the Security section.

4. **Documented non-existent commands** *(dropped, high confidence)*. All references to
   the `--batch` flag and to `trend_analyzer.py` were removed and replaced with the shell
   loop pattern (Rule 4).

## Confidence & Unverified Claims

**High confidence** (verified by running the tooling in this merge):

- All four tools execute correctly on Python 3.13, stdlib-only, offline.
- The 53-test unit suite passes cleanly from this directory.
- The bundled sample skill passes `skill_validator.py --tier BASIC` at 100.0/100 with
  zero errors, and its script produces the regenerated expected output byte-for-byte.
- The tier classification thresholds, letter-grade bands, and dimension weights in the
  references match the implemented code.
- Structure validation completes in well under a second per skill; script testing takes
  roughly 3 s per script including subprocess startup.

**Medium confidence:**

- The tier requirements matrix's LOC bands (e.g. POWERFUL = 500–800 LOC per script) are
  internally consistent with the validator's checks, but the upper bounds are enforced
  and the *quality* judgements behind them are the original team's editorial choices, not
  something this merge could validate against external evidence. Treat them as policy,
  not measurement.
- "Designed to handle repositories with 100+ skills" and "thread-safe implementation
  supports parallel validation" are claims from the original prose. `threading` is
  imported but never used for concurrent execution anywhere in the package, and no batch
  mode exists. Single-skill invocations looped in a shell are the supported path; assume
  **no** built-in parallelism.

**Low confidence / known limitations retained deliberately:**

- The "Machine Learning quality prediction", "web dashboard", and "REST API" items in the
  original's roadmap section are aspirational and unverifiable; they are **not** restated
  here as capabilities.
- `datetime.utcnow()` is used in all three CLIs and emits a `DeprecationWarning` on
  Python 3.12+. It is cosmetic — the timestamps are correct — and was left alone rather
  than risk a behaviour change.
- The validator's required-section check matches headings by regex
  (`^#+\s*Name\s*$`); a section titled `# Skill Name` will not satisfy the `Name`
  requirement even when the information is plainly present. Mind the exact heading
  wording when authoring against this spec.
