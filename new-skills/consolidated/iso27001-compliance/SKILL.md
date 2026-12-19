---
name: iso27001-compliance
description: "ISO 27001:2022 ISMS implementation, security risk assessment, internal/external ISMS audit, and certification support. Use when the user mentions ISO 27001, ISO 27002, ISMS, Annex A controls, Statement of Applicability (SOA/SOA), security risk assessment or risk register, control implementation, security compliance audit or gap analysis, nonconformity or corrective action, internal audit, Stage 1 / Stage 2 certification audit, surveillance audit or re-certification, information security policy, incident response plan, or security metrics. Includes healthcare (HIPAA) and medical-device cybersecurity overlays, plus cloud control assessment. Generates risk registers, compliance and gap reports, risk-based audit plans, finding records, and incident post-mortems."
version: 1.0.0
metadata:
  family: iso27001-compliance
  domain: engineering
  merged_from:
    - information-security-manager-iso27001
    - isms-audit-expert
  standard_edition: "ISO/IEC 27001:2022 (Annex A, 93 controls)"
---

# ISO 27001 Compliance — ISMS Build, Risk, Audit & Certification

One skill covering the full ISO 27001:2022 lifecycle: **design and operate** the ISMS, then
**independently verify** it. It merges two complementary disciplines:

- the *implementer* view (information-security-manager-iso27001): scope, risk assessment,
  control selection, Statement of Applicability, monitoring, incident response; and
- the *auditor* view (isms-audit-expert): risk-based audit programme, evidence collection,
  control testing, nonconformity management, Stage 1 / Stage 2 / surveillance support.

Both views are needed and they must never be conflated — see Decision Rule 1.

---

## Table of Contents

- [When to use](#when-to-use)
- [Modes](#modes)
- [Tools](#tools)
- [Decision rules (conflict resolutions)](#decision-rules-conflict-resolutions)
- [Step-by-step procedure](#step-by-step-procedure)
- [Output formats](#output-formats)
- [Validation checkpoints](#validation-checkpoints)
- [Worked example](#worked-example)
- [References](#references)
- [Confidence & unverified claims](#confidence--unverified-claims)

---

## When to use

Reach for this skill when the task involves **building or verifying an ISO 27001 ISMS**:

- "implement ISO 27001", "set up the ISMS", "what's in scope for our certification"
- "security risk assessment", "build a risk register", "calculate residual risk"
- "Statement of Applicability", "SoA", "which Annex A controls apply to us"
- "ISO 27001 audit", "internal audit", "gap analysis", "compliance check"
- "nonconformity", "corrective action", "finding ISMS-…", "root cause"
- "Stage 1 / Stage 2 audit", "surveillance audit", "re-certification"
- "information security policy", "security metrics", "audit programme"
- "incident response plan", "severity matrix", "breach notification"
- Healthcare/MedTech variants: "HIPAA", "patient data", "EHR", "medical device cybersecurity"
- Cloud variants: "assess our AWS/Azure security", "shared responsibility", "cloud controls"

**Do not use** for: penetration testing execution, SOC 2 / PCI-DSS programmes as the primary
framework (only as cross-references), or product security reviews unrelated to a management
system. Those belong to other skill families.

---

## Modes

The two source skills solve genuinely different jobs and are kept as **named modes**. Choose by
what is being asked, not by mood.

### MODE A — Build & Operate *(from information-security-manager-iso27001)*

For **creating or improving** the ISMS. Deliverables: scope statement, risk register, risk
treatment plan, SoA, control implementation plans, security metrics, incident response
procedures.

Core frameworks:

- **Clause 6.1.2 risk methodology** — context → asset identification → threat identification →
  vulnerability identification → risk calculation → treatment, reviewed on a loop.
- **5×5 likelihood × impact matrix** with levels Critical (20–25) / High (15–19) /
  Medium (10–14) / Low (5–9) / Minimal (1–4).
- **Treatment options** — Modify, Avoid, Share, Retain.
- **Control categories** — Organizational (A.5), People (A.6), Physical (A.7),
  Technological (A.8).
- **Incident response** — 6 phases: detection & reporting → triage → containment → eradication →
  recovery → lessons learned; severity P1–P4.
- **Healthcare/MedTech overlay** — patient-data asset classes, ransomware and medical-device
  tampering threats, HIPAA breach-notification clocks.
- **Cloud overlay** — shared-responsibility matrix by IaaS/PaaS/SaaS, AWS/Azure configuration
  checklists, provider certification verification.

### MODE B — Audit & Certify *(from isms-audit-expert)*

For **independently verifying** the ISMS. Deliverables: audit programme and schedule, audit plan,
evidence records, finding records with severity classification, corrective-action tracking,
Stage 1 / Stage 2 / surveillance readiness packs.

Core frameworks:

- **Risk-based audit frequency** — critical controls quarterly, high semi-annual, medium and low
  annual.
- **Audit conduct** — opening meeting → evidence collection → control verification
  (design + operation) → closing meeting.
- **Control testing methods** — inquiry, observation, inspection, re-performance; with defined
  sample sizes by population.
- **Finding classification** — Major Nonconformity (30 days) / Minor Nonconformity (90 days) /
  Observation (next cycle) / Good Practice.
- **Certification cycle** — Stage 1 documentation readiness, Stage 2 operational readiness,
  then a 3-year cycle of surveillance audits and re-certification.

### Domain overlays (apply to either mode)

| Overlay | Use when | Primary reference |
|---|---|---|
| Healthcare / MedTech | Regulated patient data, medical devices, HIPAA obligations | `references/risk-assessment-guide.md` (healthcare threat landscape), `references/incident-response.md` (external notification timelines) |
| Cloud | All/part of the ISMS runs on AWS or Azure | `references/cloud-security-audit.md` |

---

## Tools

All scripts are self-contained Python 3 (stdlib only). Paths are relative to this skill's
directory.

### `scripts/compliance_checker.py` — control status and gap analysis

Covers all **93 ISO 27001:2022 Annex A controls**. Never fabricates a status: without a controls
file it reports every control as *not assessed* and prints a warning, because a fabricated
compliance percentage is worse than none.

```bash
# 1. Emit a fill-in CSV of all 93 controls
python3 scripts/compliance_checker.py --inventory --output controls.csv

# 2. Fill the status column (implemented|partial|not_implemented|not_applicable|not_assessed),
#    then run the real assessment
python3 scripts/compliance_checker.py --standard iso27001 --controls-file controls.csv \
    --gap-analysis --output gaps.md

# 3. Domain-scoped check: organizational, people, physical, technological
python3 scripts/compliance_checker.py --standard iso27001 --controls-file controls.csv \
    --domains technological
```

| Parameter | Required | Description |
|---|---|---|
| `--standard` | Yes (unless `--inventory`) | `iso27001` or `iso27002` — same Annex A set, scored identically |
| `--controls-file` | No | CSV of status evidence (`control_id,name,status`) |
| `--inventory` | No | Emit the fill-in CSV of all 93 controls |
| `--gap-analysis` | No | Add prioritized remediation recommendations |
| `--domains` | No | Restrict to specific domains |
| `--output` / `--format` | No / No | Output path / `markdown` (default) or `json` |

Two percentages are reported deliberately: **coverage** (share of controls you have evidence
for) and **compliance** (share of *assessed* controls that are implemented, partial counting
half). `not_applicable` and `not_assessed` are excluded from the compliance denominator —
unassessed controls must not flatter the score.

### `scripts/risk_assessment.py` — risk register generation

ISO 27001 Clause 6.1.2 methodology with `general`, `healthcare`, and `cloud` threat catalogs.

```bash
# Healthcare assessment
python3 scripts/risk_assessment.py --scope "ehr-system" --template healthcare --output risks.json

# From a real asset inventory CSV (id,name,type,owner,classification)
python3 scripts/risk_assessment.py --scope "platform" --assets assets.csv --format csv
```

| Parameter | Required | Description |
|---|---|---|
| `--scope` | Yes | System or area being assessed |
| `--template` | No | `general` (default), `healthcare`, or `cloud` |
| `--assets` | No | Real asset inventory CSV instead of the template's sample assets |
| `--output` / `--format` | No / No | Output path; `json`, `csv`, or `markdown` (inferred from `--output` extension if omitted) |

Output: asset inventory with classification, threat/vulnerability mapping, L×I risk scores,
treatment recommendations by level, and residual risk for the top 10 risks.

**Note:** without `--assets` the tool uses *sample* assets from the template. That is a
demonstration/scaffolding aid, not an assessment of the user's environment — always say so when
presenting the result.

### `scripts/isms_audit_scheduler.py` — risk-based audit plan

```bash
# Annual plan from the built-in control risk ratings
python3 scripts/isms_audit_scheduler.py --year 2026 --format markdown --output audit_plan.md

# From your own ratings (control_id,name,risk)
python3 scripts/isms_audit_scheduler.py --controls control_risks.csv --format json
```

Frequency by risk: critical → quarterly, high → semi-annual, medium/low → annual.

**Integration point:** the scheduler's `--controls` CSV can be derived from MODE A's risk
register output, so the audit programme is driven by the actual assessment rather than the
defaults.

---

## Decision rules (conflict resolutions)

The two source skills overlap and, in a few places, disagree. Each resolution below was reached
by generating competing interpretations, stress-testing them, and picking the one that survives.
Confidence is marked per rule.

### Rule 1 — Build mode and audit mode are separated by independence, not by topic

**Conflict.** Both skills cover "controls", "risk", "audit", and "compliance", and both offer
Stage 1/Stage 2 checklists. A single hybrid mode would blur who is being asked what.

**Resolution (high confidence).** The divider is **independence**, not subject matter:

- Use **MODE A** when the user wants the ISMS *built, fixed, or assessed from inside*.
- Use **MODE B** when the user wants it *verified by someone not responsible for running it*.
- **Never audit your own work in the same engagement.** ISO 27001 and every audit standard
  require auditor independence (no operational responsibility for the audited area, no
  involvement in the audited processes in the last 12 months, no conflict of interest). If you
  helped implement a control, you cannot also issue the finding on it — say so explicitly and
  recommend an independent auditor.

### Rule 2 — ISO 27001:2022 numbering is authoritative; 2013 references must be remapped

**Conflict.** The audit-methodology reference used ISO 27001:**2013** control references
(`A.9` Access Control, `A.12.4` Logging, `A.9.2.3` Management of privileged access) while every
other document, both skills' tooling, and the stated control counts all use the **2022** Annex A
structure (93 controls in themes A.5/A.6/A.7/A.8).

**Hypotheses considered.** (1) The reference is simply stale 2013 text — supported by the fact
that everything else in the family is 2022-consistent; (2) it is intentional, for organizations
still on 2013 certificates; (3) both are conditionally true. Hypothesis 1 is by far the best fit:
2013-edition certificates have long since passed transition, and no other document in the family
uses 2013 numbering.

**Resolution (high confidence).** 2022 numbering is authoritative. The copied
`references/audit-methodology.md` has been remapped: `A.9` → `A.5.15`/`A.5.16`/`A.8.3`,
`A.9.2.3` → `A.8.2`, `A.12.4` → `A.8.15`; a numbering note was added at the top of that file. If
you genuinely audit a legacy 2013-edition certificate, remap back using ISO's published
transition cross-reference and say so.

### Rule 3 — ISO 27001 does not prescribe the 5×5 formula; it prescribes a documented method

**Conflict, internal to MODE A.** The risk guide presents `Risk = Likelihood × Impact` on a 5×5
matrix as *the* methodology, and the residual formula
`Residual = Inherent × (1 − Control Effectiveness)` as if standardized.

**Resolution (high confidence).** ISO 27001 Clause 6.1.2 requires the organization to **define
and document its own** risk assessment process and criteria — it does **not** mandate a
particular formula, scale, or matrix. The 5×5 matrix and the residual formula are sensible,
widely used *conventions*, not requirements.

Therefore: use them as the default, present them as a convention, and if the organization already
has a documented method (e.g. 3×3, or qualitative bands, or ISO 31000-based), **use theirs** —
consistency with the documented methodology is what an auditor actually checks.

A related internal wrinkle: the guide says Critical risks need "immediate action" while the script
says "within 7 days". These are compatible — treat 7 days as the concrete interpretation of
"immediate". High = 30 days, Medium = 90 days.

### Rule 4 — Audit frequency uses the 4-tier scheme, with a documented escalation path

**Conflict.** The audit skill's main table says medium-risk controls are audited **annually** and
its script implements exactly that (`medium → 1/year`). Its methodology reference instead lists
several medium-risk areas as **semi-annual**.

**Resolution (medium-high confidence).** Adopt the 4-tier scheme as canonical, since two of three
sources agree and the scheduler implements it: critical → 4×/year, high → 2×/year,
medium → 1×/year, low → 1×/year. But keep the reference's valid instinct as an explicit rule: a
**medium-risk control is escalated to semi-annual when** there are open findings against it, a
recent incident, or significant organizational change. The copied `audit-methodology.md` now
states this instead of silently listing medium areas as semi-annual.

### Rule 5 — Certification runs on a 3-year cycle, not 2

**Conflict.** The audit skill's main surveillance table covers Year 1 Q2 → Year 2 Q4 and labels
Year 2 Q4 "Re-certification preparation", while its own methodology reference correctly extends
to Year 3 Q2 re-certification.

**Resolution (high confidence).** Use the **3-year** cycle: Stage 2 certification, then annual
surveillance audits in Year 1 and Year 2, then re-certification in Year 3. Year 2 Q4 is
"continual improvement evidence", not re-certification prep. The 2-year table would put
re-certification a year early.

### Rule 6 — Control risk ratings and scenario risk scores are different axes

**Apparent conflict.** MODE A scores risk *scenarios* on a 1–25 L×I scale; MODE B rates *control
areas* as critical/high/medium/low to drive audit frequency. Naively these look like the same
scale with different labels.

**Resolution (high confidence).** They are different things and both are kept:

- **Scenario risk** (MODE A) = how bad is this threat×asset combination → drives treatment.
- **Control risk rating** (MODE B) = how much assurance do we need that this control is working
  → drives audit frequency.

**Bridging rule:** set a control's audit risk rating from the *residual* risk of the scenarios
that control mitigates, plus finding history and incidents. Do not just copy inherent scores
across — that is exactly the double-counting that makes audit programmes oversized.

### Rule 7 — A missing assessment is not a compliance failure (and vice versa)

**Conflict, between the original tool's behaviour and its stated purpose.** The original
`compliance_checker.py`, given no evidence, generated a plausible-looking compliance percentage
using `random.seed(hash(control_id))`. Since Python string hashing is randomized per process,
the number was also **non-reproducible** — a fabricated, unstable compliance figure.

**Resolution (high confidence).** Rewritten. Without evidence, every control is `not_assessed`,
a warning banner says the report is an inventory rather than an assessment, and two separate
figures are reported (coverage vs. compliance). `not_applicable` is also excluded from the
denominator, and findings are raised only for *known* gaps (`not_implemented` / `partial`), never
for unassessed controls. A new `--inventory` mode emits the fill-in CSV so the dead end becomes a
workflow step.

### Rule 8 — Healthcare overlays apply without displacing the core method

**Tension.** MODE A is explicitly HealthTech/MedTech-flavored (HIPAA timelines, patient-data
assets); MODE B is sector-neutral.

**Resolution (high confidence).** The ISO 27001 machinery is sector-neutral and always applies;
healthcare is an **overlay**, not a parallel method. Concretely: the original tool advertised a
`--standard hipaa` option that never worked (it was accepted by the argument parser then
rejected inside `check_compliance`, so `--standard hipaa` always crashed). It has been removed.
HIPAA obligations are instead handled where they actually belong — as external notification
timelines in incident response, and as additional requirements mapped onto Annex A controls
(esp. A.5.31, A.5.34, A.8.24) rather than as a separate control catalog.

---

## Step-by-step procedure

### MODE A — Build the ISMS (end-to-end)

1. **Scope and context.** Document internal/external issues, interested parties and their
   requirements, and the ISMS boundaries. *Validation: scope statement signed off by management.*
2. **Define the risk methodology.** Pick the scales and acceptance criteria. If the organization
   already has a documented method, adopt it (Rule 3). *Validation: methodology documented and
   approved before use.*
3. **Identify assets and classify them.** Build the asset register with named owners. Use
   `risk_assessment.py --assets` against a real inventory, not the sample assets.
   *Validation: every asset has an owner and a classification.*
4. **Identify threats and vulnerabilities.** Use the template catalogs as a starting checklist,
   then add organization-specific ones. *Validation: threat model covers the top industry
   threats for the sector.*
5. **Calculate and evaluate risk.** Score L×I, assign levels, build the risk register.
   *Validation: all critical/high risks have approved treatment plans.*
6. **Select treatments and controls.** Choose Modify / Avoid / Share / Retain; map to Annex A
   controls. *Validation: Statement of Applicability documents every Annex A control as
   applicable-with-justification or excluded-with-justification.*
7. **Implement and monitor.** Define metrics (incident trends, control effectiveness, training
   completion, finding closure rate). *Validation: dashboard reflects live status.*
8. **Operate incident response.** Run the 6-phase procedure; severity via the decision tree.
   *Validation: post-incident report within 5 business days of resolution.*

### MODE B — Audit the ISMS

1. **Establish the programme.** Set control risk ratings (Rule 6), derive the annual schedule
   with `isms_audit_scheduler.py`, confirm coverage of all Annex A controls across the cycle.
   *Validation: plan approved by management; all controls covered within the cycle.*
2. **Confirm auditor independence.** Apply Rule 1 *before* assignment, not after.
   *Validation: independence criteria documented for every assigned auditor.*
3. **Prepare.** Review policies, SoA, risk assessment, previous findings; issue the audit plan
   and interview schedule. *Validation: documentation received before the opening meeting.*
4. **Conduct.** Opening meeting → evidence collection (inquiry, observation, inspection,
   re-performance) → control verification (design + operation) → closing meeting.
   *Validation: every in-scope control assessed with documented evidence.*
5. **Report findings.** Classify Major / Minor / Observation / Good Practice; write the full
   finding record (evidence, risk impact, root cause, recommendation).
   *Validation: severity agreed with auditee at the closing meeting.*
6. **Track corrective action.** Auditee acknowledges → root cause analysis (10 days) → action
   plan with dates → implementation → auditor verifies effectiveness → closure with evidence.
   *Validation: root cause addressed and recurrence prevented, not just the symptom patched.*
7. **Support certification.** Stage 1 documentation pack, Stage 2 operational readiness, then the
   3-year surveillance/re-certification cycle (Rule 5).

---

## Output formats

| Deliverable | Format | Produced by |
|---|---|---|
| Risk register | Table: `Risk ID \| Asset \| Threat \| Vulnerability \| L \| I \| Inherent \| Control \| Residual \| Owner \| Status` | `risk_assessment.py` (`json`/`csv`/`markdown`) |
| Compliance / gap report | Markdown or JSON: summary, per-domain scores, priority findings, remediation with timelines | `compliance_checker.py` |
| Control status inventory | CSV: `control_id,name,priority,status` | `compliance_checker.py --inventory` |
| Audit plan | Markdown or JSON: quarterly schedule with control, risk, target date | `isms_audit_scheduler.py` |
| Finding record | Fixed template below | Written by hand in MODE B |
| SoA entry | Per control: ID, name, applicable Y/N, justification, status, description, evidence reference | Written by hand in MODE A |
| Incident post-mortem | Executive summary, timeline, root cause, impact, response effectiveness, recommendations table | `references/incident-response.md` |

**Finding record template:**

```
Finding ID: ISMS-[YEAR]-[NUMBER]
Control Reference: A.X.X - [Control Name]
Severity: [Major Nonconformity | Minor Nonconformity | Observation | Good Practice]

Evidence:
- [Specific evidence observed]
- [Records reviewed]
- [Interview statements]

Risk Impact:
- [Potential consequences if not addressed]

Root Cause:
- [Why the nonconformity occurred]

Recommendation:
- [Specific corrective action steps]
```

---

## Validation checkpoints

### Certification readiness

Before Stage 1:

- [ ] ISMS scope documented and approved
- [ ] Information security policy published and management-signed
- [ ] Risk assessment completed with documented methodology
- [ ] Risk treatment plan finalized
- [ ] Statement of Applicability finalized
- [ ] Internal audit conducted (past 12 months)
- [ ] Management review completed
- [ ] Nonconformities from internal audit addressed

Before Stage 2:

- [ ] All Stage 1 findings addressed
- [ ] ISMS operational for a minimum of 3 months
- [ ] Controls implemented and operational with evidence of effectiveness
- [ ] Staff trained and aware (records)
- [ ] Incidents logged and managed
- [ ] Access review documentation available
- [ ] Metrics collected for 3+ months

### Audit programme health

| KPI | Target |
|---|---|
| Audit plan completion | 100% of planned audits executed |
| Finding closure rate | > 90% within SLA |
| Major nonconformities | 0 at certification |
| Audit effectiveness | Security improvements implemented per cycle |

---

## Worked example

Scenario: assess and then audit a patient-data management system.

```bash
# MODE A — risk assessment for the EHR scope
python3 scripts/risk_assessment.py --scope "ehr-system" --template healthcare \
    --assets ehr_assets.csv --output risks.json
```

Sample risk register rows produced:

| Risk ID | Asset | Threat | L | I | Score | Level |
|---|---|---|---|---|---|---|
| R001 | Patient database | Patient data breach | 4 | 5 | 20 | Critical |
| R002 | Admin credentials | Credential theft | 5 | 5 | 25 | Critical |
| R003 | EHR application | Ransomware attack | 4 | 4 | 16 | High |

Treatments feed the SoA: R001 → A.8.24 cryptography, R002 → A.8.2 privileged access +
A.8.5 secure authentication, R003 → A.8.7 malware protection + A.8.13 backup.

```bash
# MODE A — control status and gaps
python3 scripts/compliance_checker.py --inventory --output controls.csv
# ...fill in status from implementation evidence...
python3 scripts/compliance_checker.py --standard iso27001 --controls-file controls.csv \
    --gap-analysis --output gaps.md
```

Sample output:

```
Total Controls | 93
Controls Assessed | 61
Implemented | 47
Partial | 6
Not Implemented | 8
Not Applicable | 12
Not Assessed | 32
Coverage | 65.6% of controls assessed
Compliance | 81.1% of assessed controls
```

Note that "Not Assessed 32" is reported as a **coverage gap** — the honest next action is to
gather evidence for those controls, not to score them.

```bash
# MODE B — derive the audit programme from the assessment
python3 scripts/isms_audit_scheduler.py --year 2026 --controls control_risks.csv \
    --format markdown --output audit_plan.md
```

The controls rated critical (A.8.2, A.8.5, A.8.8, A.8.15) land quarterly because they mitigate the
critical residual risks from the register — exactly the Rule 6 bridge.

---

## References

All references are self-contained copies under this skill's `references/` directory.

| File | Content | Source skill |
|---|---|---|
| `references/iso27001-controls.md` | Annex A control implementation guidance, evidence requirements, SoA structure | information-security-manager-iso27001 |
| `references/risk-assessment-guide.md` | Clause 6.1.2 methodology, asset classification, threat modeling (STRIDE, threat actors), 5×5 matrix, treatment options | information-security-manager-iso27001 |
| `references/incident-response.md` | 6-phase IR procedures, severity decision tree, escalation matrix, communication templates, recovery checklists, post-mortem template | information-security-manager-iso27001 |
| `references/audit-methodology.md` | Audit programme structure, pre-audit phase, evidence collection, interview protocol, finding classification, certification support — **with 2013→2022 numbering remapped** | isms-audit-expert |
| `references/security-control-testing.md` | Per-control test procedures and evidence requirements across A.5–A.8 | isms-audit-expert |
| `references/cloud-security-audit.md` | Shared responsibility model, provider certification verification, AWS/Azure configuration checklists, key management | isms-audit-expert |

---

## Confidence & unverified claims

**High confidence.**

- ISO 27001:2022 Annex A contains 93 controls across 4 themes (A.5 = 37, A.6 = 8, A.7 = 14,
  A.8 = 34). Consistent across both skills and verifiable against the standard.
- ISO 27001 does not mandate a specific risk formula or matrix (Rule 3); it requires a defined,
  documented, repeatable process.
- Auditor independence is a hard requirement, not a preference (Rule 1).
- ISO 27001 certificates run on a 3-year surveillance/re-certification cycle (Rule 5).
- The 2013 control references in the audit methodology are stale (Rule 2).

**Medium confidence.**

- The exact official English titles of all 93 Annex A controls. The web search returned no live
  sources; the list in `compliance_checker.py` was written from domain knowledge and
  cross-checked, and the titles for the previously-included 54 controls match the source skill.
  Titles are used for reporting and triage only — control IDs are the authoritative key. Before
  producing a certification-grade SoA, verify titles against the purchased ISO/IEC 27002:2022
  text.
- The treatment timelines (Critical = 7 days, High = 30 days, Medium = 90 days) and the audit
  SLAs (Major = 30 days, Minor = 90 days) are practical conventions, not standard-mandated
  values. They should be reconciled with the organization's own documented criteria.
- The residual-risk formula `Inherent × (1 − Control Effectiveness)` and the control
  effectiveness bands are a simplification useful for prioritization; the script applies the
  reduction to likelihood only (impact is unchanged), which is the more defensible of the two
  readings. Do not present either as an ISO requirement.
- The `priority` field on each control in `compliance_checker.py` is a local urgency heuristic
  for gap triage and audit scheduling, not a field defined by the standard.

**Low confidence / explicitly not claimed.**

- Sample asset and threat catalogs generated by `risk_assessment.py` without a user-supplied
  `--assets` file are **demonstrative scaffolding**, not an assessment of any real environment.
  Always label them as such.
- The healthcare notification timelines (HIPAA 60 days, GDPR 72 hours) are carried over from the
  source skill and are directionally right, but notification obligations are fact- and
  jurisdiction-specific — confirm against current law before advising a client.
- No claim is made that this skill substitutes for the purchased standard text, a certified lead
  auditor, or legal counsel.

---

## Changes made during the merge

For reviewers of the consolidation:

1. **`compliance_checker.py`** — control catalog extended from 54 to all 93 Annex A controls;
   fabricated randomized status replaced with explicit `not_assessed`; added
   `not_applicable` handling, coverage vs. compliance split, an `--inventory` mode, and a warning
   banner when no evidence is supplied; removed the broken `--standard hipaa` option; remediation
   guidance expanded.
2. **`risk_assessment.py`** — output format now inferred from the `--output` extension when
   `--format` is omitted, so `--output risks.json` no longer silently writes markdown.
3. **`references/audit-methodology.md`** — 2013 control references remapped to 2022 (Rule 2) with
   a numbering note; medium-risk audit frequency reconciled with the canonical 4-tier scheme
   (Rule 4); example risk areas re-captioned with control IDs.
4. **`references/audit-methodology.md`** renamed from `iso27001-audit-methodology.md` to drop the
   redundant prefix; all other reference filenames unchanged.
5. No file under `/root/.claude/skills` was modified or deleted.
