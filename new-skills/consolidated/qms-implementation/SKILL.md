---
name: qms-implementation
description: ISO 13485:2016 Quality Management System implementation and maintenance for medical device organizations. Gap analysis and implementation roadmap, quality manual, mandatory documented procedures, internal audit program, process validation (IQ/OQ/PQ), supplier qualification, record retention, and certification support. Use when building a QMS from scratch, preparing for an ISO 13485 audit, mapping clauses to controls, planning internal audits, validating special processes, or qualifying suppliers. Triggers on ISO 13485, QMS implementation, quality management system, internal audit, quality manual, CAPA process, process validation, design control, supplier qualification, quality records, gap analysis, IQ OQ PQ, certification audit.
version: 2.0.0
category: business
domain: medical-device-quality
source-members:
  - quality-manager-qms-iso13485
license: MIT
---

# QMS Implementation — ISO 13485:2016

ISO 13485:2016 quality management system implementation, maintenance, and
certification support for medical device organizations: gap analysis, quality
manual, documented procedures, internal audits, process validation, and supplier
qualification.

> **Scope note.** This skill builds the QMS. It defers to `qms-document-control`
> for the canonical document-control conventions (numbering, prefixes, review
> cadence, approval matrix) and to `qms-governance` for management review and
> quality KPI governance, so all three skills describe one consistent system
> rather than three competing ones.

---

## When to Use

- Implement an ISO 13485:2016 QMS from gap analysis through certification
- Build or revise the Quality Manual (scope, exclusions, process interactions)
- Establish the mandatory documented procedures and their records
- Plan and execute an internal audit program (Clause 8.2.4)
- Validate a special process (sterilization, sealing, welding, software) per
  Clause 7.5.6
- Qualify and monitor suppliers per Clause 7.4
- Decide which clauses may be excluded and how to justify it (Clause 4.2.2)
- Prepare for a certification or surveillance audit

**Do not use for:** management review leadership or quality KPI governance
(`qms-governance`), or document-control system mechanics and Part 11
compliance (`qms-document-control`).

---

## Modes / Frameworks

| Mode | Origin | Use it when |
|------|--------|-------------|
| **Gap-analysis mode** | quality-manager-qms-iso13485 | Standing up a QMS: current state vs required state, prioritized roadmap |
| **Document-control mode** | quality-manager-qms-iso13485 | Numbering, review and change control during build-out (defers to `qms-document-control`) |
| **Internal-audit mode** | quality-manager-qms-iso13485 | Annual audit program and individual audit execution |
| **Process-validation mode** | quality-manager-qms-iso13485 | IQ/OQ/PQ for special processes |
| **Supplier-qualification mode** | quality-manager-qms-iso13485 | Categorizing, evaluating, scoring, and monitoring suppliers |
| **Checklist mode** | `scripts/qms_audit_checklist.py` | Generating clause- or process-specific audit checklists |

---

## Step-by-Step Procedures

### QMS implementation (gap analysis → certification)

1. Conduct a gap analysis against ISO 13485:2016 requirements
2. Document current state vs required state for each clause
3. Prioritize gaps by regulatory criticality, risk to product safety, and
   resource requirements
4. Develop an implementation roadmap with milestones
5. Establish the Quality Manual per Clause 4.2.2: QMS scope with justified
   exclusions, process interactions, and procedure references
6. Create the required documented procedures (see the mandatory list below)
7. Deploy the processes with training
8. **Validation:** gap analysis complete; Quality Manual approved; all required
   procedures documented and trained

Use the Gap Analysis Matrix template in `references/qms-process-templates.md`
to record clause-by-clause current state, gaps, priority, and actions.

**QMS document structure:**

| Level | Document Type | Example |
|-------|---------------|---------|
| 1 | Quality Manual | QM-001 |
| 2 | Procedures | SOP-02-001 |
| 3 | Work Instructions | WI-06-012 |
| 4 | Records | Training records |

> Numbering follows the canonical convention in `qms-document-control`:
> `PREFIX-AREA-SEQUENCE-REVISION` (e.g. `SOP-02-001-01`), revision incremented
> as a plain integer on every approved change, severity recorded in change
> history.

### Mandatory documented procedures

| Procedure | Clause | Key Elements |
|-----------|--------|--------------|
| Document Control | 4.2.3 | Approval, distribution, obsolete control |
| Record Control | 4.2.4 | Identification, retention, disposal |
| Internal Audit | 8.2.4 | Program, auditor qualification, reporting |
| Control of Nonconforming Product | 8.3 | Identification, segregation, disposition |
| Corrective Action | 8.5.2 | Root cause, implementation, verification |
| Preventive Action | 8.5.3 | Risk identification, implementation |

### Internal audit program (Clause 8.2.4)

**Annual program:**

1. Identify the processes and areas requiring audit coverage
2. Assess risk factors for audit frequency: previous findings, regulatory
   changes, process changes, complaint trends
3. Assign qualified auditors who are independent of the area being audited
4. Develop the annual audit schedule
5. Obtain management approval
6. Communicate the schedule to process owners
7. Track completion and reschedule as needed
8. **Validation:** all processes covered; auditors qualified and independent;
   schedule approved

**Individual audit:**

1. Prepare the audit plan (scope, criteria, schedule)
2. Notify the auditee at least 1 week prior
3. Review procedures and previous audit results
4. Prepare the audit checklist
5. Conduct the opening meeting
6. Collect evidence via document review, record sampling, process observation,
   and personnel interviews
7. Classify findings
8. Conduct the closing meeting
9. Issue the audit report within 5 business days
10. **Validation:** all checklist items addressed; findings supported by
    evidence; report distributed

**Auditor qualification:** ISO 13485 awareness + auditor training, minimum one
audit as observer, independence from the audited area, and competence in the
audited process.

**Finding classification:**

| Classification | Criteria | Response Time |
|----------------|----------|---------------|
| Major NC | System absence, total breakdown, regulatory violation | 30 days to CAPA |
| Minor NC | Single instance, partial compliance | 60 days to CAPA |
| Observation | Potential risk, improvement opportunity | Track in the next audit |

### Process validation (Clause 7.5.6)

1. Identify processes requiring validation — output cannot be verified by
   inspection, deficiencies appear only in use (sterilization, welding, sealing,
   software)
2. Form the validation team with subject-matter experts
3. Write the validation protocol: process description and parameters, equipment
   and materials, acceptance criteria, statistical approach
4. **IQ** — verify the equipment is installed correctly and document the
   specifications
5. **OQ** — test parameter ranges and verify process control
6. **PQ** — run production conditions and verify output meets requirements
7. Write the validation report with conclusions
8. **Validation:** IQ/OQ/PQ complete; acceptance criteria met; report approved

**Revalidation triggers:** equipment change (assess impact, revalidate affected
phases) · parameter change (OQ and PQ minimum) · material change (assess impact,
PQ minimum) · process failure (full revalidation) · periodic (per validation
schedule, typically 3 years).

**Special process examples:**

| Process | Validation Standard | Critical Parameters |
|---------|--------------------|--------------------|
| EO sterilization | ISO 11135 | Temperature, humidity, EO concentration, time |
| Steam sterilization | ISO 17665 | Temperature, pressure, time |
| Radiation sterilization | ISO 11137 | Dose, dose uniformity |
| Sealing | Internal | Temperature, pressure, dwell time |
| Welding | ISO 11607 | Heat, pressure, speed |

### Supplier qualification (Clause 7.4)

1. Identify the supplier category: **A — Critical** (affects safety/performance),
   **B — Major** (affects quality), **C — Minor** (indirect impact)
2. Request supplier information: quality certifications, product specifications,
   quality history
3. Evaluate: quality system, technical capability, quality history, financial
   stability
4. For Category A: conduct an on-site audit and require a quality agreement
5. Calculate the qualification score
6. Decide: **> 80 approved · 60–80 conditional approval · < 60 not approved**
7. Add to the Approved Supplier List
8. **Validation:** evaluation criteria scored; records complete; supplier
   categorized

**Scoring:** Quality System 30% (ISO 13485 = 30, ISO 9001 = 20, documented = 10,
none = 0) · Quality History 25% (reject rate < 1% = 25, 1–3% = 15, > 3% = 0) ·
Delivery 20% (on-time > 95% = 20, 90–95% = 10, < 90% = 0) · Technical Capability
15% (Exceeds 15 / Meets 10 / Marginal 5) · Financial Stability 10% (Strong 10 /
Adequate 5 / Questionable 0).

**Category requirements:** A — on-site audit, annual review, quality agreement ·
B — questionnaire, semi-annual review, quality requirements · C — assessment,
issue-based, standard terms.

**Performance metrics:** accept rate > 98% · on-time delivery > 95% · issue
response < 5 days · documentation (complete CoCs) 100%.

---

## QMS Process Reference

For clause-by-clause requirements and audit questions, see
`references/iso13485-clause-requirements.md` (Clauses 4 through 8).

### Record retention

| Record Type | Minimum Retention | Regulatory Basis |
|-------------|-------------------|------------------|
| Device Master Record | Life of device + 2 years | 21 CFR 820.181 |
| Device History Record | Life of device + 2 years | 21 CFR 820.184 |
| Design History File | Life of device + 2 years | 21 CFR 820.30 |
| Complaint Records | Life of device + 2 years | 21 CFR 820.198 |
| Training Records | Employment + 3 years | Best practice |
| Audit Records | 7 years | Best practice |
| CAPA Records | 7 years | Best practice |
| Calibration Records | Equipment life + 2 years | Best practice |

### Management review inputs (Clause 5.6.2)

Audit results (QA Manager) · customer feedback (Customer Quality) · process
performance (Process Owners) · product conformity (QC Manager) · CAPA status
(CAPA Officer) · previous actions (QMR) · changes affecting the QMS (RA
Manager) · recommendations (all managers). For running the review itself, use
`qms-governance`.

---

## Decision Frameworks

### Exclusion justification (Clause 4.2.2)

| Clause | Permissible Exclusion | Justification Required |
|--------|----------------------|------------------------|
| 6.4.2 | Contamination control | Product not affected by contamination |
| 7.3 | Design and development | Organization does not design products |
| 7.5.2 | Product cleanliness | No cleanliness requirements |
| 7.5.3 | Installation | No installation activities |
| 7.5.4 | Servicing | No servicing activities |
| 7.5.5 | Sterile products | No sterile products |

Exclusions must be *justified* and *documented* in the Quality Manual; an
unjustified or inaccurate exclusion is a common audit finding.

### Nonconformity disposition

```
Nonconforming product identified
        │
   Can it be reworked? ── No ──► Can it be used as is?
        │        Yes                │
       Yes       │            Yes──┴──No
        │        ▼             │       │
   Rework procedure          Concession   Scrap or
   available?                approval      return to
     │    Yes                 needed?      supplier
    Yes─┴─No                   │
     │    │               Yes─┴─No
  Rework  Create             │    │
  per SOP rework          Customer  Use as is
          procedure       approval   with MRB approval
```

### CAPA initiation criteria

| Source | Automatic CAPA | Evaluate for CAPA |
|--------|----------------|-------------------|
| Customer complaint | Safety-related | All others |
| External audit | Major NC | Minor NC |
| Internal audit | Major NC | Repeat minor NC |
| Product nonconformity | Field failure | Trend exceeds threshold |
| Process deviation | Safety impact | Repeated deviations |

---

## Tools

### Audit checklist generator

```bash
python scripts/qms_audit_checklist.py --clause 7.3                    # clause-specific checklist
python scripts/qms_audit_checklist.py --process design-control        # process-based checklist
python scripts/qms_audit_checklist.py --audit-type system             # full system audit
python scripts/qms_audit_checklist.py --interactive                   # guided selection
python scripts/qms_audit_checklist.py --clause 8.2.4 --output json
```

### References

| Document | Content |
|----------|---------|
| `references/iso13485-clause-requirements.md` | Detailed requirements and audit questions for every ISO 13485:2016 clause |
| `references/qms-process-templates.md` | Ready-to-use templates: gap analysis, audit program/plan/checklist/report, CAPA, supplier, training, nonconformity |

### Templates included in `qms-process-templates.md`

Document Master List · Document Change Request · Document Review Record ·
Annual Audit Schedule · Audit Plan · Audit Checklist · Audit Report · CAPA
Request Form · Root Cause Analysis Record · CAPA Action Plan · CAPA
Effectiveness Verification · Approved Supplier List · Supplier Evaluation Form
· Supplier Performance Scorecard · Training Record · Training Attendance ·
Nonconformity Report · Material Review Board Record.

---

## Related Skills

| Skill | Integration Point |
|-------|-------------------|
| `qms-document-control` | Owns the numbering, review-cadence, and approval conventions used by every document created here |
| `qms-governance` | Management review, quality objectives, KPIs, regulatory oversight |
| CAPA skill | CAPA system management; the initiation criteria above hand off to it |
| Risk management skill (ISO 14971) | Risk management integration — area code 09 |

---

## Conflict Resolutions

1. **Document numbering.** This member originally used
   `[TYPE]-[AREA]-[SEQUENCE]-[REV]` with an 8-area code list and `POL` but no
   `PLN`, while `qms-document-control` carried a competing letter-revision
   scheme and a 10-area list. **Resolution (high confidence):** the canonical
   convention in `qms-document-control` wins everywhere — integer revision, the
   8-prefix set, and the 10-area codes. This skill's examples were updated to
   match (e.g. `SOP-02-001-01`). Both schemes are *valid* in the sense that the
   standard does not prescribe one; the reason to unify is that an organization
   running both simultaneously produces duplicate numbers and auditor
   confusion.
2. **Document review frequency.** This member specified annual review for
   Quality Manual/Procedures and 2 years for WI/Forms; the sibling
   document-control skill specified different intervals. **Resolution (high
   confidence):** the standard does not set intervals, so the conservative
   defaults in `qms-document-control` are adopted (QM/POL/SOP annual, WI 2
   years) with a documented biennial option for stable SOPs.
3. **TF approval authority.** This member listed Process Owner only for
   Template/Form approval; the canonical matrix requires QA. **Resolution
   (medium confidence):** QA approval retained — see `qms-document-control`.
4. **Inaccurate cross-skill label.** This member described
   `qms-document-control` as handling "DHF, DMR, DHR management." **Resolution
   (high confidence):** corrected. DHF/DMR/DHR *retention* is defined here and
   in `qms-document-control`; their *content* is a design-control concern.

---

## Confidence & Unverified Claims

**High confidence.** The clause mapping (4.2.3 document control, 4.2.4 records,
5.6 management review, 7.4 purchasing, 7.5.6 process validation, 8.2.4 internal
audit, 8.3 nonconforming product, 8.5.2/8.5.2 CAPA), the mandatory-procedure
list, and the IQ/OQ/PQ structure are stable, well-established ISO 13485:2016
content. The supplier scoring weights and audit-finding response times are
conventional practice.

**Medium confidence — verify before external use.**

- **Validation standards for special processes** (ISO 11135 EO, ISO 17665 steam,
  ISO 11137 radiation, ISO 11607 welding/sealing packaging): these are the
  correct standard *numbers* for the sterilization/packaging standards family,
  but verify the current edition and whether the "welding" label for ISO 11607
  applies to your process — ISO 11607 covers packaging for terminally
  sterilized medical devices, and the member's table labelled it "Welding,"
  which is a loose characterization. Confirm against the current edition before
  writing a validation protocol.
- **FDA QMSR transition.** If you operate under US FDA oversight, 21 CFR 820
  was amended to incorporate ISO 13485 by reference (final rule published 2024,
  stated effective date February 2026). Verify the current effective status and
  clause crosswalk before an FDA-facing submission. This skill does not assert a
  specific effective status.
- **Retention periods labelled "Best practice"** are conventions, not
  regulatory minimums.

**Low confidence / unverifiable.** The supplier score thresholds (> 80 / 60–80 /
< 60), the "typically 3 years" periodic revalidation interval, and the 30/60-day
finding response windows are operational defaults with no external source —
calibrate to your organization's procedures and risk class.
