---
name: application-security
description: Application security and SecOps toolkit — static security scanning, dependency CVE assessment, and compliance verification (SOC 2, PCI-DSS, HIPAA, GDPR). Use when conducting a security review or audit of a codebase, responding to a CVE or security incident, triaging vulnerabilities by CVSS, hardening infrastructure or authentication, implementing secrets management, checking OWASP Top 10 exposure, preparing for a compliance audit, or enforcing security gates in CI/CD pipelines. Bundles three runnable scanners plus secure-coding, vulnerability-management, and compliance reference material.
version: 2.0.0
metadata:
  source_skill: senior-secops
  family: application-security
  domain: engineering
  scripts:
    - scripts/security_scanner.py
    - scripts/vulnerability_assessor.py
    - scripts/compliance_checker.py
  references:
    - references/security_standards.md
    - references/vulnerability_management_guide.md
    - references/compliance_requirements.md
---

# Application Security (SecOps)

Senior SecOps toolkit consolidated from the `senior-secops` skill: source-code
security scanning, dependency vulnerability assessment, and compliance control
verification, plus secure-coding standards, CVE triage, incident response, and
supply-chain practices.

All three scanners are plain Python 3 with no third-party dependencies — they
run anywhere a Python 3 interpreter exists.

---

## Table of Contents

- [When to use](#when-to-use)
- [Bundled tools](#bundled-tools)
- [Modes](#modes)
- [Conflict resolutions and decision rules](#conflict-resolutions-and-decision-rules)
- [Step-by-step procedure](#step-by-step-procedure)
- [Output format](#output-format)
- [Limitations you must disclose](#limitations-you-must-disclose)
- [Confidence and unverified claims](#confidence-and-unverified-claims)
- [Reference documentation](#reference-documentation)

---

## When to use

Reach for this skill when the task is any of:

- **Security audit of a codebase** — "review this repo for security issues",
  "how secure is this project", pre-merge security sign-off.
- **CVE or vulnerability response** — a new CVE lands, a dependency scan flags
  something, "are we affected by CVE-XXXX-XXXXX", "how fast must we patch".
- **Compliance verification or audit prep** — SOC 2 Type II, PCI-DSS v4.0,
  HIPAA Security Rule, GDPR control checks; "what are our gaps", evidence
  collection.
- **Incident response** — active security incident; contain, eradicate,
  recover, post-incident review.
- **Secure coding and hardening** — injection, XSS, auth, session management,
  secrets, security headers; "show me the secure pattern for X".
- **CI/CD security gates** — pipeline steps that block deployment on critical
  findings; secret scanning pre-commit hooks; SBOM and artifact signing.
- **OWASP Top 10 quick-check** — rapid 15-minute exposure assessment.

Do **not** use this skill for: full penetration testing or exploitation
testing (use a dedicated pen-testing skill), or container/host OS hardening
beyond the code-centric checks here.

---

## Bundled tools

### security_scanner.py — SAST-lite source scan

Regex-based scan for hardcoded secrets, SQL injection, XSS, command injection,
and path traversal across 20 file extensions (`.py .js .ts .jsx .tsx .java .go
.rb .php .cs .rs .swift .kt .yml .yaml .json .xml .env .conf .config`),
skipping `node_modules .git __pycache__ .venv venv vendor dist build .next
coverage`.

```bash
python3 scripts/security_scanner.py /path/to/project
python3 scripts/security_scanner.py /path/to/project --severity high
python3 scripts/security_scanner.py /path/to/project --json --output security.json
```

| Option | Description |
|--------|-------------|
| `target` | Directory or file to scan (required, positional) |
| `--severity, -s` | Minimum severity to report: critical, high, medium, low, info (default: low) |
| `--verbose, -v` | Show files as they are scanned |
| `--json` | Output results as JSON |
| `--output, -o` | Write results to file |

**Exit codes:** `0` = no critical/high findings · `1` = high severity findings ·
`2` = critical severity findings.

### vulnerability_assessor.py — dependency CVE check

Reads `package.json`, `package-lock.json`, `requirements.txt`,
`requirements-dev.txt`, `requirements-prod.txt`, `pyproject.toml`, and `go.mod`;
reports CVE IDs, CVSS scores, installed vs fixed versions, and an overall 0–100
risk score.

```bash
python3 scripts/vulnerability_assessor.py /path/to/project
python3 scripts/vulnerability_assessor.py /path/to/project --severity high
python3 scripts/vulnerability_assessor.py /path/to/project --json --output vulns.json
```

| Option | Description |
|--------|-------------|
| `target` | Directory containing dependency files (required, positional) |
| `--severity, -s` | Minimum severity: critical, high, medium, low (default: low) |
| `--verbose, -v` | Show files as they are scanned |
| `--json` | Output results as JSON |
| `--output, -o` | Write results to file |

**Exit codes:** `0` = no critical/high vulnerabilities · `1` = high severity ·
`2` = critical severity.

**This tool's CVE database is small and static** — see
[Limitations](#limitations-you-must-disclose). Never treat a clean report as
proof there are no vulnerable dependencies.

### compliance_checker.py — control verification

Heuristic control checks (source-pattern and config-file presence) against
SOC 2, PCI-DSS, HIPAA, and GDPR.

```bash
python3 scripts/compliance_checker.py /path/to/project
python3 scripts/compliance_checker.py /path/to/project --framework soc2
python3 scripts/compliance_checker.py /path/to/project --framework pci-dss --json --output compliance.json
```

| Option | Description |
|--------|-------------|
| `target` | Directory to check (required, positional) |
| `--framework, -f` | soc2, pci-dss, hipaa, gdpr, all (default: all) |
| `--verbose, -v` | Show checks as they run |
| `--json` | Output results as JSON |
| `--output, -o` | Write results to file |

**Exit codes:** `0` = compliant (score 90%+) · `1` = non-compliant (50–69%) ·
`2` = critical gaps (< 50%).

**Levels:** `COMPLIANT` ≥ 90 · `PARTIALLY_COMPLIANT` ≥ 70 ·
`NON_COMPLIANT` ≥ 50 · `CRITICAL_GAPS` < 50.

---

## Modes

The source skill solves the same job from several angles. Each is kept as a
named mode — pick by situation, not by preference.

### MODE 1 — Full Security Audit

Complete assessment of a codebase. Default when the request is "audit this
repo".

```bash
# Step 1: code vulnerabilities (medium and above)
python3 scripts/security_scanner.py . --severity medium
# STOP if exit code 2 — resolve critical findings before continuing

# Step 2: dependency vulnerabilities (high and above)
python3 scripts/vulnerability_assessor.py . --severity high
# STOP if exit code 2 — patch critical CVEs before continuing

# Step 3: compliance controls
python3 scripts/compliance_checker.py . --framework all
# STOP if exit code 2 — address critical gaps before proceeding

# Step 4: machine-readable evidence
python3 scripts/security_scanner.py . --json --output security.json
python3 scripts/vulnerability_assessor.py . --json --output vulns.json
python3 scripts/compliance_checker.py . --framework all --json --output compliance.json
```

Then run the [OWASP Top 10 quick-check](#owasp-top-10-quick-check) by hand and
write the summary report (see [Output format](#output-format)).

### MODE 2 — CVE Triage

When a specific CVE lands or a scan flags a dependency.

```
1. ASSESS (0-2 hours)
   - Identify affected systems with vulnerability_assessor.py
   - Check if the CVE is being actively exploited (KEV / news / vendor advisories)
   - Determine the environmental CVSS score for your context
   - STOP if CVSS 9.0+ on an internet-facing system — escalate immediately

2. PRIORITIZE
   - Critical (CVSS 9.0+, internet-facing): 24 hours
   - High (CVSS 7.0-8.9): 7 days
   - Medium (CVSS 4.0-6.9): 30 days
   - Low (CVSS < 4.0): 90 days

3. REMEDIATE
   - Update the affected dependency to the fixed version
   - Re-run security_scanner.py to verify no new issues introduced
   - STOP if the scanner still flags a critical/high issue — do not deploy
   - Test for regressions
   - Deploy with enhanced monitoring

4. VERIFY
   - Re-run vulnerability_assessor.py
   - Confirm the CVE is no longer reported
   - Document remediation actions
```

For emergency (P0) patching, the hour-by-hour 24-hour timeline, the standard
patch ticket template, and the risk-acceptance form are in
`references/vulnerability_management_guide.md` — use those instead of
improvising.

### MODE 3 — Incident Response

Active security incident. Phases and clocks:

| Phase | Window | Key actions |
|-------|--------|-------------|
| 1. DETECT & IDENTIFY | 0–15 min | Alert acknowledged; SEV-1..SEV-4 assigned; incident commander named; comms channel opened |
| 2. CONTAIN | 15–60 min | Affected systems identified; network isolation; credentials rotated if compromised; evidence preserved (logs, memory dumps) |
| 3. ERADICATE | 1–4 hours | Root cause identified; backdoors removed; vulnerabilities patched; systems hardened |
| 4. RECOVER | 4–24 hours | Restored from clean backup; services online; enhanced monitoring; user access restored |
| 5. POST-INCIDENT | 24–72 hours | Timeline documented; RCA complete; lessons learned; preventive measures; stakeholder report |

Incident severity levels and the full checklist are in
`references/vulnerability_management_guide.md`.

### MODE 4 — CI/CD Security Gate

Deployment-blocking checks in the pipeline.

```yaml
# .github/workflows/security.yml
name: "security-scan"

on:
  pull_request:
    branches: [main, develop]

jobs:
  security-scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: "set-up-python"
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: "security-scanner"
        run: python scripts/security_scanner.py . --severity high

      - name: "vulnerability-assessment"
        run: python scripts/vulnerability_assessor.py . --severity critical

      - name: "compliance-check"
        run: python scripts/compliance_checker.py . --framework soc2
```

Each step fails the pipeline on its exit code — no deployment proceeds past a
critical finding.

Pair with real ecosystem scanners, because the bundled assessor's CVE coverage
is narrow (see [Limitations](#limitations-you-must-disclose)):

```yaml
      - name: "npm audit"
        run: npm audit --audit-level=high
      - name: "pip-audit"
        run: pip-audit -r requirements.txt
      - name: "trivy filesystem scan"
        uses: aquasecurity/trivy-action@master
        with:
          scan-type: 'fs'
          scan-ref: '.'
          severity: 'CRITICAL,HIGH'
          exit-code: '1'
```

Secret scanning — `detect-secrets` as pre-commit hook, `gitleaks` in CI:

```yaml
# .pre-commit-config.yaml
- repo: https://github.com/Yelp/detect-secrets
  rev: v1.4.0
  hooks:
    - id: detect-secrets
      args: ['--baseline', '.secrets.baseline']

# gitleaks in GitHub Actions
- name: gitleaks
  uses: gitleaks/gitleaks-action@v2
  env:
    GITLEAKS_LICENSE: ${{ secrets.GITLEAKS_LICENSE }}
```

### MODE 5 — Compliance Verification

Control-level gap analysis for one framework or all four. Use during audit
prep and for continuous control monitoring.

```bash
python3 scripts/compliance_checker.py . --framework soc2 --json --output soc2.json
```

Control coverage per framework:

- **SOC 2 Type II** — CC2 security documentation, CC3 automated scanning,
  CC6 access control + strong authentication, CC7 audit logging, CC8 change
  management.
- **PCI-DSS v4.0** — Req 3 encryption at rest, Req 4 TLS in transit, Req 6
  secure development, Req 8 session management, Req 10 security event logging,
  Req 11 vulnerability assessment.
- **HIPAA Security Rule** — 164.312(a)(1) access control, (b) audit controls,
  (c)(1) integrity, (d) person authentication, (e)(1) transmission security.
- **GDPR** — Art 25 privacy by design, Art 32 security of processing, Art 33/34
  breach notification, Art 17 right to erasure, Art 20 data portability.

The checker is a heuristic **gap finder**, not an auditor. A `passed` control
means the expected artifact or code pattern was found — it does not certify
the control operates effectively. For audit evidence collection (access
reviews, pentest reports, training records, uptime, DR tests) use the
evidence-collection and repository-structure templates in
`references/compliance_requirements.md`.

### MODE 6 — Secure Code Review

Pattern-level review and remediation guidance for specific vulnerability
classes. Use when writing or reviewing code, not when running scanners.
Full guidance with working code: `references/security_standards.md`.

Quick rules:

- **Injection** — parameterized queries / prepared statements / ORM binding;
  never interpolate user input into SQL, shell, or templates.
- **Command injection** — `subprocess.run([...], shell=False)` with validated
  input; never `os.system(f"... {user_input}")`.
- **XSS** — framework auto-escaping or `textContent`; sanitize with DOMPurify
  only where raw HTML is genuinely required.
- **Password storage** — bcrypt / argon2 / scrypt; never MD5 or SHA1.
- **Password policy** — 12+ characters minimum (this skill's standard).
- **Sessions** — secure random IDs; `HttpOnly`, `Secure`, `SameSite` flags;
  15-minute idle timeout.
- **Errors** — log full context internally, generic messages to users, no
  stack traces in production.
- **Secrets** — environment variables or a secrets manager (Vault, AWS
  Secrets Manager), never in version control; redact secrets from logs.
- **Security headers** — set `X-Content-Type-Options: nosniff`,
  `X-Frame-Options: DENY`, `Referrer-Policy`, a restrictive CSP, HSTS (HTTPS
  only), and `Permissions-Policy`.

### MODE 7 — Supply Chain

SBOM, artifact signing, and build provenance.

```bash
# SBOM from a container image or source tree
syft packages ghcr.io/org/app:latest -o cyclonedx-json > sbom.json

# Keyless container signing via Sigstore
cosign sign ghcr.io/org/app:latest
cosign verify ghcr.io/org/app:latest \
  --certificate-identity=ci@org.com \
  --certificate-oidc-issuer=https://token.actions.githubusercontent.com
```

| SLSA Level | Requirement | What it proves |
|------------|-------------|----------------|
| 1 | Build process documented | Provenance exists |
| 2 | Hosted build service, signed provenance | Tamper-resistant provenance |
| 3 | Hardened build platform, non-falsifiable provenance | Tamper-proof build |
| 4 | Two-party review, hermetic builds | Maximum supply-chain assurance |

---

## Conflict resolutions and decision rules

Issues found while consolidating, with the resolution and its confidence.

### C1. Reference doc documented a `--check` flag that does not exist — HIGH

`references/compliance_requirements.md` (Compliance Automation section) showed
invocations like `compliance_checker.py --check encryption`,
`--check pci-pan-exposure`, `--check tls-config`. The script has no `--check`
option at all, and those invocations also omit the required positional
`target`, so every one of them fails with an argparse error.

**Resolution (high confidence — verified against the script source):** the
broken examples are removed from the bundled copy of the reference and replaced
with the real CLI (`--framework soc2|pci-dss|hipaa|gdpr|all` on a target path).
Rule: any control selection is done with `--framework`; there is no per-control
selection.

### C2. Dependency assessor presented as a general CVE scanner — HIGH

The SKILL described `vulnerability_assessor.py` as scanning "dependencies for
known CVEs across npm, Python, and Go ecosystems" without stating that its
CVE knowledge is a hardcoded table of roughly 14 well-known packages with
fix-line entries from 2020–2023. The script itself comments "simplified - real
implementation would query NVD/OSV".

**Resolution (high confidence):** the tool is kept — it is genuinely useful as
a fast, offline, zero-dependency check for a known set of notorious packages —
but it is now labeled a *known-bad-versions quick check*, never a complete
dependency scan. Decision rule:

- **Use `vulnerability_assessor.py` when** you need a fast offline triage, a
  sanity check on a small project, or a demo/teaching scan.
- **Use real scanners when** results will drive a patching decision or a CI
  gate: `npm audit`, `pip-audit`, `govulncheck ./...`, `trivy`, `grype`,
  `osv-scanner`, or Snyk. These query live/advisory databases.

Every report produced from this tool must carry the coverage caveat.

### C3. "Scanner must return exit code 0" overstated verification — MEDIUM

The incident-response and CVE-remediation workflows say to re-run
`security_scanner.py` and require exit code 0. Exit 0 only means *no critical
or high findings* — medium and low findings still yield 0, and the assessor's
narrow database can miss the CVE entirely.

**Resolution (medium confidence):** reworded throughout to "no critical/high
findings at the configured threshold" and paired with re-running the
*dependency* assessor for CVE work. Rule: a clean exit code is necessary but
not sufficient; for CVE closure, confirm the specific CVE is absent from the
report, not just the exit code.

### C4. Two SLA tables looked contradictory — LOW (not a real conflict)

SKILL's triage SLAs (Critical 24h / High 7d / Medium 30d / Low 90d) and the
guide's quick-reference SLAs (Critical: 4h to triage, 24h to remediation;
High: 24h / 7d; Medium: 3d / 30d; Low: 7d / 90d) measure different things —
the first is remediation deadlines, the second splits detection-to-triage from
triage-to-remediation.

**Resolution (low confidence — they were never in conflict):** keep both, with
the distinction stated. The remediation-deadline table is used in
[prioritization](#mode-2--cve-triage); the two-stage table is used when
measuring team responsiveness.

### C5. `X-XSS-Protection: 1; mode=block` is outdated advice — MEDIUM

Both the SKILL and `security_standards.md` recommend setting the legacy
`X-XSS-Protection` auditor header. The XSS auditor in browsers was itself
found to introduce cross-site information leaks and has been removed from
modern browsers; current guidance is to omit it or set `X-XSS-Protection: 0`.

**Resolution (medium confidence):** the bundled `security_standards.md`
example still shows the header for completeness, but the merged skill's
[Mode 6](#mode-6--secure-code-review) header list omits it in favor of a
strict Content-Security-Policy, which is the effective modern control. Do not
add `X-XSS-Protection` to new services; remove it where found during reviews.

### C6. PCI-DSS sub-requirement numbering — LOW

The bundled compliance reference annotates PAN encryption as "Requirement 3.5:
Protect keys used to protect stored account data" and masking as
"Requirement 3.4: Render PAN unreadable". In PCI-DSS v4.0 the sub-requirement
numbering is shifted relative to v3.2.1, so these specific sub-requirement
numbers may not match the current standard's wording.

**Resolution (low confidence — could not verify against the standard's text
this session):** the checker's top-level requirement mapping (Req 3, 4, 6, 8,
10, 11) is stable and is what the tool reports. Treat the sub-requirement
annotations (3.4/3.5/3.6, 8.6, 10.2, 11.3) as approximate and confirm them
against the current PCI-DSS standard before citing them in an audit report.
Requirement-level claims are safe; sub-requirement-level claims are not.

---

## Step-by-step procedure

The default procedure for a security review request. Adjust per mode.

1. **Scope the request.** What is being reviewed (repo path), for what
   purpose (audit / CVE / compliance / incident), and what is the output
   expected (report / patch / gate config)?
2. **Confirm the target exists and identify its stack.** Look for
   `package.json`, `requirements.txt` / `pyproject.toml`, `go.mod`,
   CI configs, and `SECURITY.md`. This decides which tools and frameworks
   apply.
3. **Run the scanners** in order: `security_scanner.py` →
   `vulnerability_assessor.py` → `compliance_checker.py`. Write JSON evidence
   for each (see [Output format](#output-format)).
4. **Honor the STOP conditions.** Exit code 2 from any tool means stop and
   resolve before proceeding. Do not soften this — it is the gate.
5. **Triage findings.** Deduplicate, filter false positives (the scanner
   already skips comments, test/spec files, and example/placeholder values),
   and rank by severity and exposure. Apply the environmental adjustments in
   `references/vulnerability_management_guide.md` (internet-facing, WAF,
   segmentation) rather than raw CVSS alone.
6. **Manual review for what regex cannot see.** Run the
   [OWASP Top 10 quick-check](#owasp-top-10-quick-check). Access control
   (A01) and insecure design (A04) in particular need human judgement.
7. **Write the report.** Findings ordered by severity, each with file:line,
   evidence, severity, and remediation; plus the coverage caveats from
   [Limitations](#limitations-you-must-disclose).
8. **Hand off deep dives.** Exploitation testing goes to a dedicated
   pen-testing skill; license and dependency audit depth goes to a dedicated
   dependency-audit skill.

### OWASP Top 10 quick-check

Rapid 15-minute pass over each category; note pass/fail with evidence.

| # | Category | One-line check |
|---|----------|----------------|
| A01 | Broken Access Control | Verify role checks on every endpoint; test horizontal privilege escalation |
| A02 | Cryptographic Failures | Confirm TLS 1.2+ everywhere; no secrets in logs or source |
| A03 | Injection | Run parameterized query audit; check ORM raw-query usage |
| A04 | Insecure Design | Review threat model exists for critical flows |
| A05 | Security Misconfiguration | Check default credentials removed; error pages generic |
| A06 | Vulnerable Components | Run `vulnerability_assessor.py`; zero critical/high CVEs |
| A07 | Auth Failures | Verify MFA on admin; brute-force protection active |
| A08 | Software & Data Integrity | Confirm CI/CD pipeline signs artifacts; no unsigned deps |
| A09 | Logging & Monitoring | Validate audit logs capture auth events; alerts configured |
| A10 | SSRF | Test internal URL filters; block metadata endpoints (169.254.169.254) |

---

## Output format

Reports should be markdown with this structure:

```markdown
# Security Review: <project>

**Date:** <date>  **Reviewer:** <name>  **Scope:** <paths / commit>

## Executive Summary
<2-4 sentences. Overall risk level and the single most important action.>

## Method
- security_scanner.py  — <files> files scanned, <n> findings
- vulnerability_assessor.py — <n> packages scanned, risk score <x>/100 (<level>)
- compliance_checker.py — <framework>, score <x>% (<level>)
- Manual OWASP Top 10 quick-check

## Findings

### [CRITICAL] <title>
- **Location:** `path/to/file.py:42`
- **Evidence:** <code snippet or scanner rule id>
- **Impact:** <what an attacker gains>
- **Remediation:** <concrete fix>
- **Effort:** <hours / story points>

### [HIGH] ...

## Compliance Status
<score and level per framework; list failed controls with recommendations>

## Coverage Caveats
<See Limitations — verbatim list of what the tools cannot see>

## Next Steps
1. <highest priority action>
2. ...
```

Machine-readable evidence: `security.json`, `vulns.json`, `compliance.json`
(the `--json --output` files from each tool). Keep them alongside the report so
findings are reproducible.

---

## Limitations you must disclose

State these in any report generated with the bundled tools. They are the
difference between an honest audit and a false sense of security.

1. **The CVE database is static and narrow.** `vulnerability_assessor.py`
   knows roughly 14 packages with entries from 2020–2023. A clean report means
   "none of *those* packages at *those* versions", not "no vulnerable
   dependencies". Use `npm audit` / `pip-audit` / `govulncheck` / `trivy` /
   `grype` / `osv-scanner` for real coverage.
2. **The scanners are regex-based, not data-flow taint analysis.** They find
   suspicious patterns in single lines. They miss multi-line data flows,
   indirect taint propagation, vulnerabilities in unfamiliar frameworks, and
   logic-level flaws (broken access control, IDOR, insecure design). A clean
   scan is not proof of secure code.
3. **Compliance checks are heuristics.** A control "passes" when an expected
   file or code pattern is present. That says nothing about whether the
   control is correctly configured, enforced, or operating effectively. Not
   an audit opinion and not a certification.
4. **Exit codes reflect the filtered set.** With `--severity critical`, high
   findings are excluded from both the report and the exit code. Always state
   the severity threshold used alongside any exit-code claim.
5. **Version comparison is simplified.** The assessor compares numeric version
   tuples and can mis-handle pre-release suffixes, epoch versions, and
   non-PEP-440 specifiers.
6. **False positives and false negatives both occur.** The scanner suppresses
   comments, test/spec files, and lines containing example/sample/placeholder
   markers — which also suppresses real findings in test fixtures. Review
   flagged items before acting; do not assume an unflagged area is clean.
7. **No runtime or network testing.** These tools never execute the target
   code and never touch the network. DAST, penetration testing, and
   configuration-of-running-systems verification are out of scope.

---

## Confidence and unverified claims

| Claim | Confidence | Basis |
|-------|------------|-------|
| The three scripts' CLI options, exit codes, and behavior as documented above | **High** | Read directly from script source; CLI tables match argparse definitions exactly |
| `compliance_checker.py` has no `--check` flag (C1) | **High** | Verified against source; argparse defines only `target`, `--framework`, `--verbose`, `--json`, `--output` |
| `vulnerability_assessor.py` uses a small static CVE table (C2) | **High** | `KNOWN_CVES` in source; the code itself comments that a real implementation would query NVD/OSV |
| Exit 0 does not mean "no vulnerabilities" (C3) | **High** | Exit-code logic checks only `critical`/`high` counts in the severity-filtered result |
| `X-XSS-Protection` is deprecated and should not be added (C5) | **Medium** | Consistent with modern browser/hardening guidance; the bundled reference still shows the old header, so the conflict is resolved in the merged SKILL, not by editing the reference's example beyond noting it |
| PCI-DSS sub-requirement numbering 3.4/3.5/3.6 as annotated (C6) | **Low** | Not verified against the standard's text this session — a web lookup returned no results. Requirement-level (Req 3, 4, 6, 8, 10, 11) mapping is treated as safe; sub-requirement annotations are treated as approximate |
| CVSS severity bands and remediation SLAs (24h / 7d / 30d / 90d) | **Medium** | Internally consistent across SKILL and both relevant references; they are the skill's operating policy rather than a claim about any external standard's mandates |
| GDPR Art 33 72-hour breach notification; DSR 30-day response | **Medium** | Widely established; consistent with the bundled compliance reference |
| SLSA level definitions, syft/cosign/gitleaks/detect-secrets usage | **Medium** | Standard public tooling usage as documented in the source skill; not re-verified this session |
| Specific CVE entries inside `KNOWN_CVES` (IDs, CVSS scores, fixed versions) | **Low** | Not re-verified against NVD/OSV this session. Before acting on any one entry, confirm it against NVD or the GitHub Advisory Database — do not patch or decline to patch based on these stored values alone |

Anything not listed above is internally consistent within the consolidated
material and is not contradicted by a sibling skill.

---

## Reference documentation

Bundled and self-contained; no reliance on the original skill's files.

| Document | Contents |
|----------|----------|
| `references/security_standards.md` | OWASP Top 10 (A01–A05) with prevention code, secure coding (input validation, output encoding, error handling), authentication standards (password policy, JWT, TOTP/MFA), API security (rate limiting, API key management), secrets management (env vars, log redaction, HashiCorp Vault), security headers, tool recommendations |
| `references/vulnerability_management_guide.md` | Vulnerability lifecycle and states, CVE triage, CVSS v3.1 vector anatomy, environmental score adjustments, emergency/standard/risk-acceptance remediation workflows, dependency scanning pipelines, incident severity levels and response checklist, response SLAs, vulnerability databases, remediation priority formula |
| `references/compliance_requirements.md` | SOC 2 trust service criteria and CC1–CC9 control checklists, evidence collection, PCI-DSS v4.0 requirements with PAN handling/masking/Luhn/network segmentation, HIPAA safeguards with PHI access logging and minimum-necessary enforcement, GDPR principles with data-subject-request and consent management, compliance automation, audit preparation and evidence repository structure |

The three scripts are at `scripts/security_scanner.py`,
`scripts/vulnerability_assessor.py`, and `scripts/compliance_checker.py`.
