---
name: qms-governance
description: Senior Quality Manager / Management Representative (QMR) for HealthTech and MedTech companies. Quality system governance — management review leadership per ISO 13485 Clause 5.6, quality policy and objectives per Clause 5.4, quality KPI framework, cost of quality, quality culture assessment, regulatory compliance oversight across jurisdictions, and inspection readiness. Use when running or preparing a management review, setting quality objectives, building a quality KPI dashboard, assessing quality culture, planning regulatory oversight, or preparing for a Notified Body audit or FDA inspection. Triggers on management review, quality policy, quality objectives, QMR responsibilities, quality system effectiveness, quality KPIs, cost of quality, quality performance, management accountability, regulatory oversight, quality culture, quality governance, inspection readiness.
version: 2.0.0
category: business
domain: medical-device-quality
source-members:
  - quality-manager-qmr
license: MIT
---

# QMS Governance — Quality Manager / Management Representative

Quality system accountability, management review leadership, and regulatory
compliance oversight for medical device organizations, per ISO 13485 Clause 5.5.2
(management representative) and Clause 5.6 (management review).

> **Scope note.** This skill governs *how the QMS is steered*: policy,
> objectives, review cadence, KPIs, and regulatory posture. It deliberately does
> not redefine document-control conventions — those are owned by
> `qms-document-control` — and it does not cover QMS build-out and clause
> mapping, which is `qms-implementation`.

---

## When to Use

- Run or prepare an ISO 13485 management review (inputs, outputs, action tracking)
- Set or revise the quality policy and annual quality objectives
- Build a quality KPI framework with targets, data sources, and escalation
- Assess quality culture and build an improvement plan from the results
- Establish regulatory compliance oversight across jurisdictions
- Prepare inspection readiness for a Notified Body audit or FDA inspection
- Decide what the QMR may approve alone versus what must escalate

**Do not use for:** document numbering / change control mechanics
(`qms-document-control`), implementing a QMS from gap analysis
(`qms-implementation`), or running the CAPA system itself (a CAPA skill) —
governance *oversees* CAPA through metrics.

---

## Modes / Frameworks

| Mode | Origin | Use it when |
|------|--------|-------------|
| **Management review mode** | quality-manager-qmr | A scheduled review must be planned, inputs collected, and outputs tracked |
| **KPI framework mode** | quality-manager-qmr | Quality metrics need owners, targets, data sources, and escalation thresholds |
| **Objectives mode** | quality-manager-qmr | Annual quality objectives must be set, resourced, and reviewed quarterly |
| **Culture assessment mode** | quality-manager-qmr | Measuring leadership commitment, ownership, and reporting climate |
| **Regulatory oversight mode** | quality-manager-qmr | Multi-jurisdiction compliance monitoring and authority interface |
| **Tracker mode** | `scripts/management_review_tracker.py` | Input collection, action aging, and metrics summary for a review |

---

## Step-by-Step Procedures

### Management review (ISO 13485 Clause 5.6)

1. Schedule the review (minimum annually; quarterly or semi-annually is common)
2. Notify required attendees at least 2 weeks prior
3. Collect required inputs from process owners:
   - Audit results (internal and external)
   - Customer feedback (complaints, satisfaction, returns)
   - Process performance and product conformity
   - CAPA status and effectiveness
   - Previous review action items
   - Changes affecting the QMS (regulatory, organizational)
   - Recommendations for improvement
4. Compile an input summary report with trend analysis
5. Prepare presentation materials with supporting data
6. Distribute agenda and input package 1 week prior
7. Conduct the review meeting per agenda
8. **Validation:** all required inputs reviewed; decisions documented with owners
   and due dates

**Required attendees:** CEO/General Manager (required), QMR (chair), Department
Heads (required), RA Manager (required), Production Manager (required), Customer
Quality (required).

**Required inputs (Clause 5.6.2):** feedback, audit results, process
performance, product conformity, CAPA status, previous actions, changes
affecting the QMS, recommendations — all eight are mandatory at every review.

**Required outputs (Clause 5.6.3):** improvement to the QMS and its processes
(action items with owners), improvement to product (project initiation if
needed), resource needs (resource plan updates). An input-only review with no
recorded decisions is a classic audit finding.

**Input summary template** (full version in
`references/management-review-guide.md`):

```
MANAGEMENT REVIEW INPUT SUMMARY
Review Period: [Start] to [End] | Review Date: [Date] | Prepared By: [QMR]

1. AUDIT RESULTS      — internal/external completed, major/minor findings, open items, trends
2. CUSTOMER FEEDBACK  — complaints, complaint rate per 1000 units, CSAT, returns, top issues
3. PROCESS PERFORMANCE — each process: metric vs target vs status; out-of-spec list
4. PRODUCT CONFORMITY  — first pass yield, NC rate, scrap cost, top defect categories
5. CAPA STATUS         — open, overdue, effectiveness rate, average age
6. PREVIOUS ACTIONS    — completed / in progress / overdue from last review
7. CHANGES AFFECTING QMS — regulatory, organizational, process
8. RECOMMENDATIONS     — collected improvement opportunities
```

### Quality KPI framework

1. Identify the quality objectives that require measurement
2. Select KPIs per objective using SMART criteria (Specific, Measurable,
   Actionable, Relevant, Time-bound)
3. Define target values from baseline data and benchmarks
4. Assign data source and collection responsibility
5. Set reporting frequency per KPI category
6. Configure dashboards and trend analysis
7. Define escalation thresholds and alert triggers
8. **Validation:** every KPI has an owner, a target, a data source, and
   escalation criteria

**Core KPIs:**

| Category | KPI | Target | Calculation |
|----------|-----|--------|-------------|
| Process | First Pass Yield | > 95% | (Units passed first time / total units) × 100 |
| Process | Nonconformance Rate | < 1% | (NC count / total units) × 100 |
| CAPA | CAPA Closure Rate | > 90% | (On-time closures / due closures) × 100 |
| CAPA | CAPA Effectiveness | > 85% | (Effective CAPAs / verified CAPAs) × 100 |
| Audit | Finding Closure Rate | > 90% | (On-time closures / due closures) × 100 |
| Audit | Repeat Finding Rate | < 10% | (Repeat findings / total findings) × 100 |
| Customer | Complaint Rate | < 0.1% | (Complaints / units sold) × 100 |
| Customer | Satisfaction Score | > 4.0 / 5.0 | Average of survey scores |

**Review cadence:** safety/compliance daily (weekly trend, operations) ·
production quality weekly (monthly trend, department heads) · customer quality
monthly (quarterly trend, executive team) · strategic quality quarterly
(annual trend, board/C-suite).

**Performance response matrix:**

| Performance Level | Status | Action Required |
|-------------------|--------|-----------------|
| > 110% of target | Exceeding | Consider raising the target |
| 100–110% | Meeting | Maintain current approach |
| 90–100% | Approaching | Monitor closely |
| 80–90% | Below | Improvement plan required |
| < 80% | Critical | Immediate intervention |

### Quality objectives (Clause 5.4.1)

1. Review prior-year objective achievement
2. Analyse quality performance trends and gaps
3. Align with the organizational strategic plan
4. Draft objectives with measurable targets
5. Validate resource availability for achievement
6. Obtain executive approval
7. Communicate objectives organization-wide
8. **Validation:** each objective is measurable, and has an owner, target, and timeline

**Objective record:** statement, aligned policy element, target, baseline,
owner, due date, success criteria, measurement method, reporting frequency,
supporting initiatives, resource requirements. Review quarterly for progress vs
target, continued relevance, resource adequacy, and barriers.

### Quality culture assessment

1. Design or select the survey instrument
2. Define the survey population (all employees or a sample)
3. Communicate purpose and confidentiality
4. Administer with a 2-week response window
5. Analyse results by department, role, and tenure
6. Identify strengths and improvement areas
7. Build an action plan for the gaps
8. **Validation:** response rate > 60%; the action plan addresses the bottom
   three scores

**Dimensions:** leadership commitment, quality ownership, communication,
continuous improvement, training and competence, problem solving (root-cause
behaviour). Map each gap to an action — low leadership visibility → gemba walks
and all-hands quality updates; low reporting → anonymous reporting and a
no-blame culture; inadequate training → competency-based training.

### Regulatory compliance oversight

1. Maintain the regulatory requirement register
2. Subscribe to regulatory update services
3. Assess the impact of regulatory changes monthly
4. Update affected processes within 90 days of an effective date
5. Verify training completion for regulatory changes
6. Document compliance status in management review
7. Maintain the inspection-readiness checklist
8. **Validation:** all applicable requirements mapped; no expired registrations

**Multi-jurisdictional matrix:** EU MDR 2017/745 (CE marking, Notified Body,
technical file, annual review) · USA 21 CFR 820 (FDA registration, annual
registration, inspections) · ISO 13485 (certification, surveillance audits) ·
Germany MPG/MPDG (competent authority filings).

**Authority interface:** Notified Body audit (primary contact; audit package,
personnel schedules) · FDA inspection (host and escort coordinator; inspection
readiness review) · Competent Authority inquiry (response coordinator;
technical file access) · regulatory meeting (attendee or delegate; briefing
materials).

**Inspection-readiness checklist:** document control system current · training
records complete · CAPA current with no overdue items · complaint files
complete · equipment calibration current · supplier qualification files
complete · management review records available · internal audit program
current.

---

## QMR Accountability and Authority

### Clause 5.5.2 responsibilities

QMS effectiveness and suitability (evidence: management review records) ·
reporting QMS performance to top management (quality reports, dashboards) ·
promoting quality and regulatory awareness (training records, communications) ·
liaison with external parties (regulators, Notified Bodies).

### Authority boundaries

| Decision Type | QMR Authority | Escalation Required |
|---------------|---------------|---------------------|
| Process changes within the QMS | Approve with the process owner | Major process redesign |
| Document approval | Final QA approval | Policy-level changes |
| Nonconformity disposition | Accept/reject with MRB | Product release decisions |
| Supplier quality actions | Quality holds, audits | Supplier termination |
| Audit scheduling | Adjust the internal audit schedule | External audit timing |
| Training requirements | Define quality training needs | Organization-wide training budget |

### Escalation decision tree

```
Issue identified
   │
   ├─ Regulatory violation? ── Yes ──► Escalate to executive immediately
   │        No
   ├─ Safety issue? ───────── Yes ──► Escalate to the safety team
   │        No
   ├─ Affects multiple departments? ── Yes ──► Escalate to executive
   │        No
   └──► Handle at department level
```

### Quality investment prioritization

Weighted scoring: regulatory requirement 30% (Required 10 / Recommended 5 /
Optional 2) · customer impact 25% (Direct 10 / Indirect 5 / None 0) · cost
savings 20% (>$100K 10 / $50–100K 7 / <$50K 3) · implementation complexity 15%
(Simple 10 / Moderate 5 / Complex 2) · strategic alignment 10% (Core 10 /
Supporting 5 / Peripheral 2).

### Resource allocation thresholds

Quality personnel (QMR; escalate above 1 FTE addition) · quality equipment (QMR;
escalate above $25K) · external consultants (QMR; escalate above $50K or 30
days) · quality systems (executive approval above $100K).

---

## Tools

### Management review tracker

```bash
python scripts/management_review_tracker.py --data review_data.json     # tracked inputs and actions
python scripts/management_review_tracker.py --interactive               # guided mode
python scripts/management_review_tracker.py --data review_data.json --output json
```

Tracks input collection status from process owners, action-item completion and
aging, generates the metrics summary, and recommends focus areas.

### Quality effectiveness monitor

```bash
python scripts/quality_effectiveness_monitor.py --help
```

Monitors QMS effectiveness metrics over time for the management review package.

### References

| Document | Content |
|----------|---------|
| `references/management-review-guide.md` | Clause 5.6 requirements, review schedule, input/output templates, action tracking |
| `references/quality-kpi-framework.md` | KPI categories and calculations, cost of quality, dashboard templates, target-setting guidance |

---

## Related Skills

| Skill | Integration Point |
|-------|-------------------|
| `qms-implementation` | QMS process management and clause mapping; the system this skill governs |
| `qms-document-control` | Document control conventions and Part 11 compliance; management review records are controlled documents |
| CAPA skill | CAPA system oversight — this skill consumes CAPA metrics, it does not run CAPAs |

---

## Conflict Resolutions

1. **Management review frequency.** The member's workflow said "minimum
   annually, typically quarterly or semi-annually" and its reference guide said
   "planned intervals (typically quarterly or semi-annually)". **Resolution
   (high confidence):** not a real conflict — Clause 5.6 requires review "at
   planned intervals" with no mandated frequency, so the floor is annual and
   more frequent reviews are an organizational choice. Both statements are kept
   with the floor stated explicitly.
2. **KPI targets vs sister skills.** The document-control skill carries its own
   audit-finding target (< 2 per audit) and the implementation skill carries
   finding-closure targets. **Resolution (high confidence):** these are
   different metrics at different levels, not a conflict; the governance skill
   aggregates them into the review package without redefining them.
3. **Document-control conventions referenced by this skill** (approval
   authority for quality-policy documents, record retention) defer to
   `qms-document-control` so a single convention set holds across the QMS
   skills. **Resolution (high confidence)** — see that skill's conflict table
   for the underlying decisions.

---

## Confidence & Unverified Claims

**High confidence.** The Clause 5.5.2 / 5.6 / 5.4.1 requirement structure and
the eight mandatory management-review inputs are stable, well-established
ISO 13485 content. The workflows are operationally executable as written.

**Medium confidence — verify before external use.**

- **Multi-jurisdictional regulatory detail.** The EU MDR / 21 CFR 820 / MPG-MPDG
  framing reflects the state captured when the source skill was written.
  Regulatory frameworks and guidance change; verify current requirements and
  any FDA QMSR transition status against primary sources before a real
  submission or inspection. See the equivalent note in `qms-document-control`.
- **"90 days" to update processes after a regulatory effective date** and the
  escalation dollar thresholds are operational defaults, not regulatory
  requirements. Calibrate to your organization's authority matrix.
- **KPI targets** (FPY > 95%, complaint rate < 0.1%, CAPA effectiveness > 85%,
  response-matrix bands) are commonly cited quality-management goals, not
  externally sourced benchmarks. Use them as starting defaults and calibrate
  against your own baseline and device risk class.

**Low confidence / unverifiable.** The culture-assessment thresholds
(response rate > 60%, "address the bottom three scores") are heuristics with no
external validation; treat them as facilitation guidance.
