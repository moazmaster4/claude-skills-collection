---
name: qms-capa-management
description: "CAPA (Corrective and Preventive Action) system management for medical device and ISO 13485 quality systems. Root cause analysis method selection (5-Why, fishbone, fault tree, human factors, FMEA), CAPA necessity determination, action planning, effectiveness verification, and CAPA program metrics. Use when running a CAPA investigation, choosing an RCA method, writing a CAPA action plan, verifying CAPA effectiveness, tracking CAPA metrics for management review, responding to an audit finding about CAPA, or fixing recurring nonconformances."
license: MIT
metadata:
  version: 2.0.0
  author: consolidated from skills by Alireza Rezvani
  category: business
  domain: qms-capa-management
  updated: 2026-09-17
  consolidated_from:
    - capa-officer
  references_count: 2
  scripts_count: 2
triggers:
  - CAPA investigation
  - root cause analysis
  - 5 Why analysis
  - fishbone diagram
  - Ishikawa
  - fault tree analysis
  - corrective action
  - preventive action
  - effectiveness verification
  - CAPA metrics
  - nonconformance investigation
  - quality issue investigation
  - CAPA tracking
  - audit finding CAPA
  - ISO 13485 8.5
---

# QMS CAPA Management

Corrective and Preventive Action management for medical device quality management systems: systematic
root cause analysis, action implementation, and effectiveness verification. CAPA is where auditors
look hardest, because it is where "we fixed it" most often means "we treated the symptom."

**Scope note.** Written against ISO 13485:2016 clause 8.5 and FDA expectations for medical device
QMS. For the audit-side view of CAPA (how CAPA is verified *by* an audit), see the companion skill
`compliance-internal-audit`. This skill drives the CAPA record; that one audits it.

---

## When to use

**Use this skill when:**

- A complaint, nonconformance, audit finding, or trend triggers an investigation and you must decide whether a CAPA is even required.
- You need to select an RCA method and justify the choice.
- You are writing a CAPA action plan (containment / correction / corrective / preventive actions).
- You need to define effectiveness criteria and verify a CAPA before closure.
- You report CAPA metrics into management review.
- You are responding to an FDA 483 observation or notified-body finding about CAPA.

**Do NOT use this skill when:**

- The problem is a one-off correction with no systemic cause (just correct it and record it).
- You need an audit of the QMS as a whole (use `compliance-internal-audit`).
- You need a business/executive post-mortem of a failed initiative (use `executive-postmortem`) — different 5-Whys lineage: business root causes are about process and ownership, QMS root causes must be objective-evidence-backed and traceable.

---

## Modes / Frameworks

Each mode is credited to its source member. In a single-member family the "modes" are the distinct
techniques the member carries; they are complementary, not competing.

### Mode 1 — CAPA Investigation Workflow (from `capa-officer`)

The spine: initiation → necessity determination → team → evidence → RCA method selection → root
cause → actions → validation. Every stage ends with an explicit validation step (the member's
signature habit), e.g. step 8: "Root cause explains all symptoms; if eliminated, problem would not
recurrence."

**CAPA necessity determination:**

| Trigger Type | CAPA Required | Criteria |
|--------------|---------------|----------|
| Customer complaint (safety) | Yes | Any complaint involving patient/user safety |
| Customer complaint (quality) | Evaluate | Based on severity and frequency |
| Internal audit finding (Major) | Yes | Systematic failure or absence of element |
| Internal audit finding (Minor) | Recommended | Isolated lapse or partial implementation |
| Nonconformance (recurring) | Yes | Same NC type occurring 3+ times |
| Nonconformance (isolated) | Evaluate | Based on severity and risk |
| External audit finding | Yes | All Major and Minor findings |
| Trend analysis | Evaluate | Based on trend significance |

**Team composition by severity:** Critical → CAPA Officer + Process Owner + QA Manager + SME +
Management Rep. Major → CAPA Officer + Process Owner + SME. Minor → CAPA Officer + Process Owner.

**Evidence collection checklist:** problem description (what/where/when/who/how much); timeline;
relevant records; interview notes; photos/physical evidence; related complaints, NCs, prior CAPAs;
process parameters and specifications.

### Mode 2 — RCA Method Selection (from `capa-officer`, deep-dive in `rca-methodologies.md`)

Selection decision tree (run this before picking a method — the most common CAPA weakness is
defaulting to 5-Whatever-is-in-front-of-me):

```
Is this a proactive assessment (no failure yet)?
  └── Yes → FMEA
Is the issue safety-critical or a system reliability failure?
  └── Yes → FAULT TREE ANALYSIS
Is human error the suspected primary cause?
  └── Yes → HUMAN FACTORS ANALYSIS (HFACS)
How many potential contributing factors?
  ├── 1-2 (linear causation) → 5 WHY
  ├── 3-6 (complex, systemic) → FISHBONE (6M)
  └── Unknown/many → FMEA (proactive) or Fishbone (reactive)
Uncertain? → Start with 5 Why, escalate to Fishbone if it stalls
```

| Method | Use When | Team | Time |
|--------|----------|------|------|
| 5 Why | Single-cause, linear, clear failure point | 1–3 | 30–60 min |
| Fishbone | 3–6 contributing factors, systemic | 3–8 | 2–4 h |
| Fault Tree | Safety-critical, multiple failure pathways | 2–5 | 4–8 h |
| Human Factors | Procedure/training-driven human error | 3–6 | 2–4 h |
| FMEA | Proactive risk assessment (DFMEA/PFMEA) | 4–10 | 8–16 h |

**Do NOT use 5 Why when:** complex multi-factor problem; safety-critical incident; multiple
interacting causes; systemic factors suspected. 5 Whys terminates at "that's just how it works" when
the chain is not linear — the classic CAPA failure auditors cite as "root cause analysis superficial."

Fishbone categories (6M): Man (people), Machine (equipment), Method (process), Material,
Measurement, Mother Nature (environment). A 7th — Management (policy) — is used by the
`root_cause_analyzer.py` script and is worth adding in practice because management-system causes are
where most CAPAs actually terminate.

Fault tree outputs minimal cut sets; single-element cut sets are single points of failure and get
addressed first. FMEA uses RPN = Severity × Occurrence × Detection, with a **high-severity rule:
actions required for S ≥ 9 regardless of RPN.**

**Root cause validation (before any action planning):**
- [ ] Root cause verifiable with objective evidence
- [ ] If eliminated, problem would not recur
- [ ] Within organizational control
- [ ] Explains all observed symptoms
- [ ] No other significant causes unaddressed

### Mode 3 — Corrective Action Planning (from `capa-officer`)

Action types — keep the four categories distinct; conflating them is the most common planning error:

| Type | Purpose | Timeline | Example |
|------|---------|----------|---------|
| Containment | Stop immediate impact | 24–72 h | Quarantine affected product |
| Correction | Fix the specific occurrence | 1–2 weeks | Rework or replace affected items |
| Corrective | Eliminate root cause | 30–90 days | Revise procedure, add controls |
| Preventive | Prevent in other areas | 60–120 days | Extend solution to similar processes |

Action plan components: CAPA number, root cause, action description, type, responsible owner (one
name), due date, resources, measurable success criteria, verification method, implementation
timeline with milestones, and approvals (CAPA Owner / Process Owner / QA Manager).

**Effectiveness indicators:** scope addresses root cause completely (not symptoms); measurable
deliverables (not vague commitments); aggressive-but-achievable timeline; resources allocated;
permanent (not temporary) solution.

### Mode 4 — Effectiveness Verification (from `capa-officer`, deep-dive in `effectiveness-verification-guide.md`)

Plan verification **before** implementation, not after. Verification method selection: data trend
analysis (quantifiable), process audit (compliance), record review (documentation), testing/
inspection (product quality), interview/observation (training/human factors).

Criteria must be SMART. Thresholds by issue type: nonconformance → zero recurrence; process
deviation → ≥95% compliance; complaint → ≥50% reduction; calibration → <2% overdue; training → 100%
pass; documentation → 100% complete; supplier → ≤1% incoming reject.

Sample size: <10 → all; 10–50 → 10; 51–100 → 15; 101–500 → 20; >500 → 25 or 10%, whichever is less.

**Effectiveness determination:** recurrence during verification period → INEFFECTIVE (re-investigate).
No recurrence + all criteria met → EFFECTIVE. Minor gap on one criterion → extend or accept with
justification ("EFFECTIVE WITH CONDITIONS"). Significant gap → INEFFECTIVE.

**Ineffective-CAPA workflow:** reopen (never close as effective) → contain recurrence → re-evaluate
whether the root cause was correct / the action was appropriate / implementation was adequate →
escalate on second ineffective attempt, safety recurrence, or pattern across CAPAs (systemic CAPA).

### Mode 5 — CAPA Metrics and Reporting (from `capa-officer`)

| Metric | Target | Calculation |
|--------|--------|-------------|
| CAPA cycle time | <60 days average | (Close Date − Open Date) / number of CAPAs |
| Overdue rate | <10% | Overdue CAPAs / total open CAPAs |
| First-time effectiveness | >90% | Effective on first verification / total verified |
| Recurrence rate | <5% | Recurred issues / total closed CAPAs |
| Investigation quality | 100% root cause validated | Root causes validated / total CAPAs |

Aging buckets: 0–30 on track → 31–60 monitor → 61–90 warning (escalate) → >90 critical (management
intervention). Monthly management-review input: open count by severity/status, overdue list with
owners, cycle-time trend, effectiveness trend, source analysis, recommendations.

---

## Conflict resolutions (explicit decision rules)

This family has one member, so the conflicts worth stating are the **internal tensions inside the
member's own guidance** and the **boundary with the sibling audit skill**. Each was run through the
multi-hypothesis engine; resolution and confidence are given.

### Conflict A — Is "3+ occurrences" the CAPA trigger, or is one safety event enough?

- Reading 1 (literal table): recurring NC (3+) → Yes; isolated NC → Evaluate. So a single event
  never forces a CAPA.
- Reading 2 (definition-first): ISO 13485 8.5.2 requires action "to eliminate the cause of
  nonconformity" whenever a nonconformity occurs; the count is a heuristic, not a gate.
- Reading 3 (risk-first): severity overrides frequency — one safety-relevant event is a CAPA;
  ten administrative ones may be an observation.

**Resolution (high confidence):** severity dominates frequency. Decision rule — **use A when** the
event touches patient/user safety or product efficacy: CAPA immediately, regardless of count. **Use
B when** the event is quality-only: apply the 3+ recurrence rule. **Use C when** the event is
administrative: trend it and open an Observation. The member's own table encodes exactly this
(safety complaint = "Yes" unconditionally), so this is not a change to the source, only an explicit
statement of the rule that was implicit in the table's structure.

### Conflict B — Verification timeline: the CAPA-side clock vs the audit-side clock

`capa-officer` prescribes a minimum wait period (Critical 30 d / Major 60 d / Minor 90 d) plus a
post-implementation verification window (30–90 / 60–180 / 90–365 days). The sibling
`qms-audit-expert` says Major CAPAs are verified "next audit or within 6 months" and Minor ones at
"next scheduled audit." On their face these disagree about when verification happens.

**Resolution (high confidence — both are true, they are different clocks):** the CAPA-side clock is
a *minimum data-collection period* that the CAPA record must satisfy before closure. The audit-side
clock is a *verification trigger* — the independent check that the CAPA was effective. Decision
rule: the CAPA-side waiting period and verification window govern the CAPA record; where an audit
is the chosen verification method, the audit must fall **inside** the CAPA verification window —
otherwise extend the window or use a different verification method (record review, testing) rather
than closing early. Do not close a CAPA at "next scheduled audit" if that audit precedes the end of
the minimum wait period.

### Conflict C — Minor findings: 60 days (audit view) vs 60–120 days (CAPA view)

The audit skill says Minor → "60 days for correction"; the CAPA skill says corrective actions run
30–90 days and preventive 60–120 days.

**Resolution (high confidence):** these are different action classes, not a contradiction.
"Correction" (fixing the specific occurrence) is due in 60 days; "corrective action" (eliminating
the cause) legitimately runs longer. Decision rule: quote the correction deadline against the audit
finding, and quote the full action-plan timeline inside the CAPA record. Auditors read the
distinction correctly when the CAPA plan labels each action by type.

### Conflict D — Should the 7th fishbone category (Management) be used?

The SKILL.md table lists the classic 6M; the shipped `root_cause_analyzer.py` enumerates 8
categories including Management (Policy) and Software/Data.

**Resolution (medium confidence):** keep 6M as the default taught in the skill (it is what auditors
expect and what reference tables document), and treat Management and Software/Data as **explicit
extensions** to be used when the 6M brainstorm conspicuously misses the real cause. Management is
the honest answer in a large share of real CAPAs; leaving it out altogether causes investigations to
stop at "the operator didn't follow the procedure." Note in the record which categories were used.

---

## Step-by-step procedure

1. **Document the trigger** with objective evidence; state the problem precisely (what, where,
   when, who, how much).
2. **Assess significance** against the necessity table; decide CAPA yes/no/evaluate, and severity
   (Critical/Major/Minor).
3. **Form the investigation team** per the severity-based composition table.
4. **Collect evidence** against the evidence checklist.
5. **Select the RCA method** using the selection decision tree — record *why* this method fits.
6. **Run the RCA** with the corresponding template (5-Why with evidence at each level; fishbone with
   prioritized causes; fault tree with cut sets; HFACS; FMEA worksheet).
7. **Validate the root cause** against the five validation checks. If it fails, go back to step 5
   and change method — a root cause that cannot survive validation is a symptom.
8. **Plan actions** in four labeled tiers (containment / correction / corrective / preventive), each
   with one owner, one due date, measurable success criteria, and a named verification method.
9. **Define the verification plan up front** — method, SMART criteria, threshold, sample size,
   data source, schedule, approvers.
10. **Implement**, then wait the minimum verification period before collecting post-implementation
    data.
11. **Verify effectiveness** — compare to baseline, evaluate against criteria, check for recurrence.
12. **Determine status** (Effective / Effective with Conditions / Ineffective). Ineffective → run
    the ineffective-CAPA workflow, do not close.
13. **Close with documented evidence** and approvals; confirm the closure checklist is complete.
14. **Feed metrics** into the monthly management review; track aging and overdue CAPAs.

---

## Output format

Every CAPA produced by this skill emits three artifacts, in this order:

```
1. ROOT CAUSE REPORT
   PROBLEM: [precise statement]
   METHOD: [5-Why / Fishbone / FTA / HFACS / FMEA] — rationale for choice
   ANALYSIS: [method-specific template with evidence at each step]
   ROOT CAUSE: [one sentence, validated against the 5 checks]

2. ACTION PLAN
   CAPA Number: CAPA-XXXX | Severity: [Critical/Major/Minor]
   ACTION 1: [description]
     - Type: [Containment/Correction/Corrective/Preventive]
     - Responsible: [one name]  Due: [YYYY-MM-DD]
     - Success Criteria: [measurable]  Verification Method: [named]

3. EFFECTIVENESS VERIFICATION REPORT
   | Criterion | Target | Actual | Status |
   Recurrence during period: Y/N
   Determination: [EFFECTIVE / EFFECTIVE WITH CONDITIONS / INEFFECTIVE]
   Approvals: CAPA Owner ___ QA ___ Management (Major/Critical) ___
```

---

## Tools

Both scripts are pure Python 3 standard library — no dependencies. **Run them from a working
directory where output files are wanted**; they write reports into the current directory.

```bash
# Generate sample CAPA input data, then compute program metrics
python3 capa_tracker.py --sample > sample_capas.json
python3 capa_tracker.py --capas sample_capas.json
python3 capa_tracker.py --capas sample_capas.json --output json     # machine-readable
python3 capa_tracker.py --interactive

# Structured root cause analysis
python3 root_cause_analyzer.py --method 5why --problem "Defect rate high in assembly line"
python3 root_cause_analyzer.py --method fishbone --data investigation.json --output json
# methods: 5why | fishbone | fault-tree | kt (Kepner-Tregoe)
```

`capa_tracker.py` reports summary metrics (open/closed/overdue/cycle time/effectiveness), status
distribution, severity and source analysis, aging buckets, overdue list, and recommendations.
`root_cause_analyzer.py` produces a structured RCA report with confidence level and recommended
actions; note that with `--method 5why` and a bare `--problem` (no `--data`) it emits an empty
report skeleton — pass `--data investigation.json` or use `--interactive` for a populated analysis.

Sample CAPA input shape (JSON):

```json
{
  "capas": [
    {
      "capa_number": "CAPA-2024-001",
      "title": "Calibration overdue for pH meter",
      "description": "pH meter EQ-042 found 2 months overdue",
      "source": "AUDIT",
      "severity": "MAJOR",
      "status": "VERIFICATION",
      "open_date": "2024-06-15",
      "target_date": "2024-08-15",
      "owner": "J. Smith",
      "root_cause": "Procedure review gap",
      "corrective_action": "Updated SOP-EQ-001"
    }
  ]
}
```

## References

- `rca-methodologies.md` — method selection matrix, full templates and facilitation guidance for
  5-Why, fishbone, fault tree, human factors (HFACS), and FMEA (severity/occurrence/detection
  scales, RPN, high-severity rule), hybrid approaches, and documentation/retention requirements.
- `effectiveness-verification-guide.md` — verification planning by stage, the five verification
  methods, SMART criteria, sample-size tables, closure checklist, ineffective-CAPA workflow, and
  documentation templates (verification plan, evidence log, trend analysis, interview summary).

---

## Regulatory context

**ISO 13485:2016 Clause 8.5** — 8.5.2 Corrective Action (review nonconformity, determine cause,
evaluate action, implement, review effectiveness) and 8.5.3 Preventive Action (trend analysis,
determine potential causes, evaluate action, implement, review effectiveness).

**FDA** — the member cites 21 CFR 820.100 for CAPA elements (procedures, analysis of quality data
sources, cause investigation, action identification, effectiveness verification, management review).
See the confidence section below: this citation reflects the pre-2026 Quality System Regulation
numbering and needs a current-citation check.

**Common FDA 483 observations (as cited by the member):** CAPA not initiated for recurring issue
(trend analysis not performed); RCA superficial (inadequate investigation training); effectiveness
not verified (no verification procedure); actions do not address root cause (symptom treatment vs.
cause elimination).

---

## Confidence & unverified claims

- **High confidence:** the investigation workflow, RCA method-selection logic, action-type taxonomy,
  verification method selection, SMART criteria, sample-size tables, and metric targets are
  internally coherent and consistent with standard QMS practice. All templates were verified present
  and all scripts were executed successfully in this environment.
- **Medium — FDA citation currency.** FDA's Quality Management System Regulation (QMSR), published
  2 Feb 2024 with an effective date of 2 Feb 2026, incorporates ISO 13485:2016 by reference into
  21 CFR Part 820 and restructures the old QSR subparts; the member's "21 CFR 820.100" CAPA citation
  is pre-QMSR numbering. **Before quoting a CFR citation in a submission or response letter, verify
  the current numbering against the eCFR (21 CFR Part 820).** A web check was attempted during
  consolidation and the search service was unavailable, so this flag is from domain knowledge, not
  from a live source.
- **Medium — metric targets.** Targets (cycle time <60 d, overdue <10%, first-time effectiveness
  >90%, recurrence <5%) are the member's stated benchmarks, not regulatory minimums. They are
  reasonable program goals; treat them as targets to calibrate against your own history, not as
  compliance thresholds.
- **Low — 483 observation list.** The four "common FDA 483 observations" are practitioner-level
  generalizations. Consistent with how CAPA findings appear in practice, but not sourced to a
  specific dataset. Use as a self-audit prompt, not as a citation.
- **Low — timelines (24–72 h containment, 30–90 d corrective, etc.).** Defaults, not requirements.
  Where your own QMS procedure or a regulator-imposed deadline differs, the procedure governs.
