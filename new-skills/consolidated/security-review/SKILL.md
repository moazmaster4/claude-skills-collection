---
name: security-review
description: Security engineering and security review toolkit — threat modeling (STRIDE, attack trees, DREAD), vulnerability assessment, secure code review, secure architecture (Zero Trust, defense-in-depth), cryptography guidance, secret scanning, and incident response. Use when the user asks for a security review, threat model, STRIDE analysis, vulnerability assessment or scan, pentest, secure code review, security audit, attack surface analysis, CVE remediation, secure architecture or Zero Trust design, cryptography or password-hashing advice, OWASP Top 10 guidance, or security best practices.
version: 2.0.0
metadata:
  domain: engineering
  consolidated_from:
    - senior-security
  source_version: 1.0.0
  replaces: senior-security
---

# Security Review

Security engineering toolkit for threat modeling, vulnerability analysis, secure
architecture design, secure code review, and incident response.

Consolidated from the `senior-security` skill. Everything needed to run a review
is in this directory — the two scripts and three reference guides were copied in
and are self-contained.

---

## When to use

Invoke this skill when the user asks for any of:

- Threat modeling, STRIDE analysis, attack trees, DREAD scoring, risk prioritization
- A security review, security audit, or vulnerability assessment of an application or system
- Secure code review of a diff, a PR, or a whole module
- Secure architecture design — Zero Trust, defense-in-depth, authentication/authorization patterns
- Cryptography advice — algorithm choice, password hashing, key management, nonce handling
- Secret scanning / detection of hardcoded credentials
- Attack surface analysis, OWASP Top 10 mapping, CVE remediation
- Security incident triage, containment, and post-mortem

**Do not use** (hand off to a sibling skill instead):

| Need | Better skill |
|------|--------------|
| Continuous security monitoring, SOC operations, alert tuning | `senior-secops` |
| CI/CD pipeline security, infra/IaC hardening, container base images | `senior-devops` |
| API endpoint design, idempotency, REST/GraphQL contract shape | `senior-backend` |
| System-wide architectural tradeoffs (CAP, scaling, cost) | `senior-architect` |
| Deep adversarial red-teaming of an LLM application | `ai-security`, `red-team` |

Boundary rule: this skill *designs and evaluates* controls; it does not *operate*
them day to day.

---

## Modes

Five independent workflows. Pick by the job; they can be chained (threat model →
architecture → assessment → code review → incident response).

| # | Mode | Job | Source |
|---|------|-----|--------|
| 1 | **Threat Modeling** | Enumerate and prioritize threats before code exists | `senior-security` Threat Modeling Workflow |
| 2 | **Security Architecture** | Design layered controls for a system | `senior-security` Security Architecture Workflow |
| 3 | **Vulnerability Assessment** | Find and classify live vulnerabilities | `senior-security` Vulnerability Assessment Workflow |
| 4 | **Secure Code Review** | Review existing code for security defects | `senior-security` Secure Code Review Workflow |
| 5 | **Incident Response** | Contain and learn from an active incident | `senior-security` Incident Response Workflow |

---

## Conflict resolutions — explicit decision rules

The source material contained internal contradictions. Each is resolved below;
follow the rule, not the original text.

### R1 — Two risk scales coexist: DREAD vs Likelihood × Severity

The guides prescribe **DREAD** (five factors, 1–10 each, averaged, bands
8–10 Critical / 6–7.9 High / 4–5.9 Medium / 1–3.9 Low). The `threat_modeler.py`
script instead scores **likelihood × severity** (1–5 each, product of 25, bands
≥20 Critical / ≥12 High / ≥6 Medium). These produce different bands for the same
threat and must never be mixed inside one report.

**Rule:**
- Use **DREAD** whenever a human can judge all five factors — workshops, design
  reviews, anything where impact-on-users and discoverability are knowable.
- Use **likelihood × severity** for automated triage, CI runs, and quick
  first-pass enumeration where only those two inputs exist.
- The script's reported DREAD is a **derived estimate** (factors inferred from
  likelihood/severity heuristics), now labeled as such in both text and JSON
  output (`dread_source: "derived-from-likelihood-severity"`). Treat it as a
  starting point, override with real factor scores before publishing.

Confidence: **high** — both scales are present verbatim in the sources; the rule
just stops them being conflated.

### R2 — PBKDF2-SHA256 iteration floor: 600,000 vs 480,000

`cryptography-implementation.md` defaults PBKDF2 to **600,000** iterations and
cites NIST; `security-architecture-patterns.md` used **480,000** in one example.

**Rule: use 600,000.** It is the higher, current floor; a lower number is never
more secure. The copied reference has been normalized to 600,000.

Confidence: **high** — 600,000 is the NIST/OWASP figure; the 480,000 value is a
stale older recommendation and could not be traced to a current standard.

### R3 — STRIDE-per-element matrix overrides the DFD "security considerations" column

The STRIDE-per-element matrix (External Entity = S,R; Process = S,T,R,I,D,E;
Data Store = T,R,I,D; Data Flow = T,I,D) appears identically in `SKILL.md` and
`threat-modeling-guide.md` — but the same guide's *DFD Elements* table lists
Data Store and Data Flow considerations as "Tampering, disclosure, DoS",
dropping **Repudiation** from Data Store.

**Rule: the STRIDE-per-element matrix is authoritative.** Data Stores carry a
Repudiation threat (audit-log tampering). The shorter column is a summary, not
a different model.

Confidence: **high** — the matrix matches the canonical Microsoft STRIDE-per-element
model and is stated twice, consistently; the DFD table is stated once and
incompletely.

### R4 — Password composition rules vs NIST SP 800-63B

One code example enforces uppercase + lowercase + digit + special character;
`threat_modeler.py` recommends "strong password policies with complexity
requirements". NIST SP 800-63B discourages mandatory composition rules in favor
of length plus breached-password screening.

**Rule: default to minimum length 12 + screening against a breached-credential
list. Enforce composition rules only when a specific compliance regime requires
them** (e.g. a legacy policy or contract clause). If you keep the validator,
keep the length floor too — never composition without length.

Confidence: **medium** — the NIST position is well established, but I could not
re-verify against the current revision in this session; the compliance carve-out
exists precisely because the requirement is often contractual rather than
technical.

### R5 — Three severity vocabularies

DREAD bands, the impact × exploitability Vulnerability Severity Matrix, and the
P1–P4 incident levels all use the words Critical/High/Medium/Low with different
meanings.

**Rule:** match the vocabulary to the artifact.
- Threat model report → DREAD bands (R1).
- Pentest / vulnerability assessment findings → Vulnerability Severity Matrix
  (Mode 3 output format).
- Live incident handling → P1–P4 with response-time SLAs (Mode 5).
State which scale a given number came from. Never copy a number from one scale
into another without re-scoring.

Confidence: **high** — the three scales are separately and clearly defined in the
sources; only their shared vocabulary creates ambiguity.

### R6 — OWASP Top 10 mapping currency

The STRIDE↔OWASP mapping in `references/threat-modeling-guide.md` matches the
**OWASP Top 10:2021** list exactly (A01 Broken Access Control … A10 SSRF).

**Rule: use it as the working baseline, but verify against
[owasp.org/Top10](https://owasp.org/Top10) before citing it as current** — the
guide itself notes OWASP's update cadence, and a newer release may renumber or
add categories.

Confidence: **medium** — the 2021 mapping is verified correct; whether a newer
list supersedes it was not verifiable in this session.

---

## Step-by-step procedures

### Mode 1 — Threat Modeling

1. **Define scope and boundaries** — assets to protect, trust boundaries, data
   flows; state explicitly what is *out* of scope and the assumptions.
2. **Draw the data flow diagram** — external entities, processes, data stores,
   data flows, trust boundaries. Level 0 for context, Level 1 for architecture
   review, Level 2 for detailed analysis.
3. **Apply STRIDE to every DFD element** using the authoritative matrix (R3):

   | DFD Element | S | T | R | I | D | E |
   |-------------|---|---|---|---|---|---|
   | External Entity | X | | X | | | |
   | Process | X | X | X | X | X | X |
   | Data Store | | X | X | X | X | |
   | Data Flow | | X | | X | X | |

   STRIDE categories and their mitigation focus: **S**poofing → authentication
   (MFA, certificates); **T**ampering → integrity (signing, checksums,
   validation); **R**epudiation → non-repudiation (audit logs, signatures);
   **I**nformation Disclosure → confidentiality (encryption, access control);
   **D**enial of Service → availability (rate limiting, redundancy);
   **E**levation of Privilege → authorization (RBAC, least privilege).

4. **Score the risks** — DREAD (human-judged) or likelihood × severity (triage),
   per rule R1. For attacker-goal analysis, build an **attack tree**: OR nodes
   combine as `P = 1 - Π(1-pᵢ)`, AND nodes as `P = Π pᵢ`.
5. **Prioritize** by score.
6. **Define mitigations** for each threat; map controls to threats and identify
   gaps.
7. **Document** in the threat model report (output format below); record
   accepted residual risks with justification.
8. **Validate:** all DFD elements analyzed; STRIDE applied; threats scored;
   mitigations mapped; residual risks accepted.

**Script assist:** `python3 scripts/threat_modeler.py --component "User
Authentication"` (add `--json` for machine output, `--assets "a,b"` to record
in-scope assets, `--list-threats` to dump the 20-threat database,
`--interactive` for a guided run).

### Mode 2 — Security Architecture

1. **Define security requirements** — compliance regime (GDPR, HIPAA, PCI-DSS),
   data classification (public / internal / confidential / restricted), threat
   model inputs.
2. **Apply defense-in-depth layers:**

   ```
   Layer 1: PERIMETER   WAF, DDoS mitigation, DNS filtering, rate limiting
   Layer 2: NETWORK     Segmentation, IDS/IPS, monitoring, VPN, mTLS
   Layer 3: HOST        EDR, OS hardening, patching, logging
   Layer 4: APPLICATION Input validation, authentication, secure coding, SAST
   Layer 5: DATA        Encryption at rest/transit, access controls, DLP, backup
   ```

3. **Apply Zero Trust** — verify explicitly (every request), least privilege
   (JIT/JEA), assume breach (segment, monitor). Model a Policy Decision Point
   against a Policy Enforcement Point.
4. **Select authentication and authorization** (table below); choose the IdP,
   MFA policy, RBAC/ABAC model.
5. **Design the encryption strategy** — key management approach, algorithm
   selection, certificate lifecycle.
6. **Plan security monitoring** — log aggregation, SIEM integration, alert rules.
7. **Document the architecture decisions.**
8. **Validate:** defense-in-depth layers defined; Zero Trust applied; encryption
   strategy documented; monitoring planned.

**Authentication pattern selection:**

| Use case | Recommended pattern |
|----------|---------------------|
| Web application | OAuth 2.0 + PKCE with OIDC |
| API authentication | JWT with short expiration + refresh tokens |
| Service-to-service | mTLS with certificate rotation |
| CLI / automation | API keys with IP allowlisting |
| High security | FIDO2/WebAuthn hardware keys |

OAuth 2.0 + PKCE, secure JWT issuance/verification (RS256, `jti`, refresh-token
revocation), TOTP MFA, rate limiting, and field-level encryption implementations
are in `references/security-architecture-patterns.md`.

### Mode 3 — Vulnerability Assessment

1. **Define scope** — in-scope systems, testing methodology (black / gray / white
   box), rules of engagement.
2. **Gather information** — technology stack inventory, architecture docs, prior
   vulnerability reports.
3. **Run automated scanning** — SAST, DAST, dependency scanning, secret detection.
4. **Conduct manual testing** — business logic flaws, authentication bypass,
   authorization issues, injection.
5. **Classify findings** with the Vulnerability Severity Matrix:

   | Impact \ Exploitability | Easy | Moderate | Difficult |
   |-------------------------|------|----------|-----------|
   | Critical | Critical | Critical | High |
   | High | Critical | High | Medium |
   | Medium | High | Medium | Low |
   | Low | Medium | Low | Low |

6. **Build the remediation plan** — prioritize by risk, assign owners, set deadlines.
7. **Verify fixes** and document.
8. **Validate:** scope defined; automated and manual testing complete; findings
   classified; remediation tracked.

For OWASP Top 10 vulnerability descriptions and testing guidance, see
[owasp.org/Top10](https://owasp.org/Top10) (verify currency per rule R6).

**Script assist:** `python3 scripts/secret_scanner.py /path/to/project` (add
`--format json`, `--severity critical`, `--output report.txt`, or
`--list-patterns`). Exits non-zero when critical/high secrets are found, so it
drops into CI as a gate.

### Mode 4 — Secure Code Review

1. **Establish scope** — changed files and functions, security-sensitive areas
   (auth, crypto, input handling), third-party integrations.
2. **Run automated analysis** — SAST (Semgrep, CodeQL, Bandit), secret scanning,
   dependency vulnerability check.
3. **Review authentication code** — password handling and storage, session
   management, token validation.
4. **Review authorization code** — access-control checks on every endpoint, RBAC
   implementation, privilege boundaries. Server-side, always.
5. **Review data handling** — input validation, output encoding, SQL query
   construction, file path handling.
6. **Review cryptographic code** — algorithm selection, key management, random
   number generation.
7. **Document findings with severity.**
8. **Validate:** automated scans passed; auth/authz reviewed; data handling
   checked; crypto verified; findings documented.

**Review checklist:**

| Category | Check | Risk |
|----------|-------|------|
| Input validation | All user input validated and sanitized | Injection |
| Output encoding | Context-appropriate encoding applied | XSS |
| Authentication | Passwords hashed with Argon2id/bcrypt | Credential theft |
| Session | Secure cookie flags set (HttpOnly, Secure, SameSite) | Session hijacking |
| Authorization | Server-side permission checks on all endpoints | Privilege escalation |
| SQL | Parameterized queries used exclusively | SQL injection |
| File access | Path traversal sequences rejected | Path traversal |
| Secrets | No hardcoded credentials or keys | Information disclosure |
| Dependencies | Known vulnerable packages updated | Supply chain |
| Logging | Sensitive data not logged | Information disclosure |

**Secure vs insecure patterns:**

| Pattern | Issue | Secure alternative |
|---------|-------|-------------------|
| SQL string formatting | SQL injection | Parameterized queries with placeholders |
| Shell command building | Command injection | `subprocess` with argument lists, no shell |
| Path concatenation | Path traversal | Validate and canonicalize paths |
| MD5/SHA-1 for passwords | Weak hashing | Argon2id or bcrypt |
| `Math.random` for tokens | Predictable values | `crypto.getRandomValues` / `secrets` |
| ECB mode | Pattern leakage | AES-256-GCM or ChaCha20-Poly1305 |
| Static nonce | Nonce reuse breaks GCM | Random 96-bit nonce per encryption |
| Early-exit string compare | Timing attack | `hmac.compare_digest` |
| Client-side auth flag | Forged header | Server-side role check |
| Verbose error messages | Info disclosure | Generic message + server-side log |

Worked examples (SQL injection, Argon2id, secret-scan pattern matching) plus the
full anti-pattern catalog are in `references/security-architecture-patterns.md`
and `references/cryptography-implementation.md`.

### Mode 5 — Incident Response

1. **Identify and triage** — validate the incident is genuine, assess initial
   scope and severity, activate the response team.
2. **Contain** — isolate affected systems, block malicious IPs/accounts, disable
   compromised credentials, preserve evidence.
3. **Eradicate** — remove malware/backdoors, patch the exploited vulnerability,
   reset credentials.
4. **Recover** — restore from clean backups, verify system integrity, monitor
   for recurrence.
5. **Post-mortem** — timeline reconstruction, root cause analysis, lessons learned.
6. **Implement improvements** — update detection rules, enhance controls, update
   runbooks.
7. **Document and report.**
8. **Validate:** threat contained; root cause eliminated; systems recovered;
   post-mortem complete; improvements implemented.

**Incident severity levels:**

| Level | Response time | Escalation |
|-------|---------------|------------|
| P1 — Critical (active breach/exfiltration) | Immediate | CISO, Legal, Executive |
| P2 — High (confirmed, contained) | 1 hour | Security Lead, IT Director |
| P3 — Medium (potential, under investigation) | 4 hours | Security Team |
| P4 — Low (suspicious, low impact) | 24 hours | On-call engineer |

---

## Reference material

### Cryptographic algorithm selection

| Use case | Recommended | Avoid |
|----------|-------------|-------|
| Symmetric encryption | AES-256-GCM, ChaCha20-Poly1305 | DES, 3DES, AES-ECB, RC4 |
| Asymmetric encryption | RSA-OAEP (2048+), ECIES | RSA-PKCS1v1.5 |
| Digital signatures | Ed25519, ECDSA P-256, RSA-PSS | RSA-PKCS1v1.5 |
| Key exchange | X25519, ECDH P-256 | RSA key transport |
| Password hashing | Argon2id (64 MiB, 3 iterations, 4 lanes), bcrypt, scrypt | MD5, SHA-1, plain SHA-256 |
| Message authentication | HMAC-SHA256, Poly1305 | MD5, SHA-1 |
| Key derivation | PBKDF2-SHA256 (≥600,000 iterations), scrypt | ad-hoc schemes |
| Random generation | OS CSPRNG (`os.urandom`, `secrets`) | `Math.random`, time-based |
| Transport security | TLS 1.3 | TLS ≤1.1, unauthenticated |

Security-strength equivalents: RSA-2048 ≈ 112 bits ≈ AES-128; RSA-3072 ≈ 128;
ECDSA P-256 / Ed25519 ≈ 128; ECDSA P-384 ≈ 192.

Full implementations (AES-GCM, ChaCha20-Poly1305, envelope encryption, RSA-OAEP,
Ed25519, X25519+HKDF, Argon2id, bcrypt, HMAC, PBKDF2/scrypt, key rotation, KMS)
are in `references/cryptography-implementation.md`.

### Security headers

| Header | Recommended value |
|--------|-------------------|
| Content-Security-Policy | `default-src self; script-src self` |
| X-Frame-Options | `DENY` |
| X-Content-Type-Options | `nosniff` |
| Strict-Transport-Security | `max-age=31536000; includeSubDomains` |
| Referrer-Policy | `strict-origin-when-cross-origin` |
| Permissions-Policy | `geolocation=(), microphone=(), camera=()` |

### Tool catalog

| Category | Tools |
|----------|-------|
| SAST | Semgrep, CodeQL, Bandit (Python), ESLint security plugins |
| DAST | OWASP ZAP, Burp Suite, Nikto |
| Dependency scanning | Snyk, Dependabot, npm audit, pip-audit |
| Secret detection | GitLeaks, TruffleHog, detect-secrets |
| Container security | Trivy, Clair, Anchore |
| Infrastructure | Checkov, tfsec, ScoutSuite |
| Network | Wireshark, Nmap, Masscan |
| Penetration | Metasploit, sqlmap, Burp Suite Pro |

For compliance frameworks (OWASP ASVS, CIS Benchmarks, NIST CSF, PCI-DSS, HIPAA,
SOC 2) refer to the respective official documentation.

---

## Output formats

### Threat model report

```
THREAT MODEL REPORT

System: [System Name]
Version: [Version]
Date: [Date]
Author: [Name]

1. SYSTEM OVERVIEW        purpose, user types, data classification
2. SCOPE                  in scope / out of scope / assumptions
3. DATA FLOW DIAGRAM      image or ASCII representation
4. THREATS IDENTIFIED     | ID | Element | STRIDE | Threat | DREAD | Mitigation |
5. RESIDUAL RISKS         accepted risks with justification
6. RECOMMENDATIONS        prioritized security improvements
```

### Vulnerability / code-review finding

```
[ID] [CRITICAL|HIGH|MEDIUM|LOW]  <title>
Location:      <file:line> or <endpoint>
Component:     <DFD element / STRIDE category>
Scale used:    DREAD | impact x exploitability | P-level      <- always state this
Description:   what is wrong and why it is exploitable
Evidence:      payload, request, or code excerpt
Impact:        what an attacker gains
Remediation:   concrete fix + owner + deadline
Verification:  how to prove the fix works
```

### Secret scan report

Produced by `scripts/secret_scanner.py` — grouped by severity, each finding shows
pattern ID, `file:line`, masked match text, and a fix recommendation, ending with
a rotate-exposed-credentials warning.

---

## Scripts

| Script | Purpose |
|--------|---------|
| [scripts/threat_modeler.py](scripts/threat_modeler.py) | STRIDE analysis with a 20-threat database, risk scoring, JSON/text output, interactive mode. Fixes vs source: `--assets` is now recorded in report scope instead of being silently ignored; the derived DREAD estimate is labeled as derived in text and JSON. |
| [scripts/secret_scanner.py](scripts/secret_scanner.py) | Detects hardcoded secrets across 20+ patterns; CI-ready (exits 1 on critical/high). Fix vs source: the skip rule that ignored any line containing "regex" or "pattern" — which silently hid real secrets on those lines — now skips only actual pattern-definition lines. |

Both verified to run under Python 3: text/JSON output, severity filtering,
`--list-*` modes, and file output all exercised.

## References

| Document | Content |
|----------|---------|
| [references/threat-modeling-guide.md](references/threat-modeling-guide.md) | STRIDE, attack trees, DREAD scoring, DFD creation, OWASP Top 10 mapping, threat model template |
| [references/security-architecture-patterns.md](references/security-architecture-patterns.md) | Zero Trust, defense-in-depth, authentication patterns, API security, data protection, anti-patterns |
| [references/cryptography-implementation.md](references/cryptography-implementation.md) | AES-GCM, ChaCha20, envelope encryption, RSA, Ed25519, X25519, password hashing, key management |

---

## Confidence & unverified claims

| Claim | Confidence | Basis |
|-------|-----------|-------|
| STRIDE categories, per-element matrix, DREAD formula and bands | **high** | Internally consistent across two files; matches canonical STRIDE/DREAD |
| Likelihood × severity bands in `threat_modeler.py` | **high** | Read directly from running code |
| Script defects fixed here (`--assets` no-op; blanket line-skip) | **high** | Reproduced empirically before and after the fix |
| PBKDF2 floor = 600,000 iterations | **high** for "600k is the authoritative floor | NIST/OWASP figure; the conflicting 480,000 traced to no current standard |
| Argon2id parameters (64 MiB / 3 iterations / 4 parallelism) match `argon2-cffi` library defaults | **medium** | Documented as the library's defaults in the source; **not executed** — `argon2-cffi` is not installed in this environment, so the exact default values were not confirmed at runtime. Verify before relying on the bare `PasswordHasher()` call |
| OWASP Top 10 mapping is the 2021 list | **high** that it matches 2021; **medium** that 2021 is still current | Verified against the 2021 list; a newer release could not be ruled out in this session |
| NIST SP 800-63B discourages composition rules in favor of length + breach screening | **medium** | Well-established position, but the current revision was not re-verified; hence the compliance carve-out in R4 |
| Password minimum length 12 | **medium** | Consistent with the source validators; aligns with modern guidance but no specific standard re-verified |
| Tool catalog currency | **medium** | Names are stable, industry-standard tools; individual version/applicability not re-verified |
| Compliance framework references (ASVS, CIS, NIST CSF, PCI-DSS, HIPAA, SOC 2) | **low** | Named only, deliberately not summarized — the skill defers to official documentation, and no requirements were restated from memory |

**Verification note:** nothing in this skill was executed against a live target.
The scripts were smoke-tested on synthetic fixtures only. Any claim about a
specific product's behavior should be re-checked against its current docs.
