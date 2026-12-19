---
name: cicd-pipeline-setup
description: >-
  Generate a pragmatic CI/CD pipeline from the repository's actual stack, not guesswork.
  Use when bootstrapping CI for a new repo, replacing a copied pipeline that does not match
  the stack, migrating between GitHub Actions and GitLab CI, or auditing whether pipeline
  steps match the lockfiles and build commands that really exist. Detects the stack from
  manifest files, then emits a GitHub Actions or GitLab CI baseline (lint/test/build) with
  correct per-language job routing, dependency caching, and deployment gates.
version: 2.0.0
metadata:
  domain: engineering
  category: DevOps / Automation
  tier: powerful
  merged_from:
    - ci-cd-pipeline-builder
  languages: [node, python, go]
  platforms: [github, gitlab]
---

# CI/CD Pipeline Setup

## Overview

Generate CI/CD pipelines from **detected** stack signals rather than guesswork. Detect the
language, package manager, and lint/test/build commands from the repository's own manifest
files, then emit a GitHub Actions or GitLab CI baseline that runs each command in a job that
actually has its toolchain installed.

This is the consolidated form of `ci-cd-pipeline-builder`. Its scripts were verified against
the original and four internal-coherence defects were repaired (see "Conflict resolutions").
Nothing under `/root/.claude/skills` was modified; the working copies live in this skill's
own `scripts/` directory.

## When to use

- Bootstrapping CI for a new repository.
- Replacing a brittle, copied pipeline file that does not match the stack.
- Migrating between GitHub Actions and GitLab CI.
- Auditing whether pipeline steps match the actual stack.
- Creating a reproducible baseline before custom hardening.

Do **not** use this for: deployment-only orchestration (Terraform/ArgoCD flows), release
signing pipelines, or monorepo build-graph splitting — the generator covers lint/test/build
per language, plus documented deploy gates you add by hand.

## How detection works

`scripts/stack_detector.py` reads deterministic file signals, in this priority order:

1. **Lockfiles** decide the package manager (`pnpm-lock.yaml` → pnpm, `yarn.lock` → yarn,
   otherwise npm).
2. **Language manifests** decide runtime families: `package.json` → node,
   `pyproject.toml` or `requirements.txt` → python, `go.mod` → go.
3. **`scripts` in package.json** drive the node lint/test/build commands
   (`npm run lint`, `npm test`, `npm run build`).
4. **Missing scripts** become an explicit placeholder step
   (`echo 'No lint command configured'`) rather than a silently wrong command.

Signals also recorded but not yet used downstream: `Dockerfile`, `vercel.json`, `helm/`,
`charts/`, `k8s/`, `kubernetes/`.

## Modes / frameworks

### Mode 1 — Detect-then-generate (canonical, two steps)

Detect once, keep the JSON artifact, generate from it. This is the default: detection is a
separate, inspectable step, and the JSON is the single source of truth.

```bash
python3 scripts/stack_detector.py --repo . --format json > detected-stack.json
python3 scripts/stack_detector.py --repo . --format text          # human-readable summary

python3 scripts/pipeline_generator.py \
  --input detected-stack.json \
  --platform github \
  --output .github/workflows/ci.yml
```

*(Credited to `ci-cd-pipeline-builder` "Key Workflows 1-2".)*

### Mode 2 — End-to-end from the repo (one step)

Detection is delegated to `stack_detector.py` in the same directory, then the pipeline is
generated. Same result, no intermediate file. Both scripts **must** sit side by side — the
generator imports the detector rather than keeping a second, drifting copy of detection logic.

```bash
python3 scripts/pipeline_generator.py --repo . --platform gitlab --output .gitlab-ci.yml
```

*(Canonicalised in this merge; the original carried a duplicate, weaker detector inside the
generator — see conflict C4.)*

### Mode 3 — Offline analysis payload

Feed a precomputed signal payload via stdin or `--input`, with no repository access:

```bash
cat detected-stack.json | python3 scripts/pipeline_generator.py --platform github --output ci.yml
```

### Mode 4 — Deployment gates (manual, applied to the generated baseline)

The generated pipeline is **CI-only** by design (lint/test/build). Add deployment stages by
hand following `references/deployment-gates.md`:

- `lint` must pass before `test`; `test` before `build`; a build artifact is required to deploy.
- `develop` → auto-deploy to staging; `main` → manual promotion to production.
- Every deploy job defines an explicit rollback command or procedure reference.
- Production credentials live in the CI secret store behind a protected environment, never in YAML.

Order of operations: ship CI-only, add staging with an explicit environment context, then add
production behind manual approval.

## Conflict resolutions

Decisions made while consolidating, each verified by running the scripts.

**C1 — Cross-language command injection (high confidence).**
The original `github_yaml`/`gitlab_yaml` concatenated the flat `lint_commands + test_commands +
build_commands` lists into the node job only. For a polyglot repo that emitted
`go vet ./...`, `python3 -m ruff check .`, and `go build ./...` into a `node:20` job with no Go
or Python installed — a pipeline that cannot pass. *Resolution:* commands are partitioned to
the language that owns them (`npm ` → node, `python3 ` → python, `go ` → go) and each language
job runs only its own commands. A command that matches no prefix is attributed to the language
when only one is detected, otherwise reported on stderr and skipped.

**C2 — Failure masking with `|| true` (high confidence).**
The generated Python steps were `pip install -r requirements.txt || true` and
`pytest || true`, so failing tests produced a green build. This contradicted the skill's own
best practice "Require green CI before deployment jobs" and `references/deployment-gates.md`
("test must pass before build"). *Resolution:* `|| true` removed everywhere. A red pipeline is
red. Install steps are also split by manifest: `-r requirements.txt` when that file exists,
`pip install .` for a `pyproject.toml` project.

**C3 — `uses_cache` always True (high confidence).**
The summary claimed caching unconditionally, but only the GitHub node job had a `cache:` stanza
(and it was hardcoded to `'npm'` even for pnpm/yarn lockfiles, where it caches the wrong
store). *Resolution:* cache is now emitted per job and per package manager
(`cache: 'pnpm'|'yarn'|'npm'` plus `corepack enable` for the non-npm managers; `cache: 'pip'`
with `cache-dependency-path` for python; `cache: true` for `setup-go`), and `uses_cache` in the
summary is derived from what was actually emitted. A python-only GitLab repo now correctly
reports `uses_cache: False`.

**C4 — Duplicate stack detection (high confidence).**
`pipeline_generator.py` carried its own `detect_stack()`, which detected fewer signals, never
detected python/go lint or test commands, and ignored the canonical detector. This duplicated
logic drifted and contradicted the skill's own guidance ("keep one canonical pipeline source").
*Resolution:* the duplicate is deleted; `--repo` now delegates to `stack_detector.py`. If the
detector is missing, the generator exits with an explicit error instead of silently degrading.

**C5 — Advertised matrix strategy not implemented (high confidence).**
The Core Capabilities list claimed "include caching and matrix strategy", but no code emits a
matrix, and no template defines one. *Resolution:* the capability claim is dropped from the
interface; matrix remains what it always was — guidance for later scaling (see "Scaling
guidance"), not a generated feature.

**C6 — Blocking stdin read (high confidence).**
Both scripts called `sys.stdin.read()` whenever stdin was not a TTY. Under a non-interactive
shell whose stdin is a pipe with no sender and no EOF, this hangs indefinitely (reproduced).
*Resolution:* stdin is read only after `select()` reports it ready within 0.5 s. Genuine pipes
still work; empty pipes no longer hang.

**C7 — Empty stack produced an invalid workflow (medium confidence).**
A repository with no manifest yielded a GitHub workflow with an empty `jobs:` block, which
Actions rejects. *Resolution:* such a repo now emits an explicit `no-stack-detected` job naming
the manifests it looked for.

**C8 — `ci_targets` is a constant, not a detection (low confidence).**
`StackReport.ci_targets` is always `["github", "gitlab"]`. *Resolution:* left as-is to preserve
the JSON contract for existing payloads, and documented here as informational rather than
detected.

## Step-by-step procedure

1. **Detect.** Run `stack_detector.py --repo . --format json > detected-stack.json` and read the
   text summary. Confirm the languages and package managers match reality.
2. **Generate.** Run `pipeline_generator.py --input detected-stack.json --platform <github|gitlab>
   --output <path>`. Review the diff.
3. **Validate before merge** — the checklist below.
4. **Commit the baseline** to version control.
5. **Layer improvements one at a time** (cache, then matrix, then split jobs, then deploy gates).
6. **Regenerate when the stack changes materially** — new language, new package manager, or a
   changed script set.

### Validation checklist

1. Generated YAML parses (verified: both platform outputs parse with a YAML reader).
2. Every command referenced in the pipeline exists in the repo or is an explicit `echo` placeholder.
3. Cache strategy matches the package manager actually used.
4. Required secrets are documented in the CI store, never embedded in YAML.
5. Branch and protected-environment rules match org policy before any deploy job is added.

## Output format

- `stack_detector.py --format json` → `StackReport`: `repo`, `languages`,
  `package_managers`, `ci_targets` (constant), `lint_commands`, `test_commands`,
  `build_commands`, `signals`.
- `stack_detector.py --format text` → the same facts as a human-readable summary.
- `pipeline_generator.py` → YAML written to `--output` or stdout, plus a summary
  (`platform`, `output`, `stages`, `uses_cache`, `languages`) in `--format text|json`. With
  `--output` set the summary goes to stdout; without it, the summary goes to stderr so piped
  YAML stays clean.
- Placeholder steps appear as `echo 'No <kind> command configured'` — deliberate, so a missing
  script is visible in the CI log rather than silently omitted.

## Common pitfalls

1. Copying a Node pipeline into a Python or Go repo.
2. Enabling deploy jobs before tests are stable.
3. Forgetting dependency cache keys, or caching the wrong store for the lockfile.
4. Running expensive matrix builds for every trivial branch.
5. Missing branch protection around production deploy jobs.
6. Hardcoding secrets in YAML instead of using the CI secret store.

## Scaling guidance

- Split long jobs by stage when runtime exceeds ~10 minutes.
- Introduce a test matrix only when compatibility genuinely requires it — not by default.
- Separate deploy jobs from CI jobs to keep feedback fast.
- Track pipeline duration and flakiness as first-class metrics.

## Platform decision notes

- **GitHub Actions** for tight GitHub ecosystem integration.
- **GitLab CI** for integrated SCM + CI, common in self-hosted environments.
- Keep **one canonical pipeline source per repo** to reduce drift; pick a platform and delete
  the other file rather than maintaining both.

## Files in this skill

- `scripts/stack_detector.py` — stack detection (stdin guard added).
- `scripts/pipeline_generator.py` — pipeline generation (defects C1-C7 repaired).
- `references/github-actions-templates.md` — hand-written GitHub baselines.
- `references/gitlab-ci-templates.md` — hand-written GitLab baselines.
- `references/deployment-gates.md` — gate policy for adding deploy stages.
- `README.md` — quick start and installation.

## Confidence & unverified claims

- **High** — C1, C2, C3, C4, C6, C7: each reproduced by running the original scripts, then
  confirmed fixed by re-running the repaired copies across 8 platform/repository combinations
  (github/gitlab × polyglot/pnpm/python-only/no-stack).
- **High** — C5: verified by inspection that no code path emits a matrix; the claim was
  documentation-only.
- **Medium** — C8: a data-shape judgement, kept conservative to preserve contract compatibility.
- **Unverified, flagged for the user:** `corepack enable` is assumed available on
  `ubuntu-latest` Node 20 runners to provision pnpm/yarn (bundled with Node >= 16.10). Not
  tested against live GitHub runners. If your runner image lacks corepack, replace that step
  with an explicit package-manager install.
- **Unverified, flagged for the user:** pinned action versions (`actions/checkout@v4`,
  `setup-node@v4`, `setup-python@v5`, `setup-go@v5`) and image tags (`node:20`, `python:3.12`,
  `golang:1.22`) reflect the original skill's choices and were not checked against each
  project's actual current releases. Confirm or bump before relying on them.
- **Not a claim of completeness:** Docker, Vercel, Helm and Kubernetes signals are detected and
  reported, but no generated pipeline consumes them yet.
