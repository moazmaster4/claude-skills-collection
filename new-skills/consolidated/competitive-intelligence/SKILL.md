---
name: competitive-intelligence
description: "Competitive intelligence: systematic competitor tracking and market positioning, scored competitor teardowns across 12 dimensions, and data-driven competitor profiling from URLs. Use when analyzing competitors, building sales battlecards, running win/loss analysis, scoring a competitor against your product, mapping the competitive landscape, profiling competitor websites, tracking competitor pricing or funding moves, preparing for a product strategy or roadmap session, responding to a competitor's new feature or pricing change, or running a quarterly competitive review."
license: MIT
metadata:
  version: 3.0.0
  author: consolidated from skills by Alireza Rezvani
  category: strategy
  domain: competitive-intelligence
  updated: 2026-09-17
  consolidated_from:
    - competitive-intel
    - competitive-teardown
    - competitor-profiling
  scripts_count: 1
  references_count: 8
---

# Competitive Intelligence

Three complementary disciplines, one pipeline: **profile** competitors to collect traceable raw
data, **teardown** that data into a scored comparison, and run the ongoing **intelligence program**
that turns both into decisions for sales, marketing, product, and the board.

---

## When to use

**Use this skill when:**

- You need to **profile competitors** from their URLs (positioning, pricing, features, SEO, reviews).
- You are **scoring competitors** against your product across a defined rubric.
- You are **building or refreshing a sales battlecard**.
- You are running **win/loss analysis**.
- You need a **competitive positioning map** or **feature gap analysis**.
- A competitor **raised funding, shipped a major feature, or changed pricing** and you need a response.
- You are entering a **new market segment** and need to know the field.
- You are doing a **quarterly competitive review** or preparing a board/leadership competitive slide.

**Do NOT use this skill when:**

- You want to build a **comparison or alternative landing page** from profiles — that is a distinct
  content job (the `competitor-alternatives` skill owns it).
- You need **paid-ad** analysis of competitor campaigns (`paid-ads`), a full **SEO audit** of your own
  site (`seo-audit`), or **pricing strategy** as a discipline rather than a competitive datapoint
  (`pricing-strategy`). This skill collects pricing as a signal; it does not set your pricing.
- You want competitive data **fabricated to fill a template**. If a source is unavailable, mark the
  field `[data needed]` (see the evidence standard, CR-3).

---

## Modes / Frameworks

### Mode 1 — Profiling: raw data collection *(competitor-profiling)*

Collects traceable, date-stamped raw data per competitor. This is the input layer for the other two
modes.

**Four core principles:**
1. **Facts over opinions** — every claim traceable to a source (scraped page, review data, SEO
   metric). Label inferences clearly.
2. **Structured and comparable** — all profiles follow the same template. Consistency matters more
   than completeness on any single profile.
3. **Current data** — profiles are snapshots; always include the generation date and flag anything
   stale ("pricing page last updated 2023").
4. **Honest assessment** — do not exaggerate competitor weaknesses or downplay their strengths.
   Accurate profiles are useful profiles.

**Persist raw data before synthesizing.** Never let expensive API output live only in conversation:

```
competitor-profiles/
├── raw/<competitor-slug>/<YYYY-MM-DD>/
│   ├── scrapes/    # one .md per scraped page (homepage.md, pricing.md, …)
│   ├── seo/        # one .json per data call
│   └── reviews/    # one file per review source (g2.md, capterra.md, …)
├── <competitor-slug>.md    # final synthesized profile
└── _summary.md             # cross-competitor summary
```

Rules: slug is lowercase-hyphenated; the date folder supports re-running and diffing snapshots over
time; **always create the date folder fresh — never overwrite a prior date's data**; the synthesized
profile must reference the raw folder it was built from in its `## Raw Data Sources` section.

**Two depths:**
- **Quick scan** (default) — homepage + pricing page only, domain rank overview + ranked keywords.
  Abbreviated profile. Default unless the user asks for deep profiling or gives ≤3 competitors.
- **Deep profile** — all key pages plus review sites, full backlink analysis, keyword intelligence,
  competitor discovery, technology stack, content strategy. Full template.

**Pages to scrape, and what to extract:**

| Page | Extract |
|------|---------|
| Homepage | Headline, subheadline, value proposition, primary CTA, social proof claims, audience signals |
| Pricing | Tiers, prices, per-tier feature breakdown, billing options, free tier/trial, enterprise signals |
| Features | Feature categories, key capabilities, how they describe each, demo signals |
| About | Founding story, team size, funding, mission, headquarters |
| Customers | Named customers, logos, industries, case study themes |
| Integrations | Count, key integrations, categories |
| Changelog | Release velocity, recent focus areas, product direction signals |

**Cross-reference claims.** If they claim "10,000 customers", check whether their traffic and
backlink profile supports that scale. This single habit catches most invented numbers.

### Mode 2 — Teardown: scored analysis *(competitive-teardown)*

Turns raw data into a numeric comparison. Six steps, each with a validation checkpoint:

1. **Define competitors** — 2–4 competitors; confirm the primary focus.
2. **Collect data** — at least 3 sources per competitor. *Checkpoint: pricing data, ≥20 reviews, and
   job-posting counts present for each competitor.*
3. **Score with the rubric** — the 12-dimension rubric below, for each competitor **and your own
   product**. *Checkpoint: every dimension has a score and at least one supporting evidence note.*
4. **Generate outputs** — feature matrix, pricing analysis, SWOT, positioning map, UX audit.
5. **Build the action plan** — quick wins / medium-term / strategic.
6. **Package the stakeholder presentation.**

**The 12-dimension scoring rubric (1–5):**

| # | Dimension | 1 (Weak) | 3 (Average) | 5 (Best-in-class) |
|---|-----------|----------|-------------|-------------------|
| 1 | Features | Core only, many gaps | Solid coverage | Comprehensive + unique |
| 2 | Pricing | Confusing / overpriced | Market-rate, clear | Transparent, flexible, fair |
| 3 | UX | Confusing, high friction | Functional | Delightful, minimal friction |
| 4 | Performance | Slow, unreliable | Acceptable | Fast, high uptime |
| 5 | Docs | Sparse, outdated | Decent coverage | Comprehensive, searchable |
| 6 | Support | Email only, slow | Chat + email | 24/7, great response |
| 7 | Integrations | 0–5 | 6–25 | 26+ or deep ecosystem |
| 8 | Security | No mentions | SOC 2 claimed | SOC 2 Type II, ISO 27001 |
| 9 | Scalability | No enterprise tier | Mid-market ready | Enterprise-grade |
| 10 | Brand | Generic, unmemorable | Decent positioning | Strong, differentiated |
| 11 | Community | None | Forum / Slack | Active, vibrant community |
| 12 | Innovation | No recent releases | Quarterly | Frequent, meaningful |

**A scored row is not a score without evidence.** Example of the required form:

| Dimension | Acme Corp score | Evidence |
|-----------|-----------------|---------|
| UX | 2 | App Store reviews cite "confusing navigation" (38 mentions); onboarding requires 7 steps before time-to-first-value; no onboarding wizard; credit card required at signup. |

**Feature comparison matrix** — rows are core features, pricing tiers, platform capabilities (web,
iOS, Android, API); columns are your product plus up to 3 competitors; each cell scored 1–5, summed
to a total out of 60.

**UX audit checklist** — onboarding (time-to-first-value in minutes, steps to activation, credit
card required, onboarding wizard quality), key workflows (steps, friction points, comparative
score), mobile (iOS/Android ratings, feature parity, top complaint and praise), navigation (global
search, keyboard shortcuts, in-app help).

**Stakeholder presentation (7 slides):** executive summary (threat level LOW/MEDIUM/HIGH/CRITICAL,
top strength, top opportunity, recommended action) → market position (2×2 map) → feature scorecard
→ pricing analysis → UX highlights (3 where they win, 3 where we win) → voice of customer (top 3
review complaints) → our action plan, with raw data in an appendix.

**Action items by horizon:**

| Horizon | Effort | Examples |
|---------|--------|---------|
| Quick wins (0–4 wks) | Low | Add review badges, publish a comparison landing page |
| Medium-term (1–3 mo) | Moderate | Launch a free tier, improve onboarding TTFV, add the top-requested integration |
| Strategic (3–12 mo) | High | Enter a new market, build API v2, achieve SOC 2 Type II |

### Mode 3 — The intelligence program *(competitive-intel)*

Runs continuously. Five layers:

**Layer 1 — Competitor identification.** Direct (same ICP, same problem, comparable solution,
similar price), indirect (same budget, different solution — including "do nothing" and "build
in-house"), future (well-funded startups in adjacent space, incumbents with stated roadmap overlap).

The 2×2 threat matrix:

| | Same ICP | Different ICP |
|---|---|---|
| **Same problem** | Direct threat | Adjacent (watch) |
| **Different problem** | Displacement risk | Ignore for now |

Review quarterly — the question is always "who has moved quadrants?"

**Layer 2 — Eight tracking dimensions**, each with its own source and cadence:

| Dimension | Sources | Cadence |
|-----------|---------|---------|
| Product moves | Changelog, G2/Capterra reviews, Twitter/LinkedIn | Monthly |
| Pricing changes | Pricing page, sales-call intel, customer feedback | Triggered |
| Funding | Crunchbase, TechCrunch, LinkedIn | Triggered |
| Hiring signals | LinkedIn job postings, Indeed | Monthly |
| Partnerships | Press releases, co-marketing | Triggered |
| Customer wins | Case studies, review sites, LinkedIn | Monthly |
| Customer losses | Win/loss interviews, churned accounts | Ongoing |
| Messaging shifts | Homepage, ads (Facebook/Google Ad Library) | Quarterly |

**Layer 3 — Analysis frameworks.** SWOT per competitor (with the "for us" orientation — see CR-1),
the competitive positioning map on two axes chosen to show *your* differentiation clearly (common
axes: price vs feature depth, enterprise-ready vs SMB-ready, easy-to-implement vs configurable), and
the feature gap analysis:

| Feature | You | Competitor A | Competitor B | Gap status |
|---------|-----|-------------|-------------|------------|
| [Feature] | ✅ | ✅ | ❌ | Your advantage |
| [Feature] | ❌ | ✅ | ✅ | Gap — roadmap? |
| [Feature] | ✅ | ❌ | ❌ | Moat |
| [Feature] | ❌ | ❌ | ✅ | Competitor B only |

**Layer 4 — Output formats by audience:**

| Audience | Format | Cadence | Owner |
|----------|--------|---------|-------|
| AEs + SDRs | Battlecards in the CRM | Monthly + triggered | CRO |
| Marketing | Positioning brief — message shifts, differentiators to start or stop claiming | Quarterly | CMO |
| Product | Feature gap summary | Quarterly | CPO |
| Leadership | 1-page competitive summary | Monthly | CEO / COO |
| Board | Competitive landscape slide | Quarterly | CEO |

**Layer 5 — Cadence.** Monthly: review all tier-1 competitors (top 3 direct threats), update
battlecards, publish the 1-page summary. Triggered: competitor raises funding → assess within 48
hours; launches a major feature or changes pricing → product + sales response within 1 week; poaches
a key customer → win/loss interview within 2 weeks. Quarterly: full landscape review, refresh the
positioning map, add or remove companies from tracking.

**One source of truth.** All competitive intel lives in one place (Notion, Confluence, Salesforce)
and raw data lives in the dated `competitor-profiles/raw/` tree. **Avoid Slack-only distribution —
it disappears.**

**Win/loss analysis** — the highest-signal competitive data available, and the most under-used.
Interview every lost deal above $50K ACV, every churn beyond 6 months tenure, and every competitive
win (learn why — it may not be what you think). **The AE who worked the deal does not conduct the
interview** — they are too close and the prospect will not be candid; use customer success, product,
or an external researcher. Question structure: walk me through your evaluation process → who else
were you considering → what were the top 3 criteria → where did we fall short → what was the
deciding factor → what would have changed your decision. Aggregate monthly: win reasons and loss
reasons ranked by frequency, competitor win rates by competitor and segment, and patterns over time.

**The balance — intelligence without obsession.**

| Over-tracking | Under-tracking |
|---------------|----------------|
| Roadmap decisions driven primarily by "they just shipped X" | Your AEs get blindsided on calls |
| Team morale drops when competitors fundraise | Prospects know more about competitors than your team does |
| Shipping features you don't believe in to match their checklist | You missed a major launch until customers told you |
| Pricing discussions always start with "well, they charge X" | Your positioning hasn't changed in 12+ months despite market moves |

The right posture: know competitors well enough to win against them, do not let them set your
agenda. **Your roadmap is led by customer problems, informed by competitive gaps.**

**Red flags:**

| Signal | What it means |
|--------|---------------|
| Competitor win rate > 50% in your core segment | A fundamental positioning problem, not a sales problem |
| Same objection from 5+ deals: "competitor has X" | A feature gap that is real, not just optics |
| Competitor hired 10 engineers in your domain | Major product investment incoming |
| Competitor raised > $20M and targets your ICP | ~12 months of runway to compete hard |
| Prospects evaluate you to justify a competitor decision | You are the checkbox — fix perception or segment |

---

## Conflict Resolutions — Explicit Decision Rules

### CR-1 — SWOT orientation: competitor's perspective vs our perspective

`competitive-intel` defines SWOT as: Opportunities = "what could they do that would threaten you";
Threats = "what's their existential risk" — the O and T quadrants are written **about the
competitor**.

`competitive-teardown` defines SWOT as: quadrants of 3–5 bullets covering "Strengths, Weaknesses,
**Opportunities for us**, **Threats to us**" — O and T are written **about us**.

`competitor-profiling`'s profile template has a "Competitive Implications for [Your Product]"
section with Opportunities and Threats framed from our perspective.

**Resolution: use the "for us" orientation.** Confidence: **medium-high.**

**Reasoning.** Two of three members frame O/T from our perspective, and
`competitor-profiling`'s "Competitive Implications" section — the artefact that actually gets read —
matches it. More substantively: a SWOT whose Opportunities are "what the competitor could do to
threaten us" produces no action item. The "for us" framing forces the "so what for us" that makes
the exercise worth doing, and it aligns SWOT with the feature-gap and action-plan artefacts it feeds.

**Decision rule:** in every SWOT produced by this skill, Opportunities means "opportunities **for
us** created by their situation" and Threats means "threats **to us** from their trajectory". Write
the competitor's own upside as a Threat to us, not an Opportunity. If a stakeholder asks for a pure
competitor-perspective SWOT, produce it explicitly labelled as such — the two are not
interchangeable and mixing them is how SWOT becomes a useless artefact.

### CR-2 — How many competitors to analyse

`competitive-teardown` says 2–4. `competitor-profiling` says profile the top 5 if there are 10+.
`competitive-intel` tracks the top 3 tier-1 competitors monthly.

**Resolution: not a conflict — three different jobs with different scopes.** Confidence: **high.**

| Job | Scope | Rationale |
|-----|-------|-----------|
| Ongoing tier-1 tracking | Top 3 | Depth of monitoring must fit a monthly cadence |
| A teardown (deep scored analysis) | 2–4, one primary | Scoring 12 dimensions × 4 competitors with evidence is already a large effort |
| A profiling batch | Up to 5 | Batch ceiling for a scraping run; parallelise by page type |

**Decision rule:** maintain 3 tier-1 competitors continuously; when a specific decision needs a
teardown, take 2–4 of them and name the primary; never profile more than 5 in one batch — if the
user has 10+, select the top 5 by domain overlap or market similarity and say why the other 5 were
deferred.

### CR-3 — Evidence standard: how much proof before a claim

The three members have different implicit standards. `competitive-teardown` is explicit
(≥3 sources per competitor, ≥20 reviews, every dimension score needs an evidence note).
`competitor-profiling` requires traceability and clear labelling of inferences but sets no
thresholds. `competitive-intel` sets none.

**Resolution: adopt `competitive-teardown`'s explicit thresholds as the floor for the whole
skill.** Confidence: **high.**

**Decision rule — the evidence standard:**
- Every claim is traceable to a source. Where you are inferring rather than reporting, **label it as
  an inference**.
- A teardown requires **≥3 sources per competitor** and **≥20 reviews** before scoring. Fewer
  sources → the scorecard is provisional and must be labelled as such.
- **Every score needs an evidence note.** A bare number with no note is not a score.
- Where data genuinely is not available, write `[data needed]` and continue. Never substitute a
  plausible-sounding guess for a missing metric — a fabricated number in a competitive scorecard is
  worse than an acknowledged gap, because it will be quoted in a sales conversation.

### CR-4 — Who owns the battlecard

`competitive-intel` produces battlecards with a template. `competitive-teardown` produces "battle
card data". `competitor-profiling` explicitly defers: "For sales-specific battle cards, see
sales-enablement".

**Resolution: `competitive-intel` owns the artefact; the other two feed it.** Confidence: **high.**

**Decision rule:** the battlecard is a Mode 3 output, built on Mode 2's scored data and Mode 1's
profile. Use the template in `references/battlecard-template.md`. For the broader sales-collateral
job (deck, one-pagers, objection handling beyond a single competitor), defer to `sales-enablement`.

### CR-5 — Tooling: paid MCP vs free endpoints

`competitor-profiling` is built on **Firecrawl** (scraping) and **DataForSEO** (SEO/market metrics)
MCP tools, plus G2/Capterra/TrustRadius/Product Hunt. `competitive-teardown` uses the free **iTunes
Search API** for app store reviews plus Twitter/X API v2, Reddit, LinkedIn. `competitive-intel` adds
Crunchbase, TechCrunch, the Facebook and Google Ad Libraries, and Indeed.

**Resolution: take the union; make the paid-tool dependency explicit and provide the free
fallback.** Confidence: **high.**

**Decision rule:**
- If Firecrawl and DataForSEO MCP tools are available, use them — they are the only route to the
  quantitative SEO metrics (domain rank, estimated organic traffic, referring domains, ranked
  keywords) that Mode 1's profile requires.
- If they are **not** available, say so plainly and fall back to Mode 2's free sources (iTunes
  Search API for app reviews, public pricing pages, job postings, public review sites). Do **not**
  invent SEO metrics. Mark the profile as quick-scan-depth and note that quantitative SEO fields
  are `[data needed]`.
- Tool-call syntax for the MCP route is in `references/profiling__tool-reference.md`.

### CR-6 — Where competitive data lives

`competitor-profiling` persists raw scrapes and API responses to a dated on-disk tree.
`competitive-intel` insists all competitive intel lives in one shared place (Notion, Confluence,
Salesforce) and warns against Slack-only distribution.

**Resolution: both, at different layers.** Confidence: **high.**

**Decision rule:** raw, dated, auditable data belongs on disk in `competitor-profiles/raw/` — it is
the evidence trail and the input to future diffs. Published intelligence (battlecards, positioning
briefs, the 1-page summary) belongs in the shared system. Never substitute one for the other: raw
scrapes in Slack are noise, and a battlecard with no backing evidence folder is unaccountable.

---

## Step-by-Step Procedure

### A. Full pipeline (start to finish)

1. **Load any existing product/company context first.** Look for product marketing context or a
   company-context file. If it covers the answers, do not re-ask.
2. **Confirm scope** — competitor URLs or names, your product, depth (quick scan vs deep profile),
   and any focus areas. If URLs and context are available, proceed without asking.
3. **Identify and tier the field** (Mode 3, Layer 1) — direct, indirect, future. Place each on the
   2×2 threat matrix. Confirm the tier-1 set (top 3).
4. **Collect raw data** (Mode 1) — map each site, scrape the key pages, pull review sources and SEO
   metrics. Persist everything to the dated raw tree. Apply the evidence standard (CR-3): ≥3
   sources, ≥20 reviews for a teardown.
5. **Score** (Mode 2) — the 12-dimension rubric for each competitor **and your own product**, every
   score with an evidence note.
6. **Analyse** — feature comparison matrix, pricing analysis, SWOT with the "for us" orientation
   (CR-1), positioning map on axes that show your differentiation, UX audit.
7. **Cross-reference claims** — check stated customer counts and scale claims against traffic and
   backlink data.
8. **Build the action plan** — quick wins (0–4 weeks), medium-term (1–3 months), strategic (3–12
   months), each with an owner.
9. **Package** — the 7-slide stakeholder presentation, plus the audience-specific outputs
   (battlecard for sales, positioning brief for marketing, feature gap summary for product, 1-page
   summary for leadership).
10. **Write `_summary.md`** last, after all individual profiles are complete — landscape overview,
    comparison table, positioning map, 3–5 strategic takeaways, gaps and opportunities.
11. **Validate:** every score has an evidence note; every missing field is `[data needed]`; the
    generation date is on every artefact; raw data folders are referenced.

### B. Ongoing program (once established)

1. **Monthly** — review tier-1 competitors, update battlecards, publish the 1-page summary.
2. **Triggered** — funding → 48 hours; major feature or pricing change → 1 week; poached customer →
   win/loss interview within 2 weeks.
3. **Quarterly** — full landscape review, refresh the positioning map, add or remove tracked
   companies, re-run profiles (pricing pages first — they are the most volatile).

### C. Responding to a competitive move

1. **Classify the move** — product, pricing, funding, partnership, messaging, personnel.
2. **Assess threat level** against the 2×2 matrix and the red-flags table.
3. **Decide the response horizon** — immediate (a talking point for the next call), tactical
   (positioning or battlecard update), strategic (roadmap or pricing change).
4. **Do not let the move set your agenda.** A response is not a roadmap commitment. If the only
   reason to ship something is that they shipped it, that is the over-tracking signal, not a plan.

---

## Scripts

| Script | Source mode | Purpose |
|---|---|---|
| `competitive_matrix_builder.py` | Teardown | Build feature comparison matrices across competitors |

## References

8 files in `references/`:
- `ci-playbook.md` — OSINT sources, win/loss framework, positioning map construction (Mode 3)
- `battlecard-template.md` — the sales battlecard template (Mode 3)
- `analysis-templates.md` — feature matrix, pricing analysis, SWOT, positioning map, UX audit
  templates (Mode 2)
- `competitive-analysis-frameworks.md` — analysis frameworks (Mode 2)
- `data-collection-guide.md` — executable collection scripts per source type, including the iTunes
  Search API query (Mode 2)
- `scoring-rubric.md` — the 12-dimension rubric with anchors (Mode 2)
- `profiling__templates.md` — full profile and summary templates (Mode 1)
- `profiling__tool-reference.md` — Firecrawl and DataForSEO MCP tool list and example calls (Mode 1)

---

## Output Format

Every artefact carries a generation date and, where relevant, the raw data folder it was built from.

**Profile header:**
```markdown
# [Competitor Name] — Competitor Profile
**URL**: …  **Generated**: [date]  **Depth**: [quick scan / deep profile]
```

**Scored finding:**
```
[Dimension] — [score]/5
Evidence: [source + specific observation, with counts or quotes where available]
```

**Competitive summary (the artefact leadership actually reads):**
```
COMPETITIVE SUMMARY — [date]
Threat level: [LOW / MEDIUM / HIGH / CRITICAL]
Moved this period: [competitor + move + what it means]
Recommended responses: [3 max, each with an owner and a horizon]
Watch next: [the triggered events you are waiting on]
Data gaps: [fields marked [data needed]]
```

**Inferences are always labelled.** Report: "pricing page lists $X/user" (a fact). Infer and label:
"Inference: the missing enterprise tier suggests they are not yet enterprise-ready, based on tier
structure and the absence of enterprise trust badges."

---

## What was deliberately dropped, and why

- **`competitor-teardown`'s `Tier: POWERFUL` / `Category: Product Team` header block.** Internal
  taxonomy labels with no effect on behaviour. Same for its `Keywords`-style frontmatter, superseded
  by the trigger phrases in `description`.
- **`competitor-profiling`'s task-specific question list.** It duplicates the scope-confirmation
  step already covered in the pipeline, and it is phrased as questions to ask the user rather than
  steps to take.
- **`competitor-profiling`'s sibling-skill pointer list** (`competitor-alternatives`,
  `customer-research`, `content-strategy`, `seo-audit`, `sales-enablement`, `paid-ads`,
  `pricing-strategy`). All verified to exist, so the capability is real — but half of them sit in
  bundles whose catalogue counts are unreliable (see the `skill-bundle-index` merged skill). This
  skill keeps the *capability* descriptions (which hand-off is appropriate) and drops the path
  claims, so it does not become stale when skills move.
- **`competitive-intel`'s `/ci:*` slash-command list.** The commands are presentation sugar over
  the five layers; the layers are what carry the method. Where a slash command maps to a real
  artefact (battlecard, landscape, win/loss), that artefact is preserved in Mode 3.
- **`competitive-teardown`'s iTunes API response-parsing detail** (`entry[].content.label`,
  `entry[].im:rating.label`). Moved into `references/data-collection-guide.md` where it belongs as
  executable reference material, rather than occupying skill-body space.

---

## Confidence & unverified claims

**High confidence** (internally coherent, corroborated across members, and methodologically sound):

- The three-mode pipeline division (profile → teardown → program) and the hand-offs between them.
- The 12-dimension scoring rubric — it is the most concrete and self-contained artefact in the set,
  with defined 1/3/5 anchors per dimension.
- The evidence standard (CR-3), the tier-1 top-3 tracking scope, and the monthly/triggered/quarterly
  cadence.
- The battlecard ownership resolution (CR-4).
- The "intelligence without obsession" balance table and the red-flags table — these are judgement
  heuristics rather than measured findings, but they are coherent, mutually consistent, and clearly
  labelled as judgement.

**Medium confidence:**

- **CR-1 (SWOT orientation).** Two of three members support the "for us" reading and the practical
  argument for it is strong, but the source skills genuinely disagree and `competitive-intel`'s
  competitor-perspective framing is not wrong — it is just less actionable. The resolution is a
  judgement about which framing is more useful, not a finding that the other is incorrect.
- The specific **trigger clocks** (48 hours for funding, 1 week for a feature or pricing change, 2
  weeks for a poached customer). Internally consistent and plausible, but these are
  this-skill's recommended response windows, not measured best practice. If your sales cycle or
  release cadence differs, adjust them and say so.
- The **win/loss thresholds** (>$50K ACV, >6 months tenure). These are reasonable defaults for
  mid-market B2B SaaS and will be wrong for very-low-ACV or very-high-ACV businesses. Scale them to
  your deal size.

**Low confidence / explicitly unverified:**

- **Every numeric threshold in the red-flags table** (competitor win rate > 50%, the same objection
  from 5+ deals, 10 engineers hired in your domain, > $20M raised targeting your ICP, the implied
  12-month competitive runway). None of these is sourced to data; they are heuristics that read
  plausibly. Use them as prompts to investigate, never as conclusions — "they hired 10 engineers"
  does not establish that a product investment is incoming.
- **The scoring rubric's integration bands** (0–5, 6–25, 26+) and security anchors ("SOC 2 claimed"
  vs "SOC 2 Type II, ISO 27001"). These are this skill's calibration, not an industry standard.
  Recalibrate the bands to your category before the first teardown, and record your calibration so
  later teardowns are comparable.
- **The "60-point" feature matrix total** and the threat-level labels LOW/MEDIUM/HIGH/CRITICAL.
  Conventions, not measurements.
- **The > $50K ACV and 12-month figures**, the "20 reviews" floor, and the "3 sources" floor — all
  reasonable, none validated against evidence in the source material.
- **The DataForSEO / Firecrawl tool names and endpoints** (e.g. `dataforseo_labs_google_ranked_keywords`,
  `backlinks_summary`). These were taken from `competitor-profiling`'s tool reference and are not
  verified against live MCP tool signatures. Confirm the actual tool names and parameters in your
  environment before calling them.
- **The iTunes Search API query and its response field paths.** Taken from `competitive-teardown`'s
  data-collection guide unverified. Test the query before depending on the field paths.
- **Scraping competitor websites and review sites may be subject to terms of service, robots
  directives, or local law.** This skill describes collection methods without addressing their
  permissibility in any specific jurisdiction or against any specific site's terms. Verify what you
  are permitted to collect, and honour robots directives and rate limits, before scraping.
- **No professional-advice claim.** This is advisory content for competitive positioning, not market
  research delivered under a professional engagement, and it carries no liability for decisions made
  on its basis.
