---
name: compliance-internal-audit
description: >-
  Run internal compliance audits of a medical-device Quality Management System
  (ISO 13485:2016) end to end — risk-based audit programme planning, auditor
  independence checks, clause-by-clause evidence collection, Major/Minor/Observation
  finding classification, CAPA necessity determination and closure verification,
  external-audit readiness and mock audits, plus audit-programme metrics. Use when
  the user asks to plan or schedule internal audits, build an audit checklist,
  conduct an internal audit, write or classify an audit finding (major / minor /
  observation / nonconformity), verify CAPA effectiveness, close findings, prepare
  for a certification-body / Notified Body / FDA QMSR inspection, run a mock audit,
  or measure audit-programme performance. Triggers: internal audit, ISO 13485
  audit, QMS audit, audit planning, audit schedule, audit checklist, audit finding,
  nonconformity classification, finding severity, CAPA verification, effectiveness
  verification, audit closure, auditor independence, external audit prep, mock
  audit, readiness assessment, audit programme metrics, 8.2.4.
version: 2.0.0
category: business
domain: governance
family: compliance-internal-audit
source-members:
  - qms-audit-expert
license: MIT
metadata:
  consolidated_from: 1 member (qms-audit-expert)
  standard_edition: "ISO 13485:2016"
  files:
    - scripts/audit_schedule_optimizer.py
    - references/iso13485-audit-guide.md
    - references/nonconformity-classification.md
---

# Compliance Internal Audit — ISO 13485 QMS Audit Execution

This skill is the **auditor's side** of medical-device quality compliance: how you
plan an internal audit cycle, collect objective evidence, grade what you find,
decide what must become CAPA, and prove the system improved. Its single source
member was `qms-audit-expert` (ISO 13485 internal audit methodology); the
methodology transfers to any management-system audit, but the clause set, evidence
lists, and severity guidance here are written against **ISO 13485:2016** for
medical device organizations.

> **Scope note.** This skill *verifies* a QMS that already exists. It does not
> build one. Sibling boundaries are drawn in [When NOT to use](#when-not-to-use);
> the two most important are `qms-implementation` (which stands up the QMS and its
> audit programme) and `qms-capa-management` (which drives the CAPA record once an
> audit finding requires one). This skill audits CAPA; it does not run it.

---

## When to use

- Plan or refresh a risk-based internal audit programme / annual audit schedule
- Check auditor independence and qualification before assigning an audit
- Prepare an audit plan, checklist, or clause-by-clause question set
- Conduct an internal audit: opening meeting, evidence collection, closing meeting
- Write an audit finding as objective evidence, or grade one as Major / Minor / Observation
- Decide whether a finding needs a CAPA, and how deep the root-cause analysis must go
- Verify CAPA effectiveness and close findings (or escalate overdue ones)
- Prepare for an external audit: certification body, Notified Body, or FDA QMSR inspection
- Design and run a **mock audit** as the final readiness gate before an external audit
- Track audit-programme metrics (schedule compliance, closure rate, repeat findings)

## When NOT to use

| Do not use for | Use instead |
|----------------|-------------|
| Building, repairing, or gap-analysing the QMS itself; deciding mandatory procedures; generating a clause-mapped checklist during a build-out | `qms-implementation` |
| Running a CAPA record — root-cause method selection (5-Why vs fishbone vs FTA), action plans, and the mechanics of effectiveness checks | `qms-capa-management` (this skill only decides *necessity* and *verifies the result*) |
| Leading management review, setting quality objectives, quality KPI dashboards, or inspection-readiness *strategy* | `qms-governance` |
| Document-control conventions (numbering, approval matrix, 21 CFR Part 11) | `qms-document-control` |
| Device regulation: MDR classification, 510(k)/PMA, technical documentation, ISO 14971 risk management | `medical-device-regulatory` |
| An ISMS / ISO 27001 internal audit, Statement of Applicability, or security nonconformity | `iso27001-compliance` |
| SOC 2 / Trust Service Criteria control matrices, evidence requests, Type I vs Type II readiness | `compliance-audit-prep` (SOC 2 is an *attestation* regime; it has no Major/Minor NC grading) |
| Privacy compliance: DPIA, data-subject rights, records of processing | `privacy-compliance-gdpr` |
| Technical security testing, threat modelling, cloud misconfiguration scans | `security-review`, `cloud-security-audit` |

**Overlap honesty:** `qms-implementation` also mentions "internal audit mode." The
dividing line is *which side of the table you are on*: `qms-implementation` answers
"what must the QMS be, and does it exist?" when standing the system up;
`compliance-internal-audit` answers "how do I independently verify it, grade what I
find, and prove closure?" If the user is mid-implementation, let
`qms-implementation` lead and call this skill for the audit-execution sub-steps.

---

## Modes / Frameworks

| Mode | Use it when | Primary output |
|------|-------------|----------------|
| **Programme-planning mode** | Building or rebalancing the annual audit cycle | Risk-ranked audit schedule with frequency, auditor assignment, overdue alerts |
| **Execution mode** | Running a single audit from opening to closing meeting | Audit plan, evidence log, preliminary findings |
| **Classification mode** | Grading a collected gap | Severity (Major / Minor / Observation) + CAPA necessity |
| **Closure-verification mode** | A finding's action is done and must be verified | Closure record with effectiveness evidence, or escalation |
| **External-audit-prep mode** | Certification / surveillance / regulatory inspection ahead | Readiness checklist results + mock-audit findings |
| **Metrics mode** | Reporting audit-programme effectiveness to management review | KPI table with targets vs actuals |

---

## Conflict resolutions (decision rules)

These resolve contradictions inside the source member and against siblings. Apply
them literally; when a reference file disagrees, the rule below wins.

1. **Clause numbering — internal audit is 8.2.4, not 8.2.2.**
   The source member labelled internal audit "8.2.2" throughout. That numbering is
   the **2003** edition. In ISO 13485:**2016**, 8.2.1 is *General*, **8.2.2 is
   Complaint handling**, 8.2.3 is *Reporting to regulatory authorities*, and
   **8.2.4 is Internal audit**. The merged copies of the reference guide and the
   script have been corrected to 2016 numbering. *Rule: always cite the edition
   next to the clause; if any source says "8.2.2 internal audit", translate it to
   8.2.4 before writing it into a finding.* This also matches `qms-implementation`,
   which already cites 8.2.4 — the family is now consistent.

2. **Major-NC timeline: split the 30 days, don't leave it bare.**
   The member's summary table said "Major → 30 days" while its own reference said
   "30 days for root cause, 90 days for implementation." *Rule: use the split
   version* — 30 days to complete root-cause analysis, 90 days to implement the
   corrective action, Minor 60 days to correction.

3. **No frequency, due date, or turnaround is mandated by ISO 13485.**
   The quarterly / semi-annual / annual table, the 30/60/90-day clocks, the
   "<90 days overdue" trigger, ">12 months" for management review, and "report
   within 5 business days" are **organizational conventions**, not requirements of
   the standard. Clause 8.2.4 requires audits at *planned intervals*, with the
   programme planned taking into account the status and importance of the processes
   and areas to be audited and the results of previous audits. *Rule: treat the
   tables as defensible defaults; the organization's own documented audit procedure
   and quality manual govern. Never write a finding that claims "ISO 13485 requires
   a quarterly audit" — it does not.*

4. **A finding states the gap; it does not prescribe the fix.**
   The member's own writing guidelines forbid including corrective-action
   suggestions in a finding. *Rule: hand off to `qms-capa-management` for the
   remedy; the finding record stays limited to Requirement / Evidence / Gap.*

5. **CAPA ownership boundary.**
   This skill decides *whether* a finding needs CAPA and *whether* the completed
   action was effective. It does not select the root-cause method or write the
   action plan. `qms-capa-management` states the mirror rule: "This skill drives
   the CAPA record; that one audits it." Do not duplicate RCA mechanics here.

6. **Severity when the organization has no documented requirement.**
   If a finding rests on a convention from rule 3 rather than a cited clause or an
   approved internal procedure, grade it no higher than **Observation** unless a
   product-safety link is evident. Do not manufacture a Major out of an
   unverifiable expectation.

---

## Step-by-Step Procedure

### 1. Programme planning (risk-based)

1. List all QMS processes requiring audit, mapped to clauses.
2. Assign a risk level to each (High / Medium / Low).
3. Review previous findings and trends per process.
4. Determine frequency by risk level (defaults below), adjusting for prior results.
5. Assign qualified auditors and **verify independence** before assignment.
6. Create the annual schedule and communicate it to process owners.
7. **Validate:** every applicable clause is covered within the audit cycle.

Default frequency (convention — see rule 3):

| Risk Level | Default frequency | Typical processes |
|------------|-------------------|-------------------|
| High | Quarterly | Design control, CAPA, production/process validation |
| Medium | Semi-annual | Purchasing, training, document control |
| Low | Annual | Infrastructure, management review (if stable) |

Auditor independence checklist — all four must pass before assignment:

- [ ] Auditor is not responsible for the area being audited
- [ ] No direct reporting relationship to the auditee
- [ ] Not involved in the recent activities under audit
- [ ] Documented qualification for the audit scope

Tool: `scripts/audit_schedule_optimizer.py` (below) generates the risk-ranked
schedule, quarterly distribution, overdue alerts, and resource recommendations.

### 2. Audit execution

1. Prepare the audit plan (scope, criteria, schedule).
2. Review relevant documentation before the audit.
3. Hold the opening meeting with the auditee.
4. Collect evidence via document review, interview, observation, and record tracing.
5. Classify findings (Major / Minor / Observation).
6. Hold the closing meeting with preliminary findings.
7. Issue the audit report (5 business days is an internal convention — rule 3).
8. **Validate:** every scope item covered; every finding supported by objective evidence.

Evidence documentation:

| Method | Use for | Record |
|--------|---------|--------|
| Document review | Procedures, records | Document number, version, date |
| Interview | Process understanding | Interviewee name, role, statement summary |
| Observation | Actual practice | What, where, when observed |
| Record trace | Process flow | Record IDs, dates, linkage |

Question sets by clause are in `references/iso13485-audit-guide.md` (Clause 4
through Clause 8, plus the top-10 common nonconformities). Clause map summary:

| Clause | Process | Focus |
|--------|---------|-------|
| 4.2 | Documentation requirements | Approval, distribution, obsolete control, records |
| 5.6 | Management review | Inputs complete, decisions documented, actions tracked |
| 6.2 | Human resources | Competency defined, records complete, effectiveness verified |
| 7.3 | Design and development | Inputs, reviews, V&V, transfer, changes |
| 7.4 | Purchasing | Supplier evaluation, incoming verification |
| 7.5 | Production and service provision | Work instructions, process validation, DHR |
| 7.6 | Monitoring and measuring equipment | Equipment list, calibration status, out-of-tolerance |
| 8.2.4 | Internal audit | Schedule compliance, auditor independence |
| 8.3 | Control of nonconforming product | Identification, segregation, disposition |
| 8.5 | CAPA | Root cause, implementation, effectiveness |

### 3. Nonconformity management

1. Evaluate the finding against the classification criteria.
2. Assign severity (Major / Minor / Observation).
3. Document with objective evidence.
4. Communicate to the process owner.
5. Initiate CAPA for Major and Minor findings (hand to `qms-capa-management`).
6. Track to closure.
7. Verify effectiveness at follow-up.
8. **Validate:** a finding closes only after the corrective action is verified effective.

Classification decision tree:

```
Is a required element absent or failed?
├── Yes → Systematic (multiple instances)? → MAJOR
│   └── No → Could it affect product safety? → MAJOR
│       └── No → MINOR
└── No → Deviation from procedure?
    ├── Yes → Recurring? → MAJOR
    │   └── No → MINOR
    └── No → Improvement opportunity? → OBSERVATION
        └── No → NO FINDING
```

Severity, CAPA depth, and timelines:

| Severity | Definition | CAPA | Root-cause depth | Timeline (convention) |
|----------|------------|------|------------------|-----------------------|
| Major | Systematic failure or absence of an element | Required | Full 5-Why / fishbone, systemic causes | 30 days to RCA, 90 days to implementation |
| Minor | Isolated lapse or partial implementation | Recommended | Immediate cause identification | 60 days to correction |
| Observation | Improvement opportunity | Optional | Not required | As appropriate |

Verification cadence: Major — next audit or within 6 months; Minor — next scheduled
audit; Observation — noted at next audit.

Full severity matrix, clause-specific Major/Minor guidance, closure criteria, and
the finding/closure templates are in
`references/nonconformity-classification.md`.

### 4. External audit preparation

1. Complete all scheduled internal audits.
2. Verify all findings closed with effective CAPA.
3. Review documentation for currency and accuracy.
4. Conduct management review with audit results as an input (`qms-governance` leads).
5. Prepare facility and personnel.
6. Run a **mock audit** covering the full external scope.
7. Brief personnel on audit protocol.
8. **Validate:** every mock-audit Major and Minor is addressed before the external audit.

Mock audit protocol: use an external auditor or a qualified internal auditor not
associated with the area; cover the full upcoming scope; simulate real timing and
formality; document findings exactly as for a real audit; brief management on
readiness status.

Pre-audit readiness checklist:

**Documentation**
- [ ] Quality Manual current
- [ ] Procedures reflect actual practice
- [ ] Records complete and retrievable
- [ ] Previous audit findings closed

**Personnel**
- [ ] Key personnel available during the audit
- [ ] Subject matter experts identified
- [ ] Personnel briefed on audit protocol
- [ ] Escorts assigned

**Facility**
- [ ] Work areas organized
- [ ] Documents at point of use current
- [ ] Equipment calibration status visible
- [ ] Nonconforming product segregated

---

## Output format

Every finding is written in exactly this structure — no more, no less (rule 4):

```
Finding ID: NC-YYYY-XXX
Clause:    [e.g. ISO 13485:2016 7.6]
Severity:  [Major / Minor / Observation]

Requirement: [Specific clause or approved procedure requirement]
Evidence:    [What was observed, reviewed, or heard, with identifiers]
Gap:         [How the evidence fails to meet the requirement]
```

Worked example (clause numbering corrected per rule 1):

```
Requirement: ISO 13485:2016 Clause 8.2.4 requires internal audits at planned
             intervals to determine QMS conformity.

Evidence:    Audit schedule shows the Design Control audit planned for Q2 2024.
             No audit records exist. Interview with the QA Manager confirmed the
             audit was not conducted.

Gap:         The internal audit for the Design Control process was not conducted
             as planned, representing a gap in audit-programme execution.
```

Closure record:

```
Finding ID:            NC-YYYY-XXX
Original Finding:      [Brief description]
Severity:              [Major / Minor / Observation]
Corrective Action:     [Description of action implemented]
Evidence of Implementation: [Document numbers, dates, observations]
Effectiveness Verification: [Method used, results, date]
Closure Approved By:  [Name, Role, Date]
```

Audit finding log columns: `ID | Date | Clause | Finding | Severity | Status |
Due Date | Closed Date`. Status values: Open, In Progress, Pending Verification,
Closed, Escalated.

Finding-writing rules: state objective evidence; reference the specific
requirement; use factual neutral language; include document/record identifiers.
Do not use judgmental language ("poor", "inadequate"); do not generalize without
evidence ("always", "never"); do not combine multiple findings into one.

---

## Tools

### Audit schedule optimizer

```bash
# Generate a risk-based audit schedule from a process inventory
python scripts/audit_schedule_optimizer.py --processes processes.json

# Interactive mode (prompts for processes, clauses, risk levels)
python scripts/audit_schedule_optimizer.py --interactive

# Machine-readable output for integration with a tracker
python scripts/audit_schedule_optimizer.py --processes processes.json --output json
```

Scores processes on risk level, days since last audit, previous findings, and
criticality; outputs a prioritized schedule, quarterly distribution, overdue
alerts, and resource recommendations. Requires Python 3 with the standard library.

Sample input:

```json
{
  "processes": [
    {"name": "Design Control", "iso_clause": "7.3", "risk_level": "HIGH",
     "last_audit_date": "2024-06-15", "previous_findings": 2},
    {"name": "Document Control", "iso_clause": "4.2", "risk_level": "MEDIUM",
     "last_audit_date": "2024-09-01", "previous_findings": 0}
  ]
}
```

The script's built-in default clause map uses 2016 numbering (rule 1), with
complaint handling at 8.2.2 and internal audit at 8.2.4.

---

## Audit programme metrics

Report these into management review (inputs owned by `qms-governance`):

| Metric | Target | Measurement |
|--------|--------|-------------|
| Schedule compliance | >90% | Audits completed on time |
| Finding closure rate | >95% | Findings closed by due date |
| Repeat findings | <10% | Same finding in consecutive audits |
| CAPA effectiveness | >90% | Verified effective at follow-up |
| Auditor utilization | 4 days/month | Audit days per qualified auditor |

Targets are programme goals, not regulatory thresholds.

---

## Confidence & unverified claims

**This skill is an advisory prompt file, not legal or regulatory advice.** It does
not substitute for the standard text, a qualified lead auditor, or the
organization's own documented procedures. Nothing here should be represented to an
auditor, a Notified Body, or a regulator as an authoritative statement of
requirements.

Verified (higher confidence):

- **ISO 13485:2016 clause numbering**: internal audit is **8.2.4**; complaint
  handling is **8.2.2**; regulatory reporting is **8.2.3**. Confirmed against the
  sibling `qms-implementation` skill (which cites 8.2.4) and against a web lookup;
  note that the web lookup returned no citable source document, so this rests on
  cross-source agreement rather than an official ISO text — treat as **medium**
  confidence and confirm against the official ISO 13485:2016 text before quoting
  clause numbers in a regulatory submission.
- **Script behaviour**: `audit_schedule_optimizer.py` was executed against a
  4-process sample and produced a valid one-year schedule with correct overdue
  math and quarterly distribution.
- **Sibling boundaries**: the CAPA ownership split is confirmed by reading
  `qms-capa-management`, which already names this skill as the audit-side
  counterpart.

Assumed / conventions, NOT requirements of the standard (do not cite as rules):

- Quarterly / semi-annual / annual audit frequencies; "<90 days overdue" trigger.
- 30 days to root cause, 90 days to implementation, 60 days to correction.
- "Report within 5 business days" turnaround.
- ">12 months without management review = Major" — clause 5.6.1 requires review at
  *documented planned intervals*; the 12-month figure is a common convention.
- The five metric targets above.
- Auditor-independence bullets operationalize the requirement that auditor
  selection and audit conduct ensure objectivity and impartiality; the four
  checkboxes are this skill's operationalization, not a verbatim clause list.

Deliberately not asserted: any claim about what FDA QMSR, EU MDR, ISO 14971,
ISO 27001, SOC 2, GDPR, or 21 CFR Part 11 *requires*. Those belong to
`medical-device-regulatory`, `iso27001-compliance`, `compliance-audit-prep`, and
`privacy-compliance-gdpr` respectively, and this skill routes there rather than
guessing.

---

## Reference documentation

- `references/iso13485-audit-guide.md` — clause-by-clause audit methodology,
  question sets, evidence checklists, common findings, and the top-10
  nonconformity table. Corrected to ISO 13485:2016 numbering.
- `references/nonconformity-classification.md` — classification criteria and
  decision tree, impact-vs-occurrence severity matrix, clause-specific severity
  guidance, CAPA integration, finding and closure templates, finding-log schema,
  and status definitions.
- `scripts/audit_schedule_optimizer.py` — risk-based schedule generator.

All three are self-contained copies; this skill does not read anything under
`/root/.claude/skills`.
