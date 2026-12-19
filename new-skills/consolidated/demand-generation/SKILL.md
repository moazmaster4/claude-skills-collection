---
name: demand-generation
description: Build demand generation programs, optimize paid acquisition across LinkedIn / Google / Meta, run SEO and partnership motions, and structure MQL-to-SQL funnels with attribution for scaling B2B SaaS. Use when the user mentions "demand gen," "demand generation," "paid ads," "paid media," "LinkedIn ads," "Google ads," "Meta ads," "CAC," "customer acquisition cost," "lead generation," "MQL," "SQL," "pipeline generation," "acquisition strategy," "marketing budget," "attribution," "UTM," "lead scoring," "HubSpot campaigns," "Series A marketing," or "growth marketing." Covers multi-channel acquisition, CAC analysis, MQL/SQL workflows, attribution modeling, technical SEO, co-marketing partnerships, and EU/US/Canada expansion for hybrid PLG / sales-led motions.
license: MIT
metadata:
  version: 2.0.0
  author: Alireza Rezvani (merged from marketing-demand-acquisition)
  category: marketing
  domain: demand-generation
  updated: 2026-09-17
---

# Demand Generation

Acquisition playbook for Series A+ startups scaling internationally (EU / US / Canada) with a hybrid PLG / sales-led motion.

This skill plans and measures the demand program. It does not build the ad creatives (`ad-creative`), write nurture email copy (`email-sequence`), or set up raw tracking pixels (`analytics-tracking`) — though it specifies exactly what those skills must produce.

## When to use

- Planning a multi-channel demand program with a real budget.
- Structuring LinkedIn / Google / Meta campaigns for a B2B audience.
- Calculating and diagnosing CAC by channel.
- Building the MQL → SQL funnel: lead scoring, routing, SLAs.
- Choosing and configuring an attribution model.
- Running technical SEO foundations and keyword strategy.
- Setting up partnerships, affiliates, and co-marketing.
- Planning market entry or budget allocation across US / EU / Canada.

**Stage caveat:** this skill is scoped to companies with a validated offer and a budget to spend (roughly Series A and later, or the equivalent in self-funded revenue). For pre-PMF or zero-budget growth, the stage filters in `marketing-ideation` are the better starting point — spending on paid acquisition before offer validation is the most common waste in this category.

## Before starting

Check for context first, in this order:

1. `.claude/product-marketing-context.md`
2. `.agents/product-marketing-context.md`
3. `marketing-context.md`

Ask only for what is not covered. If nothing exists, note the gap — routing, scoring, and messaging all degrade without it.

Then gather: objective, budget, duration, audience, current channel mix, and what has already been tried.

---

## Core KPIs

| Pillar | KPIs |
|--------|------|
| Demand gen | MQL / SQL volume, cost per opportunity, marketing-sourced pipeline $, MQL→SQL rate |
| Paid media | CAC, ROAS, CPL, CPA, channel efficiency ratio |
| SEO | Organic sessions, non-brand traffic %, keyword rankings, technical health score |
| Partnerships | Partner-sourced pipeline $, partner CAC, co-marketing ROI |

---

## Modes / frameworks

### Mode A — Funnel-stage channel selection (source: `marketing-demand-acquisition`)

| Stage | Tactics | Target |
|-------|---------|--------|
| TOFU | Paid social, display, content syndication, SEO | Brand awareness, traffic |
| MOFU | Paid search, retargeting, gated content, email nurture | MQLs, demo requests |
| BOFU | Brand search, direct outreach, case studies, trials | SQLs, pipeline $ |

Campaign planning workflow: define objective / budget / duration / audience → select channels by funnel stage → create the campaign in HubSpot with proper UTM structure → configure lead scoring and assignment rules → launch with a test budget and validate tracking → verify UTM parameters appear in contact records.

**UTM structure (use exactly this):**

```
utm_source={channel}       // linkedin, google, meta
utm_medium={type}          // cpc, display, email, organic
utm_campaign={campaign-id} // q1-2025-linkedin-enterprise
utm_content={variant}      // ad-a, email-1
utm_term={keyword}         // [paid search only]
```

Campaign naming convention: `Q[N]-[YEAR]-[CHANNEL]-[CAMPAIGN-TYPE]`, e.g. `Q2-2025-LinkedIn-ABM-Enterprise`.

### Mode B — Paid media channel matrix (source: `marketing-demand-acquisition`)

| Channel | Best for | CAC range | Priority |
|---------|----------|-----------|----------|
| LinkedIn Ads | B2B, enterprise, ABM | $150-400 | High |
| Google Search | High-intent, BOFU | $80-250 | High |
| Google Display | Retargeting | $50-150 | Medium |
| Meta Ads | SMB, visual products | $60-200 | Medium |

**LinkedIn setup:** campaign group per initiative → Awareness / Consideration / Conversion campaigns → target Director+, 50-5000 employees, relevant industries → start at ~$50/day per campaign → scale 20% weekly while CAC is under target. Requires the LinkedIn Insight Tag firing on all pages.

**Google Ads setup:** prioritize Brand → Competitor → Solution → Category keywords → ad groups of 5-10 tightly themed keywords → 3 responsive search ads per ad group (15 headlines, 4 descriptions) → maintain a negative keyword list of 100+ terms → start on Manual CPC and switch to Target CPA after 50+ conversions. Requires conversion tracking firing and weekly search-terms review.

**Budget allocation reference (Series A, $40k/month):** LinkedIn $15k / Google Search $12k / Google Display $5k / Meta $5k / Partnerships $3k. Treat this as a starting shape to adjust from, never as a prescription. Detailed campaign hierarchies, targeting settings, scaling rules, Meta structure, and ad copy frameworks are in `references/campaign-templates.md`.

### Mode C — SEO motion (source: `marketing-demand-acquisition`)

Technical foundation checklist: XML sitemap submitted; robots.txt correct; HTTPS; mobile page speed >90; Core Web Vitals passing; structured data implemented; canonical tags on all pages; hreflang for international. Validate with a crawl and zero critical errors.

Keyword tiers, in execution order: Tier 1 high-intent BOFU (100-1k volume) → Tier 2 solution-aware MOFU (500-5k) → Tier 3 problem-aware TOFU (1k-10k).

On-page: URL with primary keyword (3-5 words); title tag primary keyword + brand (~60 chars); meta description with CTA + value prop (~155 chars); one H1 matching search intent; 2000-3000 words for comprehensive topics; 3-5 relevant internal links.

Link building priorities: digital PR (original research, industry reports) → guest posting on DA 40+ sites → partner co-marketing → community engagement (Reddit, Quora).

### Mode D — Partnerships (source: `marketing-demand-acquisition`)

| Tier | Type | Effort | ROI |
|------|------|--------|-----|
| 1 | Strategic integrations | High | Very high |
| 2 | Affiliate partners | Medium | Medium-high |
| 3 | Customer referrals | Low | Medium |
| 4 | Marketplace listings | Medium | Low-medium |

Workflow: identify partners with overlapping ICP and no competition → outreach with a specific integration or co-marketing proposal → define success metrics, revenue model, and term → create co-branded assets and partner tracking → enable the partner sales team with demo training → verify partner UTM tracking and lead routing end to end.

Affiliate setup: select a platform (PartnerStack, Impact, Rewardful) → configure commission (commonly 20-30% recurring) → build an affiliate enablement kit → recruit via outbound, inbound, and events → test that an affiliate link tracks through to conversion.

### Mode E — Attribution (source: `marketing-demand-acquisition`)

| Model | Credit distribution | Best for |
|-------|---------------------|----------|
| First-Touch | 100% to first interaction | Awareness campaigns |
| Last-Touch | 100% to last interaction | Direct response, BOFU |
| Linear | Equal across touchpoints | Simple full-funnel view |
| Time Decay | More credit to recent touches | Long sales cycles |
| **W-Shaped** | 40% first / 20% middle / 40% last | **Hybrid PLG / sales-led (recommended here)** |

W-shaped is recommended for this motion because it balances discovery and closing influence; a single-touch model systematically over-credits whichever end of the funnel you happen to measure last. Setup: Marketing → Reports → Attribution → W-Shaped → conversion event (deal created or SQL stage) → 90-day lookback → validate that all channels show data.

Weekly dashboard targets: MQL→SQL rate >15%, blended CAC under your target, pipeline velocity <60 days. Detailed model comparison, GA4 event design, and the ICE-based A/B testing framework are in `references/attribution-guide.md`.

### Mode F — MQL → SQL handoff (source: `marketing-demand-acquisition`)

```
SQL criteria (all must be true):
  Job title: Director+ or budget authority confirmed
  Company size: 50-5000 employees
  Budget: $10k+ annual
  Timeline: buying within 90 days
  Engagement: demo requested or high-intent action
```

SLAs: SDR responds to an MQL within 4 hours; AE books a demo with an SQL within 24 hours; first demo scheduled within 3 business days. Validate by pushing a test lead through the workflow and checking notifications and routing.

Lead scoring reference (adjust to your reality): content download +10 to +20, demo request +30, pricing page visit +15, webinar attendance +20, email open +2, email click +5; channel modifiers organic +15, Google search +10, referral +20, LinkedIn +5. MQL threshold around 75 points. HubSpot workflow templates, nurture sequences, and closed-lost reason tracking are in `references/hubspot-workflows.md`.

### Mode G — International expansion (source: `marketing-demand-acquisition`)

Regional budget split for a Series A entering all three: US 50% / EU 35% / Canada 15%. EU leans LinkedIn-heavy with GDPR double opt-in and consent banners, formal tone, EUR pricing, and local references; US leans Google-heavy with direct ROI messaging, dollar-impact proof points, and faster CTAs; Canada requires PIPEDA compliance and French localization for Quebec. Market-by-market tactics, channel mixes, and the localization checklist are in `references/international-playbooks.md`.

**Scale a region only when:** CAC is under 80% of target for 4 consecutive weeks, MQL→SQL beats the regional benchmark, and sales has regional capacity.

---

## Conflict resolutions (decision rules)

**Rule 1 — Lead gen forms vs. landing pages.** `references/campaign-templates.md` states LinkedIn lead gen forms convert 2-3x better but produce lower-quality leads.
Resolution: **use lead gen forms for TOFU/MOFU** (the volume and low-friction win matters when the lead will be nurtured) and **landing pages for BOFU / demo requests** (the quality and intent win matters when the next step is a sales conversation). Never use a lead gen form as the terminal step of a demo-request campaign.

**Rule 2 — Manual CPC vs. automated bidding.** The Google Ads progression says start Manual CPC, move to Target CPA at 50+ conversions, then Maximize Conversions with tCPA at 100+.
Resolution: this is a *conversion-volume-gated* rule, not a preference. Switching to Target CPA before 50 conversions starves the algorithm of signal and typically raises CPA. If you cannot reach 50 conversions in a reasonable window, the fix is a narrower campaign or a different channel — not earlier automation.

**Rule 3 — Spend timing vs. offer maturity.** This skill's budget tables assume Series A spend; `marketing-ideation` and `marketing-router` flag paid spend at pre-revenue stage as a timing risk.
Resolution: **conditional truth.** At pre-PMF, paid ads are a validation instrument with a small, capped test budget and a defined learning question — not a growth channel. At post-PMF with a measured CAC under target, the budget tables in Mode B apply. The distinction is whether the spend is buying *learning* or *customers*.

**Rule 4 — CAC by channel vs. blended CAC.** The channel CAC bands and the blended target can disagree: a channel can sit inside its band while blended CAC is over target, or a channel over its band can still be worth keeping.
Resolution: never optimize a single channel against its benchmark in isolation. Optimize blended CAC against your own LTV, and use channel bands only to decide where to investigate next. The CAC calculator prints benchmark bands for exactly this reason, with an explicit note that they are directional.

**Rule 5 — Scoring thresholds vs. SQL criteria.** A lead can cross the 75-point scoring threshold while failing the SQL criteria (wrong company size, no budget).
Resolution: the scoring threshold routes to an SDR qualification call; the SQL criteria are the gate to AE assignment. They are sequential filters, not alternatives. A lead that scores high but fails SQL criteria goes to nurture, not to a demo.

---

## Step-by-step procedure

1. **Establish context** and confirm the company is at the right stage for this skill (see "Stage caveat").
2. **Set the objective and budget** — write the campaign brief (template in `references/campaign-templates.md`) with primary and secondary success metrics.
3. **Map the funnel** — decide TOFU / MOFU / BOFU targets and which channel serves which stage (Mode A + Mode B).
4. **Check measurement before spending** — UTM structure, conversion tracking, Insight Tag / Pixel firing, and the attribution model (Mode E). If tracking is not validated, stop here; untracked spend is unoptimizable.
5. **Calculate baseline CAC** with `scripts/calculate_cac.py` against known spend and customer counts.
6. **Configure the funnel machinery** — lead scoring, MQL/SQL workflow, SLAs (Mode F).
7. **Launch with a test budget**, validate, then scale by the scaling rules (20% weekly on LinkedIn while CAC is under target).
8. **Set the review cadence** — weekly performance dashboard, monthly executive dashboard, weekly search-terms review, 4-6 A/B tests per month.
9. **Layer the long-term motions** — SEO (Mode C) and partnerships (Mode D) after the paid engine is instrumented, since they pay back on a different clock.

### CAC calculator

`scripts/calculate_cac.py` — 100% stdlib. Calculates blended and per-channel CAC and compares each against reference bands.

```bash
python3 scripts/calculate_cac.py                                  # demo mode (embedded sample)
python3 scripts/calculate_cac.py --spend 40000 --customers 50      # quick blended CAC
python3 scripts/calculate_cac.py --channel "LinkedIn Ads" --spend 15000 --customers 12
python3 scripts/calculate_cac.py --channels channels.json          # per-channel + blended
python3 scripts/calculate_cac.py --channels channels.json --json
```

`channels.json` is a JSON array of `{"channel": "...", "spend": ..., "customers": ...}`. The original version of this tool documented a `--spend/--customers` CLI it did not actually implement (it ran hardcoded sample data); the version shipped here implements that interface, adds per-channel mode, and adds JSON output.

---

## Output format

| Artifact | Format | Description |
|----------|--------|-------------|
| Campaign brief | Markdown doc | Objective, budget, duration, audience, offer, success metrics, HubSpot setup, handoff protocol |
| Channel plan | Table | Channel / funnel stage / budget / expected SQLs with CAC ranges |
| CAC analysis | Script output | Blended + per-channel CAC with benchmark comparison |
| Funnel spec | Markdown doc | Lead scoring rules, SQL criteria, routing, SLAs |
| Attribution config | Checklist | Model, conversion event, lookback window, validation result |
| Regional plan | Table | Budget split, channel mix, localization and compliance checklist |

**Communication standard:** bottom line first, then what / why / how. Tag every finding: 🟢 verified, 🟡 medium, 🔴 assumed. Every recommendation must include a validation step — the answer to "how would I know this worked."

---

## Proactive triggers

- **Over-reliance on one channel** — single-channel dependency is a business risk. Recommend diversification, with the constraint that a team of 1-2 should still not run 5+ channels.
- **No lead scoring** — unranked leads waste SDR time. Route to scoring configuration.
- **CAC approaching or exceeding LTV** — the program is unprofitable at the margin. Optimize or cut the channel; do not scale it.
- **No nurture path for non-ready leads** — most leads are not ready to buy in any given quarter. A missing nurture path means paying acquisition cost for leads that expire.
- **Spend without validated tracking** — flag before the money moves, not after.

---

## Related skills

- **paid-ads** — executing the paid acquisition campaigns this skill plans.
- **ad-creative** — generating the ad variations and validating ad copy.
- **content-strategy** — content-driven demand generation.
- **email-sequence** — nurture sequences in the demand funnel.
- **campaign-analytics** — measuring demand gen effectiveness.
- **analytics-tracking** — GA4 / GTM / event tracking setup.
- **seo-audit** — technical validation of the SEO foundation.
- **pricing-strategy** — when CAC pressure is really a pricing problem.
- **marketing-router** — when the request is not clearly a demand-gen question.

---

## Confidence & unverified claims

**High confidence:** the funnel-stage taxonomy, UTM structure, campaign naming convention, lead scoring model, SQL criteria, SLA targets, attribution model selection logic, and the CAC math are internally coherent and directly executable. The CAC calculator is stdlib-only and both modes are tested. The partnership tiers and affiliate workflow match standard B2B practice.

**Medium confidence:** the channel CAC bands, the $40k/month budget allocation, weekly dashboard targets (MQL→SQL >15%, pipeline velocity <60 days), and the "scale 20% weekly" rule. These are reasonable Series A reference points, not measured optima. The 20% weekly scaling cap in particular is a conservative convention; aggressive scaling is sometimes correct and sometimes destructive, and the difference depends on creative volume and audience saturation, which this skill does not measure.

**Low confidence / unverified — flag rather than assert:**
- **Email CTR of 15-25%** in the channel benchmark table is implausibly high as a click *rate* for anything but a small, highly engaged house list; typical broad email click rates are far lower (the `lead-magnet-creation` family cites ~2-5%, which is the more conventional figure). Treat the 15-25% figure as applying to nurture clicks on a qualified house list at best, and prefer the lower range when forecasting.
- **Google Ads "EU markets: bid 15-20% higher for same quality"** — directionally plausible (higher EU competition and lower keyword volume efficiency) but the specific premium is not sourced.
- **Lead gen forms convert "2-3x better" than landing pages** — directionally well-supported (fewer fields, no page load); the multiplier is not measured here.
- **"80% of leads aren't ready to buy"** — a widely repeated marketing statistic of unclear provenance. The qualitative point (most leads are not sales-ready at capture) is safe; the specific percentage is not.
- The affiliate commission range (20-30% recurring) reflects common SaaS practice, not a competitive necessity. Set commissions against your own margins and LTV.
- All benchmark figures drift with platform pricing and competitive conditions. Recompute from your own data rather than reusing these numbers across quarters.
