---
name: medical-device-regulatory
description: "Medical device regulatory affairs and compliance: EU MDR 2017/745 classification, Annex II technical documentation, Annex XIV clinical evaluation, EUDAMED/UDI, post-market surveillance; FDA 510(k)/De Novo/PMA pathway selection and submissions, QSR/QMSR compliance, design controls, CAPA, ISO 14971 risk management with FMEA/FTA, HIPAA for connected devices, and device cybersecurity. Use when classifying a device under MDR Annex VIII, preparing a 510(k) or PMA submission, selecting a regulatory pathway, building a technical file or risk management file, responding to FDA deficiency letters or Notified Body queries, running FMEA or a 5x5 risk matrix, planning CE marking or multi-market approval, or building a HIPAA or cybersecurity case for a connected device."
license: MIT
metadata:
  version: 3.0.0
  author: consolidated from skills by Alireza Rezvani
  category: regulatory
  domain: medical-device-compliance
  updated: 2026-09-17
  consolidated_from:
    - regulatory-affairs-head
    - mdr-745-specialist
    - fda-consultant-specialist
    - risk-management-specialist
  scripts_count: 8
  references_count: 13
---

# Medical Device Regulatory

Regulatory strategy, submissions, and lifecycle compliance for medical device and HealthTech
organisations across FDA, EU MDR, and global markets.

> **REGULATORY DISCLAIMER — read first.** This is advisory prompt content, not regulatory advice and
> not a substitute for a qualified regulatory professional or legal counsel. Medical device
> regulation changes frequently. **Every regulatory deadline, user fee, review timeline, standard
> edition, and submission-format requirement in this skill must be verified against the current
> official source before it is relied on in a submission.** See "Confidence & unverified claims" —
> several items in this skill are known to be date-sensitive and could not be verified at build time.

---

## When to use

**Use this skill when:**

- You need to **classify a device** under EU MDR Annex VIII, or under FDA class I/II/III.
- You are **selecting a pathway**: 510(k) vs De Novo vs PMA, or EU conformity assessment route.
- You are **preparing a submission or technical file**: 510(k) sections, PMA volumes, MDR Annex II
  technical documentation, GSPR compliance matrix, Clinical Evaluation Report.
- You are **implementing or auditing a quality system**: design controls, CAPA, document control.
- You are doing **risk management** under ISO 14971: hazard analysis, FMEA, FTA, risk matrix,
  benefit-risk, residual risk, post-production monitoring.
- You need **HIPAA or cybersecurity** positioning for a connected device or SaMD.
- You are **responding to an agency**: FDA deficiency letters (AI/RTA), Notified Body queries.
- You are planning **multi-market access** (FDA, EU, Health Canada, PMDA, NMPA, TGA, ANVISA).

**Do NOT use this skill when:**

- You need a legally defensible regulatory opinion. Use a qualified professional.
- The device is an **in vitro diagnostic**. The IVD Regulation (EU IVDR 2017/746) and FDA IVD
  pathways have their own classification and submission logic, which this skill does not cover.
- You need **clinical trial regulatory support** beyond IDE feasibility and CER structure (protocol
  design, GCP monitoring, statistics). Only the regulatory boundary is covered here.

---

## Modes / Frameworks

### Mode 1 — Regulatory Strategy *(regulatory-affairs-head)*

The top-level mode. Develops the strategy before any submission work begins.

**New product regulatory strategy workflow:**

1. Gather product information — intended use and indications, device classification, technology
   platform, target markets and timeline.
2. Identify applicable regulations per target market — FDA (21 CFR 820, 510(k)/PMA/De Novo), EU
   (MDR 2017/745, Notified Body), plus Health Canada, PMDA, NMPA, TGA as applicable.
3. Determine the optimal pathway — compare submission types, assess predicate availability,
   evaluate clinical evidence requirements.
4. Develop the regulatory timeline with milestones.
5. Estimate resource requirements and budget.
6. Identify regulatory risks and mitigation strategies.
7. Obtain stakeholder alignment and approval.
8. **Validation:** strategy document approved; timeline accepted; resources allocated.

**Multi-market sequencing** — leverage evidence efficiently:
- Phase 1: FDA + EU (reference markets)
- Phase 2: recognition markets (Canada, Australia)
- Phase 3: major markets (Japan, China)
- Phase 4: emerging markets

The strategy document template, pathway selection matrix, and market priority matrix are in
`references/` (see `eu-mdr-submission-guide.md`, `global-regulatory-pathways.md`,
`iso-regulatory-requirements.md`).

### Mode 2 — FDA Submissions *(fda-consultant-specialist, with regulatory-affairs-head)*

**FDA pathway selection:**

```
Predicate device exists?
├── YES → Substantially equivalent?
│   ├── YES → 510(k)
│   │   ├── No design changes      → Abbreviated 510(k)
│   │   ├── Manufacturing only      → Special 510(k)
│   │   └── Design/performance      → Traditional 510(k)
│   └── NO  → PMA or De Novo
└── NO  → Novel device?
    ├── Low-to-moderate risk → De Novo
    └── High risk (Class III) → PMA
```

**510(k) process in four phases** (planning → preparation → submission → review), each with an
explicit checkpoint. Required sections per 21 CFR 807.87: cover letter, Form 3514, device
description, indications for use (Form 3881), substantial equivalence comparison, performance
testing, software documentation (IEC 62304), labeling, and the 510(k) summary.

**Substantial equivalence comparison** — build the table with a data column, not just a "same /
different" column:

| Characteristic | Predicate (K-number) | Subject device | Same? | Notes |
|---|---|---|---|---|
| Intended use | … | … | ✓ | Identical |
| Technology | … | … | ✗ | New technological characteristic — address below |
| SE conclusion | New technological characteristic does not raise new safety/effectiveness questions; bench data demonstrates equivalent accuracy | | | |

**PMA volumes:** I administrative/device description/manufacturing, II nonclinical studies, III
clinical studies (IDE protocol, data, statistical analysis), IV labeling, V manufacturing and
sterilisation.

**QSR / quality system** — design controls workflow (820.30): design input → output → review →
verification → validation → transfer, each step with a signature verification. CAPA process (820.100):
identify → investigate (root cause) → plan → implement → verify → effectiveness (30–90 days) → close.

### Mode 3 — EU MDR 2017/745 *(mdr-745-specialist)*

**Classification workflow (Annex VIII):** identify duration (transient / short-term / long-term) →
invasiveness level → body system contact → active or not → apply rules 1–22 → for software apply
MDCG 2019-11 → document rationale → **validation: classification confirmed with Notified Body.**

| Factor | Class I | Class IIa | Class IIb | Class III |
|---|---|---|---|---|
| Duration | Any | Short-term | Long-term | Long-term |
| Invasiveness | Non-invasive | Body orifice | Surgical | Implantable |
| Body system | Any | Non-critical | Critical organs | CNS / cardiac |
| Risk | Lowest | Low-medium | Medium-high | Highest |

**Software classification (MDCG 2019-11):** informs a decision about a *non-serious* condition →
IIa; *serious* condition → IIb; drives diagnosis/treatment of a *critical* condition → III.

**Technical documentation (Annex II):** device description and UDI-DI → label and IFU → design and
manufacturing information → GSPR compliance matrix → benefit-risk analysis → verification and
validation → clinical evaluation report.

**Conformity assessment routes:**

| Class | Route | Notified Body involvement |
|---|---|---|
| I | Annex II self-declaration | None |
| Is / Im | Annex II + IX / XI | Sterile / measuring aspects |
| IIa | Annex II + IX or XI | Product or QMS |
| IIb | Annex IX + X, or X + XI | Type examination + production |
| III | Annex IX + X | Full QMS + type examination |

**Post-market surveillance (Chapter VII):** PMS plan (Article 84), complaint handling, vigilance
(Articles 87–92), PSUR, PMCF integration, trend analysis and signal detection.

**EUDAMED and UDI (Article 27):** obtain issuing entity code (GS1 / HIBCC / ICCBBA) → assign UDI-DI
per variant → assign UDI-PI → apply UDI carrier (AIDC + HRI) → register actor → register devices →
upload certificates.

### Mode 4 — ISO 14971 Risk Management *(risk-management-specialist)*

The lifecycle risk mode. Six stages, each with an explicit validation gate:

| Stage | Key activities | Output |
|---|---|---|
| **Planning** | Define scope, acceptability criteria, responsibilities, verification activities, post-production plan | Risk Management Plan |
| **Analysis** | Identify hazards, estimate probability and severity | Hazard Analysis |
| **Evaluation** | Compare to acceptability criteria, ALARP assessment | Risk Evaluation |
| **Control** | Apply the control hierarchy, verify | Risk Control Records |
| **Residual** | Overall assessment, benefit-risk | Risk Management Report |
| **Production / post-production** | Monitor, review, update | Updated Risk Management File |

**Risk control hierarchy (in order of preference):**
1. **Inherent safety by design** — eliminate the hazard, fail-safe design (highest effectiveness)
2. **Protective measures** — guards, alarms, automatic shutdown
3. **Information for safety** — warnings, training, IFU (lowest effectiveness)

**Analysis method selection:** FMEA for component/function failures; FTA for system-level failure;
HAZOP for process deviations; Use Error Analysis for user interaction; Software FMEA for software
behaviour; PHA in early design.

**Post-production update triggers:** serious incident → immediate full risk review; new hazard →
30 days; trend increase → 60 days; design change → impact assessment before implementation;
standards update → gap analysis within the transition period.

### Mode 5 — HIPAA and Device Cybersecurity *(fda-consultant-specialist)*

**HIPAA applicability test:** does the device create, store, transmit, or access PHI? A standalone
diagnostic with no data transmission is out of scope; a connected device transmitting patient data, a
device with EHR integration, or a SaMD storing patient information is in scope; a wellness app that
makes no diagnosis is in scope only if it stores PHI.

**Three safeguard families:** administrative (§164.308 — security officer, risk analysis, workforce
training, incident response, business associate agreements), physical (§164.310 — facility access,
workstation security, device disposal), technical (§164.312 — access control, audit controls,
integrity controls, authentication, transmission security).

**Device cybersecurity** — premarket: threat model (STRIDE, attack trees, trust boundaries), security
controls, SBOM (CycloneDX or SPDX), security testing, vulnerability management plan. Device tier:
Tier 1 (higher risk) if it connects to a network and a cybersecurity incident could cause patient
harm; Tier 2 otherwise. Postmarket: monitor vulnerability sources, assess applicability, patch,
communicate, report per guidance.

**Coordinated vulnerability disclosure:** researcher report → acknowledgment (48 hours) → initial
assessment (5 days) → fix development → coordinated public disclosure.

---

## Conflict Resolutions — Explicit Decision Rules

### CR-1 — FDA 510(k) submission route: eSTAR vs eCopy / ESG portal *(HIGH SEVERITY)*

`regulatory-affairs-head` instructs: *"Prepare eCopy per FDA format requirements (PDF bookmarked,
eCopy cover page)"* and *"Submit via FDA ESG portal with user fee payment."*

`fda-consultant-specialist` instructs: *"Submit via eSTAR."*

These are **mutually exclusive submission routes for the same submission type**, and the difference
is not stylistic — submitting by the wrong route can cause the submission to be refused.

**Resolution: use the eSTAR route (fda-consultant-specialist) for 510(k) submissions.** Confidence:
**medium.**

**Reasoning.** FDA's eSTAR (electronic Submission Template and Resource) is the structured,
templated submission route and has displaced the freeform-PDF eCopy route for premarket submissions.
`fda-consultant-specialist` is also the more FDA-focused of the two members and the more recent in
its submission mechanics, whereas `regulatory-affairs-head` retains the eCopy/ESG language.

**Decision rule:**
- **510(k), De Novo, and PMA** → prepare and submit through **eSTAR**. Do not follow the
  eCopy / ESG instructions in `regulatory-affairs-head`.
- **Other submission types not covered by eSTAR** → the eCopy / ESG route may still be correct.
  Verify which route the FDA currently requires for that specific submission type before preparing
  anything.
- **Do not silently delete the eCopy guidance** — it remains the correct route for some submission
  types, and the user may be working on one of them. State which route applies and why.

**Unverified:** this resolution could not be confirmed against an official FDA source at build time
(web search was unavailable). Verify the current eSTAR applicability and any exemptions before
preparing a submission. The eCopy/ESG instructions in the source skill are dated and should be
treated as suspect until verified.

### CR-2 — Quality system standard: 21 CFR 820 QSR vs ISO 13485 *(HIGH SEVERITY)*

`fda-consultant-specialist` frames the US quality system requirement as the **QSR, 21 CFR Part 820**,
and treats ISO 13485 as a separate EU obligation.

`regulatory-affairs-head` and `mdr-745-specialist` instruct: *"Establish and document QMS per
**ISO 13485**"*, including in the FDA-adjacent parts of their workflows.

These describe **two different regulatory regimes for the same job**.

**Resolution: do not treat them as equivalent; determine the operative regime by date and
jurisdiction, and verify.** Confidence: **low** (the underlying regulatory status could not be
verified — see below).

**Multi-hypothesis analysis of which reading is right:**

1. **Two separate regimes (the traditional reading).** US = 21 CFR 820 QSR; EU = ISO 13485
   certification by a Notified Body. *Supports:* this is the historically correct structure and both
   skills are internally consistent with it. *Refutes:* FDA has moved to harmonise the two.
2. **One harmonised regime.** FDA amended 21 CFR 820 to incorporate ISO 13485 by reference (the
   "Quality Management System Regulation", QMSR), with a compliance date in the past relative to this
   skill's build date. *Supports:* FDA announced this harmonisation direction; it explains why the
   EU-oriented skills route everything through ISO 13485. *Refutes:* this skill cannot confirm the
   rule's status or date from an official source.
3. **Both conditionally true.** Harmonisation is real but transitional — devices and submissions
   already in flight may remain under the prior regime for a defined window.

**Decision rule (use regardless of which hypothesis is correct):**
- If the device is **EU-bound**, ISO 13485 certification is the requirement — no ambiguity.
- If the device is **US-bound**, **verify the current text of 21 CFR Part 820** before building or
  auditing a quality system against it. Do not rely on this skill's characterisation of the US
  requirement, and do not assume the QSR sections cited here (820.20, 820.30, 820.40, 820.50,
  820.70, 820.100, 820.181) are still the operative citations.
- If the harmonised regime is in force, the two skills converge and the ISO 13485 route satisfies
  both. If it is not yet in force or is transitional, the US and EU requirements must be tracked
  separately. **Say which case you are assuming, so the user can correct you.**
- The **design controls and CAPA process logic** in Mode 2 is sound practice under either regime —
  the workflow does not change, only the citation does. Cite the standard or regulation you verified,
  not the one in this skill.

### CR-3 — FDA user fees and review timelines

| Item | regulatory-affairs-head | fda-consultant-specialist |
|---|---|---|
| 510(k) fee | ~$22K (2024) | $21,760 |
| De Novo fee | ~$135K | $134,676 |
| PMA fee | ~$440K | $425,000+ |
| 510(k) review | 90 days (MDUFA) | Traditional 90 / Special 30 / Abbreviated 30 |
| De Novo review | 150 days | 150 days |
| PMA review | 180 days | 180+ days |

**Resolution: treat all fee figures as stale; take the fuller timeline table.** Confidence: **medium.**

The two skills agree to within rounding on 510(k) and De Novo fees; PMA differs ($440K vs $425K+).
FDA user fees are **revised every fiscal year**, so a specific dollar figure is only ever correct for
one FY. Review timelines are more durable: MDUFA performance goals are stable, but the *actual*
decision date is a goal, not a guarantee, and AI/RTA requests stop the clock.

**Decision rule:**
- Never quote a user fee from this skill. Look up the current FDA user fee schedule for the fiscal
  year in which the submission will be made.
- Use the fuller timeline table (Traditional / Special / Abbreviated 30–90 days, De Novo 150, PMA
  180+) — `fda-consultant-specialist` covers the Special and Abbreviated variants that
  `regulatory-affairs-head` omits, and those are the difference between a 30-day and a 90-day
  review.
- Treat every review timeline as a **goal subject to clock stops**, and plan for the substantive
  review window, not the decision date.

### CR-4 — Clinical evidence requirements by class: two different tables

`mdr-745-specialist` (EU) and `regulatory-affairs-head` (EU, slightly different) both give
class-to-evidence tables for EU MDR that differ in wording:

- `mdr-745-specialist`: Class I — risk-benefit analysis; IIa — literature + post-market; IIb —
  systematic literature review; III — comprehensive clinical data (Article 61 requires investigation).
- `regulatory-affairs-head`: Class I — clinical evaluation report; IIa — CE report + PMCF plan;
  IIb — CE report + PMCF + clinical study (some); III — CE report + PMCF + clinical investigation.

**Resolution: use `regulatory-affairs-head`'s version; it is the more precise and more conservative
reading.** Confidence: **medium.**

`regulatory-affairs-head` names the actual deliverables (CER, PMCF plan, clinical investigation),
which is what a submission is built against; `mdr-745-specialist` describes evidence *types* without
naming artefacts, and describes Class I as needing only a "risk-benefit analysis", which understates
the requirement — a Class I device still needs a clinical evaluation under Article 61, even if a
lightweight one.

**Decision rule:** build to the deliverable list (CER + PMCF plan + investigation where the class
demands it), not to the evidence-type list. A Class I device still gets a clinical evaluation; it is
simply lighter. The one thing `mdr-745-specialist` adds that is worth keeping is the Class III
pointer to **Article 61** as the legal basis for the clinical investigation requirement.

### CR-5 — Notified Body selection criteria: two overlapping lists

`mdr-745-specialist` lists: designation scope, capacity, geographic reach, technical expertise, fee
structure. `regulatory-affairs-head` lists: scope, capacity, experience, geography, cost,
communication (responsiveness and query turnaround).

**Resolution: take the union; add "communication" as the tie-breaker.** Confidence: **high.**

The lists are complementary, not contradictory. `regulatory-affairs-head`'s **communication /
query turnaround** criterion is the one practitioners will tell you actually decides the project — a
Notified Body that is technically excellent but takes six weeks to answer a query will blow a
timeline faster than a fee difference.

**Decision rule:** score candidates on designation scope (pass/fail — if they are not designated for
your device category, nothing else matters), then capacity, technical experience, geography, fees,
and finally query turnaround as the tie-break.

### CR-6 — ISO 14971 version and the ALARP framing

Both risk-oriented sources agree on **ISO 14971:2019** (no conflict). One interpretive note worth
flagging: `risk-management-specialist` labels both Medium and High risk as "ALARP" and requires
ALARP demonstration for High.

**Resolution: keep the 5×5 matrix and the ALARP labels, but treat the acceptability criteria as the
manufacturer's own definition, not a fixed standard.** Confidence: **medium.**

ISO 14971 requires the *manufacturer* to define risk acceptability criteria in the risk management
plan. The 5×5 matrix and the Low/Medium/High/Unacceptable bands in this skill are a workable default
starting point, not a mandated calibration. The ALARP concept is widely used but is a
jurisdictional and standards-edition-sensitive framing.

**Decision rule:** state in the risk management plan which acceptability criteria are being used and
where they came from. If a Notified Body or FDA reviewer challenges the ALARP threshold, the
defensible answer is "we defined these criteria in our plan and applied them consistently", not
"ISO 14971 says so".

### CR-7 — Duplicate-but-different FDA submission guides

Both `regulatory-affairs-head` and `fda-consultant-specialist` ship a file named
`fda_submission_guide.md`. They are **different documents** (127 lines vs 400 lines) — not copies.

**Resolution: keep both, renamed.** Confidence: **high.**

`fda-consultant-specialist`'s version is the deep one (pathway decision matrices and submission
requirements). `regulatory-affairs-head`'s version is shorter and strategy-oriented. They serve
different depths of need, so both are preserved in `references/` with the `ra-head__` prefix
disambiguating the shorter one.

**Decision rule:** start with `references/fda_submission_guide.md` (the deep one); read
`references/ra-head__fda-submission-guide.md` when you need the strategy-level summary.

---

## Step-by-Step Procedure

### A. New device, no strategy yet

1. **Determine jurisdiction and class first.** Everything downstream depends on this. Run the MDR
   Annex VIII classification workflow (Mode 3) for EU and the FDA pathway decision tree (Mode 2) for
   US. Do both — a device is frequently a different class in the two markets.
2. **Write the one-sentence intended use.** "Intended patient population, body site, and clinical
   purpose." Classification and substantial equivalence both hinge on this sentence; if it is vague,
   the classification is not defensible.
3. **Select the pathway** using the relevant decision tree. Note predicate K-numbers explicitly.
4. **Write the regulatory strategy document** (Mode 1 template) — target markets and timeline,
   pathway rationale, clinical evidence strategy, risks and mitigation, resources.
5. **Run a gap analysis** — `python scripts/mdr_gap_analyzer.py --device "<name>" --class <class>`
   for the EU side, and `python scripts/qsr_compliance_checker.py --section 820.30` for the quality
   system side.
6. **Decide the QMS regime question explicitly** (CR-2). State the assumption in the strategy
   document so a reviewer can correct it.
7. **Validate:** strategy approved, timeline accepted, resources allocated.

### B. Preparing a submission

1. Confirm pathway suitability (predicate identified, SE argument supportable).
2. Decide on a **Pre-Sub / Q-Sub meeting** — schedule one for novel technology, new intended use,
   complex testing, uncertain predicate, or where clinical data is needed; skip for well-established
   devices with a clear predicate and standard testing.
3. Build the submission against the section checklist for the pathway (Mode 2). Every checkbox
   should map to an evidence document, not an intention.
4. **Build the substantial-equivalence / GSPR comparison table with a data column.** The most common
   deficiency in both FDA and EU reviews is a comparison table that asserts equivalence without
   showing the data that supports it.
5. Run the internal review against the **RTA (Refuse to Accept) checklist** before submitting — an
   RTA hold costs weeks and is entirely preventable.
6. Submit through the correct route (**eSTAR for 510(k)** — see CR-1).
7. Track milestones: `python scripts/fda_submission_tracker.py <project> --type 510k` or
   `python scripts/regulatory_tracker.py --report status`.
8. **Respond to AI/RTA requests within deadline.** Review-cycle compliance is a measurable KPI.

### C. Risk management file

1. **Write the Risk Management Plan before analysing anything** — scope, probability categories P1–P5,
   severity categories S1–S5, the acceptability matrix, responsibilities, verification methods.
   Without a pre-defined acceptability matrix, every later judgement is unprincipled.
2. Define intended use **and reasonably foreseeable misuse**. Misuse is where most real hazards live.
3. Select analysis methods by question (Mode 4 table) and identify hazards across all nine
   categories — do not skip the ones that seem unlikely; the checklist exists because they get missed.
4. Evaluate against the acceptability matrix. Apply the control hierarchy: design first, protection
   second, labelling last. **Labelling is the weakest control and reviewers know it.**
5. **Check whether each control introduced a new hazard.** This step is the one most often skipped,
   and the one that produces the worst audit findings.
6. Verify each control with a defined method and acceptance criteria; evaluate residual risk.
7. Compute and track FMEA RPNs: `python scripts/risk_matrix_calculator.py` (5×5 matrix and RPN) and
   `python scripts/fmea_analyzer.py`.
8. **Set post-production review triggers in advance** — serious incident, new hazard, trend increase,
   design change, standards update — with response times attached.

### D. Connected device: HIPAA and cybersecurity

1. Run the **HIPAA applicability test** (Mode 5). If the answer is ambiguous, treat it as in scope.
2. Inventory all systems handling ePHI and document data flows — you cannot protect what you have not
   mapped.
3. Assess safeguards across all three families; run
   `python scripts/hipaa_risk_assessment.py <project> --category technical`.
4. Build the cybersecurity case: threat model (STRIDE), SBOM (CycloneDX or SPDX), security testing,
   vulnerability plan. Determine Tier 1 vs Tier 2.
5. Establish the **coordinated vulnerability disclosure process before launch**, not after a
   researcher contacts you.

---

## KPIs

| KPI | Target |
|---|---|
| First-time approval rate | > 85% |
| On-time submission | > 90% |
| Review cycle compliance (responses within deadline) | > 95% |
| Regulatory hold time | < 20% of total review days |

These targets are self-set benchmarks from `regulatory-affairs-head`, not industry-mandated values.
Use them as internal goals; do not present them as regulatory requirements.

---

## Scripts

All stdlib-only Python. Verify each runs in the target environment before relying on it.

| Script | Source mode | Purpose |
|---|---|---|
| `mdr_gap_analyzer.py` | EU MDR | Gap analysis against MDR requirements by device class; `--output json`, `--interactive` |
| `regulatory_pathway_analyzer.py` | Strategy | Pathway selection analysis across markets |
| `regulatory_tracker.py` | Strategy | Track submissions, statuses, target dates; `--report status` |
| `fda_submission_tracker.py` | FDA | Track 510(k)/De Novo/PMA milestones and timelines |
| `qsr_compliance_checker.py` | FDA | Assess quality-system compliance by section |
| `hipaa_risk_assessment.py` | FDA | Evaluate HIPAA safeguards by category |
| `risk_matrix_calculator.py` | ISO 14971 | ISO 14971 5×5 risk matrix and FMEA RPN |
| `fmea_analyzer.py` | ISO 14971 | FMEA analysis |

## References

13 files in `references/`: `mdr-classification-guide.md` (Annex VIII rules 1–22, MDCG 2019-11,
worked examples, conformity route selection), `clinical-evidence-requirements.md`,
`technical-documentation-templates.md` (Annex II/III, DHF, GSPR matrix, Declaration of Conformity,
NB submission checklist), `eu-mdr-submission-guide.md`, `global-regulatory-pathways.md`,
`iso-regulatory-requirements.md` (ISO 13485, 14971, 10993, IEC 62304, 62366),
`fda_submission_guide.md` (deep, 400 lines), `ra-head__fda-submission-guide.md` (strategy summary),
`qsr_compliance_requirements.md`, `fda_capa_requirements.md`, `device_cybersecurity_guidance.md`,
`hipaa_compliance_framework.md`, `iso14971-implementation-guide.md`, `risk-analysis-methods.md`,
`risk-assessment-templates.md`.

---

## Output Format

Every output is gated by a **validation step** before it is called complete — this is the discipline
the source skills share, and it maps directly onto how auditors and reviewers think.

Deliverables follow the shape of the artefact being produced:

**Strategy / assessment output:**
```
REGULATORY STRATEGY — [Device name]
Classification: FDA [I/II/III] | EU MDR Class [I/IIa/IIb/III] (Rule [N])
Pathway: FDA [510(k) / De Novo / PMA] | EU: Annex [IX/X/XI] via [NB name or TBD]
Clinical evidence: [CER + PMCF / investigation required]
Key gaps: [numbered, each with an owner and a due date]
ASSUMPTIONS REQUIRING VERIFICATION: [each date-sensitive claim you relied on]
```

**Risk output:**
```
HAZARD [ID]: [description]
Initial risk: P[n] × S[n] = [Low/Medium/High/Unacceptable]
Control: [Option] — [type] — verification [method] against [acceptance criteria]
Residual risk: [level] — [acceptability rationale]
New hazards introduced: [yes/no — if yes, analysed under HAZARD [new ID]]
```

**Compliance output:** a checklist with a status column and, for every open item, an owner and a due
date. An open item without an owner is a finding waiting to happen.

**Mandatory in every output:** a short "verify before use" line listing any date-sensitive claim
(fee, timeline, standard edition, submission route, regulatory citation) that was asserted without a
current official source.

---

## What was deliberately dropped, and why

- **`regulatory-affairs-head`'s ASCII-art decision trees** for FDA pathway selection and EU MDR
  classification. The logic they encode is preserved (and is stated more compactly in Mode 2 and
  Mode 3), but the rendered ASCII trees break alignment at different terminal widths and are harder
  to read than the equivalent tables. `fda-consultant-specialist`'s 510(k) variant decision tree is
  the better of the two and its content is kept.
- **The duplicated plain-text `fda_submission_guide.md`** was not merged into one file. They are
  genuinely different documents at different depths (CR-7); merging would lose the shorter
  strategy-level view.
- **`mdr-745-specialist`'s lower-resolution clinical evidence table** (CR-4). Superseded by
  `regulatory-affairs-head`'s deliverable-level version, with the Article 61 pointer retained.
- **`regulatory-affairs-head`'s eCopy / ESG submission instructions** (CR-1). Not deleted — they are
  quarantined in CR-1 as the superseded route for 510(k), because they may remain correct for
  submission types outside eSTAR's scope.
- **The `triggers:` frontmatter block** from `mdr-745-specialist` and `regulatory-affairs-head`.
  Superseded by trigger phrases embedded in the `description` field, which is what actually drives
  invocation. Both files also lacked `license`, `version`, and `author` metadata; that is corrected
  here.
- **`fda-consultant-specialist`'s reference to ICS-CERT** in postmarket vulnerability monitoring.
  ICS-CERT was folded into CISA; the reference is retained in the source reference file but the skill
  body now says "vulnerability sources" rather than repeating a possibly-stale agency name.

---

## Confidence & unverified claims

**High confidence** (internally consistent, corroborated across 2+ members, and stable regulatory
structure):

- The MDR Annex VIII classification workflow, class matrix, software classification via MDCG
  2019-11, and conformity assessment route table.
- The MDR Annex II technical documentation structure and GSPR compliance matrix approach.
- The ISO 14971 six-stage lifecycle and the risk control hierarchy (design → protection →
  information).
- The 510(k) four-phase process and the 21 CFR 807.87 section list.
- The design controls and CAPA workflows — the process logic is sound under either quality-system
  regime (CR-2); only the citation is uncertain.
- The HIPAA three-safeguard-family structure and the cybersecurity premarket element list (threat
  model, controls, SBOM, security testing, vulnerability plan).
- The multi-market sequencing logic and the documentation efficiency strategy (single source +
  localisation).

**Medium confidence:**

- **CR-1 (eSTAR vs eCopy)** — the direction of the resolution is well-supported by which member is
  more FDA-focused and more recent, and by the general direction of FDA submission modernisation,
  but **this could not be verified against an official FDA source** (web search was unavailable at
  build time). Verify eSTAR applicability and exemptions before preparing a submission.
- **CR-3** — the fee figures are internally consistent between members to within rounding but are
  FY-specific and therefore stale by construction. Never quote them.
- **CR-4** — the preference for the deliverable-level evidence table is a judgement about which
  framing is more useful in a submission, not a determination that the other table is wrong.
- **CR-6** — the ALARP framing is defensible and widely used but is sensitive to standards edition
  and jurisdiction; treat acceptability criteria as manufacturer-defined.

**Low confidence / explicitly unverified — do not rely on without checking:**

- **CR-2 (QSR vs ISO 13485 / harmonised QMSR)** — the most consequential unverified item in this
  skill. The status, text, and effective date of any FDA harmonisation of 21 CFR 820 with ISO 13485
  could not be confirmed. **All 21 CFR 820 section citations in this skill must be verified against
  the current regulation before use.** If a harmonised regime is in force, the two members converge;
  if not, they must be tracked separately. State your assumption explicitly so a user can correct it.
- **Every specific number:** user fees ($21,760 / $134,676 / $425,000+), review timelines (30 / 90 /
  150 / 180 days), the MDR serious-incident reporting windows (2 / 10 / 15 days), the PSUR schedule
  (Class III annual, IIb implantable annual, IIb biennial, IIa "when necessary"), the probability
  frequency bands (P5 > 10⁻³ down to P1 < 10⁻⁶), and the disclosure SLAs (48-hour acknowledgment,
  5-day initial assessment). These are all plausible and mostly consistent with the regulations as
  cited by the source skills, but none was verified against an official source, and several are the
  kind of figure that changes on a schedule. **Check each one against the current official text.**
- **Standard editions** — ISO 14971:2019, ISO 13485, ISO 10993-1, IEC 62304, IEC 62366, ISO 15223-1,
  EN ISO 15223-1. Standards are revised; the edition cited may not be the one a Notified Body
  currently expects.
- **The MDR classification worked examples** (absorbable suture → Class IIb under Rule 8; AI
  diagnostic software → Class IIb under Rule 11 + MDCG 2019-11; cardiac pacemaker → Class III under
  Rule 8). The reasoning is plausible and the rules cited are the right rules, but classification
  conclusions are device-specific and must be confirmed against the full Annex VIII rule text and,
  for EU, with the Notified Body.
- **The KPI targets** (>85% first-time approval, >90% on-time, >95% review-cycle compliance, <20%
  hold time). These are internal benchmarks, not regulatory requirements.
- **No professional-advice claim.** This skill does not constitute regulatory advice, does not create
  any professional relationship, and carries no liability for submission outcomes. Any submission,
  classification, or quality-system decision made using this skill should be reviewed by a qualified
  regulatory professional with access to the current regulations.
