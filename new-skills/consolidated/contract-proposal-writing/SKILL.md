---
name: contract-proposal-writing
description: "Jurisdiction-aware business documents: freelance and development contracts (fixed-price and hourly), consulting retainers, project proposals, statements of work, SaaS partnership agreements, mutual and one-way NDAs, master service agreements, and GDPR data processing addenda. Covers US (Delaware), EU, UK, and DACH (German law) clause differences and DOCX conversion. Use when drafting a client contract, writing a proposal with pricing and timeline, preparing an SOW or MSA, issuing or signing an NDA, or needing GDPR/DPA-compliant data clauses for an EU or DACH engagement."
license: MIT
metadata:
  version: 2.0.0
  author: consolidated from skills by Alireza Rezvani
  category: business
  domain: legal-documents
  updated: 2026-09-17
  consolidated_from:
    - contract-and-proposal-writer
triggers:
  - contract
  - freelance contract
  - development agreement
  - proposal
  - statement of work
  - SOW
  - NDA
  - confidentiality agreement
  - master service agreement
  - MSA
  - retainer agreement
  - GDPR
  - data processing addendum
  - DPA
  - Delaware law
  - German contract
  - work for hire
  - IP assignment
---

# Contract & Proposal Writing

Generate professional, jurisdiction-aware business documents: freelance contracts, project
proposals, SOWs, NDAs, and MSAs, with structured Markdown output and DOCX conversion.

> **NOT A SUBSTITUTE FOR LEGAL COUNSEL.** These templates are strong starting points. Review with a
> qualified attorney for high-value or complex engagements, and before relying on any clause in a
> jurisdiction you have not been advised on. Everything below is template text, not legal advice.

---

## When to use

- Starting a new client engagement and needing a contract quickly.
- A client asks for a proposal with pricing and timeline.
- A partnership or vendor relationship requires an MSA.
- Protecting IP or confidential information with an NDA.
- An EU/DACH project requires GDPR-compliant data clauses.

**Do NOT use this skill when:**

- You need enforceability advice on a specific dispute (see a lawyer).
- The matter involves litigation, regulatory investigation, or employment termination — none of
  these templates address that.

---

## Modes / Frameworks

Single member; the modes are the document families and the jurisdiction layer that cuts across
them.

### Mode 1 — Key Clauses Reference (from `contract-and-proposal-writer`)

| Clause | Options |
|--------|--------|
| Payment terms | Net-30, milestone-based, monthly retainer |
| IP ownership | Work-for-hire (US), assignment (EU/UK), license-back |
| Liability cap | 1x contract value (standard), 3x (high-risk) |
| Termination | For cause (14-day cure), convenience (30/60/90-day notice) |
| Confidentiality | 2–5 year term, perpetual for trade secrets |
| Warranty | "As-is" disclaimer, limited 30/90-day fix warranty |
| Dispute resolution | Arbitration (AAA/ICC/LCIA/DIS), courts (jurisdiction-specific) |

### Mode 2 — Jurisdiction Notes (from `contract-and-proposal-writer`)

**US (Delaware)** — governing law Delaware; work-for-hire doctrine applies (Copyright Act §101);
arbitration under AAA Commercial Rules; non-competes enforceable with reasonable scope and time.

**EU (GDPR)** — a Data Processing Addendum is required if personal data is processed; IP assignment
may require a separate written deed in some member states; arbitration via ICC or a local chamber.

**UK (post-Brexit)** — English law governs; IP under the Patents Act 1977 / CDPA 1988; arbitration
under LCIA Rules; data protection under UK GDPR.

**DACH (Germany / Austria / Switzerland)** — the BGB governs; written form required for certain
clauses (§126 BGB — include an explicit *Schriftformklausel*); the author always retains moral
rights and must explicitly transfer *Nutzungsrechte*; post-contractual non-competes are capped at 2
years and require compensation (§74 HGB); jurisdiction at the Landgericht or DIS arbitration;
DSGVO applies to personal data processing; statutory notice periods (*Kündigungsfristen*) apply.

### Mode 3 — Requirements Intake (from `contract-and-proposal-writer`)

Ask before drafting: document type (contract / proposal / SOW / NDA / MSA); jurisdiction
(US-Delaware / EU / UK / DACH); engagement type (fixed-price / hourly / retainer); parties (names,
roles, addresses); scope summary (1–3 sentences); total value or hourly rate; start/end or duration;
special requirements (IP assignment, white-label, subcontractors).

### Mode 4 — Templates (from `contract-and-proposal-writer`)

Template selection: development contract fixed-price → Template A; consulting retainer →
Template B; SaaS partnership → Template C; NDA mutual → NDA-M; NDA one-way → NDA-OW; SOW → SOW base.
Fill every `[BRACKETED]` placeholder; flag any missing data as **REQUIRED** rather than guessing.

#### Template A — Software Development Agreement (fixed-price)

```markdown
# SOFTWARE DEVELOPMENT AGREEMENT

**Effective Date:** [DATE]
**Client:** [CLIENT LEGAL NAME], [ADDRESS] ("Client")
**Developer:** [YOUR LEGAL NAME / COMPANY], [ADDRESS] ("Developer")

## 1. SERVICES
Developer agrees to design, develop, and deliver:
**Project:** [PROJECT NAME]
**Description:** [1-3 sentence scope]
**Deliverables:**
- [Deliverable 1] due [DATE]
- [Deliverable 2] due [DATE]
- [Deliverable 3] due [DATE]

## 2. PAYMENT
**Total Fee:** [CURRENCY] [AMOUNT]
| Milestone | Amount | Due |
|-----------|--------|-----|
| Contract signing | 50% | Upon execution |
| Beta delivery | 25% | [DATE] |
| Final acceptance | 25% | Within 5 days of acceptance |
Late payments accrue interest at [RATE]% per month.
Client has [10] business days to accept or reject deliverables in writing.

## 3. INTELLECTUAL PROPERTY
Upon receipt of full payment, Developer assigns all right, title, and interest in the
Work Product to Client as a work made for hire (US) / by assignment of future copyright (EU/UK).
Developer retains the right to display Work Product in portfolio unless Client
requests confidentiality in writing within [30] days of delivery.
Pre-existing IP (tools, libraries, frameworks) remains Developer's property.
Developer grants Client a perpetual, royalty-free license to use pre-existing IP
as embedded in the Work Product.

## 4. CONFIDENTIALITY
Each party keeps confidential all non-public information received from the other.
This obligation survives termination for [3] years.

## 5. WARRANTIES
Developer warrants Work Product will substantially conform to specifications for
[90] days post-delivery. Developer will fix material defects at no charge during
this period. EXCEPT AS STATED, WORK PRODUCT IS PROVIDED "AS IS."

## 6. LIABILITY
Developer's total liability shall not exceed total fees paid under this Agreement.
Neither party liable for indirect, incidental, or consequential damages.

## 7. TERMINATION
For Cause: Either party may terminate if the other materially breaches and fails
to cure within [14] days of written notice.
For Convenience: Client may terminate with [30] days written notice and pay for
all work completed plus [10]% of remaining contract value.

## 8. DISPUTE RESOLUTION
US: Binding arbitration under AAA Commercial Rules, [CITY], Delaware law.
EU/DACH: ICC / DIS arbitration, [CITY]. German / English law.
UK: LCIA Rules, London. English law.

## 9. GENERAL
- Entire Agreement: Supersedes all prior discussions.
- Amendments: Must be in writing, signed by both parties.
- Independent Contractor: Developer is not an employee of Client.

CLIENT: _________________________ Date: _________  [CLIENT NAME], [TITLE]
DEVELOPER: ______________________ Date: _________ [YOUR NAME], [TITLE]
```

#### Template B — Consulting Retainer Agreement

```markdown
# CONSULTING RETAINER AGREEMENT

**Effective Date:** [DATE]
**Client:** [CLIENT LEGAL NAME] ("Client")
**Consultant:** [YOUR NAME / COMPANY] ("Consultant")

## 1. SERVICES
Consultant provides [DOMAIN, e.g., "CTO advisory and technical architecture"] services.
**Monthly Hours:** Up to [X] hours/month
**Rollover:** Unused hours [do / do not] roll over (max [X] hours banked)
**Overflow Rate:** [CURRENCY] [RATE]/hr for hours exceeding retainer

## 2. FEES
**Monthly Retainer:** [CURRENCY] [AMOUNT], due on the 1st of each month.
**Payment Method:** Bank transfer / Stripe / SEPA direct debit
**Late Payment:** [RATE]% monthly interest after [10]-day grace period.

## 3. TERM AND TERMINATION
**Initial Term:** [3] months starting [DATE]
**Renewal:** Auto-renews monthly unless either party gives [30] days written notice.
**Immediate termination:** For material breach uncured after [7] days notice.
On termination, Consultant delivers all work in progress within [5] business days.

## 4. INTELLECTUAL PROPERTY
Work product created under this Agreement belongs to [Client / Consultant / jointly].
Advisory output (recommendations, analyses) are Client property upon full payment.

## 5. EXCLUSIVITY
[OPTION A - Non-exclusive:] This Agreement is non-exclusive. Consultant may work with other clients.
[OPTION B - Partial exclusivity:] Consultant will not work with direct competitors of Client
during the term and [90] days thereafter.

## 6. CONFIDENTIALITY AND DATA PROTECTION
EU/DACH: If Consultant processes personal data on behalf of Client, the parties
shall execute a Data Processing Agreement (DPA) per Art. 28 GDPR.

## 7. LIABILITY
Consultant's aggregate liability is capped at [3x] the fees paid in the [3] months
preceding the claim.
```

#### Template C — SaaS Partnership Agreement

```markdown
# SAAS PARTNERSHIP AGREEMENT

**Effective Date:** [DATE]
**Provider:** [NAME], [ADDRESS]
**Partner:** [NAME], [ADDRESS]

## 1. PURPOSE
Provider grants Partner [reseller / referral / white-label / integration] rights to
Provider's [PRODUCT NAME] ("Software") subject to this Agreement.

## 2. PARTNERSHIP TYPE
[ ] Referral: Partner refers customers; earns [X]% of first-year ARR per referral.
[ ] Reseller: Partner resells licenses; earns [X]% discount off list price.
[ ] White-label: Partner rebrands Software; pays [AMOUNT]/month platform fee.
[ ] Integration: Partner integrates Software via API; terms in Exhibit A.

## 3. REVENUE SHARE
| Tier | Monthly ARR Referred | Commission |
|------|---------------------|------------|
| Bronze | < $10,000 | [X]% |
| Silver | $10,000-$50,000 | [X]% |
| Gold | > $50,000 | [X]% |
Payout: Net-30 after month close, minimum $[500] threshold.

## 4. INTELLECTUAL PROPERTY
Each party retains all IP in its own products. No implied licenses.
Partner may use Provider's marks per Provider's Brand Guidelines (Exhibit B).

## 5. DATA AND PRIVACY
Each party is an independent data controller for its own customers.
Joint processing requires a separate DPA (Exhibit C - EU/DACH projects).

## 6. TERM
Initial: [12] months. Renews annually unless [90]-day written notice given.
Termination for Cause: [30]-day cure period for material breach.

## 7. LIMITATION OF LIABILITY
Each party's liability capped at [1x] fees paid/received in prior [12] months.
Mutual indemnification for IP infringement claims from own products.
```

#### GDPR Data Processing Addendum (EU/DACH clause block)

```markdown
## DATA PROCESSING ADDENDUM (Art. 28 GDPR)

Controller: [CLIENT NAME]
Processor: [CONTRACTOR NAME]

### Subject Matter
Processor processes personal data on behalf of Controller solely to perform services
under the main Agreement.

### Categories of Data Subjects
[e.g., end users, employees, customers]

### Categories of Personal Data
[e.g., names, email addresses, usage data]

### Processing Duration
For the term of the main Agreement; deletion within [30] days of termination.

### Processor Obligations
- Process data only on Controller's documented instructions
- Ensure persons authorized to process have committed to confidentiality
- Implement technical and organizational measures per Art. 32 GDPR
- Assist Controller with data subject rights requests
- Not engage sub-processors without prior written consent
- Delete or return all personal data upon termination

### Sub-processors (current as of Effective Date)
| Sub-processor | Location | Purpose |
|--------------|----------|---------|
| [AWS / GCP / Azure] | [Region] | Cloud hosting |
| [Other] | [Location] | [Purpose] |

### Cross-border Transfers
Data transfers outside EEA covered by: [ ] SCCs  [ ] Adequacy Decision  [ ] BCRs
```

### Mode 5 — DOCX Conversion (from `contract-and-proposal-writer`)

```bash
# Install pandoc
brew install pandoc        # macOS
apt install pandoc         # Ubuntu/Debian

# Basic conversion
pandoc contract.md -o contract.docx --reference-doc=reference.docx

# Numbered sections (legal style)
pandoc contract.md -o contract.docx --number-sections -V documentclass=article -V fontsize=11pt

# With a custom company template
pandoc contract.md -o contract.docx --reference-doc=company-template.docx
```

Note: `-V` variables such as `geometry:margin=1in` are LaTeX options and have no effect on DOCX
output; they are harmless but do not set margins for a .docx. Use `--reference-doc` to control
page setup.

---

## Common pitfalls

1. **Missing IP assignment language** — "work for hire" alone is insufficient in the EU; in DACH
   you need explicit assignment of *Nutzungsrechte*.
2. **Vague acceptance criteria** — always define what "accepted" means (written sign-off, X days
   to reject).
3. **No change-order process** — scope creep kills fixed-price projects; add a clause for
   out-of-scope work.
4. **Jurisdiction mismatch** — choosing Delaware law for a German-only project creates enforcement
   problems.
5. **Missing limitation of liability** — without a cap, one bug could mean unlimited damages.
6. **Oral amendments** — contracts modified verbally are hard to enforce; always require written
   amendments.

## Best practices

- Use **milestone payments** over net-30 for projects >$10K — reduces cash flow risk.
- For EU/DACH: always check whether a DPA is needed (any personal data = yes).
- For DACH: include a **Schriftformklausel** (written form clause) explicitly.
- Add a **force majeure** clause for anything over 3 months.
- For retainers: define response-time SLAs (e.g., 4h urgent / 24h normal).
- Keep templates in version control; track changes with `git diff`.
- Review annually — laws change, especially GDPR enforcement interpretation.
- For NDAs: always specify return/destruction of confidential materials on termination.

---

## Conflict resolutions (explicit decision rules)

Single-member family; the conflicts below are the tensions inside the templates and at the
boundary with sibling skills.

### Conflict A — Who does the liability cap favor: 1x or 3x?

Template A caps liability at 1x total fees (developer-drafted, developer-favorable); Template B
caps at 3x the preceding 3 months' fees (consultant-drafted, more client-favorable in relative
terms); Template C uses 1x of prior 12 months.

**Resolution (medium confidence — the divergence is intentional, keep all three):** the cap is a
negotiated allocation of risk, not a single correct number. Decision rule: **use 1x** for
fixed-price product delivery where the deliverable's value is bounded and defects are reworkable;
**use 3x** for advisory/retainer work where a bad recommendation can cause consequential loss the
client would otherwise bear uninsured; **use 1x of trailing 12 months** for symmetric partnership
agreements where both parties face the same exposure. Always state the multiplier, the base, and
the reference period explicitly — ambiguity there is the most common drafting defect. Never leave
liability uncapped on either side without flagging it to the user as a deliberate commercial
decision.

### Conflict B — Hardcoded interest rates (1.5%/month in A, 2%/month in B)

**Resolution (high confidence — these are placeholders, not recommendations):** 1.5%/month is ~18%
APR and 2%/month is ~24% APR, which can exceed statutory interest caps or usury limits in the
chosen jurisdiction (DACH statutory default interest is well below this; some US states cap
consumer-adjacent rates). Decision rule: always mark the rate as `[RATE]` for the user to fill
after checking the jurisdiction's permitted maximum and the contractual-vs-statutory rate for B2B.
Do not present these figures as safe defaults.

### Conflict C — "Assigns all right, title, and interest" on full payment vs. portfolio carve-out

The IP clause assigns everything on payment, then immediately carves back a portfolio display
right unless the client objects within 30 days.

**Resolution (high confidence — coherent as written, but order-of-operations matters):** the
carve-out is a license reserved by the developer, not a contradiction. Decision rule: state the
portfolio right as an express *license-back* in the same clause, and for DACH/EU make the
*Nutzungsrechte* transfer explicitly named rather than relying on "all right, title, and interest,"
which does not reliably transfer usage rights in civil-law systems. Where the client is in a
regulated industry (health, finance), assume the portfolio right will be refused and draft
accordingly.

### Conflict D — Boundary with `intl-market-expansion`

The sibling skill covers entity formation and data residency per market (e.g., GmbH minimum
capital, EU data residency preferences), while this skill covers contract clauses per jurisdiction.

**Resolution (high confidence — clean split):** **use this skill for the document and its
clauses**; **use `intl-market-expansion` for the market-level decision** (whether to form an
entity, what local presence is required, what local payment or data-residency expectations exist).
When a DACH contract is needed *because* of a DACH market entry, run the market skill first to
set entity and residency facts, then draft here with those facts as inputs.

### Conflict E — NDA templates (NDA-M / NDA-OW) are referenced but not included in the source

The template table lists NDA-M (mutual) and NDA-OW (one-way), but the member ships no NDA body
text.

**Resolution (high confidence — deliberate drop, documented here):** do not invent NDA bodies.
Instead, this skill supplies the NDA clause set that any NDA needs — definition of confidential
information, exclusions (information already known, independently developed, publicly available,
disclosed pursuant to law), term (2–5 years; perpetual for trade secrets), permitted-use
restriction, return/destruction obligation on termination, and injunctive-relief acknowledgement —
and drafts the NDA from those clauses in the chosen mutual or one-way configuration. The best
practices section already carries the two rules that matter most: always specify return or
destruction on termination, and set the survival term by information type.

---

## Step-by-step procedure

1. **Intake** — run the Mode 3 question set. If jurisdiction is unknown, ask; never default a
   jurisdiction silently.
2. **Select the template** (A / B / C / NDA clause set / SOW base) by document type.
3. **Confirm the commercial defaults with the user** — payment structure, liability cap and base
   (Conflict A), interest rate (Conflict B), IP treatment, termination notice. These are decisions,
   not boilerplate; surface them explicitly.
4. **Draft** — fill all placeholders; mark unfilled ones **REQUIRED**.
5. **Apply the jurisdiction layer** — governing law, IP transfer mechanism appropriate to the
   system (common-law assignment vs. *Nutzungsrechte*), arbitration body, written-form clause for
   DACH.
6. **Add the DPA** if any personal data will be processed on behalf of the client (EU/UK/DACH).
7. **Run the pitfalls checklist** — IP assignment, acceptance criteria, change-order process,
   jurisdiction match, liability cap, written-amendments clause.
8. **Convert to DOCX** with pandoc using `--reference-doc` for page setup.
9. **Flag legal review** — restate the disclaimer, and identify which clauses are jurisdiction-
   sensitive enough to require an attorney (IP transfer in DACH, non-compete compensation,
   liability, data transfers).

---

## Confidence & unverified claims

- **High confidence:** the template structures, clause menus, and the DACH/EU/UK/US jurisdiction
  contrasts are standard commercial drafting practice and internally coherent. Specific legal
  propositions cited are accurate: §126 BGB written form, §74 HGB non-compete cap and compensation,
  work-for-hire under US Copyright Act §101, Art. 28 GDPR DPA requirement, LCIA/AAA/ICC/DIS as the
  respective arbitration bodies.
- **High — disclaimer integrity.** The skill carries and preserves the source's explicit "not a
  substitute for legal counsel" limitation, and this merged version adds explicit flags on the two
  clauses most likely to create liability if copied unthinkingly (interest rates, liability caps).
- **Medium — clause defaults.** "Liability cap 1x standard / 3x high-risk," "confidentiality 2–5
  years," "termination for convenience 30/60/90 days," and "90-day fix warranty" are common market
  practice, not legal requirements, and vary by jurisdiction and deal size. They are starting
  positions to negotiate from.
- **Medium — "milestone payments for projects >$10K"** is a heuristic threshold, not a rule of
  law; the right breakpoint depends on your cash position and the client's credit.
- **Low — arbitrariness of template numbers.** The 50/25/25 milestone split, 1.5%/2% interest,
  3-year confidentiality survival, and $500 payout threshold are placeholders from the source
  member. Every one of them should be replaced with the user's actual commercial terms before the
  document is sent.
- **Not verified — pandoc availability and behavior.** The conversion commands were not executed
  in this environment (pandoc may not be installed). The syntax matches current pandoc usage;
  verify locally before relying on it in a delivery pipeline.
