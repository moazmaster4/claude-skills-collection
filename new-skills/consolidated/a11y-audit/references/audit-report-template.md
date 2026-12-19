# Audit Report Template

The scanner prints a human-readable per-file report to stdout. Capture it with
shell redirection — there is no `--report` or `--output` flag:

```bash
python3 scripts/a11y_scanner.py /path/to/project > audit-report.md
python3 scripts/a11y_scanner.py /path/to/project --json > audit-results.json
```

Build the stakeholder report below from the JSON output. The structure is a
template — the numbers are placeholders to be replaced with real scan results.

## Generated Report Structure

```markdown
# Accessibility Audit Report
**Project:** Acme Dashboard
**Date:** 2026-09-17
**Standard:** WCAG 2.2 Level AA
**Tool:** a11y-audit (static scanner + manual checklist)

## Executive Summary
- Files Scanned: 127
- Total Violations: 14
- Critical: 3 | Serious: 7 | Moderate: 4 | Minor: 0
- Verdict: FAIL
- Remediation Priority: fix Critical before release, Serious this sprint

## Violations by Category
| Category | Count | Severity Breakdown |
|----------|-------|--------------------|
| Missing Alt Text | 3 | 2 Critical, 1 Moderate |
| Keyboard Access | 4 | 2 Critical, 2 Serious |
| Color Contrast | 3 | 3 Serious |
| Form Labels | 2 | 2 Serious |
| ARIA Usage | 2 | 2 Moderate |

## Detailed Findings
For each violation: file, line, WCAG criterion, severity, code snippet, and the
exact fix. Pulled verbatim from the `findings` array of the JSON output.

## Remediation Priority
1. Fix all Critical issues (blocks release)
2. Fix Serious issues in the current sprint
3. Schedule Moderate issues for the next 2 sprints

## Scope and Limitations
This report reflects static analysis of .html/.jsx/.tsx/.vue/.svelte/.css files
plus the manual testing checklist. It is not a WCAG conformance certification —
dynamic behavior (modals, live regions, focus management) requires a browser-based
check (e.g., axe-core) and ideally a screen reader pass.

## Recommendations
- Add a11y linting to CI (the gate in ci-cd-integration.md)
- Add eslint-plugin-jsx-a11y for React projects
- Include keyboard testing in the QA checklist
- Schedule a quarterly manual audit with assistive technology
```
