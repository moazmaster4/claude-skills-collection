---
name: revops-analysis
description: Revenue operations — the systems that connect marketing to revenue, and the measurement that tells you whether they work. Lead lifecycle (Subscriber→Evangelist), lead scoring (fit + engagement + negative), lead routing and speed-to-lead, pipeline stage hygiene and coverage, forecast accuracy (MAPE/bias), CRM automation, deal desk, data hygiene, plus GTM efficiency metrics (Magic Number, LTV:CAC, CAC payback, Burn Multiple, Rule of 40, NDR). Triggers "RevOps", "revenue operations", "lead scoring", "lead routing", "MQL", "SQL", "marketing-to-sales handoff", "pipeline coverage", "pipeline stages", "deal desk", "CRM automation", "data hygiene", "leads aren't getting to sales", "forecast accuracy", "MAPE", "GTM efficiency", "pipeline health", "speed-to-lead".
version: 1.1.0
metadata:
  source_members:
    - revenue-operations (measurement: 3 analysis scripts, benchmarks, templates)
    - revops (systems: lifecycle, scoring, routing, automation, deal desk, hygiene)
  domain: business / revenue-operations
  consolidated_from: 2 members
  fixed_in_this_merge:
    - forecast trend verdict now follows aggregate MAPE instead of a period-count heuristic that could say "Improving" while accuracy was degrading (reproduced, fixed, verified)
    - the two response-time clocks (5-minute speed-to-lead vs 4-hour MQL SLA) are separated and ranked instead of left as one flat contradiction
    - 11 dangling tool-registry links (broken in the source too) removed; tool names kept as guidance
---

# RevOps Analysis — the revenue engine, and the instruments for it

Two members, and they are not redundant. One designs the machine; the other
instruments it.

- **`revenue-operations`** — the **measurement layer**: three Python scripts that
  read your pipeline, your forecast history, and your GTM inputs, and return
  coverage, conversion, velocity, MAPE, bias, and the six efficiency metrics.
- **`revops`** — the **systems layer**: how lifecycle stages, scoring, routing,
  automation, deal desk, and data hygiene are *built*, before there is anything
  worth measuring.

The ordering is the whole point of the family: **define before automate, measure
every handoff, then act on what the measurement says.** Automating a broken
process creates broken results faster.

## When to use

- **Systems work** — designing or repairing lead lifecycle, scoring thresholds,
  routing rules, MQL-to-SQL handoff SLAs, CRM automation, deal-desk approval
  tiers, or data hygiene.
- **Measurement work** — pipeline health and coverage, forecast accuracy over
  time, GTM efficiency / unit economics for a QBR or board prep.
- **Symptom work** — "leads aren't getting to sales", "our forecast is a
  guess", "pipeline coverage is thin", "we don't know where deals die".

## When NOT to use

- **Valuing the business or modeling its finances** — `saas-metrics` computes
  the *same six efficiency metrics*, but from a CFO seat, to answer "is this
  business healthy or investable" and to run growth what-ifs. Use that skill
  for a financial-health read; use this one for a GTM-machine diagnostic and a
  spend-allocation decision. The formulas are shared — see the seam note below.
- **Outbound prospecting emails or nurture sequences** — `cold-email-outbound`
  and `email-automation-sequence`. This skill routes and scores leads; it does
  not write the copy they receive.
- **Pricing and packaging** — `offer-design-pricing`. This skill's deal desk
  decides *who approves* a discount, not what the list price is.
- **Attribution and event tracking instrumentation** — `analytics-tracking-setup`.

## The seam with `saas-metrics` (read before quoting a metric)

Both skills compute Magic Number, LTV:CAC, CAC payback, Burn Multiple, Rule of
40, and NDR from essentially the same input shape. This is deliberate, not a
bug: the *question* differs. `saas-metrics` asks "is this company healthy";
this skill asks "is this go-to-market machine efficient, and where should the
next dollar of S&M go". If you compute the metric in one and quote it from the
other, keep the formulas aligned — the two skills must not drift apart on
definitions, or the board deck and the QBR disagree.

## Architecture

```
   SYSTEMS LAYER (revops)                    MEASUREMENT LAYER (revenue-operations)
   ─────────────────────                    ──────────────────────────────────────
   lifecycle stages ──┐
   scoring model ─────┼──→ MQL ──→ SLA ──→ SQL ──→ pipeline ──→ pipeline_analyzer.py
   routing rules ─────┘        (handoff)              │            (coverage, conversion,
        │                                            │             velocity, aging, risk)
        ▼                                            ▼
   CRM automation ──→ deal desk ──→ close ──→ forecast_accuracy_tracker.py
   data hygiene                              (MAPE, bias, trend, by-rep/segment)
                                                          │
                                                          ▼
                                             gtm_efficiency_calculator.py
                                             (Magic Number, LTV:CAC, payback,
                                              Burn Multiple, Rule of 40, NDR)
```

## Mode A — Design the engine (systems)

### A1. Lead lifecycle

| Stage | Entry criteria | Exit criteria | Owner |
|---|---|---|---|
| **Subscriber** | Opts in to content | Provides company info or engages | Marketing |
| **Lead** | Identified contact, basic info | Meets minimum fit | Marketing |
| **MQL** | Passes **fit + engagement** threshold | Sales accepts or rejects within SLA | Marketing |
| **SQL** | Sales accepts, qualifies via conversation | Opportunity created or recycled | Sales (SDR/AE) |
| **Opportunity** | Budget, authority, need, timeline | Closed-won or closed-lost | Sales (AE) |
| **Customer** | Closed-won | Expands, renews, or churns | CS / AM |
| **Evangelist** | High NPS, referral, case study | Ongoing program participation | CS / Marketing |

An **MQL requires both fit and engagement.** A perfect-fit company that never
engages is not an MQL. A student downloading every ebook is not an MQL. Say it
out loud in the scoring spec — it is the single most common definitional fight
between marketing and sales.

Full stage templates and SLA examples: `references/lifecycle-definitions.md`.

### A2. Lead scoring

- **Explicit (fit)** — company size, industry, revenue, title, seniority,
  department, tech stack, geography.
- **Implicit (engagement)** — page visits (**pricing and demo weigh far more
  than the blog**), content downloads, webinar attendance, email engagement,
  product usage in a PLG motion.
- **Negative** — competitor domains, student/personal email, unsubscribes and
  spam complaints, title mismatches (intern, student).

Build sequence: weight ICP attributes → derive high-intent signals from
closed-won history → assign point values → set the MQL threshold (typically
50–80 of 100) → **test the model against historical wins** → launch, then
recalibrate quarterly.

The four mistakes, in order of how often they occur: weighting content
downloads too heavily (research is not buying intent); omitting negative
scoring; scoring all page visits equally; setting and forgetting.

`references/scoring-models.md` holds worked models.

### A3. Lead routing and speed-to-lead

| Method | How it works | Best for |
|---|---|---|
| **Round-robin** | Distribute evenly | Equal territories, similar deal sizes |
| **Territory** | Geography, vertical, or segment | Regional teams, specialists |
| **Account-based** | Named accounts to named reps | ABM, strategic accounts |
| **Skill-based** | Complexity, product line, language | Diverse product lines, global teams |

Rules essentials: route to the **most specific match first**, then fall back;
always define a **fallback owner** (unassigned leads go cold fastest); make
round-robin capacity-aware (PTO, attainment); **log every routing decision**.

**Two response clocks — do not confuse them (see C2):**
- **Inbound high-intent lead** (form fill, demo request): target contact within
  **5 minutes**, business hours. Conversion odds fall ~10× by 30 minutes; a
  lead is effectively cold at 24 hours.
- **MQL alert to the assigned rep**: floor of **4 hours** to first contact, and
  a qualify-or-reject decision within **48 hours**. This is a *minimum
  acceptable SLA*, not the ambition — if the MQL was an inbound form fill, the
  5-minute clock applies and the 4-hour floor is already a miss.

Rejected MQLs go to recycling nurture **with a reason code** — the codes are
the recalibration signal for A2.

Decision trees and platform setup: `references/routing-rules.md`.

### A4. Pipeline stage hygiene

| Stage | Required fields | Exit criteria |
|---|---|---|
| **Qualified** | Contact, company, source, fit score | Discovery call scheduled |
| **Discovery** | Pain points, current solution, timeline | Needs confirmed, demo scheduled |
| **Demo/Evaluation** | Technical requirements, decision makers | Positive evaluation, proposal requested |
| **Proposal** | Pricing, terms, stakeholder map | Proposal delivered and reviewed |
| **Negotiation** | Redlines, approval chain, close date | Terms agreed, contract sent |
| **Closed Won** | Signed contract, payment terms | CS handoff complete |
| **Closed Lost** | Loss reason, competitor if any | Post-mortem logged |

Hygiene, enforced by validation rules not by hope: block stage advancement on
missing required fields; **stale-deal alerts** beyond 2× the stage's average
days; **stage-skip detection** (Qualified → Proposal, skipping Discovery);
close-date pushes require a reason, no silent slips.

### A5. Deal desk

Trigger at ACV above **$25K**, or on any non-standard term: net-90 or quarterly
billing, multi-year custom pricing, discounts beyond published tiers, custom
legal terms or SLAs.

| Discount / term | Approval |
|---|---|
| Standard pricing | Auto-approved |
| 10–20% | Sales manager |
| 20–40% | VP Sales |
| 40%+ or custom terms | Deal desk review |
| Multi-year / enterprise | Finance + Legal |

**Document every exception, and review them quarterly.** If everyone asks for
the same exception, it is no longer an exception — make it standard.

### A6. Data hygiene

- **Dedup keys** — email domain + company name + phone. CRM record wins over
  marketing automation; most recent activity wins on fields. Weekly automated
  run with manual review of edge cases.
- **Enrichment** — Clearbit for real-time enrichment, Apollo for contact data
  and prospecting, ZoomInfo for enterprise scale. (Tool names as guidance only —
  see C5 on why no links.)
- **Quarterly audit** — merge duplicates, validate deliverability on stale
  contacts, archive 12-month-inactive contacts, review stage distribution for
  bottlenecks, spot-check enrichment accuracy.

## Mode B — Instrument the engine (measurement)

All three scripts are Python stdlib only, take `--format text` or `--format
json`, and read only the file you point them at.

```bash
# Pipeline health: coverage, conversion, velocity, aging, concentration, gaps
python scripts/pipeline_analyzer.py --input assets/sample_pipeline_data.json --format text

# Forecast accuracy over periods: MAPE, weighted MAPE, bias, trend, categories
python scripts/forecast_accuracy_tracker.py assets/sample_forecast_data.json --format text

# GTM efficiency: Magic Number, LTV:CAC, payback, Burn Multiple, Rule of 40, NDR
python scripts/gtm_efficiency_calculator.py assets/sample_gtm_data.json --format text
```

### B1. Pipeline analyzer

| Metric | What it tells you |
|---|---|
| **Coverage ratio** | Total open pipeline ÷ quota. Healthy **3–4×** |
| **Stage conversion** | Where deals die |
| **Sales velocity** | (# × avg deal × win rate) ÷ avg cycle |
| **Deal aging** | Deals past 2× the stage's average cycle |
| **Concentration** | >40% of pipeline in one deal |
| **Coverage gaps** | Quarters below the coverage target |

Input schema and worked example: `assets/sample_pipeline_data.json`; reference
output: `assets/expected_output.json` (verified to match live output).

### B2. Forecast accuracy tracker

MAPE, value-weighted MAPE (materiality), bias direction and ratio, trend, and
category breakdowns by any dimension (rep, segment, product).

| Rating | MAPE | Reading |
|---|---|---|
| Excellent | <10% | Highly predictable, data-driven |
| Good | 10–15% | Reliable, minor variance |
| Fair | 15–25% | Needs process improvement |
| Poor | >25% | Significant methodology gaps |

**The trend verdict follows aggregate MAPE** (early half vs recent half, with a
1pp dead band for "Stable"). It does *not* count how many individual periods
improved — see C1 for why that heuristic was wrong and dangerous.

### B3. GTM efficiency calculator

| Metric | Formula | Target |
|---|---|---|
| Magic Number | Net new ARR ÷ prior-period S&M spend | >0.75 |
| LTV:CAC | (ARPA × gross margin ÷ churn) ÷ CAC | >3:1 — see C3 |
| CAC Payback | CAC ÷ (ARPA × gross margin), months | <18 |
| Burn Multiple | Net burn ÷ net new ARR | <2× |
| Rule of 40 | Revenue growth % + FCF margin % | >40% |
| Net Dollar Retention | (begin + expansion − contraction − churn) ÷ begin | >110% |

Benchmarks by stage and segment: `references/gtm-efficiency-benchmarks.md`.

## Mode C — The three recurring rituals

**Weekly pipeline review** — verify the export is current and the four required
fields (stage, value, close_date, owner) are populated → run B1 → cross-check
totals against the CRM → review coverage, aging, concentration, stage shape →
document in `assets/pipeline_review_template.md` → action the aging deals,
redistribute concentration, fill the coverage gaps.

**Forecast accuracy review** (monthly or quarterly) — confirm every period has
a matching actual → run B2 → cross-check actuals against closed-won → look for
trend direction, worst reps/segments, systematic bias → document in
`assets/forecast_report_template.md` → coach high-bias reps, fix methodology,
improve data hygiene.

**GTM efficiency audit** (quarterly or board prep) — reconcile revenue, cost,
and customer figures with finance → run B3 → cross-check computed ARR and spend
against the finance system → benchmark against the six targets → document in
`assets/gtm_dashboard_template.md` → reallocate spend, fix channels, improve
retention.

**Quarterly business review** runs all three and cross-references: forward
coverage (B1) against backward accuracy (B2), and both against the efficiency
benchmarks (B3).

## Deliverables

When handing off a RevOps design, produce these as standalone documents:

1. **Lifecycle stage document** — stages, entry/exit criteria, owners, SLAs
2. **Scoring specification** — fit and engagement attributes, point values,
   negative rules, MQL threshold, and the backtest result against historical wins
3. **Routing rules document** — decision tree, assignment logic, fallbacks,
   logging requirement
4. **Pipeline configuration** — stages, required fields, automation triggers
5. **Metrics dashboard spec** — metrics, data sources, targets, three views:
   marketing (lead volume, MQL rate, source attribution, cost per MQL), sales
   (pipeline value, stage conversion, velocity, forecast accuracy), executive
   (CAC, LTV:CAC, revenue vs target, coverage)

## Context to gather first (do not block on it)

GTM motion (PLG / sales-led / hybrid), ACV range, sales cycle length, current
stack (CRM, MAP, scheduling, enrichment), current lead-management state, and
the goal (conversion, speed-to-lead, handoff leaks, or greenfield). Work with
whatever is offered and note what would strengthen the answer.

If `.claude/product-marketing-context.md` or `.agents/product-marketing-context.md`
exists, read it before asking — reuse what is already recorded.

## CRM automation essentials

Lifecycle stage auto-advancement on criteria met; a task created on every MQL
handoff; SLA alerts to the manager on a missed response time; deal-stage
triggers (proposal send, forecast update, CS notification on close). On the
marketing side: instant MQL alerts with lead context, AE notification on
meeting booking, a daily high-intent activity digest, and a re-engagement
trigger for returning dormant leads. Scheduling gets round-robin distribution,
criteria-based routing (enterprise to senior AEs), pre-meeting enrichment, and
a no-show follow-up.

Platform-specific recipes: `references/automation-playbooks.md`.

## Reference docs

- `references/revops-metrics-guide.md` — full metric hierarchy, definitions,
  formulas, interpretation
- `references/pipeline-management-framework.md` — pipeline best practice, stage
  definitions, conversion benchmarks
- `references/gtm-efficiency-benchmarks.md` — SaaS benchmarks by stage and
  segment, improvement strategies
- `references/lifecycle-definitions.md` — stage templates and SLA examples
- `references/scoring-models.md` — worked scoring models
- `references/routing-rules.md` — routing decision trees, platform setup
- `references/automation-playbooks.md` — CRM workflow recipes

## Templates (`assets/`)

- `pipeline_review_template.md`, `forecast_report_template.md`,
  `gtm_dashboard_template.md` — the three ritual documents
- `sample_pipeline_data.json`, `sample_forecast_data.json`,
  `sample_gtm_data.json` — runnable example inputs for each script
- `expected_output.json` — reference output for B1; verified against live output

## Conflict resolutions (decision rules)

### C1 — Trend verdict said "Improving" while accuracy was degrading (HIGH, fixed by execution)

The forecast tracker derived its headline trend by **counting how many
period-over-period steps improved** and comparing that to the count that
declined. On the shipped sample data the per-period errors are
`5.6, 4.3, 2.9, 7.8, 3.7, 3.6` — four improving steps, one declining — so the
report printed **"Trend: Improving"**. But its own next three lines said
`Early MAPE 4.3% → Recent MAPE 5.0%, MAPE Change +0.8%`. Accuracy was getting
*worse* while the verdict said better.

The counting heuristic rewards oscillation: a series can have more improving
steps than declining ones and still end the recent half worse than the early
half. A reader trusts the verdict and stops looking.

**Resolution:** the verdict now follows the **aggregate MAPE comparison**
(early half vs recent half, `mape_change`), with a 1pp dead band so trivial
drift reads as "Stable". The improving/declining period counts are still
computed and printed as supporting detail. Verified on the sample (now reads
"Stable", matching its own numbers) and on three synthetic series — a
genuinely worsening oscillating series now reads "Declining" where the old
logic said "Improving", a genuinely improving series reads "Improving", a flat
series reads "Stable". The defect was present in the source script and is
fixed here only.

### C2 — "Contact within 5 minutes" vs "contact within 4 hours" (HIGH, resolved)

The speed-to-lead guidance says contact an inbound lead within **5 minutes**
or conversion odds collapse. The MQL handoff SLA says the rep contacts within
**4 hours**. Taken as one flat timeline, the skill contradicts itself on the
same number by a factor of 48.

**Resolution:** these are two different clocks over two different populations.
The 5-minute figure is the **inbound high-intent lead** benchmark (a form fill
or demo request, where the prospect is on your site right now); the 4-hour
figure is the **MQL-alert SLA floor** for the general queue, with a 48-hour
qualify-or-reject decision on top. A4 now states both with their population
named, and ranks them: the 4-hour floor is a *minimum*, and where the MQL is
itself an inbound form fill, the 5-minute clock governs and the floor is
already a miss. Neither number was changed — only the ambiguity that made them
look contradictory.

### C3 — "LTV:CAC above 3:1 is Green" vs 16.2:1 as "Top 10%" (MEDIUM, caveat added)

The calculator rates any LTV:CAC above 3:1 as Green, and on the shipped sample
data it returns **16.2:1**, labelled "Top 10%". The systems member calls
3:1–5:1 healthy. Both can be read as "higher is always better".

In practice a very high LTV:CAC usually means **under-investing in growth** —
the spend is too small, not the payback too good. It is the one efficiency
metric where the extreme is a warning, not a trophy.

**Resolution:** the table target stays ">3:1" (that is the genuine healthy
floor), but this section states the ceiling reading explicitly: above roughly
5:1, ask whether CAC spend is constrained rather than whether the ratio is
impressive. No threshold is asserted as a number to optimize against. The
16.2:1 sample value is sample-data, not a benchmark.

### C4 — "5 minutes = 21× more likely to qualify" (MEDIUM, demoted)

The speed-to-lead figure is attributed to a Lead Connect study. It is real in
origin but repeatedly over-quoted, rests on older inbound-response data, and
the precise multiplier is not reproducible.

**Resolution:** kept as **directional** — response speed matters enormously and
degrades fast, which is robust. The "21×" figure is not stated as a number to
build an SLA around, and no claim is made that it is current. Flagged low
confidence below.

### C5 — Eleven dangling tool-registry links (LOW, dropped)

The systems member linked `../../tools/REGISTRY.md` and ten
`../../tools/integrations/<tool>.md` files for HubSpot, Salesforce, Calendly,
SavvyCal, Clearbit, Apollo, ActiveCampaign, Zapier, Introw, and Crossbeam.
**That registry does not exist in the source tree** — the links were already
broken before the merge, resolving to nothing.

**Resolution:** links removed; the tool names are retained as guidance in A6
and the CRM automation section, since the capability descriptions are still
sound. If a tools registry is later installed at a known path, restore the
links there.

### C6 — "Related skills" pointed at pre-merge names (LOW, remapped)

The source's cross-references (`cold-email`, `email-sequence`,
`pricing-strategy`, `analytics-tracking`, `launch-strategy`, `sales-enablement`)
are the names of skills before consolidation. Following them post-merge finds
nothing.

**Resolution:** remapped to the merged taxonomy — `cold-email-outbound`,
`email-automation-sequence`, `offer-design-pricing`, `analytics-tracking-setup`,
`product-launch-gtm`, `sales-collateral` — and each existence verified. The
"When NOT to use" section is the authoritative version.

## Confidence & unverified claims

- **HIGH** — C1: reproduced by execution, fixed, and re-verified against the
  sample plus three synthetic series. C2 is a pure internal ambiguity between
  two numbers in the same source, resolved by naming each one's population. All
  three scripts were smoke-tested against their shipped sample inputs and
  produce correct, self-consistent output; `expected_output.json` matches live
  output exactly. The lifecycle, scoring, routing, deal-desk, and hygiene
  material is the source's own operational substance and internally coherent.
- **MEDIUM** — C3's ceiling reading and the CAC-payback / Rule-of-40 targets:
  standard SaaS practice, reasoned rather than sourced. The ritual cadences
  (weekly / monthly / quarterly) are conventions, not empirics.
- **LOW / unverified:**
  - **The 5-minute / 21× speed-to-lead figure** (C4) — directional only; no
    claim of currency, and no multiplier is asserted as actionable.
  - **All benchmark bands** — 3–4× coverage, >0.75 Magic Number, <18-month
    payback, <2× burn, >110% NDR, 5–15% lead-to-MQL, 30–50% MQL-to-SQL, 20–30%
    win rate — are rules of thumb carried over from the members. None were
    checked against a current benchmark dataset; re-anchor against your own
    stage and segment before quoting them in a board document.
  - **The enrichment-tool landscape** (Clearbit / Apollo / ZoomInfo) is as
    documented in the source and was not re-researched; acquisitions and
    repositioning in that category are frequent.
  - **LTV:CAC 16.2:1 and the other values in the sample data** are synthetic
    inputs chosen to exercise the code, not a real company and not a benchmark.
  - No web search was performed. Every claim above is either internal to the
    two members, verified by execution, or explicitly demoted to low confidence.
