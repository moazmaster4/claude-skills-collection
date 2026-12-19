---
name: a11y-audit
description: "Accessibility audit skill for scanning, fixing, and verifying WCAG 2.2 compliance in React, Next.js, Vue, Svelte, and plain HTML codebases. Use when auditing accessibility, fixing a11y violations, checking color contrast, generating compliance reports, or integrating accessibility checks into CI/CD pipelines. Runs a static scanner over JSX/TSX/Vue/Svelte/HTML/CSS and produces per-violation fixes."
license: MIT
metadata:
  version: 3.0.0
  author: Alireza Rezvani (merged & corrected)
  category: engineering
  updated: 2026-09-17
  source_members:
    - a11y-audit (v2.1.2)
---

# Accessibility Audit — WCAG 2.2 Scan, Fix, Verify

A three-phase accessibility pipeline for modern web applications: **Scan → Fix →
Verify**. It identifies WCAG 2.2 violations with a static scanner, generates
exact fix code per framework, and produces stakeholder-ready reports.

## When to Use

- "Audit this component/project for accessibility"
- "Fix these a11y violations" / "make this WCAG compliant"
- "Check this color contrast" / "is this contrast AA?"
- "Add accessibility checks to CI" / "prevent a11y regressions"
- Writing or reviewing frontend code that must meet WCAG 2.2 Level A/AA

**Trigger phrases:** accessibility, a11y, WCAG, ADA compliance, screen reader,
ARIA, keyboard navigation, focus, contrast ratio, alt text, tab order, aria-live,
Section 508, EN 301 549.

## What the Scanner Actually Does (read this first)

The shipped scanner is a **static, heuristic, stdlib-only Python tool**. Being
precise about its scope prevents over-promising to users:

- It scans files by extension: `.html`, `.htm`, `.jsx`, `.tsx`, `.vue`, `.svelte`,
  `.css`. It does **not** scan `.ts` or `.js`, so **Angular component TypeScript
  is out of scope** — only an Angular app's `.html` templates would be scanned.
- There is **no framework detection**. Framework-specific *fixes* come from the
  reference catalog (`references/framework-a11y-patterns.md`), applied by you,
  not from the scanner.
- It runs ~24 static checks (images, forms, headings, landmarks, keyboard, ARIA,
  color, links, tables, media). It is **not** a claim of full WCAG 2.2 A/AA
  coverage — contrast, dynamic content, and ARIA *semantics* need the manual
  checklist in `references/testing-checklist.md` and ideally a browser run with
  axe-core or a screen reader.
- Severity vocabulary is **critical / serious / moderate / minor**. Older docs
  used critical/major/minor; this merged skill standardizes on the vocabulary the
  tool actually emits.

### Severity Definitions

| Severity | Meaning | Target SLA |
|----------|---------|------------|
| **Critical** | Blocks access for entire user groups (missing alt, no keyboard access) | Before release |
| **Serious** | Significant barrier (missing form labels, no skip link, skipped headings) | Current sprint |
| **Moderate** | Usability friction (redundant ARIA, multiple h1s, positive tabindex) | Next 2 sprints |
| **Minor** | Polish-level issues | Backlog |

Exit codes: `0` = pass, `1` = critical/serious found, `2` = moderate/minor only.
These are CI-friendly as-is.

---

## Modes

### Mode 1 — Scan (source: a11y-audit, Phase 1)

```bash
# Scan a file, directory, or whole project
python3 scripts/a11y_scanner.py ./src

# JSON for tooling / CI
python3 scripts/a11y_scanner.py ./src --json

# Filter to a minimum severity (comma-separated)
python3 scripts/a11y_scanner.py ./src --severity critical,serious

# Force a specific output format
python3 scripts/a11y_scanner.py ./src --format json
```

Available flags (verified against the script): `PATH` (file or dir),
`--json`, `--format {text,json}`, `--severity critical,serious,...`.

JSON output shape (verified by running the scanner — the shipped
`expected_outputs/sample-scan-output.json` sample in the source skill is
aspirational and does **not** match real output; use this shape):

```json
{
  "summary": {
    "files_scanned": 1,
    "total_issues": 6,
    "by_severity": { "critical": 3, "serious": 2, "moderate": 1 }
  },
  "findings": [
    {
      "rule_id": "keyboard-click-no-key",
      "category": "keyboard",
      "severity": "critical",
      "message": "<div> has click handler but no keyboard handler",
      "file": "ProductCard.tsx", "line": 1,
      "snippet": "<div onClick={...}>",
      "wcag_criterion": "2.1.1 Keyboard",
      "fix": "Add onKeyDown handler or use <button> instead of <div>."
    }
  ]
}
```

Key facts for any tooling: counts live at `summary.by_severity.<level>` (not
top-level), there is **no** `verdict` field, each finding carries `rule_id`,
`snippet`, and `wcag_criterion` (a string like `"2.1.1 Keyboard"`, not a bare
number). Severity levels present are `critical` / `serious` / `moderate` /
`minor`; absent levels are simply omitted from `by_severity`.

> Older reference docs read a nonexistent `violations` key with bare-number
> `wcag` fields. Any CI pipeline copied from them silently reports zero issues.
> The corrected `references/ci-cd-integration.md` uses the real shape.

**Operational caveat — page-level checks on component files:** the scanner
applies page-level rules (missing skip link, missing `<nav>`, missing `<h1>`)
even to a single component file. Scanning one component in isolation will
therefore surface findings that do not apply to it. Scan at page/`app` level for
a fair result, or filter with `--severity` when checking a component.

### Mode 2 — Fix (source: a11y-audit, Phase 2)

For each finding, produce before/after code for the detected framework, using
the catalogs:

| Reference | Contents |
|-----------|----------|
| [framework-a11y-patterns.md](references/framework-a11y-patterns.md) | React/Next.js, Vue, Angular, Svelte, HTML fix patterns |
| [aria-patterns.md](references/aria-patterns.md) | Landmark roles, live regions, keyboard interaction, widget patterns |
| [color-contrast-guide.md](references/color-contrast-guide.md) | Common contrast fixes, Tailwind palette mapping, `.sr-only` class |
| [wcag-22-new-criteria.md](references/wcag-22-new-criteria.md) | Focus Appearance, Dragging Movements, Target Size, Redundant Entry, Accessible Authentication |
| [examples-by-framework.md](references/examples-by-framework.md) | Full worked audits for Vue, Angular, Next.js, Svelte |

**Worked example — React component:**

```tsx
// BEFORE: src/components/ProductCard.tsx
function ProductCard({ product }) {
  return (
    <div onClick={() => navigate(`/product/${product.id}`)}>
      <img src={product.image} />
      <div style={{ color: '#aaa', fontSize: '12px' }}>{product.name}</div>
      <span style={{ color: '#999' }}>${product.price}</span>
    </div>
  );
}
```

| # | WCAG | Severity | Issue |
|---|------|----------|-------|
| 1 | 1.1.1 | Critical | `<img>` missing `alt` attribute |
| 2 | 2.1.1 | Critical | `<div onClick>` not keyboard accessible |
| 3 | 1.4.3 | Serious | Color `#aaa` on white fails contrast (2.32:1, needs 4.5:1) |
| 4 | 1.4.3 | Serious | Color `#999` on white fails contrast (2.85:1, needs 4.5:1) |
| 5 | 4.1.2 | Serious | Interactive element missing role and accessible name |

```tsx
// AFTER: src/components/ProductCard.tsx
function ProductCard({ product }) {
  return (
    <a href={`/product/${product.id}`} className="product-card"
       aria-label={`View ${product.name} - $${product.price}`}>
      <img src={product.image} alt={product.imageAlt || product.name} />
      <div style={{ color: '#595959', fontSize: '12px' }}>{product.name}</div>
      <span style={{ color: '#767676' }}>${product.price}</span>
    </a>
  );
}
```

Note `#767676` on white is 4.54:1 — it passes AA for normal text but only just.
Prefer `#595959` (7.0:1) where AAA-level robustness is wanted.

### Mode 3 — Contrast Check (source: a11y-audit, color tool)

```bash
# Check one pair (positional arguments)
python3 scripts/contrast_checker.py "#777777" "#ffffff"

# Suggest accessible alternatives for a foreground color
python3 scripts/contrast_checker.py --suggest "#336699"

# Extract and check every color pair in a CSS file
python3 scripts/contrast_checker.py --batch src/styles/globals.css

# Machine-readable output
python3 scripts/contrast_checker.py "#777777" "#ffffff" --json
```

Available flags (verified): foreground and background as **positional** args
(`#RRGGBB`, `#RGB`, `rgb(r,g,b)`, or named colors), `--suggest COLOR`,
`--batch CSS_FILE`, `--json`, `--demo`.

Output reports AA/AAA for normal text (4.5:1 / 7.0:1), large text (3.0:1 /
4.5:1), and UI components (3.0:1), with a PASS/FAIL verdict per category — see
`references/sample-contrast-output.txt` for a real example.

### Mode 4 — Verify (source: a11y-audit, Phase 3)

Re-run the scan after fixing and confirm the counts dropped without new
findings. There is no stored-baseline flag — compare two JSON runs yourself:

```bash
python3 scripts/a11y_scanner.py ./src --json > before.json
# ... apply fixes ...
python3 scripts/a11y_scanner.py ./src --json > after.json
```

Then complete the manual checks that static scanning cannot cover:
`references/testing-checklist.md` (keyboard, screen reader, visual, forms). For
dynamic apps, run axe-core in a browser as the authoritative check.

### Mode 5 — Report & CI (source: a11y-audit)

The scanner's text output is already a per-file report; the JSON output feeds
stakeholder reports and CI. Use `references/audit-report-template.md` as the
shape for a human-facing report (executive summary, counts by severity, findings
table, remediation priority) — but note the template's example CLI invocation
has been corrected: there is no `--report` flag; write the text output to a file
with shell redirection.

For pipelines, see the corrected [ci-cd-integration.md](references/ci-cd-integration.md)
— GitHub Actions, GitLab CI, Azure DevOps, and a pre-commit hook, all reading the
real `findings`/`summary` JSON shape.

---

## Step-by-Step Procedure

1. **Scope.** Confirm the target path and which file types it contains. If the
   project is Angular, say plainly that `.ts` components won't be scanned and
   only `.html` templates are in scope.
2. **Scan.** Run `a11y_scanner.py <path> --json`. Read `summary` for counts and
   verdict; read `findings` for detail.
3. **Triage.** Critical first (blocks release), then serious (this sprint), then
   moderate/minor. Group findings by file so fixes are applied per-component
   rather than per-violation.
4. **Fix.** Generate before/after code per framework from the pattern catalogs.
   Prefer native elements (`<button>` over `<div role="button">`) — they include
   keyboard handling for free.
5. **Verify.** Re-scan; confirm counts dropped and no new findings appeared. Then
   walk the manual testing checklist for anything static analysis can't see
   (dynamic content, focus management in modals, live regions).
6. **Report.** Produce the stakeholder report: counts by severity, top findings,
   remediation priorities with SLAs, and a CI recommendation if the project has
   a pipeline.
7. **Prevent.** If the repo has CI, add the a11y gate from
   `ci-cd-integration.md`; recommend `eslint-plugin-jsx-a11y` for React projects
   as the editor-time complement.

## Output Format

1. **Summary table** — files scanned, issues by severity, verdict (PASS/FAIL)
2. **Findings** — one row per violation: file:line, WCAG criterion, severity,
   what's wrong, the exact fix
3. **Fixed code** — before/after blocks for each touched component
4. **Manual-check results** — the testing-checklist sections you completed
5. **Remediation plan** — ordered by severity with the SLA targets above
6. **CI recommendation** — if applicable

## Common Pitfalls

| Pitfall | Correct Approach |
|---------|------------------|
| `role="button"` on a `<div>` | Use native `<button>` — keyboard handling comes free |
| `tabindex="0"` on everything | Only interactive elements need focus; use native elements |
| `aria-label` on non-interactive elements | Use `aria-labelledby` pointing to visible text |
| `display: none` for screen reader hiding | Use the `.sr-only` class instead |
| Color alone to convey meaning | Add icons, text labels, or patterns alongside color |
| Placeholder as the only label | Always provide a visible `<label>` |
| `outline: none` without replacement | Provide a visible `focus-visible` indicator |
| Empty `alt=""` on informational images | Informational images need descriptive alt text |
| Skipping heading levels (h1 → h3) | Heading levels must be sequential |
| `onClick` without `onKeyDown` | Add keyboard support or prefer native elements |
| Ignoring `prefers-reduced-motion` | Wrap animations in `@media (prefers-reduced-motion: no-preference)` |
| Treating static scan results as complete WCAG certification | They aren't — add manual checks and a browser-based axe run |

## Scripts

| Script | Purpose |
|--------|---------|
| `scripts/a11y_scanner.py` | Static WCAG 2.2 scan of HTML/JSX/TSX/Vue/Svelte/CSS; ~24 checks; CI exit codes |
| `scripts/contrast_checker.py` | WCAG contrast ratios (AA/AAA, normal/large/UI), `--suggest` and `--batch` modes |

Both are stdlib-only — no pip install needed.

## Related Skills

| Skill | Relationship |
|-------|--------------|
| `senior-frontend` | Frontend patterns used in a11y fixes |
| `code-reviewer` | Include a11y checks in code review workflows |
| `senior-qa` | Integration of a11y testing into QA processes |
| `playwright-pro` | Automated browser testing with accessibility assertions |

## Confidence & Unverified Claims

**High confidence:** script interfaces and JSON shape (read directly from the
source); the severity vocabulary and exit codes; the check categories; the
before/after fix patterns; the contrast math (`#aaa`=2.32:1, `#999`=2.85:1,
`#767676`=4.54:1, `#595959`=7.0:1 on white — all recomputed). The WCAG 2.2
success-criterion numbers, levels, and the five new 2.2 criteria cited in
`wcag-22-new-criteria.md` are standard and correct; WCAG 2.2 is the current W3C
Recommendation.

**Corrections made in this merge (the source docs were wrong):**
- The source SKILL.md documented scanner flags that do not exist: `--format
  {table,csv}`, `--framework`, `--baseline`, `--report`, `--output`, `--quiet`,
  `--ci`. Actual: `--json`, `--format {text,json}`, `--severity`. Removed.
- The source documented contrast flags that do not exist: `--fg`, `--bg`,
  `--file`, `--tailwind`, `--level`. Actual: positional fg/bg, `--suggest`,
  `--batch`, `--json`, `--demo`. Removed.
- Source claimed "Framework Detection — auto-detects React, Next.js, Vue,
  Angular, Svelte." False: the scanner selects files by extension only, and
  Angular `.ts` is not scanned at all. Corrected.
- Source claimed full "Level A and AA success criteria" coverage. Softened to
  "~24 static checks" plus manual verification — static analysis cannot certify
  WCAG conformance.
- CI YAML read `data.get('violations', [])`; the real key is `findings`, with
  counts in `summary`. Fixed in `references/ci-cd-integration.md` — this was a
  silent-failure bug in any pipeline copied from the source.
- Severity vocabulary standardized to critical/serious/moderate/minor (what the
  tool emits), replacing the source's critical/major/minor.

**Low confidence / unverified:**
- The `.sr-only` snippet and Tailwind class mapping in
  `color-contrast-guide.md` are standard practice; the specific Tailwind
  contrast ratios (e.g., `text-gray-400` = 2.68:1) were not recomputed here.
  Verify against your own theme before relying on a specific figure.
- The audit-report-template example numbers ("Compliance Score: 72%",
  "Estimated Remediation: 8-12 hours") are illustrative placeholders, not
  computed values.
- Remediation SLAs (release / sprint / 2 sprints) are conventions, not legal
  requirements. If the engagement is an ADA or EN 301 549 compliance matter,
  defer to legal counsel — this skill is engineering guidance, not a compliance
  attestation.
