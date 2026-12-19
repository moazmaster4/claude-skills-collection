# CI/CD Pipeline Setup

Detects a repository's stack from its manifest files and generates practical CI pipeline
baselines for GitHub Actions and GitLab CI. Designed as a fast, correct baseline you extend
with deployment controls.

## Quick start

```bash
# 1. Detect the stack (keeps an inspectable JSON artifact)
python3 scripts/stack_detector.py --repo . --format json > detected-stack.json

# 2. Generate a GitHub Actions workflow
python3 scripts/pipeline_generator.py \
  --input detected-stack.json \
  --platform github \
  --output .github/workflows/ci.yml
```

Or in one step (detection is delegated to the detector, so keep both scripts together):

```bash
python3 scripts/pipeline_generator.py --repo . --platform gitlab --output .gitlab-ci.yml
```

## Included tools

- `scripts/stack_detector.py` — repository signal detection, JSON or text output.
  Reads a precomputed payload from `--input` or stdin when there is no repository to scan.
- `scripts/pipeline_generator.py` — GitHub/GitLab YAML from a detection payload.
  Writes to `--output` or stdout. Requires `stack_detector.py` beside it.

## References

- `references/github-actions-templates.md`
- `references/gitlab-ci-templates.md`
- `references/deployment-gates.md` — gate policy for adding deploy stages by hand

## Notes

- The generated baseline is CI-only (lint/test/build). Add deployment stages following
  `references/deployment-gates.md`: staging auto on `develop`, production manual on `main`,
  every deploy job carrying a rollback command.
- See `SKILL.md` for the full conflict-resolution log and the list of defects repaired
  relative to the original `ci-cd-pipeline-builder`.

## Installation

```bash
cp -R cicd-pipeline-setup ~/.claude/skills/cicd-pipeline-setup
```
