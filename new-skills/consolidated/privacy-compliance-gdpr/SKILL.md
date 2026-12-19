---
name: privacy-compliance-gdpr
description: GDPR / DSGVO and German BDSG privacy compliance toolkit. Use when the user needs a privacy or data-protection audit, a DPIA (Data Protection Impact Assessment, Art. 35), handling of a data subject rights request (access, erasure / right to be forgotten, rectification, restriction, portability, objection, Art. 15-22), a codebase scan for personal data and privacy risks, records of processing activities, international data transfer safeguards, breach notification timing, or German-specific rules (DPO appointment under § 38 BDSG, employee data under § 26, video surveillance under § 4, credit scoring under § 31). Covers EU GDPR plus German national additions.
version: 2.0.0
metadata:
  source_skill: gdpr-dsgvo-expert
  domain: engineering
  consolidated_from: 1 member
  tools:
    - scripts/gdpr_compliance_checker.py
    - scripts/dpia_generator.py
    - scripts/data_subject_rights_tracker.py
  references:
    - references/gdpr_compliance_guide.md
    - references/german_bdsg_requirements.md
    - references/dpia_methodology.md
---

# Privacy Compliance — GDPR / DSGVO / German BDSG

Tools and guidance for EU General Data Protection Regulation (GDPR) compliance,
including the German national additions in the Bundesdatenschutzgesetz (BDSG).

Consolidated from the single member skill `gdpr-dsgvo-expert`. All three scripts
and all three reference guides were carried over, with correctness fixes applied
(see "Fixes applied to the originals" below).

## How to invoke the scripts

Every command below is written against this skill's own directory. The scripts
run from any working directory when given these absolute paths:

```
SKILL=/root/skills_merged/privacy-compliance-gdpr
```

All three scripts are pure standard-library Python 3 — no dependencies, no
installation step.

---

## When to use

Use this skill when the user's goal is any of these:

- **Privacy audit of a codebase** — "scan my repo for GDPR issues", "do we
  process personal data?", "where is our compliance weak?"
- **DPIA** — "is a DPIA required for this feature?", "generate a data
  protection impact assessment", "Art. 35 assessment", anything touching
  profiling, large-scale special category data, systematic monitoring, or
  automated decision-making.
- **Data subject rights request** — a user or customer has exercised a right
  under Art. 15-22 (access, rectification, erasure, restriction, portability,
  objection, automated decisions) and a deadline must be tracked and met.
- **New processing activity assessment** — "we are launching a feature that
  processes personal data, what do we need to do?"
- **German-specific questions** — do we need a Datenschutzbeauftragter (DPO)?
  Employee data, works council co-determination, video surveillance signage,
  credit scoring explainability.
- **Transfer / breach questions** — third-country transfers, standard
  contractual clauses, 72-hour breach notification, Art. 33/34 decisions.

Do **not** use for: non-EU privacy regimes (CCPA, LGPD, PIPL) — the reference
material does not cover them; or for legal advice on a specific supervisory
authority proceeding — this is a practitioner toolkit, not a substitute for a
qualified DPO or lawyer.

---

## Modes / frameworks

The member skill offers four distinct ways of working. They are complementary,
not competing — pick by what the user asked for.

### Mode 1 — Codebase Scan
*Source: `gdpr-dsgvo-expert`, tool `gdpr_compliance_checker.py`*

Static regex scan of source and config files for (a) personal data patterns —
email, phone, IP address, IBAN, credit card, German ID number shape, date of
birth, and Art. 9 special category data (health, biometric, religion) — and
(b) risky code patterns: logging of personal data, tracking without consent,
indefinite retention, third-party transfer without a DPA, unencrypted secrets,
and disabled deletion. Produces a 0-100 compliance score, risk categorisation,
and prioritised recommendations with GDPR article references.

```
python3 $SKILL/scripts/gdpr_compliance_checker.py /path/to/project
python3 $SKILL/scripts/gdpr_compliance_checker.py . --json --output report.json
```

### Mode 2 — DPIA Generation
*Source: `gdpr-dsgvo-expert`, tool `dpia_generator.py`*

Takes a JSON description of a processing activity, runs the Art. 35(3) / WP29
threshold assessment, and emits a structured Markdown DPIA report covering
threshold result, processing description, legal basis, data subjects, data
categories, processing operations, recipients, risk assessment, necessity and
proportionality, DPO consultation, sign-off, and review schedule.

```
python3 $SKILL/scripts/dpia_generator.py --template > input.json      # fill this in
python3 $SKILL/scripts/dpia_generator.py --input input.json --output dpia_report.md
```

### Mode 3 — Data Subject Rights Tracking
*Source: `gdpr-dsgvo-expert`, tool `data_subject_rights_tracker.py`*

A state machine for individual rights requests: log a request with an automatic
30-day deadline, verify identity, track status, extend the deadline for complex
cases, generate a response letter template, and produce a compliance report
showing overdue requests and on-time rate.

```
python3 $SKILL/scripts/data_subject_rights_tracker.py add \
  --type access --subject "John Doe" --email "john@example.com"
python3 $SKILL/scripts/data_subject_rights_tracker.py list --overdue
python3 $SKILL/scripts/data_subject_rights_tracker.py status --id DSR-202601-0001 --update verified
python3 $SKILL/scripts/data_subject_rights_tracker.py template --id DSR-202601-0001
python3 $SKILL/scripts/data_subject_rights_tracker.py report --output compliance.json
```

Supported request types (all 30-day base deadline): `access` (Art. 15),
`rectification` (16), `erasure` (17), `restriction` (18), `portability` (20),
`objection` (21), `automated` (22).

### Mode 4 — Reference Lookups (no script)
*Source: `gdpr-dsgvo-expert`, the three reference guides*

Read these when the user needs the law, not a tool:

| Question | File |
|---|---|
| Legal bases, consent validity, Art. 9 special categories, rights detail, accountability (Art. 30), transfers (Ch. V), breach notification (Art. 33-34) | `references/gdpr_compliance_guide.md` |
| German DPO threshold, employee data, video surveillance, credit scoring, state laws and authorities | `references/german_bdsg_requirements.md` |
| DPIA threshold criteria, WP29 high-risk indicators, 6-phase DPIA process, risk matrix, checklists | `references/dpia_methodology.md` |

---

## Conflict resolutions and decision rules

These are the judgment calls a naive reading of the material can get wrong.

### Rule A — "30 days" vs. "one month" for subject rights
The scripts use a flat 30-day deadline; the law says "without undue delay and in
any event within one month" (Art. 12(3)), extendable by a further two months for
complex requests. **Use the script's 30 days as the operational default** — it
is the conservative reading and keeps a single comparable metric — but if a
request lands near a month boundary, compute calendar months rather than 30-day
blocks. The tracker caps the total at **90 days from receipt** (one month plus
two further months), which is the legal maximum.

### Rule B — Codebase scan findings are leads, not findings
A regex match on "health" or "patient" does not establish that Art. 9 data is
processed — the word may appear in a health-check endpoint, a variable name, or
documentation. **Treat every scanner hit as a prompt to read the file, never as
a compliance conclusion.** The compliance score is a triage signal for where to
spend review time. Any report delivered to the user must carry this caveat; the
script itself prints it.

### Rule C — Consent vs. legitimate interests as the legal basis
The compliance guide lists legitimate interests as suitable for "fraud
prevention, network security, direct marketing (B2B)". Note the asymmetry:
legitimate interests requires a documented **balancing test** (Art. 6(1)(f)),
and public authorities cannot rely on it at all. **Use consent where the data
subject has a genuine free choice; use legitimate interests only where you can
show necessity plus a documented balance, and never for public bodies.** When
generating a DPIA, the script lists the requirements the chosen basis must
satisfy — read them, do not just fill in the field.

### Rule D — German BDSG rules layer on top of GDPR, they do not replace it
Where BDSG opens a clause (DPO threshold § 38, employee data § 26, video § 4,
scoring § 31), the German rule sets a *stricter or more specific* bar that a
Germany-based controller must additionally meet. **Check GDPR first, then check
whether the German addition applies.** The most common trap: the GDPR DPO
requirement is risk-based, so a company can wrongly conclude it needs no DPO,
while § 38 BDSG makes one mandatory at 20+ employees engaged in automated
processing, or whenever any processing requires a DPIA, regardless of headcount.

### Rule E — 72-hour video retention is a rule of thumb, not the law
§ 4 BDSG requires deletion "when no longer necessary". The 72-hour figure comes
from older guidance and some state authority publications. **Do not present 72
hours as a statutory limit**; cite it as a common benchmark and justify any
longer retention case by case. (The reference file has been corrected to say
this explicitly.)

---

## Step-by-step procedures

### Workflow 1 — New processing activity assessment
1. Run the compliance checker on the codebase:
   `python3 $SKILL/scripts/gdpr_compliance_checker.py /path/to/code`
2. Review findings and the score; read the files behind every critical and high
   finding (see Rule B).
3. Decide whether a DPIA is required. Use the threshold workflow in
   `references/dpia_methodology.md`: mandatory supervisory-authority list →
   Art. 35(3) categories → 2+ WP29 criteria → residual "could this be high
   risk?" judgment.
4. If required (or if in doubt), generate the DPIA:
   `--template` → fill in → `--input` → `--output`. Attach the checker report as
   supporting evidence.
5. File the result in the records of processing activities (Art. 30).

### Workflow 2 — Data subject request handling
1. Log the request immediately — the deadline clock starts on receipt:
   `add --type <type> --subject ... --email ...`
2. Verify identity using proportionate measures (do not over-demand documents
   for a simple access request): `status --id <ID> --update verified`.
3. Gather the data across all systems: `status --id <ID> --update in_progress`.
   If the request is complex and you will miss 30 days, extend:
   `status --id <ID> --update extended --note "reason for extension"`.
4. Generate the response letter: `template --id <ID>`, then fill in the bracketed
   placeholders (DPO contact, supervisory authority details, controller name).
5. Send and close: `status --id <ID> --update completed`.
6. Monitor the overall position: `report --output compliance.json`.

### Workflow 3 — German BDSG compliance check
1. Determine whether a DPO is required under § 38: 20+ employees constantly
   engaged in automated processing, **or** any processing that requires a DPIA,
   **or** business involves personal data transfer or market research.
2. If employees are involved, document the legal basis for employee data under
   § 26 and check works council co-determination rights (BetrVG § 87(1) No. 6)
   before introducing any technical monitoring system.
3. If video surveillance is used, comply with § 4: signage with controller
   identity and a rights contact, documented necessity, limited access, and a
   defined deletion trigger.
4. If scoring is used, ensure the procedure is scientifically recognised and its
   core elements explainable (§ 31).
5. Register the DPO with the competent supervisory authority — for private
   sector entities, the authority of the state where the main establishment
   sits.

---

## Output formats

- **Codebase scan** — human-readable table report to stdout, or JSON
  (`summary`, `personal_data_findings`, `code_issues`, `config_issues`,
  `recommendations`) for CI/CD use.
- **DPIA** — a single Markdown document with 11 numbered sections, ending in a
  sign-off table and a review schedule. Delivered as a draft that a human must
  complete and a DPO must sign.
- **Rights tracker** — `dsr_requests.json` (append-only store), plus a JSON
  compliance report (`summary`, `by_status`, `by_type`, `overdue_details`,
  `performance`) and plain-text response letter templates.

---

## Fixes applied to the originals

The member skill was sound overall, but five real defects were found while
verifying it and corrected in this copy. The originals under
`/root/.claude/skills` are untouched.

1. **Tracker crashed on refused requests.** `report()` called
   `datetime.fromisoformat()` on a null completion date for any request in
   status `refused`, since refusing never sets one. Reproduced as a hard
   `TypeError` crash; now counted as `closed_without_response` and excluded
   from the on-time metric.
2. **Deadline extension was uncapped.** Each `--update extended` added 60 days
   to the *current* deadline, so repeated use granted 150 days against a legal
   maximum of 90. Now the deadline is clamped to receipt + 90 days, which also
   makes the operation idempotent.
3. **German ID regex matched any 9-letter word.** `\b[A-Z0-9]{9}\b` under
   `re.IGNORECASE` matched ordinary words like `diagnosis` and constant names,
   producing large numbers of false "government_id, high risk" findings. Now
   case-sensitive and required to contain a digit, and its risk level lowered
   from high to medium to reflect that the shape alone is weak evidence.
4. **Duplicate matches destroyed the compliance score.** Every line-level match
   was a separate finding, so one file with a repeated word produced 40
   critical + 40 high findings and a score of 0. Findings are now deduplicated
   per (pattern, file) with an `occurrences` count; the score reflects distinct
   issues.
5. **Malformed IBAN regex and misleading DPIA denominator.** The IBAN pattern
   could not match real IBANs; corrected to the 15-34 character shape. The DPIA
   report printed "Risk Score: X/100" against an unreachable denominator — the
   true maximum weight is 72, now computed and displayed.

The `missing_consent` code pattern was also moved from a same-line negative
lookahead (which any comment containing "consent" would defeat, and which fired
on every tracking call in a file) to a single file-level check.

---

## Confidence and unverified claims

**High confidence.** Legal article numbering and deadlines used throughout
(Art. 6, 7, 9, 12, 15-22, 25, 28, 30, 33-36, Chapter V), the Art. 12(3)
one-month-plus-two-months deadline structure, the 72-hour breach notification,
the 8-weeks-extendable-to-14 supervisory authority consultation period, the
WP29 two-or-more-criteria rule, and the SCC four-module structure are standard,
stable provisions. The BDSG section numbers (§ 4, § 26, § 31, § 38, § 41) and
the 20-employee DPO threshold are correct as amended.

**Medium confidence.** The list of countries with adequacy decisions is a
moving target — new decisions are adopted and others are challenged, so
`references/gdpr_compliance_guide.md` should be re-checked against the European
Commission's current list before it is relied on in a live transfer decision.
The 72-hour video-retention benchmark is deliberately presented as a rule of
thumb (see Rule E). The German state law and authority table reflects the
post-2018 structure but state-level reorganisations do occur.

**Low confidence / not asserted.** The scanner's regexes are heuristics with
known false-positive and false-negative rates; no claim is made that a clean
scan means a compliant codebase, or that a flagged file means a violation (see
Rule B). No case law, fine amounts, or authority-specific enforcement practice
beyond the general statements in the BDSG reference is asserted. Nothing in
this skill is legal advice.
