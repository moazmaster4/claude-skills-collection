---
name: compliance-audit-prep
description: SOC 2 audit preparation for SaaS and technology companies. Trust Service Criteria mapping, control matrix generation, evidence collection and automation, gap analysis, Type I vs Type II readiness, vendor risk management, and continuous compliance. Use when preparing for a SOC 2 audit, mapping Trust Service Criteria, building a control matrix, collecting audit evidence, performing a gap analysis, deciding between Type I and Type II, or assessing audit readiness. Triggers on SOC 2, SOC2, Type I, Type II, Trust Service Criteria, TSC, control matrix, audit evidence, gap analysis, audit readiness, AICPA, subservice organization, CUEC, vendor risk assessment, continuous compliance.
version: 2.0.0
category: business
domain: compliance
source-members:
  - soc2-compliance
license: MIT
---

# SOC 2 Compliance Preparation

SOC 2 Type I and Type II compliance preparation for SaaS companies: Trust
Service Criteria mapping, control matrix generation, evidence collection, gap
analysis, and audit readiness assessment.

## When to Use

- Preparing for a SOC 2 audit (Type I or Type II)
- Mapping Trust Service Criteria to your controls
- Building or regenerating a control matrix
- Planning evidence collection, or automating it
- Running a gap analysis and remediation plan
- Deciding between Type I and Type II, or planning the upgrade path
- Assessing vendor risk and subservice organizations
- Moving from point-in-time to continuous compliance

**Related but separate:** GDPR/DSGVO for EU personal-data obligations (the SOC 2
Privacy criteria overlap with but do not replace it), and ISO 27001 for an ISMS
whose Annex A controls can share evidence with SOC 2 Security criteria.

---

## Overview

SOC 2 (System and Organization Controls 2) is an auditing framework developed by
the AICPA that evaluates how a service organization manages customer data. It
applies to any technology company that stores, processes, or transmits customer
information — primarily SaaS, cloud infrastructure, and managed service
providers.

### Type I vs Type II

| Aspect | Type I | Type II |
|--------|--------|---------|
| **Scope** | Design of controls at a point in time | Design **and** operating effectiveness over a period |
| **Duration** | Snapshot (single date) | Observation window (3–12 months, typically 6) |
| **Evidence** | Control descriptions, policies | Descriptions + operating evidence (logs, tickets, screenshots) |
| **Cost** | ~$20K–$50K audit fees | ~$30K–$100K+ audit fees |
| **Timeline** | 1–2 months audit phase | 6–12 months observation + audit |
| **Best for** | First-time compliance, rapid market need | Mature organizations, enterprise customers |

### Typical journey

```
Gap Assessment → Remediation → Type I Audit → Observation Period → Type II Audit → Annual Renewal
   (4–8 wk)       (8–16 wk)      (4–6 wk)       (6–12 mo)          (4–6 wk)        (ongoing)
```

---

## Modes / Frameworks

| Mode | Origin | Use it when |
|------|--------|-------------|
| **Control-matrix mode** | soc2-compliance + `control_matrix_builder.py` | Generating the baseline matrix from selected TSC categories |
| **Gap-analysis mode** | soc2-compliance + `gap_analyzer.py` | Current controls vs requirements, remediation plan and timeline |
| **Evidence mode** | soc2-compliance + `evidence_tracker.py` | Evidence collection status per control, automation opportunities |
| **Readiness mode** | soc2-compliance | Pre-audit checklist and readiness scoring |
| **Vendor mode** | soc2-compliance | Third-party risk tiers and subservice organizations |
| **Continuous mode** | soc2-compliance | Moving from point-in-time to always-on compliance |

---

## Trust Service Criteria

SOC 2 is organized around five Trust Service Criteria categories. **Security is
required for every SOC 2 report**; the other four are optional and selected by
business need.

### Security (Common Criteria CC1–CC9) — required

| Criteria | Domain | Key Controls |
|----------|--------|-------------|
| **CC1** | Control Environment | Integrity/ethics, board oversight, org structure, competence, accountability |
| **CC2** | Communication & Information | Internal/external communication, information quality |
| **CC3** | Risk Assessment | Risk identification, fraud risk, change impact analysis |
| **CC4** | Monitoring Activities | Ongoing monitoring, deficiency evaluation, corrective actions |
| **CC5** | Control Activities | Policies/procedures, technology controls, deployment through policies |
| **CC6** | Logical & Physical Access | Access provisioning, authentication, encryption, physical restrictions |
| **CC7** | System Operations | Vulnerability management, anomaly detection, incident response |
| **CC8** | Change Management | Change authorization, testing, approval, emergency changes |
| **CC9** | Risk Mitigation | Vendor/business partner risk management |

### Optional criteria

| Criteria | Focus | Select when |
|----------|-------|-------------|
| **Availability (A1)** | Capacity management, recovery operations, recovery testing | Customers depend on uptime; you have SLAs; downtime causes direct business impact |
| **Confidentiality (C1)** | Data identification, protection, disposal | You handle trade secrets, proprietary data, or contractually confidential information |
| **Processing Integrity (PI1)** | Accuracy, completeness, timeliness, authorization of processing | Data accuracy is critical (financial processing, healthcare records, analytics) |
| **Privacy (P1–P8)** | Notice, choice, collection, use/retention, access, disclosure, quality, monitoring | You process PII and customers expect privacy assurance (complements GDPR) |

Over-scoping is a real cost: select categories from actual customer and
business requirements, not completeness.

---

## Step-by-Step Procedures

### Control matrix

A control matrix maps each TSC criterion to specific controls, owners,
evidence, and testing procedures.

| Field | Description |
|-------|-------------|
| **Control ID** | Unique identifier (SEC-001, AVL-003) |
| **TSC Mapping** | Which criteria the control addresses (CC6.1, A1.2) |
| **Control Description** | What the control does |
| **Control Type** | Preventive, Detective, or Corrective |
| **Owner** | Responsible person/team |
| **Frequency** | Continuous, Daily, Weekly, Monthly, Quarterly, Annual |
| **Evidence Type** | Screenshot, Log, Policy, Config, Ticket |
| **Testing Procedure** | How the auditor verifies the control |

**Naming convention:** `SEC-nnn` Security · `AVL-nnn` Availability ·
`CON-nnn` Confidentiality · `PRI-nnn` Processing Integrity · `PRV-nnn` Privacy.

1. Select the applicable TSC categories from business needs
2. Run `control_matrix_builder.py` to generate the baseline matrix
3. Customize controls to match your actual environment
4. Assign owners and evidence requirements
5. Validate coverage — **every selected TSC criterion must have at least one
   control**

### Gap analysis

**Phase 1 — current state:** inventory existing policies, procedures, and
technical controls; map them to TSC; collect evidence samples; interview control
owners.

**Phase 2 — gap identification** (`gap_analyzer.py`): missing controls (a
criterion with no control) · partially implemented (control exists but lacks
evidence or consistency) · design gaps (control does not adequately address the
criterion) · operating gaps (Type II only — designed correctly but not
operating).

**Phase 3 — remediation planning.** For each gap record: Gap ID, TSC criteria,
description, remediation action, owner, priority (Critical/High/Medium/Low),
target date, and dependencies.

**Phase 4 — timeline:**

| Priority | Target Remediation |
|----------|--------------------|
| Critical | 2–4 weeks |
| High | 4–8 weeks |
| Medium | 8–12 weeks |
| Low | 12–16 weeks |

### Evidence collection

| Control Area | Primary Evidence | Secondary Evidence |
|--------------|-----------------|--------------------|
| Access Management | User access reviews, provisioning tickets | Role matrix, access logs |
| Change Management | Change tickets, approval records | Deployment logs, test results |
| Incident Response | Incident tickets, postmortems | Runbooks, escalation records |
| Vulnerability Management | Scan reports, patch records | Remediation timelines |
| Encryption | Configuration screenshots, certificate inventory | Key rotation logs |
| Backup & Recovery | Backup logs, DR test results | Recovery time measurements |
| Monitoring | Alert configurations, dashboard screenshots | On-call schedules, escalation records |
| Policy Management | Signed policies, version history | Training completion records |
| Vendor Management | Vendor assessments, SOC 2 reports | Contract reviews, risk registers |

**Automation:** integrate IAM with ticketing for automatic quarterly access
reviews · IaC snapshots and compliance-as-code for configuration evidence ·
scheduled vulnerability scanning with auto-generated reports · git-based change
audit trail (commits, PRs, approvals) · automated SLA/uptime dashboards ·
automated restore tests with success/failure logging.

**Sampling:** sample sizes scale with control frequency — annual controls need
fewer samples than continuous ones; see the sampling methodology in
`references/evidence_collection_guide.md`.

### Audit readiness

**Pre-audit (4–6 weeks before):**

- [ ] All controls documented with descriptions, owners, and frequencies
- [ ] Evidence collected for the entire observation period (Type II)
- [ ] Control matrix reviewed and gaps remediated
- [ ] Policies signed and distributed within the last 12 months
- [ ] Access reviews completed within the required frequency
- [ ] Vulnerability scans current (no critical/high unpatched beyond SLA)
- [ ] Incident response plan tested within the last 12 months
- [ ] Vendor risk assessments current for all subservice organizations
- [ ] DR/BCP tested and documented within the last 12 months
- [ ] Employee security training completed for all staff

**Readiness scoring:** 90–100% Audit Ready · 75–89% Minor Gaps · 50–74%
Significant Gaps · < 50% Not Ready.

### Type I vs Type II — the decision rule

This is the one place the source material argued with itself, so the rule is
stated explicitly:

```
if controls are newly designed or never tested:
    → Type I first. You cannot evidence operating effectiveness you have not run.
elif an enterprise customer requires Type II within 6 months:
    → Type I now as the bridge, begin the observation period immediately,
      then upgrade (see below). This is not "skipping" Type I.
elif controls have been operating with evidence for ≥ 3–6 months:
    → Type II directly is legitimate; the operating history is what Type II tests.
else:
    → Type I first.
```

**Upgrade path:** receive the Type I report → address Type I findings → begin
the observation period → maintain controls and collect evidence throughout →
Type II audit. Use a bridge letter to cover the gap between the Type I report
date and the start of the Type II observation window.

**What auditors test differently:** Type I tests control *design* at a point in
time; Type II additionally tests *operating effectiveness* across the period —
which is why Type II evidence needs coverage over time, not a single snapshot.

### Vendor management

Every vendor that accesses, stores, or processes customer data must be
assessed: vendor inventory → risk classification → due diligence (SOC 2
reports, security questionnaires, certifications) → contractual protections
(DPAs, security requirements, breach notification) → ongoing monitoring.

| Tier | Data Access | Assessment Frequency | Requirements |
|------|-------------|---------------------|--------------|
| Critical | Processes/stores customer data | Annual + continuous monitoring | SOC 2 Type II, penetration test, security review |
| High | Accesses customer environment | Annual | SOC 2 Type II or equivalent, questionnaire |
| Medium | Indirect access, support tools | Annual questionnaire | Security certifications, questionnaire |
| Low | No data access | Biennial questionnaire | Basic security questionnaire |

**Subservice organizations** (AWS, GCP, Azure): most companies use the
**carve-out** method — your report excludes their controls but references their
SOC 2 report and includes complementary user entity controls (CUECs). The
inclusive method covers their controls directly and requires their cooperation.

### Continuous compliance

| Aspect | Point-in-Time | Continuous |
|--------|---------------|------------|
| Evidence collection | Manual, before audit | Automated, ongoing |
| Control monitoring | Periodic review | Real-time dashboards |
| Drift detection | Found during audit | Alert-based, immediate |
| Remediation | Reactive | Proactive |
| Audit preparation | 4–8 week scramble | Always ready |

1. Automate evidence gathering (cron jobs, API integrations, IaC snapshots)
2. Build control dashboards aggregating control status into one view
3. Configure drift alerts for controls falling out of compliance
4. Establish review cadence (weekly control-owner check-ins, monthly steering)
5. Maintain a centralized, timestamped, auditor-accessible evidence repository

**Annual cycle:** Q1 risk assessment, policy refresh, vendor reassessment
launch · Q2 internal control testing and remediation · Q3 pre-audit readiness
and evidence completeness · Q4 external audit, management assertion, report
distribution.

---

## Anti-Patterns

| Anti-Pattern | Why It Fails | Better Approach |
|--------------|-------------|-----------------|
| Point-in-time compliance | Controls degrade between audits; gaps found during the audit | Continuous monitoring and automated evidence |
| Manual evidence collection | Time-consuming, inconsistent, error-prone | Automate with scripts, IaC, compliance platforms |
| Missing vendor assessments | Auditors flag incomplete vendor due diligence | Maintain a vendor register with risk-tiered schedule |
| Copy-paste policies | Generic policies don't match actual operations | Tailor policies to your actual environment and stack |
| Security theater | Controls exist on paper but aren't followed | Verify operating effectiveness; build controls into workflows |
| Skipping Type I without operating history | No evidence of effectiveness to test | Start with Type I, or ensure ≥ 3–6 months of operating evidence first |
| Over-scoping TSC | Cost and effort for criteria nobody asked for | Select categories from actual customer/business requirements |
| Treating the audit as a project | Compliance degrades after the report is issued | Build compliance into daily operations and engineering culture |

---

## Tools

```bash
# Control matrix from selected TSC categories
python scripts/control_matrix_builder.py --categories security --format md
python scripts/control_matrix_builder.py --categories security,availability,confidentiality --format json
python scripts/control_matrix_builder.py --categories security,availability,confidentiality,processing-integrity,privacy --format csv

# Evidence status per control
python scripts/evidence_tracker.py --matrix controls.json --status
python scripts/evidence_tracker.py --matrix controls.json --status --json

# Gap analysis
python scripts/gap_analyzer.py --controls current_controls.json --type type1
python scripts/gap_analyzer.py --controls current_controls.json --type type2 --json
```

### References

| Document | Content |
|----------|---------|
| `references/trust_service_criteria.md` | All 5 TSC categories with sub-criteria, control objectives, evidence examples, selection guide, and framework mapping |
| `references/evidence_collection_guide.md` | Evidence quality criteria, evidence by control area, automation sources and script pattern, sampling methodology |
| `references/type1_vs_type2.md` | Detailed comparison, timelines, cost breakdown, upgrade path, bridge letters, decision framework |

---

## Conflict Resolutions

This family has a single member, but it contained one genuine internal
contradiction:

1. **"Skipping Type I" as an unconditional anti-pattern vs "when to go direct to
   Type II."** The anti-pattern table lists "Skipping Type I — jumping to Type
   II without foundational readiness" as a failure mode, while the reference
   guide has a whole section on *when* to go directly to Type II.
   **Resolution (high confidence):** both are conditionally true. The
   anti-pattern is *unconditional* skipping — starting a Type II observation
   with untested, never-operated controls. Going direct to Type II *with* a
   documented ≥ 3–6 month operating history is legitimate. The explicit
   decision rule above reconciles them, and the anti-pattern was reworded to
   "Skipping Type I **without operating history**." The bridge path (Type I now
   + immediate observation start) covers the common "customer needs Type II in
   6 months" case without ever claiming Type I was unnecessary.
2. **Cost figures.** The $20K–$50K / $30K–$100K+ fee ranges were kept but moved
   to the comparison table and flagged as illustrative rather than authoritative
   (see below). **Resolution (medium confidence):** real audit fees vary widely
   by scope, auditor, and organization size.
3. **Evidence table duplication.** The SKILL and the evidence guide carried
   near-duplicate evidence tables. **Resolution (high confidence):** the SKILL
   keeps the summary table; the guide remains the detailed reference with
   sampling methodology, so the two do not drift.

---

## Confidence & Unverified Claims

**High confidence.** The TSC structure (Security CC1–CC9 required; A1, C1, PI1,
P1–P8 optional) matches the AICPA Trust Services Criteria framework, which is
stable. Control-matrix fields, evidence types by control area, the carve-out vs
inclusive distinction, CUECs, and bridge letters are all standard SOC 2
practice. The workflows are executable as written and the three scripts were
verified to run during consolidation.

**Medium confidence — verify before external use.**

- **Audit fee ranges** ($20K–$50K Type I, $30K–$100K+ Type II) and **timeline
  ranges** are typical, not authoritative. They vary substantially by scope,
  auditor, organization size, and year. Validate against current auditor quotes
  before quoting them to a customer or board.
- **Remediation timelines** (Critical 2–4 weeks, etc.) and **readiness scoring
  bands** are heuristics, not AICPA requirements.
- **Sample sizes by control frequency** in the evidence guide follow common
  audit practice but the specific numbers should be confirmed with your
  auditor, who will set the final testing approach.

**Low confidence / unverifiable.** Nothing in this skill constitutes legal or
audit advice; the "who needs SOC 2" and vendor-tier requirements are general
guidance. The claim that ISO 27001 Annex A controls "map closely" to SOC 2
Security criteria is directionally true and commonly relied on, but the
specific crosswalk is not reproduced here — do not assume one-for-one
equivalence without building the mapping.
