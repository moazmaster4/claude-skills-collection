---
name: release-management
description: >-
  Use when the user asks to plan a release, cut a release branch, generate a CHANGELOG,
  pick the next semantic version, bump versions, write release notes, assess release
  readiness, coordinate a deployment, hotfix production, or roll back a failed release.
  Covers conventional commits, SemVer, Git Flow / GitHub Flow / trunk-based release
  strategies, feature-flag rollouts, and incident response.
version: 2.0.0
metadata:
  domain: engineering
  category: DevOps / Release Management
  tier: powerful
  source_member: release-manager
  bundled_scripts:
    - changelog_generator.py
    - version_bumper.py
    - release_planner.py
  requires: python3.7+ (standard library only — no pip installs)
---

# Release Management

End-to-end software release management: parse conventional commits, generate changelogs,
determine the correct SemVer bump, assess release readiness, coordinate deployment, and
run hotfixes and rollbacks.

This skill consolidates the `release-manager` skill (scripts + methodology + reference
guides) into one self-contained unit. Everything it needs lives in this directory.

## When to use

Invoke this skill when the user wants to do any of the following:

- "Generate a changelog / write release notes for v2.3.0"
- "What version should this release be?" / "Bump the version"
- "Is this release ready to ship?" / "What's blocking the release?"
- "Cut a release branch" / "Tag the release"
- "Plan the release", "Coordinate the deployment", "Write a rollback plan"
- "We have a P0 in production" / "Hotfix the payment service"
- "Roll back the last deployment"
- "Set up conventional commits / release automation in this repo"

Do **not** use it for: pure CI/CD pipeline authoring (that's a CI skill), infrastructure
provisioning, or day-to-day feature branching decisions that don't touch a release
boundary.

## What's in this directory

| Path | Purpose |
|------|---------|
| `changelog_generator.py` | Parses conventional commits → Keep-a-Changelog markdown / JSON |
| `version_bumper.py` | Determines the SemVer bump (major/minor/patch/none) from commits |
| `release_planner.py` | Reads a release plan JSON → readiness report, checklist, comms, rollback runbook |
| `assets/sample_git_log.txt`, `sample_git_log_full.txt`, `sample_commits.json` | Sample commit input for testing |
| `assets/sample_release_plan.json` | Sample release plan showing the full input schema |
| `expected_outputs/` | Reference outputs the scripts should produce |
| `references/conventional-commits-guide.md` | Conventional Commits spec, examples, mistakes to avoid |
| `references/release-workflow-comparison.md` | Git Flow vs GitHub Flow vs trunk-based, decision matrix |
| `references/hotfix-procedures.md` | Severity classification, emergency response, incident templates |

All three scripts are pure standard-library Python. Run them directly with `python3`;
no virtualenv or `pip install` is needed.

---

## Modes / frameworks

The original skill offered several genuinely different ways to solve the same job. They
are kept here as named **modes** — pick the one that matches the situation.

### Release-strategy modes (branching workflow)

Chosen once per repo, based on team size and deployment frequency. Full comparison and
decision matrix in `references/release-workflow-comparison.md`.

| Mode | Best for | Release cadence | Release mechanism |
|------|----------|-----------------|-------------------|
| **Release Train** (Git Flow) | 10+ engineers, scheduled cycles, enterprise/formal QA, multiple supported versions | Weekly/monthly | Dedicated `release/X.Y.Z` branch off `develop`, merged to `main` + tagged |
| **Continuous** (GitHub Flow) | 3–10 engineers, web apps/APIs, strong CI/CD | Daily | Every approved PR merged to `main` deploys |
| **Trunk + Flags** (trunk-based) | Expert teams, mature DevOps, microservices, feature-flag infra | Multiple times per day | Feature-flag toggles, not code deployments |

Quick rule of thumb: start with **Release Train** if the team is large or the release is
scheduled; use **Continuous** if `main` is always deployable and CI is trustworthy; use
**Trunk + Flags** only when feature-flag infrastructure and fast (<10 min) CI already exist.

### Task modes (what you're doing right now)

- **Changelog mode** — `changelog_generator.py`: produce the `## [X.Y.Z]` entry.
- **Version mode** — `version_bumper.py`: decide the next version and emit bump commands.
- **Readiness mode** — `release_planner.py`: gate a release on approvals, coverage, quality gates.
- **Hotfix mode** — severity-classify, minimal fix, expedited path per workflow, rollback ready.

---

## Core procedure

### Step 0 — Establish the commit convention

Everything downstream (changelog, version bump) depends on conventional commits. If the
repo's history isn't conventional, the scripts fall back to an "unparsed" bucket and the
version recommendation is unreliable — say so rather than presenting a guess as a result.

Format: `<type>[scope]: <description>`, blank line, optional body, optional footers.

Standard types (per `references/conventional-commits-guide.md`):

`feat` · `fix` · `build` · `ci` · `docs` · `perf` · `refactor` · `style` · `test` ·
`chore` · `revert`

Breaking changes are marked **only** by `!` after the type (`feat(api)!: ...`) or a
`BREAKING CHANGE:` footer — never by a `breaking` type (see decision rule D1).

### Step 1 — Determine the version bump

```bash
# Commits since the last tag, piped in
git log --oneline "$(git describe --tags --abbrev=0)..HEAD" \
  | python3 version_bumper.py --current-version "$(git describe --tags --abbrev=0)" \
      --analysis --include-commands --include-files
```

Bump rules the script actually applies (priority: breaking > feature > fix > none):

| Signal | Bump |
|--------|------|
| `BREAKING CHANGE:` footer or `!` in header | **MAJOR** |
| `feat` (also non-standard `add`) | **MINOR** |
| `fix`, `perf`, `bugfix`, non-standard `security` | **PATCH** |
| `docs`, `style`, `test`, `chore`, `ci`, `build`, `refactor` only | **NONE** |

Useful flags: `--prerelease alpha|beta|rc`, `--custom-rules '{"security":"patch"}'`,
`--ignore-types "docs,style,test"`, `--output-format text|json|commands`.

### Step 2 — Generate the changelog

```bash
git log --oneline "$(git describe --tags --abbrev=0)..HEAD" \
  | python3 changelog_generator.py \
      --version "2.3.0" --date "2026-09-17" \
      --base-url "https://github.com/owner/repo" \
      --format markdown --summary --output CHANGELOG_ENTRY.md
```

Category mapping the script uses (authoritative — see decision rule D3):

| Commit type | Changelog section |
|-------------|-------------------|
| `feat`, `add` | Added |
| `fix`, `bugfix`, `revert` | Fixed |
| `security` | Security |
| `perf` | Fixed |
| `refactor`, `style`, `docs`, other | Changed |
| `remove` | Removed |
| `deprecate` | Deprecated |

Section order: `Breaking Changes → Added → Changed → Deprecated → Removed → Fixed → Security`.
When commits carry scopes, the script nests scope subheadings (`#### Cache`) inside sections.
Breaking changes are hoisted to the top and flagged.

### Step 3 — Assess release readiness

Build a release plan JSON (schema shown by `assets/sample_release_plan.json`) with
`release_name`, `version`, `target_date`, and arrays of `features`, `quality_gates`,
`stakeholders`, `rollback_steps`, then:

```bash
python3 release_planner.py --input release_plan.json \
  --output-format markdown --include-checklist --include-communication --include-rollback \
  --min-coverage 85
```

Output states: `READY`, `AT_RISK`, or `BLOCKED`, with a readiness score, blocking issues,
warnings, and recommendations. Feature fields that gate it: `status`, `risk_level`,
`qa_approved` / `security_approved` / `pm_approved`, `test_coverage_actual` vs the
threshold, `breaking_changes`, `dependencies`, `requires_migration`.

### Step 4 — Cut the release (per workflow)

**Release Train (Git Flow):**
```bash
git checkout develop && git pull
git checkout -b release/2.3.0
# bump version, regenerate changelog, commit
git checkout main && git merge --no-ff release/2.3.0
git tag -a v2.3.0 -m "Release v2.3.0"
git checkout develop && git merge --no-ff release/2.3.0   # merge back
git push origin main develop --tags
```

**Continuous (GitHub Flow):** merge the approved PR to `main`; CI deploys; tag optionally.

**Trunk + Flags:** deploy `main`; enable the flag by percentage; monitor; then remove the
flag and the dead code in a follow-up change.

### Step 5 — Deploy and monitor

Deployment sequence with explicit decision points:

1. **T-24h** — final validation, code freeze
2. **T-2h** — run and validate database migrations
3. **T-0** — switch traffic (blue-green / canary / flag percentage)
4. **T+1h** — monitor error rate, latency, business metrics
5. **T+4h** — **rollback decision point**

Prefer disabling a feature flag over reverting code; prefer code revert over a database
rollback; never attempt a destructive DB rollback (see D6).

### Step 6 — Hotfix path (when production is burning)

Severity classes and SLAs (organizational defaults, not standards — see D7):

| Sev | Definition | Target fix | Approval |
|-----|------------|-----------|----------|
| **P0** | Full outage, data loss, active security breach | 2h | Eng Lead + On-call Manager (verbal OK) |
| **P1** | Major feature broken, large user impact | 24h | Eng Lead + Product Manager |
| **P2** | Minor/cosmetic, limited impact | Next regular release | Standard PR review |

Emergency process: declare incident → assemble team → branch hotfix from the last stable
release (from `main` in Git Flow) → **minimal** fix only, no scope creep → expedited tests
+ staging smoke → emergency deploy → monitor → blameless post-incident review within 24–48h.
In Git Flow, merge the hotfix back to `develop` as well as `main`. Full runbook and
communication templates (P0 alert, resolution notice, incident report) are in
`references/hotfix-procedures.md`.

### Step 7 — Measure and improve

DORA-adjacent metrics to track: lead time (commit → production), deployment frequency,
mean time to recovery, change failure rate; plus rollback rate, hotfix rate, bug escape
rate, time to detection.

---

## Conflict resolutions — explicit decision rules

These are the contradictions and ambiguities found inside the source material, resolved
here so the skill gives one answer.

**D1 — There is no `breaking` commit type. [HIGH]**
The methodology listed `breaking` as a commit type alongside `feat`, `fix`, etc. That
contradicts the Conventional Commits spec and this skill's own reference guide, and
neither script recognizes such a type (it would silently land in "Changed" and count for
no bump). **Rule:** signal breaking changes *only* with `!` (`feat(api)!: ...`) or a
`BREAKING CHANGE:` footer. If you find `breaking:` commits in a repo, treat them as
unparsed and reword the message or pass `--custom-rules '{"breaking":"major"}'`.

**D2 — `security` is a supported extension, not a standard type. [HIGH that it's non-standard; MEDIUM on the recommendation]**
Both scripts handle `security:` (→ Security section, PATCH bump), and the bump-rule prose
lists it. It is not in the Conventional Commits spec. **Rule:** use `security:` freely
with this skill's tooling, but if the team enforces strict standard commitlint, either add
`security` to `type-enum` or write `fix(security): ...` instead.

**D3 — Script category map wins over prose descriptions. [HIGH]**
The methodology described groupings loosely ("Changed for changes in existing
functionality") which disagree with the executable mapping (e.g. `perf` → Fixed, `docs`
→ Changed). **Rule:** the table in Step 2 is authoritative; it is what the tool actually
emits. Verified by running `changelog_generator.py` against `assets/sample_git_log.txt`.

**D4 — Coverage threshold is per-release policy, not a universal 85%. [HIGH]**
The readiness checklist says "≥ 85%", the sample plan's gate threshold is 85%, but
`release_planner.py` defaults to `--min-coverage 80`. **Rule:** pass `--min-coverage`
explicitly to match the release's own policy; never quote 85% as a standard.

**D5 — `refactor` yields no bump. [HIGH]**
The "NO BUMP" rule list omitted `refactor`, but the script counts it toward nothing.
**Rule:** a range containing only `refactor`/`docs`/`style`/`test`/`chore`/`ci`/`build`
commits recommends no version change.

**D6 — Database rollback is a last resort, and only for non-destructive migrations. [HIGH]**
The methodology lists "Database Rollback" as a peer option; the safer ordering is a
hard constraint. **Rule:** back up before any migration; write forward-only migrations
(add columns, don't drop); if a rollback is needed, disable the flag or revert code first;
attempt a DB rollback only for reversible, non-destructive migrations.

**D7 — All numeric thresholds are tunable defaults, not standards. [HIGH]**
Rollback triggers (">2x baseline error rate within 30 min", ">50% latency increase"),
hotfix SLAs (2h/24h), and "feature freeze 48h before release" are organizational choices.
**Rule:** present them as starting-point examples and calibrate to the service's SLOs.

**D8 — Pre-release promotion drops the bump. [MEDIUM — verified behavior, defensible]**
`version_bumper.py` promoting `1.0.0-rc.1` to stable yields `1.0.0` regardless of the
detected bump, and `--prerelease beta` on `1.0.0-alpha.5` yields `1.0.0-beta.1`. This
matches the documented pre-release ladder but means a breaking change found during an
RC won't push to `2.0.0`. **Rule:** for 0.x / pre-1.0 work where the base version still
moves, verify the recommended number by hand rather than trusting the promotion path.

---

## Output format

Deliverables, in the order a release needs them:

1. **Version recommendation** — current → recommended, bump type, breaking changes listed,
   with `npm` / `python` / `rust` / `git` / `docker` bump commands (`--include-commands`).
2. **Changelog entry** — Keep-a-Changelog markdown, breaking changes on top, summary stats
   appended when `--summary` is set.
3. **Readiness report** — `READY` / `AT_RISK` / `BLOCKED` + score + blocking issues +
   warnings + recommendations; optionally the checklist, communication plan, and rollback
   runbook.
4. **Release commit / tag** — the exact `git tag -a vX.Y.Z` command for the chosen workflow.
5. **Rollback plan** — numbered steps with estimated times and per-step verification
   (generated from `rollback_steps` in the plan JSON).

Every script can emit JSON (`--output-format json`) so downstream automation can consume
the result; `text`/`markdown` are for humans.

## Verified behavior

Run against the bundled samples on consolidation (2026-09-17):

- `changelog_generator.py` on `assets/sample_git_log.txt` → markdown + summary, exit 0.
- `version_bumper.py` on `assets/sample_commits.json` from `1.2.3` → `2.0.0` (major), with
  the one breaking change listed, exit 0. From `2.2.5` → `3.0.0` per `expected_outputs/`.
- `release_planner.py` on `assets/sample_release_plan.json` → `BLOCKED`, 72.2%, exit 0,
  in `text`, `json`, and `markdown` formats with checklist, communication, and rollback.

**Bug fixed in this copy:** `release_planner.py` used the `re` module without importing
it, so `--include-rollback` crashed with `NameError` on any plan whose rollback steps
carry time estimates. `import re` added; the rollback runbook now generates. The original
file under `/root/.claude/skills` is untouched.

**Known limitation:** `_calculate_rollback_time` parses only the first number in each
`estimated_time` string and only matches one unit per step — a step written as
`"1 hour 30 minutes"` counts as 60 minutes, not 90. Write per-step times as a single unit
(e.g. `"90 minutes"`).

## Confidence & unverified claims

- **HIGH** — everything in "Core procedure", the script CLIs, category/bump mappings, the
  bug fix, and decision rules D1–D6: verified by reading the code and executing the
  scripts against the bundled sample data.
- **MEDIUM** — D2's recommendation about strict commitlint; D8's promotion semantics
  (verified as code behavior, but whether it matches user intent per repo is untested).
- **LOW / organizational defaults, not factual claims** — the numeric thresholds in D7
  (hotfix SLAs, rollback triggers, feature-freeze window, 85% coverage), and the vendor
  tool lists (Datadog/New Relic/Sentry/PagerDuty/Slack etc.) which are examples, not
  endorsements. Calibrate all of these to the target organization; do not present them as
  industry standards.
- **Not verified** — that `actions/create-release@v1` (used in the source README's CI
  example) still works; it is long deprecated. The example was dropped rather than
  reproduced. If you generate a release workflow, use a currently maintained action and
  confirm it against the repo's CI.
- **Deliberately not included** — the source README's `python setup.py --version 2.3.0`
  snippet is invalid (`setup.py --version` takes no argument) and was omitted; use
  `version_bumper.py --include-files` output or `bump2version` instead.

## Getting started with a new repo

1. Check the git history for conventional-commit compliance (Step 0).
2. Run `version_bumper.py` and `changelog_generator.py` on the last release range to see
   what the tooling can parse.
3. Pick a release-strategy mode from the table above.
4. Copy `assets/sample_release_plan.json` and fill it in for the next release.
5. Wire the two piped commands into CI once the outputs look right.
6. Track the metrics from Step 7 and adjust thresholds (D7) after two or three releases.
