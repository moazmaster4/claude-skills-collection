# ISO 27001 ISMS Audit Methodology

Complete audit framework and procedures for Information Security Management System assessments.

> **Numbering note (merge fix):** the source version of this document cited ISO 27001:**2013** control
> references (A.9, A.12.4, A.9.2.3). Those have been remapped to ISO 27001:**2022** Annex A numbering,
> which is what the rest of this skill family uses (93 controls, themes A.5 Organizational / A.6 People /
> A.7 Physical / A.8 Technological). If you audit an organization still holding a 2013-edition
> certificate, remap back using the ISO published transition cross-reference.

---

## Table of Contents

- [Audit Program Structure](#audit-program-structure)
- [Pre-Audit Phase](#pre-audit-phase)
- [Audit Execution](#audit-execution)
- [Finding Classification](#finding-classification)
- [Certification Audit Support](#certification-audit-support)

---

## Audit Program Structure

### Annual Audit Schedule

| Quarter | Focus Area | Audit Type |
|---------|------------|------------|
| Q1 | Access Control, Cryptography | Internal |
| Q2 | Operations Security, Communications | Internal |
| Q3 | System Acquisition, Supplier Relations | Internal |
| Q4 | Full ISMS Review | Pre-certification |

### Risk-Based Scheduling

Prioritize audit frequency based on:
- Asset criticality and data classification
- Previous finding history
- Regulatory requirements
- Recent security incidents
- Organizational changes

**Critical Risk Areas (Quarterly):**
- Privileged access management (A.8.2)
- Secure authentication (A.8.5)
- Technical vulnerability management (A.8.8)
- Logging and monitoring (A.8.15, A.8.16)
- Cryptographic key management (A.8.24)

**High Risk Areas (Semi-Annual):**
- Access management systems (A.5.15, A.5.16)
- Incident management processes (A.5.24-A.5.27)
- Backup and recovery (A.8.13)
- Third-party / supplier access controls (A.5.19-A.5.22)
- Network security (A.8.20)

**Medium Risk Areas (Annual, or Semi-Annual if findings/incidents warrant escalation):**
- Change management (A.8.32)
- Physical security (A.7.1-A.7.4)
- Security awareness training (A.6.3)
- Supplier service monitoring (A.5.22)

**Lower Risk Areas (Annual):**
- Documentation management (A.5.37)
- Asset inventory (A.5.9)
- Business continuity planning (A.5.29, A.5.30)

---

## Pre-Audit Phase

### Documentation Review Checklist

- [ ] ISMS scope statement and boundaries
- [ ] Information security policy (signed, current)
- [ ] Statement of Applicability (SoA)
- [ ] Risk assessment methodology and results
- [ ] Risk treatment plan
- [ ] Security objectives and metrics
- [ ] Previous audit reports and corrective actions

### Audit Plan Template

```
ISMS Audit Plan

Audit ID: ISMS-[YEAR]-[NUMBER]
Scope: [ISMS scope or specific controls]
Date: [Start] to [End]
Lead Auditor: [Name]
Audit Team: [Names]

Day 1:
  09:00 - Opening meeting
  10:00 - Document review (policies, SoA)
  14:00 - Interview: Information Security Manager

Day 2:
  09:00 - Technical control verification
  14:00 - Process observation

Day 3:
  09:00 - Remaining interviews
  14:00 - Finding consolidation
  16:00 - Closing meeting
```

### Auditor Independence

Verify before audit assignment:
- No operational responsibility for audited area
- No recent (12 months) involvement in audited processes
- No conflict of interest with auditees
- Required competencies documented

---

## Audit Execution

### Evidence Collection Methods

| Method | Use Case | Evidence Type |
|--------|----------|---------------|
| Document review | Policy verification | Screenshots, copies |
| Interviews | Process understanding | Notes, recordings |
| Observation | Operational checks | Photos, timestamps |
| Technical testing | Control effectiveness | System logs, reports |

### Interview Protocol

1. Introduce audit purpose and confidentiality
2. Explain interview will be documented
3. Ask open-ended questions about processes
4. Request evidence to support statements
5. Clarify any inconsistencies
6. Summarize key points before closing

### Sample Interview Questions

**For Security Managers:**
- Describe the risk assessment process
- How are security incidents reported and managed?
- What metrics track ISMS effectiveness?

**For System Administrators:**
- How is privileged access managed?
- Walk through the change management process
- Show backup verification records

**For End Users:**
- What security training have you received?
- How do you report suspicious activity?
- Describe the password policy requirements

### Control Testing Procedures

**Access Control (A.5.15 Access control, A.5.16 Access rights, A.8.3 Information access restriction):**
1. Request user access list for critical system
2. Verify access rights match job roles
3. Check for terminated user accounts
4. Test password policy enforcement
5. Verify MFA configuration

**Privileged Access (A.8.2 Privileged access rights):**
1. Obtain inventory of privileged accounts
2. Verify each account has documented justification
3. Confirm admin and user accounts are separate
4. Verify MFA is enforced for all privileged access
5. Review privileged activity logs for accountability

**Logging (A.8.15 Logging):**
1. Confirm logging enabled on systems in scope
2. Verify log retention meets policy
3. Check log protection from tampering
4. Review sample security event alerts

---

## Finding Classification

### Severity Levels

| Level | Definition | Response Time |
|-------|------------|---------------|
| Major Nonconformity | Failure of control, significant risk | 30 days corrective action |
| Minor Nonconformity | Isolated deviation, limited impact | 90 days corrective action |
| Observation | Improvement opportunity | Next audit cycle |
| Good Practice | Exceeds requirements | Document and share |

### Finding Documentation

```
Finding ID: ISMS-2025-001
Control Reference: A.8.2 - Privileged access rights
Severity: Major Nonconformity

Evidence:
- 15 shared admin accounts identified
- No approval records for privileged access
- Last access review: 18 months ago

Risk Impact:
- Unauthorized access to critical systems
- No accountability for admin actions
- Regulatory non-compliance

Root Cause:
- No defined process for privileged access management
- Insufficient tooling for access tracking

Recommendation:
- Implement PAM solution within 30 days
- Document and enforce privileged access process
- Conduct immediate access review
```

### Corrective Action Tracking

| Field | Content |
|-------|---------|
| Finding ID | Link to original finding |
| Root Cause | Why the nonconformity occurred |
| Corrective Action | Specific steps to address |
| Responsible Person | Named accountable party |
| Target Date | Completion deadline |
| Verification Method | How closure will be confirmed |
| Status | Open / In Progress / Closed |

---

## Certification Audit Support

### Stage 1 Audit Preparation

Ensure availability of:
- [ ] ISMS documentation (scope, policy, SoA)
- [ ] Risk assessment records
- [ ] Internal audit results from past 12 months
- [ ] Management review minutes
- [ ] Corrective action evidence

### Stage 2 Audit Preparation

- [ ] All Stage 1 findings addressed
- [ ] ISMS operational for minimum 3 months
- [ ] Evidence of control effectiveness
- [ ] Training and awareness records
- [ ] Incident response records (if any)

### Surveillance Audit Cycle

| Year | Quarter | Focus |
|------|---------|-------|
| Year 1 | Q2 | High-risk controls, Stage 2 findings |
| Year 1 | Q4 | Remaining controls sample |
| Year 2 | Q2 | Full surveillance |
| Year 2 | Q4 | Continual improvement evidence |
| Year 3 | Q2 | Re-certification preparation |

### Audit Findings Response Template

```
Subject: Response to Finding ISMS-2025-001

Finding: Major Nonconformity - Privileged Access Management

Root Cause Analysis:
[5 Whys or fishbone analysis results]

Corrective Action Plan:
1. [Action] - [Owner] - [Date]
2. [Action] - [Owner] - [Date]

Evidence of Correction:
- [Document/screenshot reference]

Preventive Measures:
- [Steps to prevent recurrence]

Verification Request: [Date auditor can verify]
```
