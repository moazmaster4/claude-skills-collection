---
name: incident-response-management
description: "Use when an incident is live or just-detected and needs command, triage, severity classification, escalation, evidence collection, or a post-incident review. Covers both operations/SRE outages (SEV1-4, war room, incident commander, timeline reconstruction, PIR/postmortem, RCA) and security incidents (14-type taxonomy, MITRE mapping, false-positive filtering, forensic chain of custody, GDPR/PCI/HIPAA/NIS2 notification deadlines). Triggers: 'SEV1', 'outage', 'incident commander', 'war room', 'ransomware', 'data breach', 'exfiltration', 'escalate', 'triage this alert', 'write the PIR/postmortem', 'regulatory notification deadline'."
version: 2.0.0
metadata:
  consolidated_from:
    - incident-commander
    - incident-response
  domain: engineering
  category: Engineering Team
  tier: powerful
  source_authors: Claude Skills Team
  merged_date: 2026-09-18
---

# Incident Response Management

One comprehensive skill for **declaring, commanding, and closing** incidents of any kind — operations/SRE outages and security incidents — plus generating the post-incident review afterward.

This skill consolidates two formerly separate skills:

| Source skill | Lens | What it contributed |
|---|---|---|
| `incident-commander` | Operations / SRE | Incident Commander role, severity matrix, communication templates, timeline reconstruction, PIR/RCA generation, runbook framework, stakeholder cadence, SLA management |
| `incident-response` | Security / SOC | 14-type security incident taxonomy, MITRE technique mapping, false-positive filtering, forensic evidence collection under chain of custody, escalation paths, regulatory notification deadlines |

These are **not redundant**. They are the two halves of incident management: an outage is mitigated first and analyzed later; a security incident is often **investigated first and contained deliberately**, because hasty containment destroys evidence and triggers regulatory liability. Section *Conflict Resolutions* makes the switching rule explicit.

---

## Table of Contents

- [When to Use This Skill](#when-to-use-this-skill)
- [Modes](#modes)
- [Severity Framework](#severity-framework)
- [Conflict Resolutions](#conflict-resolutions)
- [Step-by-Step Procedure](#step-by-step-procedure)
- [Tools and Scripts](#tools-and-scripts)
- [Communication Templates](#communication-templates)
- [Regulatory Notification Obligations](#regulatory-notification-obligations)
- [Post-Incident Review and RCA](#post-incident-review-and-rca)
- [Runbook Generation Framework](#runbook-generation-framework)
- [Anti-Patterns](#anti-patterns)
- [Output Format](#output-format)
- [Confidence and Unverified Claims](#confidence-and-unverified-claims)

---

## When to Use This Skill

**Use it when:**

- An incident has been detected or declared and needs severity classification and an escalation decision.
- You are (or are supporting) an Incident Commander running a live SEV1/SEV2.
- A security alert needs triage: is it real, what type, how severe, who gets paged.
- An outage needs timeline reconstruction from scattered logs, alerts, and chat messages.
- A resolved incident needs a Post-Incident Review, postmortem, or root cause analysis.
- You must determine a regulatory notification deadline (GDPR, PCI-DSS, HIPAA, NIS2, SEC, DORA).
- You are generating or maintaining an incident response runbook.
- You are running a tabletop exercise and want to simulate classification without a real event.

**Do not use it for:**

- Proactive threat hunting before any alert fires — that is pre-incident work, not incident management.
- Routine cloud posture assessment (IAM/S3/network misconfiguration auditing) — that is preventive, not reactive.
- Offensive simulation or penetration testing — those *test* response capability; they are not incidents.
- Post-incident compliance control mapping as a standalone exercise — this skill covers the notification deadlines, not full control-audit programs.

**Entry prerequisite:** an event has been ingested from a SIEM alert, EDR detection, monitoring alert, threat intel feed, or user report. If no event exists yet, you are not in incident response — you are in threat hunting or monitoring.

---

## Modes

Two named modes. Choose by the *nature of the failure*, not by which team is on call. Both modes can apply to the same incident (a ransomware attack encrypting a production database is both); when they do, run Mode B's evidence rules inside Mode A's command structure.

### MODE A — Operations Incident Command (source: `incident-commander`)

The outage/degradation lens. Goal: **restore service fast.**

- Failure is your own system misbehaving: outages, degradation, bad deploys, capacity exhaustion, data corruption.
- Bias toward action over analysis. Prefer rollback to risky fix-forward under pressure. Validate before declaring resolution.
- Roles (PagerDuty/Google SRE/Atlassian hybrid, see `references/incident-response-framework.md`):
  - **Incident Commander (IC)** — owns the incident end-to-end, delegates, makes final escalation decisions. Does *not* perform technical investigation. Single point of authority; conflicts are resolved by the IC, not by committee.
  - **Scribe** — captures timestamped decisions, actions, and findings in the incident channel. Never participates in technical work.
  - **Communications Lead / Customer Liaison** — owns all outbound customer communication and status page drafts for IC approval. Shields responders from inbound inquiries.
  - **Operations Lead** — runs the technical mitigation track.
  - **SMEs** — pulled in on demand for specific subsystems; report findings to the IC, not to each other.
- Two parallel tracks (Google SRE): the **operational track** (technical mitigation) and the **communication track** (stakeholder, executive, customer updates). They run independently with the IC bridging them. The person debugging must never be the person updating stakeholders.
- IC rotation every 60-90 minutes for SEV1. Handoffs happen on the bridge call, not asynchronously, and include: current status, active hypotheses, pending actions, escalation state.
- All decisions announced in the dedicated incident channel, never in DMs or side threads.

**When Mode A alone is right:** teams under ~20 engineers (PagerDuty's lightweight model is enough); 50+ microservices (Google SRE dual-track becomes critical); regulated industries (Atlassian's handbook/template-driven model satisfies auditors). The recommended hybrid for most teams at scale is: PagerDuty's role definitions + Google's track separation + Atlassian's template library.

### MODE B — Security Incident Response (source: `incident-response`)

The adversary lens. Goal: **contain deliberately, preserve evidence, satisfy legal clocks.**

- An external or insider adversary is involved: ransomware, exfiltration, APT, credential compromise, lateral movement, insider threat, supply-chain compromise.
- Classification is by **incident type**, not by impact percentage — 14 types, each with a default severity, MITRE technique, and response SLA (see *Severity Framework* below).
- Evidence comes first: volatile evidence (RAM, running processes, network connections) is acquired **in parallel with** containment, never after. Rebooting or isolating a host before capturing RAM destroys the evidence.
- Chain of custody is mandatory for every artifact: SHA-256 hash at acquisition, UTC timestamp with offset, tool provenance, investigator identity, transfer log.
- **Human approval gate is non-negotiable for all mutating containment actions** (network isolation, credential revocation). Automated containment run without human approval can cause production outages, destroy evidence, and create liability.
- The regulatory notification clock starts at **declaration/discovery**, not at investigation completion. If scope is unclear at declaration, assume the most restrictive applicable deadline and confirm scope within the first response window.
- Incidents close when eradication and recovery are complete — *not* when the investigation is done. Forensic reporting and regulatory submissions may continue after operational closure.

**When Mode B alone is right:** any confirmed or suspected adversary action, any PII/PHI/cardholder data exposure, any insider misuse, any supply-chain compromise. If you are unsure whether an anomaly is adversarial, treat it as Mode B until disproven — the cost of wrong mode here is destroyed evidence and regulatory penalty, not just slower mitigation.

---

## Severity Framework

The two source skills used the same SEV1-SEV4 labels with **different criteria and different clocks**. That is intentional: one measures user/business impact, the other measures adversary capability and data risk. Use the column that matches your mode.

### SEV Level Matrix

| Level | Mode A — Operations criteria (impact/urgency) | Mode B — Security criteria (adversary/data risk) | Response target | Update cadence |
|---|---|---|---|---|
| **SEV1 Critical** | Complete service failure affecting all users or critical business functions; revenue loss; data loss/corruption; total outage | Confirmed ransomware; active PII/PHI exfiltration (>10K records); domain controller breach; defense evasion (CloudTrail/SIEM disabled); supply-chain compromise | A: page IC + on-call within 5 min, all hands within 15 min. B: 15-minute response SLA, immediate war room | Every 15 minutes (Mode A: also continuous in incident channel) |
| **SEV2 Major** | Partial degradation >25% of users; non-critical features unavailable; data inconsistencies not affecting UX; internal tools hurting productivity | Confirmed unauthorized access to sensitive systems; credential compromise with elevated privileges; lateral movement confirmed; ransomware indicators without confirmed execution | A: on-call within 15 min, IC within 30 min. B: 1-hour response SLA, 1-hour bridge call | Every 30 minutes (every 15 min in incident channel) |
| **SEV3 Minor** | Single feature/component affected; <25% of users; workaround available; non-urgent monitoring alerts | Suspected unauthorized access (unconfirmed); malware detected and contained; single account compromise with no privilege escalation | A: 2 hours during business hours (next business day acceptable outside hours). B: 4-hour response SLA | At key milestones only (Mode A: every 2 hours if actively worked) |
| **SEV4 Low** | Cosmetic bugs, documentation issues, logging/monitoring gaps, no user impact, dev/test environment issues | Security alert with no confirmed impact; informational indicator; policy violation with no data risk | 1-2 business days (Mode B: 24-hour L3 analyst queue) | Standard cycle / none scheduled |

### Mode B Incident Taxonomy (14 types)

Classification drives default severity, MITRE mapping, and response SLA.

| Incident type | Default severity | MITRE technique | Response SLA |
|---|---|---|---|
| ransomware | SEV1 | T1486 | 15 min |
| data_exfiltration | SEV1 | T1048 | 15 min |
| apt_intrusion | SEV1 | T1566 | 15 min |
| supply_chain_compromise | SEV1 | T1195 | 15 min |
| domain_controller_breach | SEV1 | T1078.002 | 15 min |
| credential_compromise | SEV2 | T1110 | 1 hour |
| lateral_movement | SEV2 | T1021 | 1 hour |
| malware_infection | SEV2 | T1204 | 1 hour |
| insider_threat | SEV2 | T1078 | 1 hour |
| cloud_account_compromise | SEV2 | T1078.004 | 1 hour |
| unauthorized_access | SEV3 | T1190 | 4 hours |
| policy_violation | SEV3 | N/A | 4 hours |
| phishing_attempt | SEV4 | T1566.001 | 24 hours |
| security_alert | SEV4 | N/A | 24 hours |

### Mode B Escalation Triggers (auto-upgrade)

Any single trigger re-declares a higher severity regardless of the table above:

| Trigger | New severity |
|---|---|
| Ransomware note found | SEV1 |
| Active exfiltration confirmed | SEV1 |
| CloudTrail or SIEM disabled | SEV1 |
| Domain controller access confirmed | SEV1 |
| Second system compromised | SEV1 |
| Exfiltration volume exceeds 1 GB | SEV2 minimum |
| C-suite account accessed | SEV2 minimum |

Mode A also reassesses severity on a clock (Atlassian model): severity is assigned at triage and reassessed every 30 minutes; upgrade to SEV1 if impact expands, escalate to executives if a SEV2 is unresolved after 1 hour.

### Escalation Paths

**Mode A (operations):** on-call engineer → Incident Commander → engineering leadership → executives. The IC can pull in any team member, escalate to senior leadership, approve emergency spend, and make the call on communication channels and timing.

**Mode B (security):**

| Severity | Immediate contact | Bridge call | External notification |
|---|---|---|---|
| SEV1 | SOC Lead + CISO (15 min) | Immediate war room | Legal + PR standby; regulatory notification per deadline table |
| SEV2 | SOC Lead (30 min async) | 1-hour bridge | Legal notification if PII involved |
| SEV3 | Security Manager (4 hours) | Async only | None unless scope expands |
| SEV4 | L3 analyst queue (24 hours) | None | None |

SEV1 security escalation chain: SOC Lead → CISO → CEO → Board Chair.

**By incident type (Mode B):**

| Incident type | Primary escalation | Secondary |
|---|---|---|
| Ransomware / APT | CISO + CEO | Board if data at risk |
| PII/PHI breach | Legal + CISO | Regulatory body per deadline table |
| Cloud account compromise | Cloud security team | CISO |
| Insider threat | HR + Legal + CISO | Law enforcement if criminal |
| Supply chain | CISO + Vendor management | Board |

### Stakeholder Communication Cadence (Mode A)

| Stakeholder | SEV1 | SEV2 | SEV3 | SEV4 |
|---|---|---|---|---|
| Engineering Leadership | Real-time | 30 min | 4 hrs | Daily |
| Executive Team | 15 min | 1 hr | End of day | Weekly |
| Customer Support | Real-time | 30 min | 2 hrs | As needed |
| Customers | 15 min | 1 hr | Optional | None |
| Partners | 30 min | 2 hrs | Optional | None |

Stakeholder classes to keep in mind for both modes: engineering leadership, product management, customer support, sales/account management, executives, legal/compliance (internal); customers, partners, vendors, regulators, public/media (external).

---

## Conflict Resolutions

The two source skills disagree in five places. Each resolution below is a decision rule, not a suggestion.

### C1 — Same SEV labels, different criteria (high confidence)

**Conflict:** Mode A scores severity by user impact percentage and revenue loss. Mode B scores it by adversary capability (ransomware, domain controller breach) and data volume. A ransomware note on a non-critical internal server scores SEV4 by impact but SEV1 by taxonomy.

**Resolution:** *both are conditionally true — use the higher of the two.* Rule: **severity = max(ops_severity, security_severity)**, and any Mode B escalation trigger wins outright. A low-impact security incident is still a security incident; the taxonomy exists precisely because impact lags adversary capability. Conversely a total outage with no adversary is a SEV1 on the ops axis alone.

**Failure mode of the resolution:** severity inflation if both axes are applied to noisy alerts. Mitigation: the false-positive filters below run *before* either severity is declared.

### C2 — Bias toward action vs. preserve evidence first (high confidence)

**Conflict:** Mode A's decision framework says "bias toward action over analysis" and "prefer rollbacks to risky fixes under pressure" — a rollback restarts hosts and wipes volatile state. Mode B's anti-pattern #2 explicitly forbids containing before volatile evidence is collected: rebooting or isolating destroys RAM, processes, and connections.

**Resolution:** the mode decides the order.
- **Mode A (no adversary):** act first. Rollback, restart, fail over. Analysis happens in the PIR.
- **Mode B (adversary suspected or confirmed):** **volatile evidence acquisition runs in parallel with containment, never after.** No reboot, no isolation, no credential revocation until RAM and live network state are captured or a human has explicitly accepted the evidence loss. Mode A's "bias toward action" is suspended for the specific actions that destroy evidence.
- **When unsure whether an adversary is involved:** default to Mode B ordering. The asymmetry is decisive — restoring service early costs revenue; destroying evidence costs the entire investigation plus regulatory penalties.

**Vulnerability check:** a genuinely destructive live ransomware payload actively encrypting could argue for immediate isolation to stop spread. That is the accepted exception: imminent catastrophic and *ongoing* data destruction justifies isolation, but RAM capture should still be attempted in the same minute and the loss documented if it cannot be. The decision and rationale go into the evidence chain either way.

### C3 — IC full authority vs. mandatory human approval gates (high confidence)

**Conflict:** Mode A gives the IC full authority for emergency decisions, including approving rollback vs. fix-forward and emergency spend. Mode B states human approval is non-negotiable for all mutating containment actions, which reads as a limit on IC authority.

**Resolution:** these target different things. The IC *is* the human approval gate — the rule forbids **automated** containment executing without a human decision, it does not forbid an IC from deciding. Rule: **the IC's authority is total and personal; it is never delegated to automation.** Every mutating containment action (network isolation, credential revocation, shutdown) carries an explicit IC-or-above approval, timestamped and logged with rationale. Decisions made under uncertainty are logged anyway — undocumented decisions cannot be defended in regulatory investigations.

### C4 — Internal response-time discrepancies inside Mode A (medium confidence)

**Conflict:** the source skill contradicted itself on response times. Its SKILL.md said SEV2 on-call response within 15 minutes and IC within 30; its README summary table said SEV2 response time 15 minutes; its own framework reference said SEV2 IC assigned within 15 minutes and responders mobilized within 30. SEV3 was stated as "2 hours" in one place and "acknowledged within 1 hour, investigation within 4 hours" in another.

**Resolution:** adopt the more granular framework-reference figures, which are the operationally useful ones, and treat the coarser numbers as approximations. Authoritative targets for Mode A:

| Level | Acknowledge | IC assigned / responders mobilized |
|---|---|---|
| SEV1 | 5 min | IC + on-call paged within 5 min; all hands within 15 min |
| SEV2 | 15 min | IC within 15 min; responders mobilized within 30 min |
| SEV3 | 1 hour | Investigation started within 4 hours |
| SEV4 | 1 business day | Prioritized against backlog |

Where a source said "next business day response acceptable outside hours" for SEV3, that applies only to organizations without 24x7 staffing — an explicitly documented exception, not the default.

### C5 — Rollback vs. fix-forward (medium confidence)

**Conflict:** Mode A recommends preferring rollback under pressure in its best-practices section but also tasks the IC with approving "rollback vs. fix-forward strategies" without a selection rule.

**Resolution:** **rollback is the default when a recent change is implicated and the blast radius of rolling back is smaller than the blast radius of the incident.** Fix-forward is justified only when: the change is not implicated, rollback is impossible (e.g., schema migrations, data-destructive migrations), or rollback would itself cause data loss. The IC owns the trade-off call between speed and risk, and must validate the fix before resolution is declared. Plan for secondary failures and cascading effects either way.

---

## Step-by-Step Procedure

The unified lifecycle below merges Mode A's seven phases (detect, triage, mobilize, investigate, mitigate, resolve, postmortem) with Mode B's NIST SP 800-61-aligned and DFRWS-aligned sequence. Times are relative to first detection (T+0).

### Phase 1 — Detection and intake (T+0)

- Event arrives from SIEM, EDR, monitoring, threat intel, or user report.
- Record the detection timestamp. In Mode B, this is the legal anchor for notification clocks.
- **Corroborate before declaring.** Do not classify from a single source — one SIEM alert alone frequently misclassifies. Collect at least two independent signals before declaring SEV1.
- Mode B: run false-positive filtering *before* any escalation (see below).

### Phase 2 — Triage and classification (T+5)

```bash
# Mode A: classify an operational incident
echo '{"description":"Payment API 500 errors, 80% of users affected","affected_users":"80%","business_impact":"high"}' \
  | python3 scripts/incident_classifier.py --format text
# or the weighted multi-dimensional scorer:
python3 scripts/severity_classifier.py assets/sample_incident_data.json --format markdown

# Mode B: classify a security event with false-positive filtering
echo '{"event_type":"ransomware","host":"prod-db-01","user":"svc_backup"}' \
  | python3 scripts/incident_triage.py --classify --false-positive-check --json
```

> **Exit code encodes severity, not success.** `severity_classifier.py` exits
> `0` for SEV3/SEV4, `1` for SEV2, and `2` for SEV1, so a *successful*
> classification of a major incident returns a non-zero exit code. Do not gate
> on `$?` alone — read the output. The bundled sample is a SEV2, so the command
> above ends with exit 1 even though it ran correctly. *(verified by execution)*

Decide the mode (A, B, or both), apply the severity rule from C1, and record the classification confidence.

**Exit codes from `incident_triage.py`** (machine-readable escalation signal):

| Code | Meaning | Required response |
|---|---|---|
| 0 | SEV3/SEV4 or clean | Standard ticket-based handling |
| 1 | SEV2 — elevated | 1-hour bridge call, async coordination |
| 2 | SEV1 — critical | Immediate 15-minute war room, all hands |

### Phase 3 — Mobilization (T+5 to T+15)

- Assign the IC. SEV1/SEV2: page the IC; do not wait for consensus.
- Open the dedicated incident channel (one per incident) and the bridge/war room for SEV1/SEV2.
- Assign Scribe, Communications Lead/Customer Liaison, Operations Lead. Separate the operational and communication tracks (C-resolved role separation).
- Create the incident tracking ticket.
- Mode B SEV1: page CISO, open war room, **start the regulatory clock** at declaration.
- Send the initial incident notification (template below) and post the first status page update.

### Phase 4 — Investigation (parallel with Phase 5)

- Mode A: check recent deployments, review error logs, verify dependencies.
- Mode B: **forensic collection begins now, volatile-first**, in parallel with containment assessment — never after (see C2).
  - DFRWS six phases: Identification and Preservation (immediate) → Collection in volatility order (immediate) → Examination (within 2 hours) → Analysis (within 4 hours) → Presentation with chain of custody (before closure).
  - Volatile order: live memory/RAM dump → running processes and open connections (`netstat`, `ps`) → logged-in users and sessions → system uptime and current time (timeline anchor) → environment variables and loaded kernel modules.
  - Every artifact: SHA-256 at acquisition, UTC timestamp with offset, tool provenance (Volatility, FTK Imager, dd, CloudTrail export), investigator identity, transfer log.
- Reconstruct the timeline as events arrive (see Tools).

### Phase 5 — Mitigation and containment (T+15 onward)

- Mode A: execute the runbook mitigation strategy; prefer rollback per C5; validate at each checkpoint.
- Mode B: **human approval gate at T+30 for any mutating containment action** (network isolation, credential revocation). Execute approved containment at ~T+45. Never automate past the gate.
- At T+60: assess containment effectiveness; brief Legal if PII/PHI scope is confirmed.
- Update stakeholders on the committed cadence — including when there is no new information. Absence of an update reads as absence of progress.

### Phase 6 — Resolution and recovery (T+ hours)

- Restore service; run data consistency checks; validate performance and end-to-end functionality.
- Confirm on monitoring metrics, not on the absence of complaints.
- Update status page, notify stakeholders, and schedule the PIR.
- Mode B: eradication and recovery plan by ~T+8h; final forensic evidence package and dwell-time estimate by ~T+4h. **Operational closure is not investigation closure** — forensic reporting and regulatory submissions continue after the incident is operationally closed.

### Phase 7 — Post-incident (within days)

- Hold a blameless PIR: focus on system failures, not individual mistakes.
- Generate the PIR/postmortem (see *Post-Incident Review and RCA*).
- Assign action items with specific owners and due dates; track progress publicly.
- Update runbooks with lessons learned; share PIRs broadly.
- Submit regulatory notifications within their deadlines (see *Regulatory Notification Obligations*).

### Workflow reference: full SEV1 security incident timeline

```
T+0    Detection arrives (SIEM alert, EDR, user report)
T+5    Classify with incident_triage.py --classify --false-positive-check
T+10   If SEV1: page CISO, open war room, start regulatory clock
T+15   Initiate forensic collection (volatile evidence first)
T+15   Containment assessment (parallel with forensics)
T+30   Human approval gate for any containment action
T+45   Execute approved containment
T+60   Assess containment effectiveness, brief Legal if PII/PHI scope
T+4h   Final forensic evidence package, dwell time estimate
T+8h   Eradication and recovery plan
T+72h  Regulatory notification submission (if GDPR/NIS2 triggered)
```

### Tabletop exercises

Simulate classification without a real event — useful for validating escalation paths:

```bash
# Simulate SEV1 ransomware
echo '{"event_type":"ransomware","host":"prod-db-01","user":"svc_backup"}' \
  | python3 scripts/incident_triage.py --classify --severity sev1 --json

# Simulate SEV2 credential compromise
echo '{"event_type":"credential_compromise","user":"admin_user","source_ip":"203.0.113.5"}' \
  | python3 scripts/incident_triage.py --classify --false-positive-check --json

# Verify escalation paths across all 14 types
for type in ransomware data_exfiltration credential_compromise lateral_movement; do
  echo "{\"event_type\": \"$type\"}" | python3 scripts/incident_triage.py --classify --json
done
```

---

## Tools and Scripts

All scripts are Python 3.6+, standard library only, no external dependencies. All accept JSON from a file or stdin and emit text, JSON, or markdown.

### Mode A — operations tooling

| Script | Purpose | Use it when |
|---|---|---|
| `scripts/incident_classifier.py` | Keyword/pattern classification of a text or JSON incident description; recommends teams, initial actions, and a communication template | Fast first-pass triage of a described outage; piping a raw description or alert text; interactive one-off classification |
| `scripts/severity_classifier.py` | Multi-dimensional **weighted** severity scoring across revenue impact, user scope, data/security risk, service criticality, and blast radius; produces escalation path, action plan, and SLA/error-budget impact | You need a defensible, explainable severity score rather than a keyword match; severity will be reviewed or audited |
| `scripts/timeline_reconstructor.py` | Reconstructs a chronological timeline from timestamped events; phase detection, gap analysis, duration and communication-effectiveness metrics | After the fact, from raw event arrays (logs, alerts, chat) |
| `scripts/incident_timeline_builder.py` | Builds structured timelines with phase detection plus generated communication templates and response metrics | When you want the timeline and the stakeholder comms derived from it in one pass |
| `scripts/pir_generator.py` | Full PIR generation with multiple RCA methods (5 Whys, Fishbone, Timeline, Bow Tie), action items, lessons learned, follow-up planning, completeness assessment | The formal post-incident review, especially for complex multi-cause failures |
| `scripts/postmortem_generator.py` | Structured postmortem with 5-Whys analysis, contributing-factor classification, action-item validation, MTTD/MTTR metrics, customer impact summary | A faster, lighter postmortem when 5 Whys is sufficient |

**Tool-selection note (tested):** `incident_classifier.py` is keyword-driven and can mis-route on sparse input — in a smoke test of *"Payment API 500 errors, 80% of users"* it correctly scored SEV1 but recommended **Compliance Team** as the primary response team, which is wrong for an API outage. Prefer `severity_classifier.py` when team routing matters, and always have the IC confirm routing rather than accepting it.

### Mode B — security tooling

| Script | Purpose |
|---|---|
| `scripts/incident_triage.py` | Classifies events into the 14-type taxonomy, applies five false-positive filters, scores severity, determines the escalation path, and performs forensic pre-analysis (IOC summary, dwell time, chain-of-custody steps). Exit code encodes severity. |

**False-positive filter types** applied before escalation:

| Filter | Description | Example patterns |
|---|---|---|
| CI/CD agent activity | Known build/deploy agents flagged as anomalies | jenkins, github-actions, circleci, gitlab-runner |
| Test environment tagging | Assets tagged non-production | test-, staging-, dev-, sandbox- |
| Scheduled job patterns | Expected batch processes triggering alerts | cron, scheduled_task, batch_job, backup_ |
| Whitelisted identities | Explicitly approved service accounts | svc_monitoring, svc_backup, datadog-agent |
| Scanner activity | Known security scanners and vulnerability tools | nessus, qualys, rapid7, aws_inspector |

A confirmed false positive suppresses escalation and logs the suppression reason for audit. Recurring false positives from the same source should be tuned out **at the detection layer**, not filtered repeatedly at triage — filtering is a safety net, not a fix.

**Tool note (tested):** `incident_triage.py` emits `false_positive_indicators` and a `recommended_action` string, but does **not** emit the `false_positive_flag` boolean that the source skill's workflow told users to read. Read `false_positive_indicators` (non-empty list = treat as suspected false positive, verify with the asset owner, then close or reclassify) and the `recommended_action` field instead.

### Sample data and expected outputs

- `assets/` — sample incident data, timeline events, PIR data, classification JSON, and the `runbook_template.md` / `incident_report_template.md` documents. `simple_incident.json` and `simple_timeline_events.json` are minimal smoke-test fixtures.
- `expected_outputs/` — reference outputs showing what each Mode A script produces, useful for verifying a run.
- `references/` — deep-dive documentation (see below).

### Reference documents

| File | Contents |
|---|---|
| `references/incident-response-framework.md` | Source-of-truth framework: PagerDuty / Google SRE / Atlassian model comparison, role definitions, communication protocols, escalation matrix, lifecycle phases |
| `references/incident_severity_matrix.md` | Full severity classification system with decision trees and examples |
| `references/rca_frameworks_guide.md` | 5 Whys, Fishbone (Ishikawa), Timeline analysis, Bow Tie analysis, and framework selection guidelines |
| `references/communication_templates.md` | Severity- and stakeholder-specific templates including escalation and resolution communications |
| `references/sla-management-guide.md` | SLI / SLO / SLA definitions, error budgets, and how to communicate SLA status during and after incidents |
| `references/regulatory-deadlines.md` | Full notification deadline reference across GDPR, PCI-DSS, HIPAA, NY DFS, SEC, CCPA, NIS2, DORA, SOX, Australia Privacy Act, PIPL |
| `references/reference-information.md` | PIR timeline/ownership and runbook reference-information checklist |

---

## Communication Templates

### Initial incident notification (SEV1/SEV2)

```
Subject: [SEV{severity}] {Service Name} - {Brief Description}

Incident Details:
- Start Time: {timestamp}
- Severity: SEV{level}
- Impact: {user impact description}
- Current Status: {investigating/mitigating/resolved}

Technical Details:
- Affected Services: {service list}
- Symptoms: {what users are experiencing}
- Initial Assessment: {suspected root cause if known}

Response Team:
- Incident Commander: {name}
- Technical Lead: {name}
- SMEs Engaged: {list}

Next Update: {timestamp}
Status Page: {link}
War Room: {bridge/chat link}

---
{Incident Commander Name}
{Contact Information}
```

### Executive summary (SEV1)

```
Subject: URGENT - Customer-Impacting Outage - {Service Name}

Executive Summary:
{2-3 sentence description of customer impact and business implications}

Key Metrics:
- Time to Detection: {X minutes}
- Time to Engagement: {X minutes}
- Estimated Customer Impact: {number/percentage}
- Current Status: {status}
- ETA to Resolution: {time or "investigating"}

Leadership Actions Required:
- [ ] Customer communication approval
- [ ] PR/Communications coordination
- [ ] Resource allocation decisions
- [ ] External vendor engagement

Incident Commander: {name} ({contact})
Next Update: {time}
```

### Customer communication

```
We are currently experiencing {brief description of issue} affecting {scope of impact}.

Our engineering team was alerted at {time} and is actively working to resolve the issue. We will provide updates every {frequency} until resolved.

What we know:
- {factual statement of impact}
- {factual statement of scope}
- {brief status of response}

What we're doing:
- {primary response action}
- {secondary response action}

Workaround (if available):
{workaround steps or "No workaround currently available"}

We apologize for the inconvenience and will share more information as it becomes available.

Next update: {time}
Status page: {link}
```

Communication principles for all of the above: be clear and concise (no jargon), be factual (state only what is known, no speculation), be timely (send updates at the committed cadence even with no new information), and send updates to the channel — never in DMs or side threads.

---

## Regulatory Notification Obligations

The notification clock starts at **incident declaration/discovery**, not at investigation completion. Declaring late exposes the organization to maximum penalties even if the incident itself was minor. If scope is unclear at declaration, assume the most restrictive applicable deadline and confirm scope within the first response window; document the assumption and its resolution in the incident record.

| Framework | Incident type | Deadline | Penalty exposure |
|---|---|---|---|
| GDPR (EU 2016/679) | Personal data breach | 72 hours after discovery (to DPA); without undue delay to data subjects if high risk | Up to 4% of global annual turnover or €20M |
| PCI-DSS v4.0 | Cardholder data breach | 24 hours to acquirer and card brands | Card brand fines; potential processing suspension |
| HIPAA (45 CFR 164) | PHI breach >500 individuals | 60 days after discovery (HHS OCR; media notice if state-specific) | Up to $1.9M per violation category per year |
| NY DFS 23 NYCRR 500 | Cybersecurity event | 72 hours to DFS Superintendent | Regulatory sanctions, fines, license revocation |
| SEC Rule (17 CFR 229.106) | Material cybersecurity incident | 4 business days after materiality determination (Form 8-K) | SEC enforcement; restatement risk |
| CCPA / CPRA | Breach of sensitive personal information | Without unreasonable delay | Civil penalties up to $7,500 per intentional violation |
| NIS2 (EU 2022/2555) | Significant incident | 24-hour early warning; 72-hour full notification | Up to €10M or 2% of global turnover |

GDPR specifics: notification to the supervisory authority is required when a breach poses a risk to individuals' rights and freedoms; the exception is genuinely unreadable encrypted data where the key was not compromised. If full information is unavailable within 72 hours, submit what is known and phase in the rest, documenting why. Additional frameworks (DORA, SOX, Australia Privacy Act, PIPL) and GDPR Articles 33/34 detail are in `references/regulatory-deadlines.md`.

---

## Post-Incident Review and RCA

### Requirements

- Mode A: postmortem required for all SEV1/SEV2 (Atlassian: SEV3 optional; PagerDuty: all SEV1/SEV2; Google SRE: all incidents). Adopt the stricter bar: **all SEV1/SEV2 mandatory, SEV3 at IC discretion.**
- Blameless: focus on system failures, not individual mistakes. Encourage honest reporting. Celebrate learning.
- Action items get specific owners and due dates, tracked publicly, prioritized by risk and effort.

### RCA framework selection

| Incident type | Recommended framework | Why |
|---|---|---|
| Process failure | 5 Whys | Simple, direct cause-effect chain |
| Complex system failure | Fishbone + Timeline | Multiple contributing factors |
| High-risk / catastrophic | Bow Tie | Maps preventive and reactive controls around the event |
| Any (baseline) | Timeline analysis | Always applicable; anchors every other method |

### Generating the PIR

```bash
# Full PIR with timeline and chosen RCA method
python3 scripts/pir_generator.py --incident assets/sample_incident_pir_data.json \
  --timeline assets/sample_timeline_events.json --rca-method fishbone --action-items

# Lighter postmortem with 5 Whys and MTTD/MTTR metrics
python3 scripts/postmortem_generator.py assets/sample_incident_data.json --format markdown

# Reconstruct the timeline first if you only have raw events
python3 scripts/timeline_reconstructor.py --input assets/sample_timeline_events.json \
  --detect-phases --gap-analysis --format markdown --output timeline.md
```

PIR documents should include: executive summary, incident overview (ID, timestamps, duration, severity, IC, responders), customer impact, timeline, root cause analysis, contributing factors, lessons learned, action items with owners and due dates, and follow-up recommendations. Use `assets/incident_report_template.md` as the skeleton.

---

## Runbook Generation Framework

Runbooks are how this skill's output becomes reusable. Three playbook classes:

1. **Detection playbooks** — monitoring alert definitions, triage decision trees, escalation trigger points, initial response actions.
2. **Response playbooks** — step-by-step mitigation procedures, rollback instructions, validation checkpoints, communication checkpoints.
3. **Recovery playbooks** — service restoration procedures, data consistency checks, performance validation, user notification processes.

Structure per runbook (full template in `assets/runbook_template.md`): Quick Reference (severity indicators, key contacts, critical commands) → Detection (monitoring alerts, manual detection signs) → Initial Response 0-15 min checklist → Mitigation Strategies (each with "use when", steps, rollback plan) → Recovery and Validation → Common Pitfalls → Reference Information.

---

## Anti-Patterns

Consolidated from both source skills. Each is a failure mode with a mechanism, not a stylistic note.

1. **Starting the notification clock at investigation completion** — GDPR's 72 hours and PCI's 24 hours start at discovery. Late declaration maximizes penalty exposure even for minor incidents.
2. **Containing before collecting volatile evidence** — rebooting or isolating destroys RAM, processes, and connections. Forensic collection runs in parallel with containment, never after.
3. **Skipping false-positive verification before escalation** — escalating every alert to SEV1 degrades SOC credibility and causes alert fatigue. Run the filters before paging the CISO.
4. **Undocumented incident command decisions** — every SEV1 decision, including decisions made under uncertainty, must be logged with timestamp and rationale. Undocumented decisions cannot be defended in regulatory investigations.
5. **Treating incident closure as investigation completion** — incidents close when eradication and recovery are complete. The forensic report and regulatory submissions may continue afterward.
6. **Single-source classification** — classifying from one SIEM alert without corroboration frequently misclassifies. Collect at least two independent signals before declaring SEV1.
7. **Bypassing human approval gates for containment** — automated containment without human approval can cause production outages, destroy evidence, and create liability. Non-negotiable for all mutating containment actions.
8. **One person doing mitigation and communication simultaneously** — context-switching between technical work and stakeholder updates degrades both. Keep the operational and communication tracks separate.
9. **Side-channel decisions** — decisions made in DMs or side threads instead of the incident channel break the shared timeline and the scribe's record.
10. **Accepting script output as authority** — the classifiers are pattern matchers. The IC confirms severity, team routing, and escalation; the tool proposes.

---

## Output Format

This skill produces, depending on the phase:

- **Classification** — text report or JSON: severity with confidence, reasoning, recommended teams, prioritized initial actions with timeouts, communication subject/recipients/urgency. Mode B adds: incident type, MITRE technique, false-positive indicators, escalation path, forensic pre-analysis, IOC summary, chain-of-custody steps.
- **Timeline** — phase-segmented chronological narrative with per-phase durations, event counts, gap analysis, and response metrics (MTTD, MTTR, time-to-engagement).
- **PIR / postmortem** — markdown document: executive summary, incident overview, customer impact, timeline, RCA (method stated), contributing factors, lessons learned, action items with owners and due dates, follow-up recommendations, completeness assessment.
- **Communications** — filled templates per the stakeholder cadence table.
- **Runbooks** — the structured playbook document above.

All outputs are plain markdown/text or JSON. No proprietary tooling is required to read them.

---

## Confidence and Unverified Claims

Confidence in the framework overall: **high.** The severity model, command structure, evidence-handling rules, and anti-patterns are internally coherent, operationally executable, and not contradicted between the two source skills once the mode switch is applied. The conflict resolutions C1-C3 are high confidence; C4 and C5 are medium confidence (they reconcile internal inconsistencies in a single source where the source itself was ambiguous).

Specific claims flagged as unverified or partially verified:

- **Quantified improvements attributed to industry models** — the source framework reference states that a good scribe "reduces postmortem preparation time by 70%", that combining mitigation and communication duties "increased MTTR by 40%" (attributed to Google), and that Atlassian runbooks "reduce MTTR for known issues by 50-60%". These are cited as measured figures but no study or source is given. Treat as directional, not quantitative. *(low confidence)*
- **Regulatory penalty figures** — "up to 4% of global annual turnover or €20M" (GDPR) and "up to $1.9M per violation category" (HIPAA) are consistent with the regulations as commonly summarized, but penalty caps are adjusted periodically and vary by enforcement context. Verify against the current official text before quoting in a legal filing. *(medium confidence)*
- **DORA timelines** — the deadline reference lists a 4-hour initial notification for major ICT-related incidents. DORA's implementing technical standards distinguish incident severity classifications with different clocks; the 4-hour figure applies to the most severe class, not all incidents. *(medium confidence)*
- **Tool behavior** — verified by direct execution: all seven scripts run on Python 3 with standard library only; `incident_triage.py` returns exit codes 0/1/2 correctly mapped to severity (tested with ransomware/credential_compromise/phishing_attempt inputs). Two documentation defects were found and the working substitutes are described in *Tools and Scripts*: the missing `false_positive_flag` field, and `incident_classifier.py`'s unreliable team routing. *(high confidence — directly tested)*
- **Framework attributions** — PagerDuty's role/phase model, Google SRE Chapter 14's dual-track model, and Atlassian's severity-driven handbook model are attributed to their respective published methodologies. The attributions are accurate in character if not in exact wording. *(medium confidence)*

---

## Integration with Existing Tooling

- **Escalation/alerting:** PagerDuty, Opsgenie.
- **Metrics and dashboards:** Datadog, Grafana.
- **Logs:** ELK, Splunk.
- **Coordination:** Slack/Teams (war room), Zoom/Meet (bridge).
- **Status pages:** Statuspage.io and equivalents.
- **Documentation:** Confluence/Notion (PIR storage), GitHub/GitLab (runbook version control), JIRA/Linear (action item tracking).
- **Change management:** CI/CD pipeline integration, deployment tracking, feature flag platforms for fast rollback.

---

*The goal is not to prevent all incidents — impossible. It is to detect quickly, respond effectively, communicate clearly, preserve what the investigation needs, satisfy the legal clocks, and learn continuously.*
