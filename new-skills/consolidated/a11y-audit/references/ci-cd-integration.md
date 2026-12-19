# CI/CD Integration for Accessibility Auditing

All examples use the real scanner interface — `a11y_scanner.py <path>` with
`--json`, `--format {text,json}`, `--severity`. Counts live at
`summary.by_severity.<level>` and findings at `findings[]`, where each finding
has `rule_id`, `category`, `severity`, `message`, `file`, `line`, `snippet`,
`wcag_criterion`, `fix`. Exit codes: `0` = pass, `1` = critical/serious found,
`2` = moderate/minor only.

> Corrected from the original: earlier versions of this file read a nonexistent
> `violations` key, used `summary.critical` (real path is
> `summary.by_severity.critical`), and used flags (`--quiet`, `--output`,
> `--ci`) that the scanner does not implement. Those pipelines silently reported
> zero issues.

## GitHub Actions

```yaml
# .github/workflows/a11y-audit.yml
name: Accessibility Audit

on:
  pull_request:
    paths:
      - 'src/**/*.tsx'
      - 'src/**/*.jsx'
      - 'src/**/*.vue'
      - 'src/**/*.html'
      - 'src/**/*.svelte'
      - 'src/**/*.css'

jobs:
  a11y-audit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Run A11y Scanner
        run: |
          python scripts/a11y_scanner.py ./src --json > a11y-results.json

      - name: Check for Critical or Serious Issues
        run: |
          python -c "
          import json, sys
          with open('a11y-results.json') as f:
              data = json.load(f)
          by_sev = data.get('summary', {}).get('by_severity', {})
          blocking = by_sev.get('critical', 0) + by_sev.get('serious', 0)
          if blocking:
              print(f'FAILED: {blocking} critical/serious a11y violations')
              for v in data.get('findings', []):
                  if v['severity'] in ('critical', 'serious'):
                      print(f\"  [{v['severity']}] {v['wcag_criterion']} {v['file']}:{v['line']} - {v['message']}\")
              sys.exit(1)
          print('PASSED: no critical/serious a11y violations')
          "

      - name: Upload Audit Report
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: a11y-audit-report
          path: a11y-results.json

      - name: Comment on PR
        if: failure()
        uses: marocchino/sticky-pull-request-comment@v2
        with:
          header: a11y-audit
          message: |
            ## Accessibility Audit Failed
            Critical or serious WCAG 2.2 violations were found. See the uploaded
            artifact for details. Run `python scripts/a11y_scanner.py ./src`
            locally to view and fix issues.
```

The scanner's own exit code is already CI-friendly, so the simplest possible gate
is:

```yaml
      - name: A11y gate
        run: python scripts/a11y_scanner.py ./src --severity critical,serious
```

Exit `1` means a critical/serious finding; exit `2` means only moderate/minor
issues (non-blocking by default, but still reported).

## GitLab CI

```yaml
# .gitlab-ci.yml
a11y-audit:
  stage: test
  image: python:3.11-slim
  script:
    - python scripts/a11y_scanner.py ./src --json > a11y-results.json
    - |
      python -c "
      import json, sys
      data = json.load(open('a11y-results.json'))
      by_sev = data.get('summary', {}).get('by_severity', {})
      blocking = by_sev.get('critical', 0) + by_sev.get('serious', 0)
      if blocking:
          print(f'FAILED: {blocking} critical/serious violations')
          sys.exit(1)
      print('A11y audit passed')
      "
  artifacts:
    paths:
      - a11y-results.json
    when: always
  rules:
    - changes:
        - "src/**/*.{tsx,jsx,vue,html,svelte,css}"
```

## Azure DevOps

```yaml
# azure-pipelines.yml
- task: UsePythonVersion@0
  inputs:
    versionSpec: '3.11'

- task: PythonScript@0
  displayName: 'Run A11y Audit'
  inputs:
    scriptSource: 'filePath'
    scriptPath: 'scripts/a11y_scanner.py'
    arguments: './src --json'
    workingDirectory: '$(Build.SourcesDirectory)'

- task: PublishBuildArtifacts@1
  condition: always()
  inputs:
    PathtoPublish: 'a11y-results.json'
    ArtifactName: 'a11y-audit-report'
```

Note: the scanner writes to stdout only. To capture a file in Azure DevOps,
redirect with a Bash step (`python scripts/a11y_scanner.py ./src --json >
a11y-results.json`) rather than relying on an `--output` flag, which does not
exist.

## Pre-Commit Hook

```bash
#!/bin/bash
# .git/hooks/pre-commit

# Run the a11y scan on staged files only (exit 1 = critical/serious found)
STAGED_FILES=$(git diff --cached --name-only --diff-filter=ACM \
  | grep -E '\.(tsx|jsx|vue|html|svelte)$')

if [ -n "$STAGED_FILES" ]; then
  echo "Running accessibility audit on staged files..."
  FAILED=0
  for file in $STAGED_FILES; do
    python scripts/a11y_scanner.py "$file" --severity critical,serious
    # exit 2 means only moderate/minor issues — allow the commit
    RC=$?
    if [ "$RC" -eq 1 ]; then
      echo "A11y audit FAILED for $file. Fix critical/serious issues before committing."
      FAILED=1
    fi
  done
  [ "$FAILED" -ne 0 ] && exit 1
  echo "A11y audit passed."
fi
```
