---
name: dependency-audit
description: >-
  Audit, scan, and triage third-party dependencies for security vulnerabilities,
  license compliance, and upgrade planning. Use when a user asks to "audit
  dependencies", "scan for CVEs", "check package licenses", "find GPL/AGPL
  contamination", "see which dependencies are outdated", or "plan safe dependency
  upgrades". Covers npm, PyPI, Go, Cargo, and RubyGems projects.
version: 2.0.0
license: MIT
metadata:
  source_skill: dependency-auditor
  domain: engineering
  category: Dependency Management & Security
  ecosystems: [npm, pypi, go, cargo, rubygems]
  requires_network: false
---

# Dependency Audit

Analyze, audit, and remediate third-party dependencies across multi-language
projects: known-vulnerability matching, license compliance and conflict
detection, and prioritized upgrade planning.

**Scope.** Five ecosystems are supported: **npm, PyPI, Go, Cargo, RubyGems**.
All tooling is pure Python 3.7+ standard library — no installs, no network.

## When to use

- A user asks whether their project has vulnerable or outdated dependencies.
- A new dependency is being considered and needs a security/license check.
- A license-compliance review is needed before a release or distribution.
- A team wants a phased, risk-ranked plan for catching up on dependency updates.
- A CVE lands and the user needs to know whether their pinned version is affected.

This skill is **advisory**. It matches against a small built-in CVE/advisory set
and static license metadata; it is not a live registry or a substitute for
`npm audit`, `pip-audit`, GitHub Dependabot, or Snyk. Always confirm material
findings against the authoritative advisory source before acting.

## Modes / frameworks

Three command-line tools, plus a manual advisory framework. Each is credited to
its source.

### Mode 1 — Vulnerability scan (`scripts/dep_scanner.py`)
*Source: dependency-auditor*

Parses manifests and lockfiles, extracts direct and transitive dependencies, and
matches each against a built-in advisory database keyed by package name plus an
affected-version range.

```bash
python scripts/dep_scanner.py /path/to/project
python scripts/dep_scanner.py . --format json --output scan.json
python scripts/dep_scanner.py . --fail-on-high     # exit 1 if any HIGH advisory
python scripts/dep_scanner.py . --quick-scan        # direct deps only, skip lockfiles
```

Recognized files: `package.json`, `package-lock.json`, `yarn.lock`,
`requirements.txt`, `pyproject.toml`, `Pipfile.lock`, `poetry.lock`, `go.mod`,
`go.sum`, `Cargo.toml`, `Cargo.lock`, `Gemfile`, `Gemfile.lock`.

Extending the advisory set — set `CUSTOM_VULN_DB` to a JSON file:

```json
{
  "mongoose": [
    {
      "id": "CVE-2024-XXXXX",
      "summary": "Short description",
      "severity": "HIGH",
      "cvss_score": 8.1,
      "affected_versions": "<8.0.0",
      "fixed_version": "8.0.1",
      "published_date": "2024-06-01",
      "references": ["https://nvd.nist.gov/vuln/detail/CVE-2024-XXXXX"]
    }
  ]
}
```

```bash
CUSTOM_VULN_DB=/path/to/feed.json python scripts/dep_scanner.py /project
```

### Mode 2 — License compliance (`scripts/license_checker.py`)
*Source: dependency-auditor*

Classifies every dependency license, detects conflicts against the project
license, and scores compliance 0–100.

```bash
python scripts/license_checker.py /path/to/project
python scripts/license_checker.py . --inventory scan.json     # reuse Mode 1 output
python scripts/license_checker.py . --policy strict           # stricter gate
python scripts/license_checker.py . --warn-conflicts          # exit 2 if conflicts
```

Policy semantics:

| Policy | Flagged |
| --- | --- |
| `permissive` (default) | Strong copyleft (GPL, AGPL), proprietary |
| `strict` | All of the above, plus weak copyleft (LGPL, MPL) and any unverified license |

`--policy strict` exits 1 when the compliance score is below 80.

### Mode 3 — Upgrade planning (`scripts/upgrade_planner.py`)
*Source: dependency-auditor*

Consumes a dependency inventory (typically Mode 1's JSON) and produces a
risk-ranked, phased upgrade plan with rollback guidance.

```bash
python scripts/upgrade_planner.py scan.json
python scripts/upgrade_planner.py scan.json --timeline 60 --format json
python scripts/upgrade_planner.py scan.json --security-only
python scripts/upgrade_planner.py scan.json --risk-threshold medium
```

Phasing (from the source skill): Phase 1 = security fixes and safe updates;
Phase 2 = regular maintenance updates; Phase 3 = major/high-risk updates.

**Coverage is the weakest link.** The built-in "latest version" table knows a
handful of well-known packages. Without a real version source the plan silently
under-reports, so the tool now lists everything it could not evaluate under
`NOT EVALUATED`. Supply a JSON name→version map via `DEP_AUDIT_LATEST_DB`:

```bash
DEP_AUDIT_LATEST_DB=/path/to/latest.json python scripts/upgrade_planner.py scan.json
```

```json
{ "express": "4.19.2", "lodash": "4.17.21", "@babel/core": "7.24.5" }
```

On the bundled test project this lifts coverage from 3 of 39 dependencies to
35 of 39. Prefer seeding it from a live registry (`npm view <pkg> version`,
`pip index versions <pkg>`) before trusting any "no upgrades available" result.

### Mode 4 — Manual advisory framework
*Source: dependency-auditor `references/`*

Use without running any code, when the user needs judgment rather than a scan.

- **Prioritization matrix** (`references/vulnerability_assessment_guide.md`):
  severity × exploitability × business impact → P0 (immediate) … P3 (30 days).
  Response SLAs: Critical 24 h, High 7 d, Medium 30 d, Low next release.
- **Weighted priority score**: Technical 40% + Business 35% + Operational 25%.
- **License decision tree** (`references/license_compatibility_matrix.md`):
  permissive + strong copyleft → the whole derivative work must relicense;
  AGPL extends copyleft to network services.
- **Dependency scorecard** (`references/dependency_management_best_practices.md`):
  Necessity 25 / Quality 30 / Maintenance 25 / Compatibility 20. Below 40 = avoid.

## Conflict resolutions (decision rules)

These are points where the source skill's own documentation disagreed with its
code. The rule below is what the code now implements; prefer it.

1. **Built-in database size.** Documentation claimed "500+ CVE patterns" and
   "20+ license types". The actual built-in sets are 9 advisories and 13
   licenses. *Resolution:* treat the built-in set as a seed, not a database.
   For any real audit, extend with `CUSTOM_VULN_DB` or cross-check against a
   live scanner. **Confidence: high** (verified by direct count).

2. **Ecosystem coverage.** Documentation listed Java/Maven, PHP, and C#/.NET as
   supported. No parsers for them exist. *Resolution:* npm, PyPI, Go, Cargo,
   RubyGems only. For other ecosystems, use Mode 4 judgment plus the ecosystem's
   native audit tool. **Confidence: high** (verified by running each parser).

3. **Advisory duplication.** Advisory lookup tried the package name and its
   lowercase form; for already-lowercase names the same key matched twice, so
   every CVE was reported twice — doubling severity counts and repeating each
   recommendation. *Resolution:* dedupe the candidate name list and de-dupe by
   advisory ID. Verified on the bundled test project: 6 advisories → 3.
   **Confidence: high** (verified by execution).

4. **Lockfile/manifest double-counting.** A project with both a manifest and a
   lockfile produced the same package twice (once direct, once transitive),
   inflating counts and repeating findings. *Resolution:* collapse on
   (name, ecosystem, version), keep the direct occurrence, and recompute
   severity counters afterward. **Confidence: high** (verified by execution).

5. **npm scopes truncated.** `@babel/core` was parsed as `core`, so advisories
   and licenses were matched against the wrong package. *Resolution:* strip the
   `node_modules/` prefix but preserve the scope. **Confidence: high**
   (verified by execution).

6. **Project license never read from the manifest.** Only top-level
   `LICENSE`/`COPYING` files were checked, so a project declaring
   `"license": "MIT"` in `package.json` was reported as unlicensed — cascading
   into dozens of false conflicts. *Resolution:* fall back to the manifest's
   `license` field. **Confidence: high** (verified by execution).

7. **License checker was npm-only.** A Python or Go project with no
   `package.json` yielded zero dependencies and a false 100/100 compliance
   score. *Resolution:* the checker now reuses the Mode 1 multi-format parsers,
   falling back to `package.json` only if that is unavailable.
   **Confidence: high** (verified on a Python-only project).

8. **`--quick-scan` was a no-op.** The flag was accepted but never read.
   *Resolution:* it now skips lockfile parsers and reports direct dependencies
   only. **Confidence: high** (verified: 5 deps → 2 with the flag set).

9. **`--policy` only changed the exit code.** Strict and permissive produced
   identical analysis. *Resolution:* strict now flags weak copyleft and
   unverified licenses in the analysis itself, not just the exit status.
   **Confidence: high** (verified by execution).

10. **Missing compatibility-matrix rows.** Only 5 of 13 licenses had rows, so a
    BSD-, ISC-, MPL-, or LGPL-licensed project silently skipped conflict
    detection entirely. *Resolution:* added rows for all 13 licenses, following
    `references/license_compatibility_matrix.md`. **Confidence: medium** — the
    reference matrix itself marks some pairs "compatible with conditions"
    rather than a plain yes/no; the tool collapses those to compatible and
    notes the condition in the conflict description when a pair is flagged.

11. **Unverified license mislabelled as "incompatible".** A package whose
    license could not be determined was reported as a license *incompatibility*,
    implying a proven conflict. *Resolution:* it is now reported as
    "Unverified dependency license" with resolution options about clarifying
    rather than relicensing. **Confidence: high** (verified by execution).

12. **Compliance score triple-penalised unknown licenses.** An unresolved
    license was deducted once as unknown, again as high-risk, and again once
    per conflict, so any project without per-package license metadata scored
    0/100 and drowned real findings. *Resolution:* score each underlying issue
    once and cap per-conflict-type penalties at 30 (critical) and 20 (high).
    On the bundled test project this moved the score from 0.0 to 40.0 while
    still surfacing every unresolved license. **Confidence: medium** — the
    specific weights are a judgment call, not a standard.

13. **Declared lockfile licenses were dropped.** `package-lock.json` per-package
    `license` fields were parsed away, so a GPL dependency declared in the
    lockfile was never flagged. *Resolution:* carry the lockfile license through
    the merge into the checker. **Confidence: high** (verified: GPL-3.0 and
    AGPL-3.0 contamination now detected in an MIT project).

14. **`DEP_AUDIT_DEBUG` documented but absent.** The source README described a
    debug environment variable that no code read. *Resolution:* the variable is
    not re-implemented; the README claim is dropped here rather than left as a
    dangling promise. To debug, run the scripts directly and read their stderr.

## Step-by-step procedure

1. **Locate the project.** Confirm the target directory exists and note which
   ecosystems are present (`package.json`, `requirements.txt`, `go.mod`, etc.).

2. **Scan for vulnerabilities.**
   `python scripts/dep_scanner.py <project> --format json --output scan.json`
   Read the JSON, not just the text report — the JSON is what Mode 2 and Mode 3
   consume. Note the `--fail-on-high` exit code if wiring this into CI.

3. **Check licenses.**
   `python scripts/license_checker.py <project> --inventory scan.json`
   Feed the scan in via `--inventory` so both modes see the same dependency set.

4. **Plan upgrades.** Seed `DEP_AUDIT_LATEST_DB` from a live registry first.
   Then `python scripts/upgrade_planner.py scan.json`. Read the
   `NOT EVALUATED` section before concluding anything is up to date.

5. **Prioritize.** Apply the Mode 4 matrix: P0 for critical/high with a known
   fix on a direct dependency in a production path; P3 for low-severity or
   dev-only findings.

6. **Report honestly.** State which packages could not be evaluated and which
   advisories came from the small built-in set. Never present "no findings" as
   "verified clean" when coverage was partial.

## Output format

Each tool emits `text` (default) or `--format json`, and can write to
`--output <file>`. The JSON schemas are stable and pipe into one another:

- `scan.json` → `dependencies[]` (name, version, ecosystem, direct, license,
  vulnerabilities[]), severity counters, `scan_summary`, `recommendations`.
- license report → `dependencies[]` with `license_detected` and `confidence`,
  `conflicts[]`, `compliance_score` (0–100), `risk_assessment`.
- upgrade plan → `available_upgrades[]` with `risk_level`, `update_type`,
  `security_updates`, `priority_score`; `upgrade_plans[]` phased;
  `untracked_dependencies[]` (what could not be evaluated).

Exit codes: `dep_scanner.py --fail-on-high` exits 1 on any HIGH advisory;
`license_checker.py --policy strict` exits 1 below a 80 score and
`--warn-conflicts` exits 2 when conflicts exist.

## What this skill does NOT do

The following appeared in the source skill's documentation but are **not
implemented**. Do not claim they are:

- Signature or checksum verification, typosquatting or malicious-package
  detection, maintainer/ownership change tracking, supply-chain provenance.
- Unused-dependency / bloat detection, bundle-size analysis, redundancy
  detection, import-vs-declared usage mapping.
- Environment comparison (dev vs staging vs prod), lockfile drift validation,
  integrity-hash validation.
- Release-frequency or maintenance-status analysis, abandoned-package or
  end-of-life detection.
- Maven, Gradle, Composer, NuGet, or any ecosystem outside the five listed.
- Live registry queries. All version data comes from the built-in tables or the
  `CUSTOM_VULN_DB` / `DEP_AUDIT_LATEST_DB` files you supply.

## Confidence & unverified claims

- **High.** All conflict resolutions 1–11 and 13: each was verified by executing
  the tool before and after the fix on the bundled `test-project/` and on
  purpose-built fixtures.
- **Medium.** Resolution 10's per-license compatibility booleans depend on
  `references/license_compatibility_matrix.md`, which itself marks several pairs
  as conditional rather than yes/no. Resolution 12's score weights are a
  judgment call, not a published standard.
- **Low.** The advisory data itself. The 9 built-in CVE entries were authored
  alongside the tool and were not independently re-verified against NVD here.
  Treat every advisory as unverified until checked against the authoritative
  source; the references include NVD/RustSec links for exactly this.
- **Unverified claim removed.** "500+ CVE patterns", "20+ license types", and
  "8+ ecosystems" were documented in the source skill but false. They are not
  repeated here.

## Files

```
dependency-audit/
├── SKILL.md                      # this file
├── scripts/
│   ├── dep_scanner.py            # Mode 1: vulnerability scan
│   ├── license_checker.py        # Mode 2: license compliance
│   └── upgrade_planner.py        # Mode 3: upgrade planning
├── references/
│   ├── dependency_management_best_practices.md
│   ├── license_compatibility_matrix.md
│   └── vulnerability_assessment_guide.md
├── assets/                       # sample manifests for trying the tools
│   ├── sample_package.json
│   ├── sample_requirements.txt
│   └── sample_go.mod
├── test-project/package.json     # 39-dependency npm fixture
└── expected_outputs/
    └── sample_vulnerability_report.json
```
