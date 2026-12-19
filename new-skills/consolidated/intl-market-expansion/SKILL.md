---
name: intl-market-expansion
description: "International market expansion strategy for a company entering a new country or region: market selection with a weighted scoring matrix, entry-mode choice (export, partnership, local team, entity, acquisition), regulatory gating, localization, regional go-to-market, and the validation-to-scale ramp. Use when the user says 'we're expanding to [country]', 'which international market should we enter first', 'market entry strategy', 'should we open a subsidiary in Germany / hire in Japan / set up in Singapore', 'how do we price for LATAM / Eastern Europe', 'localization plan', 'do we need a local entity', 'country manager hire', 'going global', 'cross-border expansion', 'entering the US from Europe', 'APAC expansion', or is evaluating, prioritising, or planning entry into any market outside the home country."
license: MIT
version: 2.0.0
metadata:
  author: consolidated from skills by Alireza Rezvani
  category: strategy
  domain: international-market-expansion
  family: intl-market-expansion
  updated: 2026-09-21
  consolidated_from:
    - intl-expansion  (/root/.claude/skills/intl-expansion)
  members: 1
  references_count: 2
  templates_count: 1
  sibling_boundary:
    - "competitive-intelligence — profiling and scoring the competitors already in a target market (12-dimension teardowns, battlecards, win/loss, ongoing monitoring program). This skill asks 'who is winning there and can we displace them' as ONE scoring input; the actual profiling, evidence standard, and battlecard belong to competitive-intelligence. Feed its output into the selection matrix, do not rebuild it."
    - "csuite-context-system — each executive role's full operating playbook (charter, dashboard, red flags, cadence). This skill states only what each role CONTRIBUTES to an expansion decision; it does not load the role. For 'how does our CFO actually run', use csuite-context-system."
    - "ma-strategy — the M&A entry mode. This skill names acquisition as an entry mode and gives its trigger; due diligence, valuation, and the 100-day integration plan belong to ma-strategy. As of this writing ma-strategy has no SKILL.md (partial checklists only) — do not represent it as a working dependency."
    - "product-launch-gtm — launch campaign mechanics (phased launch funnels, Product Hunt, launch day, 30-day momentum) in a market you are already in. This skill decides WHICH market and HOW TO ENTER IT; the launch-day campaign is product-launch-gtm."
    - "privacy-compliance-gdpr — the actual GDPR / data-residency implementation work. This skill carries a regulatory GATE that checks whether data residency or privacy law blocks entry; making the company compliant is the other skill's job, and regulated industries need qualified counsel."
    - "compliance-internal-audit — QMS / ISO 13485 internal audit programmes and nonconformity classification. No overlap with market entry; listed because 'regulatory compliance' appears in both descriptions and they are not the same job."
    - "market-entry, competitive-analysis, localization — no merged siblings by these names exist. Their capabilities are: market entry = this skill; competitive analysis = competitive-intelligence; localization = the Localization Checklist in this skill."
---

# International Market Expansion

One decision sequence for entering a new country: **validate → select → choose the entry mode →
clear the regulatory gate → localize → go to market → scale**. Each step has a pass criterion; a
market that fails an early step is dropped or downgraded, not carried forward on enthusiasm.

The core conviction running through every artifact here: **expansion is pulled, not pushed.** The
strongest signal is inbound demand from the market; the weakest is a board member saying "we should
be in X." Every framework below exists to distinguish one from the other before money is committed.

---

## When to use

**Use this skill when:**

- You are **selecting** which international market(s) to enter, or **prioritising** a candidate list.
- You are choosing an **entry mode** — sell remotely, find a partner, hire locally, open a
  subsidiary, or acquire.
- You are **validating demand** in a market before committing resources.
- You are building a **localization plan** (product, go-to-market, or operations).
- You need **market-specific guidance** for a region — DACH, Nordics, France, UK, Southern or
  Eastern Europe, the US, Singapore / Australia / Japan / India, LATAM.
- You are deciding **whether a local entity or a country manager is now justified**.
- You are **pricing for a foreign market** and want the band rather than a currency conversion.
- You are running the **post-entry review**: is this market working, and should we invest more?

**When NOT to use this skill:**

- **You are launching a product or feature, not a country.** A launch campaign in a market you
  already serve is `product-launch-gtm`; a new-country entry is here. The two compose — enter the
  market with this skill, then run the launch with that one.
- **You need a competitor teardown, battlecard, or win/loss programme.** That is
  `competitive-intelligence`. This skill consumes competitor findings as a selection input and does
  not duplicate the evidence standard.
- **You need GDPR, data-residency, tax, or employment-law implementation.** This skill carries a
  *gate* that detects a blocking requirement; executing the remediation is `privacy-compliance-gdpr`
  and qualified counsel. Nothing here is legal advice.
- **You need M&A due diligence or integration planning.** Acquisition is one of this skill's entry
  modes; the deal itself is `ma-strategy` (currently checklists only — see the boundary note).
- **You want a full executive operating playbook.** This skill states each role's contribution to an
  expansion decision; `csuite-context-system` loads the role.
- **You want to be told a market is attractive.** The default posture is sceptical: market research
  saying a market is big is ranked the *weakest* validation signal, and a market can be eliminated
  by the regulatory gate before scoring begins.

---

## Modes / Frameworks

A single-member family, so the source's four phases survive intact as the modes. They are
sequential by default and each has a pass criterion.

### Mode 1 — Validation (4–8 weeks)

Before committing resources, establish whether demand exists. **Signal strength ranking:**

| Signal | Strength | Action |
|--------|----------|--------|
| Inbound inquiries from the market | Strong | Fast-track evaluation |
| Existing customers using you from that market | Strong | Interview them, understand their needs |
| Competitor succeeding there | Medium | Market exists — but so does competition |
| Partner referral | Medium | Validate independently |
| Market research says it is big | Weak | Research ≠ demand |
| Board says "we should be in X" | Weakest | Push back with data |

**Lightweight validation — matched to your motion (CR-7):**

- *Self-serve / SMB motion:* localized landing page with a waitlist; $2–5K targeted ad spend
  measured for conversion; 20 sales conversations.
- *Enterprise / long-cycle motion:* **replace the ad test** — 20+ discovery conversations, 3–5
  local partner conversations, and 1–2 design-partner letters of intent. An ad test will not
  generate $50K of qualified pipeline on a 9-month cycle, and running one anyway manufactures a
  false negative.

**Pass criteria — at least 2 of 3:** qualified pipeline > $50K · waitlist > 100 · a partner willing
to co-sell.

### Mode 2 — Market Selection

Score each surviving market on six weighted factors (weights sum to 100):

| Factor | Weight | How to assess |
|--------|--------|---------------|
| Market size (addressable) | 25% | TAM in your target segment, willingness to pay |
| Competitive intensity | 20% | Incumbent strength, market gaps |
| Regulatory complexity | 20% | Barriers to entry, compliance cost, timeline |
| Cultural distance | 15% | Language, business practices, buying behaviour |
| Existing traction | 10% | Inbound demand, existing customers, partnerships |
| Operational complexity | 10% | Time zones, infrastructure, payment systems |

**The regulatory gate runs BEFORE this matrix (CR-3).** A market with a hard blocker — data
residency you cannot satisfy, a licensing regime you cannot enter, an import/export prohibition —
is eliminated regardless of how it would score. Soft regulatory cost stays in the 20% weight.

Score in `templates/market-selection-scorecard.md`; the scorecard is the artifact this mode produces.

### Mode 3 — Entry Mode and Graduation

| Mode | Investment | Control | Risk | Best for |
|------|-----------|---------|------|----------|
| **Export** (sell remotely) | Low | Low | Low | Testing demand |
| **Partnership** (reseller / distributor) | Medium | Medium | Medium | Markets with strong local requirements |
| **Local team** (hire in-market) | High | High | High | Strategic markets with proven demand |
| **Entity** (full subsidiary) | Very high | Full | High | Major markets, or regulatory requirement |
| **Acquisition** | Highest | Full | Highest | Fast entry with an existing customer base |

**Default path:** Export → Partnership → Local team → Entity. Graduate as revenue justifies.
Acquisition is a shortcut that skips the path, not a step in it — see the `ma-strategy` boundary.

**Upgrade triggers — minimum viable presence to full:**

| Element | MVP | Full | When to upgrade |
|---------|-----|------|-----------------|
| Legal entity | None (sell cross-border) | Local subsidiary | Compliance-mandated, **or** revenue > $500K/yr (CR-2) |
| Team | Remote sales + support | Local office | > 5 local employees |
| Product | English + key translations | Full localization | Customer feedback demands it |
| Payments | International card processing | Local payment methods | Conversion drops |
| Support | Home team covers (extended hours) | Local support team | Volume requires it |

### Mode 4 — Localization

Three checklists; product is non-optional, the other two scale with the entry mode.

**Product**
- [ ] Language (UI, documentation, support content)
- [ ] Currency and pricing — **local pricing, not a conversion** (see CR-1)
- [ ] Payment methods (these vary wildly by market)
- [ ] Date / time / number formats
- [ ] Legal requirements (data residency, privacy)
- [ ] Cultural adaptation — this is not translation

**Go-to-market**
- [ ] Messaging adaptation (what resonates locally)
- [ ] Channel strategy (channels differ by market)
- [ ] Local case studies and social proof
- [ ] Local partnerships and integrations
- [ ] Event / conference presence
- [ ] Local SEO and content

**Operations**
- [ ] Legal entity (if required)
- [ ] Tax compliance
- [ ] Employment law (if hiring locally)
- [ ] Customer support (hours, language)
- [ ] Banking and payments

---

## Regional and Market-Type Guidance

Detail in `references/regional-guide.md` (regions) and `references/market-entry-playbook.md`
(market-type playbooks, launch sequence, metrics). The load-bearing rules:

**Pricing bands — always quoted as a fraction of core-market price (CR-1):**

| Market tier | % of core-market price | Examples |
|-------------|--------------------------|----------|
| Developed (premium positioning) | 100–140% | US, UK, DACH, Nordics |
| Growth | 60–80% | Southern Europe |
| Emerging | 30–60% | Eastern Europe, LATAM, SEA |
| Enterprise, everywhere | Do not discount — add local value instead | — |

**Market-type playbooks:**
- *Within Europe:* UK → Nordics → Benelux → France → Spain → Italy is the common sequencing.
  English works for the Nordics and the Netherlands, not for France / Spain / Italy. Direct sales
  works in DACH and the Nordics; Southern Europe is partner-heavy.
- *Entering the US from Europe:* Delaware C-Corp if seeking US investment. Higher prices and larger
  deals, but faster response expectations and a litigious contracting culture. Start on a coast, not
  middle America.
- *Entering APAC:* not one market. Singapore is the usual hub (English, business-friendly, small
  domestic market); Japan requires a local partner and full Japanese localization; India is large,
  price-sensitive, and often a talent market before a sales market; China is a separate strategy.

**Cross-region rules — what works everywhere:** start with existing pull · invest in local-language
support before local sales · price for the market, not your cost structure · build local case studies
fast · find one strong local partner before hiring.

**What never works:** assuming English is enough even where people speak it · translating marketing
materials without adapting them · ignoring local payment preferences · treating "Europe" or "APAC"
as single markets · sending your best home-market rep without local context.

---

## Conflict Resolutions — Explicit Decision Rules

### CR-1 — Pricing bands were arithmetically contradictory

`market-entry-playbook.md` gives discounts (Growth markets 20–40% off; Emerging 40–60% off).
`regional-guide.md` gives fractions (Eastern Europe "30–50% of Western European pricing", i.e. a
50–70% discount — *deeper* than the playbook's Growth band for the same market). For the US, the
playbook says 20–30% above Europe and the regional guide says 20–40%.

**Resolution: quote every band as a percentage of core-market price, and let the region-specific
number win over the generic band.** Confidence: **medium.**

**Reasoning.** The discount-vs-fraction mix is what created the contradiction — "40% discount" and
"40% of price" are opposite numbers, and the two files used the same words for both. Restating in
one unit eliminates the class of error, not just this instance. On Eastern Europe specifically, the
regional guide is the more market-facing instrument and its number is too specific to be a slip, so
Eastern Europe sits at 30–60% of core price (bridging the Growth floor and the Emerging band)
rather than in the Growth band.

**Decision rule:**
- State every pricing recommendation as **% of your core-market price**, never as "% discount" —
  and if a stakeholder quotes a discount, convert it aloud before acting on it.
- A number in `regional-guide.md` for a specific market overrides the generic band table for that
  market. Say which one you used.
- US: use **20–40% above core** as the range and **20–30%** as the default planning assumption.
- Enterprise deals: never discount — add local value (local support hours, local compliance
  artifacts, local case studies).

### CR-2 — The $500K trigger fires twice, and the entry-mode table says entities are regulation-driven

The MVP table upgrades to a local subsidiary at revenue > $500K/yr; the Phase 3 table fires a
country manager at revenue > $500K ARR; the entry-mode table says an entity is for "major markets,
regulatory requirement" — investment-driven, not revenue-driven.

**Resolution: two separate trigger classes, and the country manager needs a second condition.**
Confidence: **medium-high.**

| Trigger class | Fires when | Rule |
|---------------|------------|------|
| Compliance-mandated entity | Law or a customer requirement demands local presence | **Never gated on revenue.** Establish it at whatever revenue you have, or do not enter. |
| Scale-triggered entity | Revenue > $500K ARR from the market | Optional — a commercial decision, not an obligation. |
| Country manager | Revenue > $500K ARR **AND** product-market-fit evidence in that market | Both conditions. Revenue alone is not fit. |

**Decision rule:** separate the two classes explicitly in the plan. A compliance-mandated entity
brought forward to satisfy a customer or a regulator is correct at any revenue; a scale entity
before $500K ARR is premature. And the country-manager hire additionally requires local
product-market-fit evidence — repeatable acquisition, not one lucky deal — which is what reconciles
the $500K trigger with the "hiring a country manager too early" mistake below.

### CR-3 — Regulatory assessment was ordered after entry-mode selection

The Quick Start sequence runs *Market selection → Entry mode → Regulatory assessment*, yet
regulatory complexity carries 20% of the selection weight and the Common Mistakes table demands
"regulatory assessment BEFORE committing."

**Resolution: split it into a gate and a weight.** Confidence: **high.**

**Decision rule:**
- **The gate** runs during selection and is PASS/FAIL: does any law *block* entry — data residency
  you cannot meet, a licensing regime, import/export controls, industry restrictions? A failing
  market is eliminated before scoring, however attractive. Capture the gate result on the
  scorecard.
- **The weight** stays at 20% and measures *cost and friction* — compliance cost, timeline to
  compliance, and reporting burden — for markets that pass the gate.
- **The assessment** then runs before entry-mode commitment, covering: data residency, industry
  regulations, tax (VAT, withholding, nexus), employment law if hiring, import/export, and the
  timeline to compliance in weeks / months / years.

### CR-4 — "Can we launch before the paperwork is done?" invites regulatory risk

The source asks this as a Key Question without distinguishing blocking from non-blocking
requirements. Taken at face value it recommends operating before compliance.

**Resolution: classify the requirement first; only non-blocking work may run in parallel.**
Confidence: **high.**

**Decision rule:**
- **Blocking** (licensed industries, data-residency mandates, import/export controls, regulated
  products): must be satisfied *before* launch in that market. This skill will not produce a plan
  that launches into a regulated activity without compliance sign-off.
- **Non-blocking** (registrations that can follow, tax-nexus filings, local-currency banking): may
  run in parallel with launch, each with a named owner and a date.
- If unsure which class a requirement is in, treat it as blocking until counsel says otherwise, and
  hand the implementation to `privacy-compliance-gdpr` for privacy/data-residency work. **This is
  not legal advice.**

### CR-5 — Percentage metrics are meaningless at a market's first 10 customers

The metrics table targets < 5% monthly churn and NPS > 30 in month 3, when the customer count
target is 5–10. One churned customer out of eight is 12.5% monthly churn — a "failure" produced by
sample size alone.

**Resolution: counts and narrative below the threshold; percentages only with n and a caveat.**
Confidence: **high.**

**Decision rule:** until a market has **≥ 20 paying customers**, report retention as "X of Y
customers retained" plus the named reason for each loss, never as a percentage. Until you have
**≥ 15 NPS responses**, report the response count and the distribution, not the score. Percentages
quoted below those thresholds are noise and will drive wrong decisions — typically a premature
pivot out of a market that is working.

### CR-6 — The validation bar is not a forecast baseline

Validation passes at ≥ $50K qualified pipeline, and the month-3 target is pipeline at 10x the
revenue target — with a revenue target of $50–100K, that is $500K–1M of pipeline three months after
a $50K validation run, a 10x extrapolation presented as a plan.

**Resolution: validation measures evidence of pull; it does not size the market.** Confidence:
**high.**

**Decision rule:** never extrapolate the validation pipeline into the launch forecast. If validation
produced only the $50K minimum, either re-plan the month-3 pipeline target downward or extend the
timeline — and say which. State the forecast's basis explicitly: "validation produced $X; we assume
a ramp of Y, which gives $Z."

### CR-7 — The validation toolkit is SMB/SaaS-shaped and produces false negatives in enterprise markets

The prescribed tests are a landing page, $2–5K of ads, and 20 calls. Against a 9-month enterprise
cycle, that ad spend cannot produce $50K of qualified pipeline, so an attractive enterprise market
fails the pass criteria for structural reasons.

**Resolution: match the validation instruments to the go-to-market motion; keep the pass criteria.**
Confidence: **medium-high.**

**Decision rule:** self-serve / SMB markets get the landing page, ad, and waitlist tests; enterprise
/ long-cycle markets substitute discovery conversations, partner conversations, and letters of
intent (see Mode 1). Record which instrument set was used — a market scored on the wrong set was
not validated.

### CR-8 — "DACH → EU" and "GDPR already covers you" are factually wrong as written

The Europe playbook is headed "Expanding Within Europe (DACH → EU)" as if DACH sat outside the EU,
and states GDPR "already covers you." Germany and Austria are EU member states; Switzerland is not
and has its own revised data-protection law. The UK has its own UK GDPR with an EU adequacy
decision in force — the regime is *separate*, not "covered."

**Resolution: fix the facts, split DACH, and delegate implementation.** Confidence: **high** on the
membership and separate-regime facts, **medium** on current adequacy status (time-sensitive —
verify before relying on it).

**Decision rule:** treat DACH as two regulatory situations (Germany/Austria inside the EU framework;
Switzerland outside it), state data-protection applicability per country rather than per region,
and check the current UK adequacy position rather than assuming it. GDPR implementation belongs to
`privacy-compliance-gdpr`, not this skill.

### CR-9 — The C-suite role table overlaps `csuite-context-system`

**Not a conflict — a scope rule.** Confidence: **high.**

**Decision rule:** this skill states what each role *contributes to an expansion decision*
(selection, investment sizing, localization roadmap, data residency, local hiring). For the role's
own operating playbook — its dashboard, red flags, cadence, and diagnostic questions — use
`csuite-context-system`. Do not present this table as an executive operating system.

### CR-10 — "Max 1–2 new markets per year" vs. sub-26-week phases

Not a contradiction once the arithmetic is stated: Validation (4–8) + Planning (4–6) + Entry (8–12)
is 16–26 weeks per market, so two markets fit a year when run largely in sequence. Confidence:
**high.**

**Decision rule:** a second concurrent market does not halve the calendar — it doubles the
validation capacity required, which is precisely the failure mode the "too many markets at once"
mistake describes. Run a second market in parallel only if the validation team is genuinely
doubled, and say so.

---

## Step-by-Step Procedure

1. **Load context first.** Look for a product-marketing or company-context file (`.claude/`,
   project root). If it covers the answer, do not re-ask. Missing facts are marked
   `[data needed]`, never invented.
2. **Frame the decision.** Is this a *selection* question (which market), an *entry-mode* question
   (how), or a *review* question (is it working)? Different questions start at different modes.
3. **Ask the diagnostic questions before reaching for a framework.** "Is there pull from the market,
   or are we pushing?" · "What is the cost of entry vs the 3-year revenue opportunity?" · "Can we
   serve this market from HQ, or do we need boots on the ground?" · "Who is winning there and what
   would it take to displace them?" If the user cannot answer the pull question, that is the
   finding — go to Mode 1.
4. **Validate (Mode 1).** Rank the signals. Run the instrument set matched to the motion (CR-7).
   Apply the 2-of-3 pass criteria. A market that fails is closed with the reason recorded, not
   carried forward.
5. **Run the regulatory gate, then score (Mode 2).** Gate first (CR-3), then the six-factor weighted
   matrix in `templates/market-selection-scorecard.md`. Score at least three markets — a single
   scored market is a rationalisation, not a selection.
6. **Clear the regulatory assessment and choose the entry mode (Mode 3, CR-4).** Classify every
   requirement as blocking or non-blocking. Then pick the mode, and set the upgrade triggers in
   advance rather than deciding them later under pressure.
7. **Build the localization plan (Mode 4).** Product is mandatory; GTM and operations scale with the
   mode. Set local pricing using the bands in CR-1, as a percentage of core-market price.
8. **Plan the launch sequence.** Weeks 1–2 minimum-viable product localization · 3–4 local pricing
   and payments · 5–6 marketing launch · 7–8 sales activation and partner launch · 9–12 iterate on
   the first customers. Campaign-day mechanics belong to `product-launch-gtm`.
9. **Over-invest in the first 10 customers.** Weekly check-ins for 90 days, a dedicated support
   contact, a feedback loop to product, case studies, and a referral programme. These are the
   market's foundation, not an expense line.
10. **Review against the ramp, using counts below threshold (CR-5).** Report what the market is
    actually doing; where a metric is below its minimum n, say so rather than quoting a number.
11. **Decide on further investment against the scale triggers** — pipeline > 3x capacity, > 30% of
    support tickets in the local language, a compliance-mandated entity, revenue > $500K ARR, or 3+
    enterprise deals requiring local presence. For the country manager, both conditions (CR-2) and
    the profile below must hold.
12. **Record the decision.** Market, entry mode, the gate result, pricing basis, and the review date
    — so the next session can check whether the assumptions held.

**Country-manager profile:** must have domain expertise, a local network, and a startup mentality;
nice to have experience with your type of product; the ideal is a generalist who can sell, support,
and partner. **Red flag: someone who wants to build a big team immediately.**

**Common mistakes — with their preventions:**

| Mistake | Why it happens | Prevention |
|---------|---------------|------------|
| Entering too many markets at once | FOMO, board pressure | Max 1–2 new markets per year (CR-10) |
| Copy-pasting the home-market GTM | Assuming buyers are the same | Research local buying behaviour |
| Underestimating regulatory cost | "We'll figure it out" | The gate and assessment before commitment (CR-3) |
| Hiring too early | Optimism | Prove demand before hiring a local team (CR-2) |
| Wrong pricing — just converting | Laziness | Research local willingness to pay; use the bands (CR-1) |
| Building a full local team before the model is proven | Optimism | Graduate through the modes, don't skip |
| Letting the local team operate independently | Out of sight | Integrate them, don't isolate them |
| Ignoring local competition | They know the market better | `competitive-intelligence` feeds the matrix |

---

## Role Contributions

What each role owes an expansion decision — contributions, not operating playbooks (CR-9).

| Role | Contribution |
|------|--------------|
| CEO | Market selection, strategic commitment |
| CFO | Investment sizing, ROI modelling, entity structure |
| CRO | Revenue targets, sales-model adaptation |
| CMO | Positioning, channel strategy, local brand |
| CPO | Localization roadmap, feature priorities |
| CTO | Infrastructure, data residency, scaling |
| CHRO | Local hiring, employment law, compensation |
| COO | Operations setup, process adaptation |

---

## Output Format

Bottom line first, no preamble:

```
**Bottom Line:** [The recommendation — enter / defer / reject this market, and in which mode]

**What:** [What is true about this market, with a confidence tag]
**Why:** [The evidence — validation signals, score, gate result]
**How to Act:** [Specific, owned, time-bound next steps — max 5]
**Your Decision:** [The option the human must actually choose]
```

Every finding tagged: 🟢 verified · 🟡 medium confidence · 🔴 assumed.

The **market-selection scorecard** (one per candidate market) is the standing artifact:

```
MARKET SCORECARD — [market] — [date]
Gate: [PASS / FAIL — and the blocking requirement if any]
Validation: [instrument set used — SMB or enterprise] · [2-of-3 criteria met: Y/N, with numbers]
Score: [weighted total / 100] · [rank among candidates]
Recommended mode: [Export / Partnership / Local team / Entity / Acquisition]
Pricing basis: [X% of core-market price] · [source: regional guide or band table]
Upgrade triggers: [the pre-set conditions, with the entity trigger class — CR-2]
Data gaps: [fields marked [data needed]]
```

Quality checklist before delivery:

- [ ] The regulatory gate was run and its result recorded, not assumed
- [ ] Validation used the instrument set matching the go-to-market motion
- [ ] At least three markets scored, or the single-market rationale stated
- [ ] Pricing stated as % of core-market price, never as a discount
- [ ] Entity and country-manager triggers carry their correct class and conditions
- [ ] Metrics below minimum n reported as counts, not percentages
- [ ] Blocking requirements are not scheduled in parallel with launch
- [ ] Sibling hand-offs named where the work leaves this skill
- [ ] Every gap marked `[data needed]` rather than filled with a plausible guess

---

## Templates

- `templates/market-selection-scorecard.md` — the per-market scoring artifact, with the gate, the
  six weighted factors, and the upgrade-trigger block.

## References

Copied from the source member into `references/`; each carries a reconciliation note pointing back
to the CRs in this file so the reference cannot contradict the skill body:

- `references/market-entry-playbook.md` — the four phases in depth: signal assessment, lightweight
  validation, market-specific GTM, pricing, regulatory pre-work, minimum viable presence, launch
  sequence, first-10-customers programme, scale triggers, country-manager profile, market-type
  playbooks, and the metrics ramp.
- `references/regional-guide.md` — DACH, Nordics, France, UK, Southern Europe, Eastern Europe, the
  US (with its regional differences), Singapore, Australia, Japan, India, Brazil, Mexico, and the
  cross-region rules for what works everywhere and what never works.

---

## What was deliberately dropped, and why

- **The `Keywords` list.** Superseded by the trigger phrases in the frontmatter description, which
  is what actually drives invocation. Keeping both invites drift between them — the same rule the
  sibling consolidations applied.
- **The bare `Resources` pointer list at the foot of the source.** Replaced with a References
  section that states what each file contains and how it reconciles to this skill, so the reference
  is a known dependency rather than a path.
- **The standalone "Quick Start" one-liner.** Its decision sequence is preserved — but reordered and
  corrected, because as written it placed regulatory assessment *after* entry-mode selection (CR-3).
  Restating it in the Steps is the fix, not a deletion of the content.
- **The duplicate "Key Questions" section.** Moved into Step 3 as diagnostic questions, where they
  do the work; a separate list would duplicate the step and drift from it.
- **The raw "Integration with C-Suite Roles" framing.** Retained as the Role Contributions table with
  an explicit boundary to `csuite-context-system` (CR-9), so it is not mistaken for an executive
  operating playbook.
- **Nothing was merged away.** This is a single-member family: the source's four phases, both
  checklists, the entry-mode table, the common-mistakes table, and both reference files all survive.

---

## Confidence & unverified claims

**High confidence** (internally coherent, executable, and not contradicted by the source's own
references once the CRs are applied):

- The four-phase sequence and its pass criteria — validation before selection before entry-mode
  commitment.
- The six-factor weighted selection matrix (weights sum to 100) and the regulatory gate placed
  ahead of it (CR-3).
- The entry-mode table and the graduation path Export → Partnership → Local team → Entity.
- The two-class entity/country-manager trigger resolution (CR-2) and the minimum-n reporting rule
  (CR-5) — these are coherence fixes, and both are directly executable.
- The "pulled, not pushed" validation hierarchy, including the deliberately low rank given to
  third-party market research.

**Medium confidence:**

- **CR-1, the pricing bands.** The contradiction in the source is real and the single-unit restating
  is the right repair, but the resulting band edges (30–60% of core price for emerging markets,
  20–40% above core for the US) are this skill's calibration, not market data. Willingness to pay
  must be researched locally; the band is a starting point to challenge, not a price.
- **CR-6 and CR-7** — both are judgement calls about how validation evidence should be used. Sound,
  but no source skill states the "do not extrapolate" or "match the instrument to the motion" rules
  explicitly; they are inferred from the source's own structure.
- **All phase durations** (4–8, 4–6, 8–12 weeks), the **launch sequence weeks**, and the **upgrade
  thresholds** ($500K ARR, > 5 local employees, > 30% local-language tickets, 3x pipeline). These
  are plausible defaults for mid-market B2B SaaS and will be wrong at other deal sizes or in
  heavily regulated industries. Scale them and say so.
- **The metrics ramp** (pipeline 10x / 5x / 3x of target, customers 5–10 → 20–50 → 50–100+, ARR
  $50–100K → $200–500K → $500K–1M, NPS > 30 → 40 → 50). Convention, not measurement — and remember
  CR-6: the ramp is a target, not an extrapolation of your validation pipeline.

**Low confidence / explicitly unverified — present as commonly used reference points and always
replace with local research:**

- **Every specific number in `references/regional-guide.md`** — GmbH minimum capital, Eastern
  European pricing as a fraction of Western, US pricing premiums, tax-system characterisations,
  payment-method claims. These are plausible regional patterns, not sourced data. Verify the ones
  you intend to act on, especially anything legal or tax-related.
- **UK data adequacy status (CR-8).** An adequacy decision was in force at the time of writing, but
  this is exactly the kind of fact that changes. Check it before relying on cross-border data flows.
- **The GmbH / C-Corp / SAS / SARL entity recommendations.** Correct as general patterns; entity and
  tax structuring needs qualified advice in the actual jurisdiction.
- **Regulatory characterisations** — "GDPR covers you", industry-specific regimes (MDR, BaFin, CNIL,
  FCA, LGPD, NF-e / ICMS / PIS-COFINS), CCPA/CPRA and state privacy laws. Directionally right and
  useful for the gate; none of it is legal advice, and regulated industries need counsel before any
  commitment.
- **Scratch the idea that any framework here substitutes for local research.** A scoring matrix
  ranks the markets you already know enough to score; it does not generate knowledge. Where a factor
  cannot be assessed, score it low and mark it `[data needed]` — an unknown factor is a risk, not a
  neutral.
- **No professional-advice claim.** This is advisory strategy content. It is not legal, tax,
  accounting, or regulatory advice, creates no fiduciary relationship, and carries no liability for
  decisions made on its basis. Entity formation, cross-border tax, employment law, and regulated
  products require qualified professionals in the relevant jurisdiction.
