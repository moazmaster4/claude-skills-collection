---
name: penetration-testing
description: "Use when the user asks to perform a penetration test, pen test, security assessment, vulnerability scan, OWASP Top 10 audit, offensive security check, or to find vulnerabilities before attackers do. Covers SQLi/XSS/SSRF/injection testing, API authorization testing (IDOR/BOLA/BFLA), JWT manipulation, dependency and secret scanning, TLS/security-header review, and pen test report generation."
version: "1.0.0"
metadata:
  consolidated_from:
    - security-pen-testing
  member_count: 1
  domain: engineering
  source_note: "Single-member family. The member's three scripts and three reference docs were copied into this skill and are referenced by relative path. Two scripts carry verified bug-fixes over the original (see 'Fixes applied to bundled scripts'); all other content is the member's, reorganized."
---

# Penetration Testing

Hands-on offensive security testing: systematically probing a system to find exploitable
vulnerabilities before attackers do. Covers web applications, APIs, infrastructure, and the
software supply chain.

This is **not** compliance checking, security policy writing, or incident response — those are
different jobs (see "Scope boundaries" below).

> **Authorization is a prerequisite, not a step.** Every technique here assumes written
> authorization from the system owner (signed scope-of-work, rules of engagement, or a bug
> bounty program's terms). Unauthorized testing is illegal under the CFAA (US), the Computer
> Misuse Act (UK), and equivalents worldwide. If you cannot point to the authorization, stop
> and get it. See `references/responsible_disclosure.md` for the legal detail.

---

## When to use

Use this skill when the request is about **finding vulnerabilities through active testing**:

- "Run a penetration test on / a security assessment of ..." any app, API, or service
- "Check this for vulnerabilities" / "how secure is this?" / "audit the security of ..."
- Named OWASP work: "check for injection", "test for IDOR", "SSRF", "XSS", "broken access control"
- "Scan dependencies for CVEs" / "are any of our packages vulnerable?" / supply chain review
- "Check for leaked secrets / hardcoded credentials in the repo"
- "Review our TLS / security headers / hardened config"
- "Generate a pen test report" from findings already in hand

**Do not use** for: writing security policy or a risk register, configuring SIEM/incident
response, designing CI/CD pipelines (even security gates — that's a pipeline skill), or
compliance audits against ISO/SOC2/GDPR. This skill finds exploitable weaknesses; it does not
produce attestation paperwork.

### Choosing a mode

Pick the mode by what the user actually wants. When unclear, ask one question — the answer
determines both the mode and the authorization level required:

| If the user wants... | Use mode | Authorization needed |
|---|---|---|
| A structured sweep of a web app or API | **A. Checklist-Driven Audit** | Written, active |
| To find flaws by reading the code itself | **B. Source Pattern Scan** | None (own codebase) |
| To test whether one user can reach another's data | **C. API Authorization Testing** | Written, active |
| To know if shipped packages are vulnerable | **D. Dependency & Supply Chain Audit** | None (own manifests) |
| To verify TLS, headers, exposed services | **E. Infrastructure Config Review** | Passive: owner's OK; active: written |
| A deliverable report from findings | **F. Report Generation** | n/a |

---

## Modes / Frameworks

All modes originate from the single member `security-pen-testing`, which bundled them as
sections and workflows. They are genuinely different methods for the same job, so each is kept
as a named mode rather than blended into one procedure.

### Mode A — Checklist-Driven Audit

Systematic OWASP Top 10 (2021) sweep. Best when you need coverage and a defensible "we checked
everything" result. Generates a checklist, then you work through it.

```bash
# Full checklist for a web target
python3 scripts/vulnerability_scanner.py --target web --scope full

# API target, critical/high only, machine-readable
python3 scripts/vulnerability_scanner.py --target api --scope quick --json
```

`--target` accepts `web`, `api`, `mobile`. `--scope quick` drops low/info checks.

**Limitation — know this before trusting the output:** `mobile` coverage is effectively one
check (A06-01, dependency audit). Do not present a `--target mobile` run as a mobile
application assessment. For mobile, treat this mode as a starting point only.

Detailed per-category test procedures, vulnerable/safe code patterns, remediation, and CVSS
guidance: `references/owasp_top_10_checklist.md`.

### Mode B — Source Pattern Scan

Static, regex-based scan of source code for high-signal vulnerability patterns. Requires no
live target and no authorization beyond access to the code. Fast, high-recall, moderate
precision — treat hits as candidates to confirm by reading the code, not as findings.

```bash
python3 scripts/vulnerability_scanner.py --target web --source ./src --scope full
```

The scanner exits **1** when critical/high patterns are found and **0** otherwise — so it
drops straight into a CI gate as-is.

For deeper, taint-aware static analysis use real SAST tooling (CodeQL, Semgrep) rather than
this mode; this mode is the zero-setup first pass. Custom-rule examples for CodeQL, Semgrep,
and eslint-plugin-security live in `references/attack_patterns.md`.

### Mode C — API Authorization Testing

The highest-value manual technique, and the one automated scanners are worst at. Uses two
test accounts (attacker A and victim B) and cross-requests resources.

1. **Map identifiers** — every endpoint parameter that names a resource (`/users/{id}`,
   `/orders/{orderId}`, `/documents/{docId}/download`).
2. **Create two accounts**, capture both tokens.
3. **Cross-account access** — with A's token, request B's resources across read (GET), write
   (PUT/PATCH), and delete (DELETE). Every one should return 403.
4. **Manipulate IDs** — increment sequential IDs; decode/re-encode base64 IDs; check whether
   UUIDs leak in other responses; test predictable hash-based IDs (`md5(email)`).
5. **BFLA** — as a regular user, hit admin endpoints (`/api/admin/*`), expecting 403. Also try
   `X-HTTP-Method-Override: DELETE` and `_method=DELETE` overrides.
6. **Mass assignment** — add `role`, `is_admin`, `is_verified`, `permissions` to an update
   body, then GET the resource back to see whether they persisted.
7. **JWT** — decode without verifying, then try `alg: none`, RS256→HS256 key confusion,
   claim escalation (`role`, `exp`, `iss`), weak-secret dictionary, and `jku` JWKS injection.
8. **GraphQL** (if present) — introspection (should be off in prod), query depth, query
   complexity via aliases, batch queries to dodge rate limits, field-suggestion leakage,
   restricted fields via inline fragments.
9. **Rate limiting** — rapid-fire an auth endpoint, expect 429; then try the bypasses
   (`X-Forwarded-For`/`X-Real-IP` rotation, case/path/method variation, unicode encoding).

Full payload sets for every step: `references/attack_patterns.md`.

### Mode D — Dependency & Supply Chain Audit

```bash
python3 scripts/dependency_auditor.py --file package.json --severity high
python3 scripts/dependency_auditor.py --file requirements.txt --json
python3 scripts/dependency_auditor.py --file go.mod
python3 scripts/dependency_auditor.py --file Gemfile
```

Supports npm, PyPI, Go, RubyGems. Also flags typosquat/malicious package names, unpinned
versions, and dev-heavy manifests. Exits 1 when critical/high CVEs are found.

**Honest scope of this script — read before reporting:** its `KNOWN_VULNS` table is a curated
set of ~15 high-profile CVEs, not a vulnerability database. It is a fast offline first-pass
for the most commonly shipped bad packages. It is **not** a substitute for `npm audit`,
`pip audit`, `govulncheck ./...`, `bundle audit`, or an OSV/github-security-advisory lookup.
When a dependency question matters, run the ecosystem tool as the authority and use this
script for triage and for the risky-pattern checks the ecosystem tools don't do.

Secret scanning is a separate concern: `trufflehog git file://. --only-verified --json` for
history, `trufflehog filesystem .` for the working tree, or `gitleaks` with a custom
`.gitleaks.toml`. Wire both into pre-commit hooks and CI.

### Mode E — Infrastructure Config Review

- **Cloud storage** — `aws s3 ls s3://bucket --no-sign-request` plus bucket policy and ACL
  review.
- **HTTP security headers** — HSTS, CSP (reject `unsafe-inline`/`unsafe-eval`),
  X-Content-Type-Options, X-Frame-Options, Referrer-Policy.
- **TLS** — prefer `testssl.sh` or `openssl s_client`; `nmap --script ssl-cert -p 443` for
  certificates. Reject TLS 1.0/1.1, RC4, 3DES, export-grade ciphers.
- **Exposed services** — `nmap -sV`; flag FTP/21, Telnet/23, Redis/6379, MongoDB/27017 open
  to the world.

### Mode F — Report Generation

```bash
# Get the template shape first
python3 scripts/pentest_report_generator.py --sample > findings.json

# Then generate
python3 scripts/pentest_report_generator.py --findings findings.json --format md --output pentest-report.md
python3 scripts/pentest_report_generator.py --findings findings.json --format json --output pentest-report.json
```

The generator accepts a bare JSON array of findings, or an object with a `metadata` block
(`title`, `target`, `tester`, `date_range`, `scope`, `exclusions`, `test_type`). It produces:
header, executive summary, scope, findings table, detailed findings, remediation priority
matrix, methodology, appendix.

---

## Conflict resolutions (explicit decision rules)

The member contains several statements that are only conditionally true. These are the rules
that resolve them; apply them rather than the blanket statement.

### Rule 1 — Disclosure timeline applies to third-party systems, not internal ones

The member states responsible disclosure is "mandatory for any vulnerability found" and
prescribes a 90-day public-disclosure deadline. Taken literally for an internal assessment,
that means publishing your own employer's unpatched vulnerabilities — which would be a leak,
not responsible disclosure. Both readings are conditionally correct.

- **Use the disclosure timeline when** the finding is in a third-party product, an external
  scope, a bug bounty program, or independent research. Standard 90-day; accelerated 30-day
  for CVSS ≥ 9.0 or active exploitation; extended 120-day only when the vendor is
  communicating and demonstrably working the fix. Silence does not earn an extension.
- **Use remediation tracking only when** you are the system owner or an internal team. File
  internally, assign an owner and a fix date, and never publish details of an unpatched
  internal system.

### Rule 2 — Production testing: split passive from active

The member both runs infrastructure checks (which usually point at production) and lists
"testing in production without authorization" as an anti-pattern. Reconcile by destructiveness:

- **Passive / non-destructive** — reading response headers, TLS probing, `OPTIONS`, fetching
  documented endpoints. Acceptable against production with the owner's OK, for a config
  review.
- **Active / intrusive** — injection payloads, brute force and rate-limit testing, port
  scanning (`nmap -sV` is noisy and can upset fragile services), GraphQL depth/complexity
  attacks. Staging only, unless the written rules of engagement explicitly cover that test
  against production.
- **DoS-adjacent tests need a named window** — rate-limit, lockout, and GraphQL
  resource-exhaustion testing can degrade a live service. Get explicit approval for the
  technique, the time window, and the rollback before running them.

### Rule 3 — Automated findings are candidates; manual validation makes them findings

The member's workflows are tool-heavy while its anti-patterns warn against relying solely on
tools. Both are true at different stages:

- **Automation gives breadth** — it enumerates the attack surface and produces candidates.
- **Manual testing gives depth** — business logic flaws, chained exploits, and novel vectors
  are invisible to scanners.
- **Hard rule: no automated critical/high goes into the report unvalidated.** Reproduce it by
  hand, capture the request/response pair as evidence, and record the CVSS vector you
  computed. This is what keeps the report defensible and keeps false positives out of it.

### Rule 4 — Merge gate blocks on critical/high; lows are tracked, never dismissed

The member says to block merges on critical/high while also warning that ignoring low
findings is an anti-pattern. These are compatible:

- **Block** on critical/high.
- **Warn** on medium.
- **Log** low/info — and explicitly review them for chaining. A chain of lows is a critical
  exploit path; the individual lows stay low-severity but the chain gets its own finding.

### Rule 5 — Use the official CVSS calculator for the number in the report

`references/owasp_top_10_checklist.md` carries per-finding CVSS guidance (e.g. horizontal
escalation read = 6.5, write = 8.1, vertical escalation = 8.8). Recomputing several of these
by the CVSS 3.1 formula gives 6.4, 8.0, and 8.7 — each about 0.1 high, consistently. The
guidance is useful for ranking and for triage conversation; it is **not** precise enough to
quote in a report. Use it to prioritize, then compute the real score and vector with the
official FIRST CVSS calculator and record that.

---

## Step-by-step procedure

The end-to-end flow, from authorization to report. Modes A–E are the discovery stages; Mode F
is the output.

**0. Establish authorization and scope.** Confirm written authorization exists. Record in
scope, out of scope, test type (black/gray/white box), dates, and any technique exclusions.
If it does not exist, stop here.

**1. Reconnaissance.** Map the attack surface: endpoints, auth flows, third-party
integrations, technologies. Run Mode A at full scope and Mode D across every manifest. Run a
secret scan over full git history. Run Mode B over the source tree.

**2. Triage.** Deduplicate findings across tools. Group dependency CVEs by CVE ID across
direct and transitive deps. Rank: critical + exploitable + reachable = fix now.

**3. Manual testing.** Mode C in depth — authentication and authorization first (IDOR/BOLA,
BFLA, mass assignment, JWT), then injection points (SQLi, XSS, SSRF, command, template),
then business logic, then API specifics (GraphQL, rate limiting). This is where the real
findings come from.

**4. Infrastructure.** Mode E — cloud storage permissions, TLS, security headers, exposed
services.

**5. Validate and score.** Apply Rule 3: reproduce every critical/high by hand, capture
evidence, compute the real CVSS score and vector (Rule 5).

**6. Report.** Assemble `findings.json` (use `--sample` for the schema), generate the report
with Mode F.

**7. Disclosure or internal handoff.** Apply Rule 1: third-party finding → disclosure
timeline with the templates in `references/responsible_disclosure.md`; internal finding →
remediation tracking with an owner and a date.

**8. Make it continuous.** A point-in-time test decays. Wire the recurring checks into CI —
secret scanning, dependency audit, SAST (Semgrep `p/security-audit`, `p/owasp-top-ten`),
security headers on staging — and schedule periodic full assessments.

### Fast path: 15-minute pre-merge check

When the ask is a quick health check rather than a full assessment:

```bash
python3 scripts/vulnerability_scanner.py --target web --scope quick          # checklist
python3 scripts/dependency_auditor.py --file package.json --severity high    # deps
trufflehog git file://. --only-verified --json                               # secrets
curl -sI https://target.com | grep -iE "(strict-transport|content-security|x-frame|x-content-type)"  # headers
```

Decision: any critical or high blocks the merge (Rule 4).

---

## Output format

The deliverable is the pen test report. Structure, produced by Mode F:

1. **Executive summary** — business impact, overall risk level, top 3 findings.
2. **Scope** — in scope, exclusions, test type, dates.
3. **Findings table** — sorted by severity, with CVSS scores.
4. **Detailed findings** — each with description, evidence, impact, remediation, references.
5. **Remediation priority matrix** — severity × effort → P1–P4.
6. **Methodology** — tools and approach used.
7. **Appendix** — raw tool output, full payload lists.

Findings JSON schema (the contract between discovery and reporting):

```json
[
  {
    "title": "SQL Injection in Login Endpoint",
    "severity": "critical",
    "cvss_score": 9.8,
    "cvss_vector": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H",
    "category": "A03:2021 - Injection",
    "description": "The /api/login endpoint is vulnerable to SQL injection via the email parameter.",
    "evidence": "Request: POST /api/login {\"email\": \"' OR 1=1--\", \"password\": \"x\"}\nResponse: 200 OK with admin session token",
    "impact": "Full database access, authentication bypass, potential remote code execution",
    "remediation": "Use parameterized queries. Replace string concatenation with prepared statements.",
    "references": ["https://cwe.mitre.org/data/definitions/89.html"],
    "effort": "low"
  }
]
```

`severity` ∈ critical/high/medium/low/info. `effort` ∈ low/medium/high and feeds the P1–P4
priority heuristic in the generator — that heuristic is this skill's own convention, not an
industry standard; present it as a suggested ordering, not a mandated one.

**Every finding must carry remediation guidance.** A finding without a fix is not finished.

### Evidence handling

Pen test evidence — request/response pairs, payloads, captured tokens, screenshots — is
sensitive material. Encrypt it, restrict access, and do not leave it in a world-readable
directory or an unsecured chat log. Do not exfiltrate real user data to prove a finding: a
response showing "1000 records returned" is sufficient proof, and downloading the records is
not.

---

## Anti-patterns

1. **Testing without written authorization** — the legal and ethical floor. Use staging or
   test environments whenever possible.
2. **Reporting unvalidated automated hits** — see Rule 3. An unverified scanner output is a
   lead, not a finding.
3. **Ignoring low-severity findings** — they compound. Review for chaining.
4. **Skipping responsible disclosure / internal handoff** — every vulnerability needs an
   owner and a path to a fix.
5. **Relying solely on automated tools** — business logic flaws, chained exploits, and novel
   vectors need a human.
6. **Testing without a defined scope** — scope creep creates legal liability. Document what is
   and is not in scope, before starting.
7. **Reporting without remediation guidance** — every finding needs an actionable fix.
8. **Storing evidence insecurely** — see Evidence handling above.
9. **One-time testing** — security testing must be continuous; integrate into CI/CD and
   schedule periodic assessments.
10. **Over-claiming from the dependency script** — see Mode D; its CVE table is a curated
    subset, not a database.

---

## Scope boundaries (what this skill is not)

| Job | Not this skill |
|---|---|
| Security operations, monitoring, incident response, SIEM | Defensive ops |
| Security policy, governance, risk registers, frameworks | Governance |
| CI/CD pipeline construction, even with security gates | Pipeline engineering |
| ISO 27001 / SOC 2 / GDPR attestation and audit prep | Compliance |

These are separate skills in the broader set; this one finds exploitable weaknesses.

---

## Bundled files

Everything this skill needs is inside its own directory — it does not read from any other
skill's files.

| Path | Contents |
|---|---|
| `scripts/vulnerability_scanner.py` | OWASP checklist generation + source pattern scan (Modes A, B) |
| `scripts/dependency_auditor.py` | Manifest audit for CVEs and risky patterns (Mode D) |
| `scripts/pentest_report_generator.py` | Report generation from findings JSON (Mode F) |
| `references/owasp_top_10_checklist.md` | Per-category procedures, code patterns, remediation, CVSS guidance |
| `references/attack_patterns.md` | XSS/SQLi/SSRF/JWT/IDOR/GraphQL/rate-limit payloads; CodeQL, Semgrep, ESLint configs |
| `references/responsible_disclosure.md` | Disclosure timelines, report and follow-up email templates, legal, bug bounty, CVE process |

All three scripts are pure Python 3 with stdlib-only dependencies.

### Fixes applied to bundled scripts

The bundled `dependency_auditor.py` and `vulnerability_scanner.py` differ from the original
member's copies. The changes fix false positives and a robustness bug, and were verified by
testing before being kept:

**`dependency_auditor.py`**
- **False-positive CVEs from version ranges (fixed).** A requirement written as
  `requests>=2.20.0` was parsed as installed version `2.20.0` and then matched against CVE
  thresholds, reporting a CVE for a version the script invented. A range tells you a
  constraint, not what is installed. Now only exact pins (`==`) and bare versions yield a
  version number; everything else records `unknown` and is surfaced by the risky-pattern
  check as *unpinned* — which is the accurate finding.
- **Hard failure on non-standard filenames (fixed).** The parser keyed off the filename, so
  `requirements.prod.txt` exited with an error. It now sniffs the content as a fallback and
  parses it.
- `_version_below` returns `False` for unparseable versions, so an unreadable version is
  never reported as matching a CVE.

**`vulnerability_scanner.py`**
- **Parameterized queries flagged as SQL injection (fixed).** The SQLi-001 pattern matched
  `execute("SELECT ... WHERE id = %s", (id,))` — the correct, safe form. The pattern now
  matches only genuine interpolation: f-strings, concatenation, `str.format()`, and
  %-interpolation of the query string itself.
- **Safe YAML loading flagged as unsafe deserialization (fixed).** The negative lookahead in
  DESER-001 was anchored after the closing parenthesis, so it never saw the arguments and
  flagged `yaml.load(data, Loader=yaml.SafeLoader)`. The lookahead now inspects inside the
  call, so `Loader=yaml.SafeLoader` / `FullLoader` pass while bare `yaml.load(x)` is still
  flagged.

Verified behavior after the fixes, against a file holding both safe and vulnerable forms:

```
SQLI-001   critical   cursor.execute("... email = '" + email + "'")   -> flagged  (true positive)
SQLI-001   critical   cursor.execute(f"... id = {uid}")               -> flagged  (true positive)
SQLI-001              cursor.execute("... id = %s", (user_id,))       -> not flagged  (correct)
DESER-001  critical   yaml.load(data)                                 -> flagged  (true positive)
DESER-001  critical   pickle.load(data)                               -> flagged  (true positive)
DESER-001             yaml.load(data, Loader=yaml.SafeLoader)         -> not flagged  (correct)
```

---

## Confidence & unverified claims

**High confidence**
- The OWASP Top 10 (2021) category set, the mapping of vulnerability classes to categories,
  and the CWE groupings in `references/owasp_top_10_checklist.md`. Standard, stable, and
  cross-checked against the checklist's internal test procedures.
- The payload and technique catalogs in `references/attack_patterns.md` — SQLi/XSS/SSRF/JWT/
  IDOR/BFLA/mass-assignment/GraphQL/rate-limit patterns are long-established and internally
  consistent. The JWT decode examples were checked: the base64 shown decodes to the stated
  header and payload.
- The report structure, findings schema, and the generator's behavior — verified by running
  the generator end-to-end on its own sample findings and inspecting the output.
- The five conflict resolutions in this document. Each addresses a real tension in the
  member, and each rule is stated so it can be applied without interpretation.
- The script fixes described above — each verified by running the fixed script against safe
  and vulnerable code and confirming true/false-positive behavior.

**Medium confidence**
- `nmap --script ssl-enum-ciphers` as a TLS audit method. My recollection is that this NSE
  script was removed from Nmap's distributed scripts around the 7.94/7.95 cycle (late 2023 –
  2024), but I could not confirm it — the web search returned no usable results. So this
  skill recommends `testssl.sh` / `openssl s_client` as primary and treats the nmap script as
  a fallback that may not be present on a given install. Run `nmap --script ssl-cert` for
  certificates regardless. **Verify against your local `nmap --script list` before relying on
  any specific NSE script name.**
- The curated CVE table in `dependency_auditor.py`. The CVE IDs, affected packages, and fixed
  versions are real and recognizable, but a small static table cannot track disclosure
  churn. Use ecosystem audit tools and a live vulnerability database as the authority. This
  is stated in Mode D and repeated in the anti-patterns so it is not over-trusted.

**Low confidence — treat as approximate, verify before quoting**
- The per-finding CVSS scores in `references/owasp_top_10_checklist.md`. Recomputing several
  by the CVSS 3.1 formula gives values about 0.1 lower than stated, consistently. Use them
  for ranking and triage conversation only; compute the real score and vector with the
  official FIRST CVSS calculator before putting a number in a report. See Rule 5.
- The 90/30/120-day disclosure timelines in `references/responsible_disclosure.md` are
  widely used norms (Google Project Zero, CERT/CC style), not law and not contract. They are
  a sound default, but a specific program's policy or a signed engagement's terms override
  them. This is also why Rule 1 exists.
- The P1–P4 remediation-priority heuristic in the report generator is this skill's own
  severity × effort formula, not a recognized standard. Present it as a suggested ordering.
