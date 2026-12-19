---
name: qms-document-control
description: Medical-device QMS document control system design and management. Use when designing or fixing document control — document numbering conventions, version/revision control, review-and-approval workflows, change control, Document Master List, distribution and obsolete-document control, record retention, or FDA 21 CFR Part 11 electronic record/e-signature compliance. Triggers on document control, document numbering, version control, change control, document approval, electronic signature, 21 CFR Part 11, audit trail, document lifecycle, controlled document, Document Master List, record retention, controlled print, obsolete documents.
version: 2.0.0
category: business
domain: medical-device-quality
source-members:
  - quality-documentation-manager
license: MIT
---

# QMS Document Control

Document control system design and management for ISO 13485-compliant quality
management systems: numbering conventions, review and approval workflows, change
control, distribution, and FDA 21 CFR Part 11 electronic record and signature
compliance.

> **Scope note.** This skill owns the *canonical* document-control conventions
> (numbering, prefixes, review cadence, approval matrix). The sibling skills
> `qms-implementation` (ISO 13485 system build-out) and `qms-governance`
> (management review / QMR oversight) defer to the conventions defined here so a
> single organization never carries two conflicting numbering schemes. See
> [Cross-family conventions](#cross-family-conventions-canonical) below.

---

## When to Use

Use this skill when the user needs to:

- Design a document control system from scratch, or repair one that failed an audit
- Define document numbering, prefixes, and revision conventions
- Build or fix a review-and-approval workflow (reviewers, approvers, signatures)
- Stand up change control with classification, impact assessment, and history
- Control distribution: master list, controlled print, uncontrolled copies, obsolete removal
- Set record retention periods and disposal procedure
- Achieve or assess 21 CFR Part 11 compliance for an eQMS/DMS (audit trail, e-signatures)
- Prepare document-control evidence for an internal or external audit

**Do not use for:** whole-QMS implementation and clause mapping (use
`qms-implementation`), management review leadership and quality KPI governance
(use `qms-governance`), or CAPA system management (use a CAPA skill). Document
control is the *system* that governs documents; those skills are its customers.

---

## Cross-Family Conventions (Canonical)

These conventions are the single source of truth shared with `qms-implementation`
and `qms-governance`. They were consolidated from three overlapping skills that
previously disagreed; the resolution rationale is recorded in
[Conflict resolutions](#conflict-resolutions) so auditors and implementers can
see *why* the convention is what it is.

### Numbering format

```
PREFIX-AREA-SEQUENCE-REVISION
SOP-02-001-01
 │    │   │    └─ 2-digit integer revision, incremented on every approved change
 │    │   └────── 3-4 digit sequence within the area
 │    └────────── 2-digit functional area code
 └────────────── 2-3 letter document type prefix
```

**Revision rule (canonical):** the revision designator is a plain integer that
increments on *every approved change* — `01 → 02 → 03`. Change severity
(Administrative / Minor / Major / Emergency) is recorded as a field in the change
history and drives the approval level, but is **never encoded in the number**.
Draft iterations use a separate draft label (`Draft 1`, `Draft 2`) and never
receive a revision number until approval.

### Document type prefixes

| Prefix | Document Type | Typical Content | Required Approvers |
|--------|---------------|-----------------|--------------------|
| QM | Quality Manual | QMS scope, policy, process interactions | Management Representative + CEO |
| POL | Policy | Policy statements | Department Head + QA |
| SOP | Standard Operating Procedure | Process-level procedures | Process Owner + QA |
| WI | Work Instruction | Task-level step-by-step | Supervisor + QA |
| TF | Template/Form | Controlled forms and records | Process Owner + QA |
| SPEC | Specification | Product/process specifications | Engineering + QA |
| PLN | Plan | Project and quality plans | Plan sponsor + QA |
| RPT | Report | Technical and quality reports | Author manager + QA |

### Area codes

| Code | Functional Area | Examples |
|------|-----------------|----------|
| 01 | Quality Management | QMS procedures, management review, internal audit |
| 02 | Document Control | Document control, master list, change control |
| 03 | Human Resources & Training | Training, competency |
| 04 | Design & Development | Design control |
| 05 | Purchasing | Supplier management |
| 06 | Production | Manufacturing procedures |
| 07 | Quality Control | Inspection, testing |
| 08 | CAPA | Corrective and preventive actions |
| 09 | Risk Management | ISO 14971 processes |
| 10 | Regulatory Affairs | Submissions, compliance |

### Periodic review schedule

| Document Type | Review Frequency | Trigger for Unscheduled Review |
|---------------|------------------|--------------------------------|
| Quality Manual / Policy | Annual | Organizational change |
| SOP | Annual (biennial acceptable where justified in the procedure) | Audit finding, regulation change |
| Work Instruction | 2 years | Process change |
| Specification | As needed, or with product change | Product change |
| Template/Form | 2–3 years | User feedback |

> **Compliance note:** ISO 13485 requires documents to be reviewed at *defined
> intervals*; it does not prescribe the calendar interval. The frequencies above
> are organizational policy — set them, justify them, and state them in your
> document control procedure so an auditor can verify you do what you say.

---

## Modes / Frameworks

| Mode | Origin | Use it when |
|------|--------|-------------|
| **Lifecycle & workflow mode** | quality-documentation-manager | Building the draft→obsolete pipeline and the master list that tracks it |
| **Change-control mode** | quality-documentation-manager | A change request needs classification, impact assessment, and approval routing |
| **21 CFR Part 11 mode** | quality-documentation-manager | An eQMS/DMS must hold regulated records or apply electronic signatures |
| **Validation-tool mode** | `scripts/document_validator.py` | Checking a document's metadata against the conventions above before release |

---

## Step-by-Step Procedure

### 1. Document control workflow (creation → effective)

1. Assign document number per the [numbering format](#numbering-format)
2. Create the document using the controlled template for its type
3. Route for review to the required reviewers (see prefixes table)
4. Address every review comment and record its disposition
5. Obtain the required approval signatures (name, signature, date, role)
6. Assign effective date and distribute
7. Update the Document Master List
8. **Validation:** document is accessible at the point of use; all obsolete
   versions are removed from active use areas

### 2. Document lifecycle stages

| Stage | Definition | Actions Required |
|-------|------------|------------------|
| Draft | Under creation or revision | Author editing; not for use |
| Review | Circulated for review | Reviewers provide feedback |
| Approved | All signatures obtained | Ready for training/distribution |
| Effective | Training complete, released | Available for use |
| Superseded | Replaced by newer revision | Remove from active use |
| Obsolete | No longer applicable | Archive per retention schedule |

Status indicators: "DRAFT" watermark on drafts, approval signature block on
approved, effective date in the header once effective, "OBSOLETE" stamp across
all pages when retired.

### 3. Review and approval

- Reviewers return comments within the review period (5–10 business days)
- Every comment gets a documented disposition:

| Disposition | Action Required |
|-------------|-----------------|
| Accept | Incorporate comment as written |
| Accept with modification | Incorporate with changes; document rationale |
| Reject | Do not incorporate; document justification |
| Defer | Address in a future revision; document reason |

- Keep a Review Comment Log: section, line/paragraph, comment, disposition,
  response — this is audit evidence that review actually happened.

### 4. Change control

1. Identify the need for a document change
2. Complete the Change Request Form with justification
3. Document Control assigns a change number and logs the request
4. Route to reviewers for impact assessment
5. Obtain approvals based on change classification
6. Author implements the approved changes
7. Increment the revision number and update change history
8. **Validation:** changes match the approved scope; change history is complete

**Change classification (drives approval level, not the revision number):**

| Class | Definition | Approval Level | Examples |
|-------|------------|----------------|----------|
| Administrative | No impact on content meaning | Document Control | Typos, formatting, references |
| Minor | Limited content change, no process impact | Process Owner + QA | Clarifications, minor additions |
| Major | Significant content change, process impact | Full review cycle | New requirements, process changes |
| Emergency | Urgent change for safety/compliance | Expedited approval + retrospective review | Safety issues, regulatory mandates |

**Impact assessment checklist** — Training (retraining needed? who?), Equipment,
Validation (revalidation?), Regulatory (filings affected?), Other documents
(which need updating?), Records (which are affected?).

**Change history** lives in every document:

```
| Revision | Date | Description of Change | Author | Approver |
|----------|------|----------------------|--------|----------|
| 01 | YYYY-MM-DD | Initial release | [Name] | [Name] |
| 02 | YYYY-MM-DD | [Change description] | [Name] | [Name] |
```

### 5. Distribution and access control

| Method | Use Case | Control Mechanism |
|--------|----------|-------------------|
| Electronic (DMS) | Primary method | Access permissions |
| Controlled print | Manufacturing floor | Signature log |
| Uncontrolled copy | External distribution | Watermark "UNCONTROLLED" |
| Reference copy | Training/archive | Watermark "REFERENCE ONLY" |

Access levels: Read → Print → Review → Author → Approve → Admin.

**Obsolete-document control:** mark OBSOLETE in the DMS → notify copy holders →
collect and destroy controlled prints → update the master list → archive the
master copy per retention → validate no obsolete copies remain in active use.

### 6. Document Master List

Required fields: document number, title, current revision, effective date,
status, process owner, next review date, category, storage location. Update
within 24 hours of any status change; review quarterly for accuracy; audit
annually for completeness.

### 7. Record retention

| Record Type | Minimum Retention | Basis |
|-------------|-------------------|-------|
| Device Master Record (DMR) | Life of device + 2 years | 21 CFR 820.181 |
| Device History Record (DHR) | Life of device + 2 years | 21 CFR 820.184 |
| Design History File (DHF) | Life of device + 2 years | 21 CFR 820.30 |
| Complaint Records | Life of device + 2 years | 21 CFR 820.198 |
| Quality Records | 2 years beyond device discontinuation | ISO 13485 |
| Training Records | Employment + 3 years | Best practice |
| Audit Records | 7 years | Best practice |
| CAPA Records | 7 years | Best practice |
| Calibration Records | Equipment life + 2 years | Best practice |
| Supplier Records | Life of relationship + 3 years | Best practice |

Disposal: verify retention expired → check for legal holds → obtain disposal
authorization → secure destruction (shred paper, wipe electronic) → document in
the Disposal Log.

---

## 21 CFR Part 11 Compliance

### Scope

Part 11 governs *how* FDA predicate-rule records are maintained when electronic.
It creates no new record requirements.

| Applies To | Does Not Apply To |
|------------|-------------------|
| Records required by FDA regulations | Paper records |
| Records submitted to FDA | Internal documents not required by regulation |
| Electronic signatures on required records | General email communication |
| Systems creating/maintaining regulated records | Non-regulated systems |

### Electronic record controls (§11.10)

Validate the system for accuracy and reliability · generate accurate, complete,
human-readable copies · protect records throughout the retention period · limit
access to authorized individuals · maintain a secure, computer-generated,
time-stamped audit trail · enforce operational sequencing · run authority checks
· train personnel · hold written policies and accountability.

**Audit trail:** secure (users cannot modify it), computer-generated,
time-stamped, independent of application data, retains original values on
modification, captures who/what/when, and the reason for change where the
predicate rule requires it. Captures record creation, modification (old + new
value), deletion, login/logout, signature application, and failed access.

### Electronic signatures (§11.50, §11.100, §11.200, §11.70)

- Unique to an individual; never shared or reused; identity verified before assignment
- Non-biometric signatures use **at least two distinct components** (user ID +
  password) at first signing; at least one component within a controlled session
  for subsequent signings
- **Signature manifestation** must display printed name, date and time, and the
  meaning of the signature (e.g. "Approved for Release")
- Signatures are **linked to the record** — they cannot be excised, copied, or
  transferred (§11.70)
- The organization certifies to FDA that e-signatures are legally binding (§11.100(c))

### System controls checklist

- [ ] Unique user ID per person; not shared or reassigned
- [ ] Account lockout after failed attempts; session timeout on inactivity
- [ ] Role-based access control; encryption in transit and at rest
- [ ] All record creation and modification logged with old/new values
- [ ] Signature workflow enforced before release
- [ ] Backup and tested recovery
- [ ] System validated for intended use, with change control on changes

> The specific password length / expiry / lockout numbers many guides quote are
> *organizational policy examples*, not Part 11 requirements. Modern practice
> (NIST SP 800-63B) has moved away from forced periodic password rotation —
> set your policy deliberately and document the rationale. See
> [Confidence & unverified claims](#confidence--unverified-claims).

---

## Tools

### Document validator

```bash
# Validate a document's metadata against the conventions in this skill
python scripts/document_validator.py --doc document.json

# Interactive mode
python scripts/document_validator.py --interactive

# JSON output for integration
python scripts/document_validator.py --doc document.json --output json

# Generate a sample document to see the expected input shape
python scripts/document_validator.py --sample > sample_doc.json
```

Validates numbering-convention compliance, title and status requirements, date
validation (effective / review due), approval requirements by document type,
change-history completeness, and Part 11 controls (audit trail, signature
components).

**Sample input:**

```json
{
  "number": "SOP-02-001",
  "title": "Document Control Procedure",
  "doc_type": "SOP",
  "revision": "03",
  "status": "Effective",
  "effective_date": "2026-01-15",
  "review_date": "2027-01-15",
  "author": "J. Smith",
  "approver": "M. Jones",
  "change_history": [
    {"revision": "01", "date": "2024-01-01", "description": "Initial release"},
    {"revision": "02", "date": "2025-01-15", "description": "Updated workflow"},
    {"revision": "03", "date": "2026-01-15", "description": "Added e-signature requirements"}
  ],
  "has_audit_trail": true,
  "has_electronic_signature": true,
  "signature_components": 2
}
```

### Document version control

```bash
python scripts/document_version_control.py --help
```

Tracks revision history and change records per document.

### References

| Document | Content |
|----------|---------|
| `references/document-control-procedures.md` | Numbering detail, lifecycle, review/approval workflow, change control, distribution and access control, retention, master list |
| `references/21cfr11-compliance-guide.md` | Part 11 scope, §11.10/11.50/11.100/11.200 requirements, system controls, validation approach, gap-assessment template, common FDA deficiencies |

---

## Document Control Metrics

| Metric | Target | Calculation |
|--------|--------|-------------|
| Document cycle time | < 30 days | Average days from draft to effective |
| Review completion rate | > 95% | Reviews completed on time / total reviews |
| Change request backlog | < 10 | Open change requests at month end |
| Overdue review rate | < 5% | Documents past review date / total effective |
| Audit finding rate | < 2 per audit | Document-control findings per internal audit |

---

## Conflict Resolutions

These conflicts were found across the three QMS skills and resolved here. All
are **condition-true** resolutions rather than one-side-wins where noted.

1. **Revision designator: letter vs number.** One member showed `SOP-02-001-A`
   (letter) while its own change-history examples used `Rev 01 → Rev 02`
   (number), and a sibling used `SOP-02-001-01`. **Resolution (high
   confidence):** canonical is the integer revision, incremented on every
   approved change, with severity recorded in change history only. Letters do
   not scale past 26 revisions and cannot express sub-classes without
   ambiguous `01.1`/`01a` suffixes; the integer scheme is also what mainstream
   eQMS platforms emit.
2. **Prefix set: 6 vs 8 prefixes.** Members carried 6 (`QM, SOP, WI, TF, SPEC,
   PLN`), 6 (`QM, POL, SOP, WI, TF, SPEC`), and 8 (adding `POL`, `RPT`)
   respectively. **Resolution (high confidence):** adopt the 8-prefix superset
   — it is the most complete and comes from the document-control specialist.
3. **Area codes: 8 vs 10.** One member's area 03 was "Training", another's "Human
   Resources"; only one had 09 Risk Management and 10 Regulatory Affairs.
   **Resolution (high confidence):** adopt the 10-code set, labelling 03
   "Human Resources & Training" so both readings are covered.
4. **Review frequency.** Members disagreed (SOP: 2-yearly vs annual; Quality
   Manual: 3-yearly vs annual; Forms: 3-yearly vs 2-yearly). **Resolution
   (high confidence):** neither is mandated by the standard — the organization
   defines and justifies the interval. Defaults are set to the more
   conservative annual cadence for QM/POL/SOP, with a documented biennial
   option for SOPs whose content is demonstrably stable.
5. **TF (Template/Form) approval authority.** One member required QA approval;
   the other listed Process Owner only. **Resolution (medium confidence):**
   QA approval is retained — forms capture quality records, and QA sign-off is
   the safer default and common practice. The procedure may document a
   delegation if the organization chooses otherwise.
6. **Cross-skill mislabel.** A sibling's integration table described this skill
   as covering "DHF, DMR, DHR management." That is inaccurate — DHF/DMR/DHR
   *retention periods* live here and in `qms-implementation`; the design-history
   / device-master / device-history *file content* is a design-control concern.
   **Resolution (high confidence):** the mislabel is dropped.

---

## Confidence & Unverified Claims

**High confidence.** The workflows, tables, and templates in this skill are
internally consistent and consistent with the sibling QMS skills after the
resolutions above. The Part 11 requirement structure (§11.10 records, §11.50
manifestation, §11.70 linking, §11.100 certification, §11.200 components)
reflects the regulation's stable architecture.

**Medium confidence — verify before external use.**

- **FDA QMSR.** FDA's Quality Management System Regulation amended 21 CFR 820 to
  incorporate ISO 13485 by reference (final rule published 2024, stated
  effective date February 2026). If you operate under US FDA oversight, verify
  the current effective status and language of 21 CFR 820 and how it maps to
  your ISO 13485 documentation before relying on the QSR clause numbers in the
  retention table. This skill does not assert a specific effective status.
- **Retention periods labelled "Best practice"** (training, audit, CAPA,
  calibration, supplier) are conventions, not regulatory minimums. Confirm
  against your jurisdiction and customer contracts.
- **Password / session control specifics** are policy examples, not Part 11
  mandates (see the note above).

**Low confidence / unverifiable in this environment.** The KPI targets
(cycle time, backlog, finding rate) are operational goals, not benchmarks with
an external source — treat them as starting defaults to calibrate against your
own baseline.
