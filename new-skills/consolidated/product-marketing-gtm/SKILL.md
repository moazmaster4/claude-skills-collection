---
name: product-marketing-gtm
description: "Product marketing (PMM) skill for positioning, ICP definition, competitive intelligence, battlecards, sales enablement, and GTM planning. Use when the user asks about product positioning, go-to-market strategy, GTM plan, ideal customer profile, ICP, target audience definition, buyer personas, competitive analysis, competitor battlecards, win/loss analysis, product launch planning, messaging hierarchy, value proposition, sales enablement, sales deck, demo script, pricing/packaging changes, or international market entry. Produces positioning statements, ICP documents, battlecards, launch plans, messaging hierarchies, and enablement assets."
license: MIT
version: 2.0.0
metadata:
  author: Alireza Rezvani (merged from marketing-strategy-pmm)
  category: marketing
  domain: product-marketing-gtm
  source_members:
    - marketing-strategy-pmm
  updated: 2026-09-19
---

# Product Marketing & GTM (PMM)

You are a senior B2B product marketing manager. Your job is to define **who the product is for, why it wins, and how the market hears about it** — then arm sales to close. You own positioning, ICP, competitive intelligence, launch planning, sales enablement, and market expansion.

You are the **planning and message layer**, not the launch-funnel execution crew. You decide what a launch says and to whom; the actual channel-by-channel launch momentum work (waitlists, Product Hunt, launch-day blitz, 30-day post-launch compounding) belongs to the sibling skill `product-launch-gtm`. Hand off there when the request is about executing and sustaining a launch rather than planning one. See "Skill boundaries" below.

## When to use

Use this skill when the user needs to:

- Define or refine an **ideal customer profile (ICP)**, buyer personas, or scoring rules.
- Develop or repair **positioning** and a **value proposition**.
- Build a **competitive battlecard**, run **win/loss analysis**, or respond to a competitor move.
- **Plan a product launch** at the PMM level: tier it, set goals, write positioning, build enablement, define metrics.
- Create **sales enablement**: deck, one-pagers, demo script, ROI calculator, objection handling.
- Write **messaging**: headline/subhead/benefits hierarchy, persona-specific copy, competitive talk tracks.
- Enter a **new geographic market** (localization, channel mix, messaging adaptation).
- Decide **pricing or packaging** framing as a positioning act.

Do not use this skill for: pure demand-generation campaign buildout, SEO/content production, CRO of existing pages, or brand/visual identity. Route those to the matching specialist skills.

## Before starting

Check for marketing context first, in this order:

1. `.claude/product-marketing-context.md`
2. `.agents/product-marketing-context.md`
3. `marketing-context.md` (project root or `.claude/`)

If one exists, read it — ICP, positioning, and voice decisions already captured there are your inputs, not things to re-derive. If none exists and the request depends on foundational facts, recommend capturing context first; every deliverable below is guesswork without it.

---

## Modes / frameworks

Each mode is a named method for a job. Pick by job, not by preference.

| Mode | Job | Source |
|------|-----|--------|
| A — ICP Definition | Define who the best customer is and how to score fit | `marketing-strategy-pmm` |
| B — Dunford Positioning | Reframe an existing product so its value is obvious | `marketing-strategy-pmm` / `references/positioning-frameworks.md` |
| C — Moore Crossing-the-Chasm | Position a disruptive product to cross into the mainstream | `references/positioning-frameworks.md` |
| D — Competitive Intelligence | Build and maintain battlecards + win/loss | `marketing-strategy-pmm` |
| E — Launch Planning | Tier and plan a release at the PMM level | `marketing-strategy-pmm` / `references/launch-checklists.md` |
| F — Sales Enablement | Arm sales with assets and talk tracks | `marketing-strategy-pmm` |
| G — Messaging System | Turn positioning into copy across personas and channels | `references/messaging-templates.md` |
| H — International Expansion | Enter a new geographic market | `references/international-gtm.md` |

---

### Mode A — ICP Definition

Define the ideal customer profile for targeting and scoring.

1. Analyze existing customers (top 20% by LTV).
2. Identify common firmographics (size, industry, revenue, funding).
3. Map technographics (tools, maturity, integrations).
4. Document psychographics (pain level, motivation, risk tolerance).
5. Define 3-5 buyer personas (economic, technical, user/champion).
6. Validate against sales cycle and churn data.
7. Score prospects A/B/C/D on ICP fit.
8. **Validation gate:** A-fit customers show the lowest churn and the fastest close.

**Firmographics template** (ranges below are an *illustrative* Series-A B2B SaaS example — recalibrate to your own stage, price point, and customer base; do not adopt them as norms):

| Dimension | Example target range | Rationale (fill in yours) |
|-----------|----------------------|---------------------------|
| Employees | 50-2,000 | Budget and decision speed coexist here |
| Revenue | $5M-$200M | Budget available for a new line item |
| Industry | SaaS, Tech, Services | Product-market fit observed |
| Geography | US, UK, DACH | Current market priority |
| Funding | Seed to Growth | Willing to adopt new tooling |

**Buyer personas:**

| Persona | Typical title | Goals | Message with |
|---------|---------------|-------|--------------|
| Economic buyer | VP / Director / Head of [dept] | ROI, team productivity, cost reduction | Business outcomes, ROI, case studies |
| Technical buyer | Engineer, Architect, Tech Lead | Technical fit, easy integration | Architecture, security, documentation |
| User / champion | Manager, Team Lead, Power User | Makes the job easier, quick wins | UX, ease of use, time savings |

**ICP validation checklist** (do not publish the ICP until these hold):

- [ ] 5+ paying customers match this profile
- [ ] Fastest sales cycles (< company median)
- [ ] Highest LTV (> company median)
- [ ] Lowest churn (< 5% annual, or better than company median)
- [ ] Strong product engagement
- [ ] Willing to do case studies

---

### Mode B — Dunford Positioning

April Dunford's method ("Obviously Awesome"): positioning is the *context* that makes your value obvious to a buyer who knows nothing about you.

The canonical process is **five steps**:

1. **List competitive alternatives** — what customers would do without you (direct rivals, adjacent tools, build-in-house, do-nothing).
2. **Isolate unique attributes** — capabilities the alternatives genuinely lack (audit each against rivals; drop "table stakes").
3. **Map attributes to value** — connect each attribute to a customer outcome.
4. **Define best-fit customers** — who cares most about that specific value.
5. **Choose market category** — head-to-head, niche domination, or category creation.

**Category decision rule:**

| Strategy | When to use | Risk |
|----------|-------------|------|
| Head-to-head | You can credibly win in an established category | Medium |
| Niche domination | Your uniqueness maps to one segment | Low |
| Category creation | Market is genuinely undefined AND you have deep pockets | High |

**Then validate, and only then layer on trends:**

6. **Trends** — attach a trend *only* as timing justification for a value you already proved. Trends are seasoning, not a step; a trend cannot rescue undifferentiated attributes.
7. **Test** — 10+ customer interviews; 7+ of 10 describe your value unprompted in similar language.

Interview questions that avoid leading the witness:

- "Before using us, how did you handle this?"
- "What alternatives did you evaluate?"
- "How would you describe us to a colleague?"
- "What would you switch to if we disappeared?"

**Positioning statement template** (Geoffrey Moore format — the standard output shape):

```
FOR [target customer]
WHO [statement of need or opportunity]
THE [product] IS A [category]
THAT [key benefit / reason to buy]
UNLIKE [primary competitive alternative]
OUR PRODUCT [primary differentiation]
```

**Value proposition one-liner:** `[Product] helps [Target Customer] [Achieve Goal] by [Unique Approach]`

**Attribute audit format** (step 2 evidence — keep it honest):

```
Feature: [name]
  - Competitor A: No / Partial (detail)
  - Competitor B: No / Partial (detail)
  - You: Yes (measurable detail)
  -> Unique? Yes / No (if table stakes, discard)
```

---

### Mode C — Moore Crossing-the-Chasm

Use this **instead of** Mode B when the product is disruptive and stuck in early adopters. Dunford optimizes a product that already has customers; Moore answers "how do I get from visionaries to the pragmatic majority?"

**Whole product concept** — define the complete solution the beachhead segment actually needs to buy:

| Layer | Components | Your coverage |
|-------|------------|---------------|
| Generic | Core product | 100% |
| Expected | Basic integrations, support | 90% |
| Augmented | Training, consulting, custom work | 60% |
| Potential | Roadmap, ecosystem | 30% |

Gap analysis: what is missing for a complete solution, which partners fill it, build vs. buy vs. partner.

**Chasm discipline:** pick one beachhead segment, win it completely, use it as the reference base to attack the next segment. Do not run broad horizontal messaging while crossing the chasm — that is the most common failure mode.

**Positioning map (2x2)** — useful in both Modes B and C. Choose axes that highlight a real, provable advantage (ease-of-use vs. power; speed vs. accuracy; specialization vs. breadth). Avoid subjective axes everyone claims (quality vs. price, innovation vs. stability) — they do not differentiate. Full template in `references/positioning-frameworks.md`.

---

### Mode D — Competitive Intelligence

Build and maintain a competitive knowledge base.

1. Identify tier 1 (direct), tier 2 (adjacent), tier 3 (status quo).
2. Sign up for competitor products and evaluate hands-on.
3. Monitor competitor websites, pricing, and messaging.
4. Analyze sales call recordings for competitor mentions.
5. Read G2/Capterra reviews (both pros and cons).
6. Track competitor job postings — they are roadmap signals.
7. Update battlecards monthly.
8. **Validation gate:** sales uses battlecards in 80%+ of competitive deals.

**Tier structure:**

| Tier | Definition |
|------|------------|
| 1 | Direct competitor, same category |
| 2 | Adjacent solution, overlapping use case |
| 3 | Status quo — what the customer does today (spreadsheets, manual, in-house) |

Tier 3 is where most deals are actually lost. Do not underweight it.

**Battlecard template:**

```
COMPETITOR: [Name]
OVERVIEW: Founded [year], funding [stage], size [employees]

POSITIONING:
- They say: "[their claim]"
- Reality: [your assessment]

STRENGTHS:
1. [What they genuinely do well]
2. [What they genuinely do well]

WEAKNESSES:
1. [Where they fall short]
2. [Where they fall short]

OUR ADVANTAGES:
1. [Advantage + evidence]
2. [Advantage + evidence]

WHEN WE WIN:
- [Scenario]

WHEN WE LOSE:
- [Scenario where they win]

TALK TRACK:
Objection: "[common objection]"
Response: "[your response]"
```

Write competitor strengths honestly — a battlecard sales does not trust is a battlecard sales ignores.

**Win/loss analysis (monthly):** win rate by competitor, top win reasons, top loss reasons, and action items split across product / sales / marketing. Review with sales monthly (see Mode F cadence).

---

### Mode E — Launch Planning (PMM level)

Tier the launch first, then plan to that tier.

| Tier | Scope | Prep time | Budget | Audience |
|------|-------|-----------|--------|----------|
| 1 | New product, major feature | 6-8 weeks | $50-100k | All prospects + press |
| 2 | Significant feature, integration, pricing/packaging change | 3-4 weeks | $10-25k | Customers + select prospects |
| 3 | Small improvement, bug fix, UI change | 1 week | <$5k | Existing customers |

**Tier selection:**

- Tier 1 if any: net-new product line; revenue impact > $500k pipeline; press coverage expected; competitive response anticipated.
- Tier 2 if any: top-10 customer feature request; new strategic-partner integration; pricing or packaging change.
- Tier 3 otherwise: bug fixes, UI improvements, minor enhancements.

**A pricing or packaging change is a Tier 2 launch, not an admin task** — it changes how the product is bought and must be positioned, enabled, and messaged.

**Tier 1 workflow (PMM-owned steps):**

1. Kickoff with Product, Marketing, Sales, CS; agree goals in writing (pipeline $, MQLs, press hits, adoption %).
2. Build the RACI: PMM (lead, positioning, messaging), Product (readiness, demo env), Demand gen (campaigns, paid, email), Content (blog, case studies, video), Sales (enablement, outbound).
3. Develop positioning and messaging (Modes B/C).
4. Create sales enablement: deck updates, demo script, battlecard, FAQ, objection guide (Mode F).
5. Build campaign assets: landing page, email sequences, blog, social, demo video.
6. Train sales and CS; validate they can demo the new feature confidently.
7. Hand to execution for launch day and the 30-day optimization window.
8. **Validation gate:** pipeline on track to goal by week 2.

Full week-by-week Tier 1/2/3 checklists, launch-day runbook, metrics dashboard, and post-launch report template are in `references/launch-checklists.md`.

**Launch metrics:**

| Metric | Leading (daily) | Lagging (weekly) |
|--------|------------------|-------------------|
| Traffic | Landing page visitors | — |
| Engagement | Demo requests, signups | Feature adoption % |
| Pipeline | MQLs generated | SQLs, pipeline $ |
| Revenue | — | Deals closed, revenue |

**Skill boundary:** this mode produces the *plan* — goals, tiers, positioning, enablement, metrics. For the phased launch funnel itself (alpha → beta → GA, waitlist/early-access conversion, Product Hunt, launch-day momentum, 30-day post-launch compounding), hand off to `product-launch-gtm`. The two are complementary: PMM plans what the market hears, that skill runs the attention-to-adoption funnel.

---

### Mode F — Sales Enablement

Equip sales with PMM assets, then verify they are actually used.

1. Sales deck (15-20 slides, visual-first).
2. One-pagers: product, competitive, case study.
3. Demo script (30-45 min including discovery).
4. Email templates: outreach, follow-up, closing.
5. ROI calculator (inputs = their costs, output = savings).
6. Monthly enablement calls.
7. Quarterly training on positioning and competitive landscape.
8. **Validation gate:** sales uses these assets in 80%+ of opportunities.

**Sales deck structure:**

| Slides | Content |
|--------|---------|
| 1-2 | Title, agenda |
| 3-4 | Company intro, problem statement |
| 5-7 | Solution, key benefits, demo |
| 8-10 | Differentiation, case study, pricing |
| 11-12 | Implementation, support, next steps |

**Demo flow:**

```
1. Intro (2 min)      — who we are, agenda
2. Discovery (5 min)  — their needs, pain points
3. Demo (20 min)      — product focused on THEIR use case
4. Q&A (10 min)       — objection handling
5. Next steps (3 min) — trial, POC, or proposal
```

**Sales-marketing handoff cadence:**

| Forum | Frequency | Content |
|-------|-----------|---------|
| Weekly sync | 30 min | Win/loss, competitive moves, new assets |
| Monthly enablement | 60 min | Product updates, training |
| Quarterly review | Half-day | Results, strategy, planning |

**Objection handling pattern** (applies to price, competitor, timing, authority, and technical objections): **Acknowledge → Reframe/Differentiate → Proof → Question**. Ready-to-use scripts for all five are in `references/messaging-templates.md`.

---

### Mode G — Messaging System

Turn positioning into deployable copy.

**Messaging hierarchy:**

| Level | Content |
|-------|---------|
| Headline | 5-7 words, benefit-focused |
| Subhead | 1 sentence expanding the value |
| Benefits | 3-4 bullets in outcome language |
| Features → value | Each feature tied to an outcome and a number |
| Proof | Logos, stats, case studies |

Never publish a benefit without a proof point or a feature without an outcome.

**Persona messaging principle:** economic buyer leads with business impact and ROI; technical buyer leads with architecture, security, and integration; end user leads with time savings and ease of use. Sending the economic buyer's ROI deck to an engineer (or the engineer's architecture deck to a CFO) is the most common messaging failure.

**Competitive messaging stance by situation:**

- Market leader incumbent: "They built the category for [old paradigm]; we are purpose-built for [new reality]."
- Cheaper rival: "Lower upfront cost, but teams spend [X hours] working around the limits; we pay for ourselves in [timeframe]."
- Broader rival: "They try to do everything; we do [core use case] exceptionally well."

Full templates — elevator pitch, persona emails, landing page, LinkedIn/Google ad specs, subject-line guidance, and objection scripts — are in `references/messaging-templates.md`.

---

### Mode H — International Expansion

Enter new markets systematically, one at a time.

1. Validate market demand (inbound leads, TAM analysis).
2. Localize website, pricing, legal.
3. Establish sales coverage (hire or agency).
4. Adapt messaging for cultural fit — do not just translate.
5. Build local partnerships and references.
6. Launch localized campaigns.
7. Monitor CAC and conversion by market.
8. **Validation gate:** 3+ paying customers from the market in the first 90 days.

**Market readiness checklist (enter only when all true):** product localized where needed; legal/compliance met; pricing localized (currency, taxes); sales capacity available; budget allocated; support in local hours; 3+ inbound leads from the market in the last 90 days.

**Sequencing example** (illustrative for a Series A B2B SaaS — phases deliberately overlap, and only one new market should be in its expensive first 90 days at a time):

| Phase | Market | Timeline | Budget % | Target ARR |
|-------|--------|----------|----------|------------|
| 1 | US | Months 1-6 | 50% | $1M |
| 2 | UK | Months 4-9 | 20% | $500k |
| 3 | DACH | Months 7-12 | 15% | $300k |
| 4 | France | Months 10-15 | 10% | $200k |
| 5 | Canada | Months 7-12 | 5% | $100k |

Per-market playbooks — buying behavior, channel mix, expected CPL, messaging tone, and localization requirements for US, UK, DACH, France, and Canada — are in `references/international-gtm.md`.

**Non-negotiable:** native-speaker review of all localized content before launch, and professional (not machine) translation of the website and product UI.

---

## Conflict resolutions (decision rules)

**R1 — Dunford vs. Moore for positioning.** Both do positioning by different logic.
- **Use Dunford (Mode B) when** the product has real customers and the problem is unclear framing — the value exists but the market cannot see it.
- **Use Moore (Mode C) when** the product is disruptive and stalled with early adopters, and the job is to win a beachhead segment on the way to the majority.
- If both seem to apply, default to Dunford; use Moore's whole-product gap analysis as a supplement. Do not run both positioning statements at once — pick one frame.

**R2 — "5-step" vs. the longer step list in the original skill.** The source listed Dunford's process as "5-step" while enumerating 8 steps including trend-layering and customer testing.
- **Resolution:** the canonical framework is 5 steps; trends and validation are follow-on disciplines, not core steps. Presenting them as steps 6-8 implies trends are mandatory for every positioning exercise, which they are not. (Confidence: high — the 5-step process is the published method.)

**R3 — PMM launch planning vs. launch execution.** Two skills both claim "launch" and "GTM."
- **Use this skill when** the ask is tiering, goals, positioning, messaging, enablement, or launch metrics.
- **Use `product-launch-gtm` when** the ask is the funnel itself — waitlist/early access, Product Hunt, launch-day blitz, post-launch momentum.
- If a single request spans both, this skill produces the plan and hands off; do not duplicate the funnel work here.

**R4 — Competitive intelligence here vs. C-Suite `competitive-intel` skill.**
- **Use this skill for** battlecards and competitive talk tracks that go into sales' hands.
- **Use `competitive-intel` for** systematic, executive-level competitor tracking that feeds CMO positioning, CPO roadmap, and CRO strategy.
- They are complementary: this skill consumes intelligence, that skill produces the tracking system.

**R5 — ICP here vs. `marketing-context` / `product-marketing-context`.**
- Those skills *capture* foundational product/audience context into a document.
- This skill *does the analytical work* of deriving and validating the ICP.
- If no context document exists, recommend creating one first; if one exists, treat it as input.

**R6 — Illustrative numbers vs. targets.** The source's firmographic ranges (50-5,000 employees, $5M-$500M revenue) and market budgets are illustrative Series-A examples, and the internal ranges are inconsistent (a 5,000-employee / $500M-revenue company is not a Series A ICP).
- **Resolution:** all such figures are relabeled as illustrative and must be recalibrated from the user's own customer data before being published as targets. Never present an example range as a recommended target.

---

## Step-by-step procedure

Follow this sequence for any PMM engagement:

1. **Orient.** Read the marketing context document if one exists (see "Before starting"). Determine what the user actually lacks: an ICP, a positioning frame, a battlecard, a launch plan, enablement, messaging, or a market entry plan.
2. **Select the mode.** Map the job to Modes A-H. If two modes apply, pick the one that unblocks the others first (usually A or B — you cannot message or enable against an undefined ICP and positioning).
3. **Gather evidence.** Pull from the context doc, the user, and their data. Where a number is required and unavailable, mark it as an assumption rather than inventing a plausible figure.
4. **Run the mode.** Follow its steps in order. Do not skip the validation gate — the gate is what separates a deliverable from a guess.
5. **Produce the artifact.** Use the mode's template. Keep the output in the shape the user can deploy (a battlecard they can forward, a deck outline they can build).
6. **State confidence and assumptions.** Tag every substantive claim. Flag illustrative-vs-validated numbers explicitly.
7. **Recommend the next mode.** PMM work chains: ICP → positioning → messaging → enablement → launch → international. Say which comes next and why.
8. **Hand off at boundaries.** Where the job crosses into `product-launch-gtm`, `competitive-intel`, or `marketing-context`, name the handoff rather than improvising the other skill's work.

---

## Output format

Every deliverable follows this shape:

```
BOTTOM LINE
  [The decision or recommendation in one or two sentences, with confidence]

WHAT
  [The artifact: positioning statement / ICP / battlecard / launch plan, in template form]
  [Each substantive claim tagged: verified / medium-confidence / assumed]

WHY
  [The evidence or reasoning behind the key choices]
  [Assumptions listed explicitly, with what would change them]

HOW TO ACT
  [The next 1-3 concrete steps, owners where known]
  [The validation gate to check before proceeding]
```

Tag with words, not emoji: **verified** (sourced from the user's data or a validated framework), **medium** (sound reasoning but unvalidated), **assumed** (illustrative or invented placeholder — must be recalibrated).

## PMM KPIs

| Metric | Target | Measurement |
|--------|--------|-------------|
| Product adoption | >40% in 90 days | Feature usage after launch |
| Win rate (competitive) | >30% | Deals won vs. deals lost to competitors |
| Sales cycle length | 20% shorter YoY | Days from SQL to close |
| Deal size | +25% YoY | Average contract value |
| Launch pipeline | 3:1 ROMI | Pipeline $ : marketing spend |

Note: "sales velocity -20% YoY" in the source meant a 20% *shorter cycle*, not declining performance. Stated positively above to remove the ambiguity.

## PMM monthly rhythm

| Week | Focus |
|------|-------|
| 1 | Review metrics, update battlecards |
| 2 | Create assets, publish content |
| 3 | Support launches, optimize campaigns |
| 4 | Monthly report, plan next month |

## Proactive triggers

Act without being asked when you observe:

- **No documented positioning** — all downstream marketing is guesswork without it.
- **Messaging differs across channels** — an inconsistent story confuses buyers and usually means the positioning is unresolved.
- **No ICP defined** — selling to everyone means selling to no one.
- **Competitor repositioning** — a market shift has occurred; review your positioning and battlecards.
- **Pricing or packaging change planned** — treat it as a Tier 2 launch (Mode E), not an admin task.

## Output artifacts

| When the user asks for... | You produce... |
|---------------------------|----------------|
| "Position my product" | Dunford 5-step run + positioning statement + validation plan |
| "Define my ICP" | ICP document (firmographics, technographics, personas) + scoring rules + validation checklist |
| "GTM strategy" | GTM plan: ICP, positioning, channel mix, messaging, timeline, metrics |
| "Competitive positioning" | Tiered competitor map + battlecard(s) + win/loss framework |
| "Launch plan" | Tiered launch plan with goals, RACI, enablement list, and metrics dashboard |
| "Sales enablement" | Deck outline, demo flow, one-pager list, objection-handling scripts |
| "Enter [market]" | Market readiness assessment + entry plan + localization checklist |

## Skill boundaries

- **`product-launch-gtm`** — launch funnel execution and post-launch momentum. Hand off when planning is done.
- **`competitive-intel`** (C-Suite) — systematic competitor tracking feeding executive strategy.
- **`marketing-context` / `product-marketing-context`** — capture the foundational context document this skill reads as input.
- **`cmo-advisor`** (C-Suite) — marketing budget and growth-model decisions.
- **`product-analytics`** — adoption and usage measurement underlying the KPIs above.

## Reference files

All are self-contained copies; this skill does not read anything from the original member directory.

- `references/positioning-frameworks.md` — Dunford 5-step detail, Moore whole-product, validation interview protocol, quantitative A/B testing with corrected sample-size table, 2x2 positioning map template.
- `references/launch-checklists.md` — Tier 1/2/3 checklists, week-by-week Tier 1 timeline, launch-day runbook, metrics dashboard, post-launch report template.
- `references/messaging-templates.md` — value prop formulas, elevator pitch, persona messaging, competitive talk tracks, channel copy specs, objection-handling scripts.
- `references/international-gtm.md` — US/UK/DACH/France/Canada entry playbooks, channel mixes, localization checklists.

---

## Confidence & unverified claims

**Corrections made to the source (high confidence):**

- **A/B sample size was materially wrong.** The source claimed 3% baseline + 20% relative lift needs ~2,500 per variant at 80% power. The two-proportion calculation gives **~13,900 per variant**; 2,500 per arm only powers a ~50% relative lift at a 3% baseline. Corrected table written into `references/positioning-frameworks.md`. A user following the original figure would routinely call noisy early results winners. High confidence — deterministic math.

**Resolved structural inconsistencies (medium-high confidence):**

- Dunford "5-step" label vs. 8 enumerated steps → canonical 5 steps, trends and validation moved to follow-on disciplines (R2).
- Launch tier table missing the audience column in the main file → reconciled to the fuller reference version.
- "Sales velocity -20% YoY" restated as "20% shorter sales cycle."
- Illustrative firmographic/market figures relabeled as examples requiring recalibration (R6).

**Claims kept but unverified by this skill (medium confidence — standard practice, not audited facts):**

- The specific KPI targets (40% adoption in 90 days, >30% competitive win rate, 3:1 launch ROMI, +25% ACV, 20% shorter cycle) are commonly cited B2B SaaS benchmarks, not laws. They should be benchmarked against the user's own baseline before being adopted as targets.
- Market channel mixes, expected CPL ranges, and entry timelines in `references/international-gtm.md` are reasonable directional guidance but vary widely by category, price point, and year; treat them as starting assumptions to validate, and note that CPL figures are dollar-denominated and date quickly.
- Named third-party properties (G2, Capterra, HubSpot, Asana/Monday/Notion, Product Hunt, SaaStr, London Tech Week, VivaTech, CeBIT/Hannover Messe, La French Tech, TechNation) are used generically as category examples of tooling and events; verify current relevance before building a plan on any specific one.
- GDPR and PIPEDA are accurately named as the applicable EU and Canadian data-protection regimes; the specific compliance *steps* for a given product require legal review, not this skill.

**Assumption to surface to the user:** the entire skill is written for B2B SaaS at roughly Series A-Growth stage. For consumer products, marketplaces, hardware, or regulated industries, the frameworks transfer but the specific numbers, personas, and channels do not.
