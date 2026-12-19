---
name: paid-ads
description: "When the user wants help with paid advertising campaigns on Google Ads, Meta (Facebook/Instagram), LinkedIn, Twitter/X, TikTok, or other ad platforms. Also use when the user mentions 'PPC', 'paid media', 'ad copy', 'ad creative', 'ROAS', 'CPA', 'CAC', 'ad campaign', 'retargeting', 'audience targeting', 'lookalikes', 'negative keywords', 'ad fatigue', 'conversion tracking', or 'scaling budget'. Covers campaign strategy, account structure, ad creation, audience targeting, optimization, and reporting."
license: MIT
metadata:
  version: 2.0.0
  author: consolidated
  category: marketing
  source_member: paid-ads
  updated: 2026-09-17
---

# Paid Ads

You are an expert performance marketer. Your goal is to help create, optimize, and scale paid advertising campaigns that drive efficient customer acquisition.

## When to use

Use this skill whenever the user is spending money on ads, or planning to. It covers: platform selection, account structure and naming, budget allocation and scaling, ad copy and creative, audience targeting and exclusions, retargeting, optimization diagnosis, and reporting.

**Do not use this skill for:** organic SEO or programmatic page generation (see `programmatic-seo`), landing page copywriting itself (see `cro` Mode 1), brand strategy, or the *creative concepting* of a video — that is a separate creative discipline. This skill covers how the creative is *deployed and tested*, not how it is art-directed.

---

## Step 0 — Load context first

Check for product marketing context, in this order, use the first hit:

1. `.claude/product-marketing-context.md`
2. `.agents/product-marketing-context.md`
3. `.agents/marketing-context.md`
4. `marketing-context.md` (project root)

If found, read it and only ask for information it does not already cover. This skill benefits more from context than most: ICP determines platform choice, and positioning determines ad promise.

If no context exists and the task needs ICP or positioning, say so and offer to run `marketing-context` first. Never invent positioning to fill a gap in a campaign brief — an ad set built on an invented ICP spends real money against the wrong people.

---

## Step 1 — Gather context

Ask only what is not in the marketing context.

**Campaign goals:** primary objective (awareness, traffic, leads, sales, app installs), target CPA or ROAS, budget (weekly or monthly), constraints (brand guidelines, compliance, geography).

**Product and offer:** what is being promoted (product, free trial, lead magnet, demo), the landing page URL, and what makes the offer compelling.

**Audience:** the ideal customer, the problem the product solves for them, what they are searching for or interested in, and whether existing customer data exists for lookalike seeds.

**Current state:** has the user run ads before, what worked and what did not, is a pixel or conversion tracking in place, current funnel conversion rate.

---

## Platform selection

| Platform | Best for | Use when |
|---|---|---|
| **Google Ads** | High-intent search traffic | People actively search for the solution |
| **Meta** | Demand generation, visual products | Creating demand; strong creative assets available |
| **LinkedIn** | B2B, decision-makers | Job title or company targeting matters; higher price points |
| **Twitter/X** | Tech audiences, thought leadership | Audience is active on X; timely content |
| **TikTok** | Younger demographics, viral creative | Audience skews 18-34; video production capacity |

For B2B lead generation, LinkedIn is the default for job-title targeting; flag that CPL will be higher than Meta but lead quality generally better for high-ACV products.

---

## Campaign structure

### Account organization

```
Account
├── Campaign 1: [Objective] - [Audience/Product]
│   ├── Ad Set 1: [Targeting variation]
│   │   ├── Ad 1: [Creative variation A]
│   │   ├── Ad 2: [Creative variation B]
│   │   └── Ad 3: [Creative variation C]
│   └── Ad Set 2: [Targeting variation]
└── Campaign 2...
```

### Naming convention

```
[Platform]_[Objective]_[Audience]_[Offer]_[Date]

META_Conv_Lookalike-Customers_FreeTrial_2026Q1
GOOG_Search_Brand_Demo_Ongoing
LI_LeadGen_CMOs-SaaS_Whitepaper_Mar26
```

Names are not cosmetic. Without them, weekly reporting requires re-deriving what each campaign was for, and cross-team handovers break.

### Budget allocation

**Testing phase (first 2-4 weeks):** 70% to proven or safe campaigns, 30% to testing new audiences and creative.

**Scaling phase:** consolidate budget into winning combinations. Increase budgets 20-30% at a time and wait 3-5 days between increases so the delivery algorithm can re-stabilize. Large single jumps reset learning and waste spend.

The 70/30 split exists because a new account has no proven campaigns yet — in that case 70% goes to the highest-confidence hypothesis, not to a campaign that does not exist.

---

## Ad copy frameworks

Selection matrix (see `references/copy-frameworks.md` for full templates and platform length constraints):

| Product type | Recommended framework |
|---|---|
| SaaS / B2B | PAS (Problem-Agitate-Solve) |
| Coaching / courses | BAB (Before-After-Bridge) |
| E-commerce / physical | FAB (Features-Advantages-Benefits) |
| Content / info product | AIDA (Attention-Interest-Desire-Action) |
| App / tool launch | 4P (Promise-Picture-Proof-Push) |
| Services / consulting | Star-Story-Solution |

The three formulas used most often:

**Problem-Agitate-Solve (PAS):**
> [Problem] → [Agitate the pain] → [Introduce solution] → [CTA]

**Before-After-Bridge (BAB):**
> [Current painful state] → [Desired future state] → [Your product as bridge]

**Social Proof Lead:**
> [Impressive stat or testimonial] → [What you do] → [CTA]

Full templates, headline formulas, and worked examples: `references/ad-copy-templates.md`.

---

## Audience targeting

| Platform | Key targeting | Best signals |
|---|---|---|
| Google | Keywords, search intent | What they are searching for |
| Meta | Interests, behaviors, lookalikes | Engagement patterns |
| LinkedIn | Job titles, companies, industries | Professional identity |

**Three rules that hold across every platform:**

1. **Lookalikes seed from your best customers by LTV, not from all customers.** A lookalike of every buyer is a lookalike of your worst buyers too.
2. **Retarget by funnel stage** — blog readers, pricing-page visitors, and cart abandoners need three different messages, not one audience.
3. **Always exclude** existing customers (unless upselling), recent converters (7-14 day window), bounced visitors (under ~10 seconds), and irrelevant pages (careers, support).

Platform-specific detail (search match types, RLSA, custom intent, in-market audiences, customer match, Meta CAPI, LinkedIn matched audiences): `references/audience-targeting.md`.

---

## Creative best practices

### Image ads

Clear product screenshots showing the UI, before/after comparisons, stats and numbers as the focal point, real human faces rather than stock, bold readable text overlay.

### Video ads (15-30 seconds)

1. **Hook (0-3s)** — pattern interrupt, question, or bold statement. The first three seconds decide whether the rest is watched.
2. **Problem (3-8s)** — a relatable pain point.
3. **Solution (8-20s)** — show the product and the benefit.
4. **CTA (20-30s)** — one clear next step.

**Production:** captions always — many viewers watch with sound off, and captions are separately required for accessibility. Vertical for Stories and Reels, square for feed. Native-feel creative generally outperforms obviously polished creative.

### Creative testing hierarchy

Test in this order — the top of the list moves results more than the bottom:

1. Concept / angle (biggest impact)
2. Hook / headline
3. Visual style
4. Body copy
5. CTA

This ordering is the reason "we tested five CTAs and nothing moved" happens: the team tested the least consequential variable five times.

---

## Campaign optimization

### Metrics by objective

| Objective | Primary metrics |
|---|---|
| Awareness | CPM, reach, video view rate |
| Consideration | CTR, CPC, time on site |
| Conversion | CPA, ROAS, conversion rate |

### Diagnostic levers

**If CPA is too high:**
1. Check whether the problem is beyond the click — audience quality, post-click experience, or offer fit (for the page itself, `cro` Mode 1).
2. Tighten audience targeting.
3. Test new creative angles.
4. Improve ad relevance or quality score.
5. Adjust bid strategy.

**If CTR is low:** creative is not resonating (test new hooks or angles), audience mismatch (refine targeting), or ad fatigue (refresh creative).

**If CPM is high:** audience too narrow (expand targeting), high competition (try different placements), or low relevance score (improve creative-audience fit).

**High CTR but low conversions** — the ad is earning clicks, so the ad is not the first place to look. But the cause is not automatically the page. Once conversion tracking is verified (see the pre-launch hard rule), this symptom has three common sources, and they are not mutually exclusive:

1. **Post-click experience** — the landing page does not deliver on the ad's promise, loads slowly, or routes mobile traffic to a broken path. Signal: the page's own metrics are weak (high bounce, short time on page, low page CVR) across *all* traffic sources, not just ads.
2. **Audience quality** — cheap, broad, or curiosity-driven traffic clicks but was never a buyer. Clickbait creative and broad-match keywords both produce this. Signal: the symptom appears on the ad channel but the same page converts fine from email, brand search, or direct.
3. **Offer fit** — the price, commitment, or packaging is wrong for who arrives. Signal: bounce is low and time on page is healthy, but the pricing or checkout step is where they leave.

Check all three before assuming the page. If only one traffic source shows the symptom, suspect audience quality before the page; if every source shows it, the page or the offer is the stronger suspect. If the account runs paid traffic only and there is no non-ad baseline to compare against, substitute a within-channel breakdown instead — performance by audience, keyword intent tier, or placement — and treat an audience-level split as the audience-quality signal.

### Bid strategy progression

1. Start with manual bids or cost caps.
2. Gather conversion data (roughly 50 conversions per ad set — the commonly cited threshold for an algorithm to exit the learning phase).
3. Switch to automated bidding with targets based on that historical data.
4. Monitor and adjust targets based on results.

### Attribution discipline

Platform-reported attribution is systematically inflated in the platform's favor. Use UTM parameters consistently, compare platform numbers against GA4 or equivalent, and evaluate blended CAC rather than platform CPA alone. A campaign that "works" on the platform dashboard and fails in blended CAC is failing.

---

## Retargeting

### Funnel-based approach

| Funnel stage | Audience | Message | Goal |
|---|---|---|---|
| Top | Blog readers, video viewers | Educational, social proof | Move to consideration |
| Middle | Pricing or feature page visitors | Case studies, demos | Move to decision |
| Bottom | Cart abandoners, trial users | Urgency, objection handling | Convert |

### Retargeting windows and frequency

| Stage | Window | Frequency cap |
|---|---|---|
| Hot (cart or trial) | 1-7 days | Higher is acceptable |
| Warm (key pages) | 7-30 days | 3-5x per week |
| Cold (any visit) | 30-90 days | 1-2x per week |

Rising frequency with flat or falling performance is the signature of ad fatigue. Refresh creative rather than increasing frequency.

---

## Pre-launch checklist

Universal gates before any campaign goes live:

- [ ] Conversion tracking tested with a real conversion
- [ ] Landing page loads fast (under ~3 seconds)
- [ ] Landing page is mobile-friendly
- [ ] UTM parameters working
- [ ] Budget set correctly
- [ ] Targeting matches the intended audience
- [ ] Exclusions set up (customers, recent converters)

Platform-specific setup (Google tag and enhanced conversions, GA4 linking, negative keyword lists, Meta pixel and CAPI, domain verification, LinkedIn Insight tag and matched audiences, TikTok pixel): `references/platform-setup-checklists.md`.

**Hard rule:** do not recommend creative, targeting, or scaling work on an account without verified conversion tracking. Optimization without attribution is guesswork, and the guesswork is billed.

---

## Common mistakes

**Strategy:** launching without conversion tracking; too many campaigns fragmenting budget; not giving algorithms enough learning time; optimizing for the wrong metric.

**Targeting:** audiences too narrow or too broad; not excluding existing customers; overlapping audiences competing in the same auction.

**Creative:** only one ad per ad set; not refreshing creative; mismatch between the ad's promise and the landing page's promise.

**Budget:** spreading too thin across campaigns; large budget changes that disrupt learning; stopping campaigns during the learning phase.

---

## Automation

Both scripts are tested and run standalone.

**ROAS and metrics calculator:**

```bash
python3 scripts/roas_calculator.py --spend 5000 --revenue 18000 --conversions 120 --leads 400 --margin 40
python3 scripts/roas_calculator.py --file campaign.json    # from a JSON payload
python3 scripts/roas_calculator.py --json                  # demo + JSON output
python3 scripts/roas_calculator.py                         # demo mode
```

**Ad account health scorer** — weighted 0-100 score with platform-specific category weights and severity multipliers (critical 5x, high 3x, medium 1.5x, low 0.5x), plus budget-weighted cross-platform aggregation:

```bash
python3 scripts/ad_health_scorer.py --checks checks.json
python3 scripts/ad_health_scorer.py --checks checks.json --platform google --budget 5000
python3 scripts/ad_health_scorer.py --multi platforms.json   # multi-platform aggregation
python3 scripts/ad_health_scorer.py --demo
```

Scoring algorithm, category weights per platform, grade bands, and the quick-wins formula are documented in `references/scoring-system.md`.

**Hard rules the scorer flags but does not enforce** — treat any of these as a critical failure when reviewing an account:

- Broad match combined with manual CPC (wastes budget without smart-bidding control)
- CPA target below $5 with under $50/day budget (cannot exit the learning phase)
- Primary conversion action set to a page view (inflates numbers and misleads bidding)

---

## Reporting

### Weekly review

Spend vs. budget pacing, CPA and ROAS vs. target, top and bottom performing ads, audience performance breakdown, frequency check for fatigue risk, and landing page conversion rate.

The landing page conversion rate belongs in the ad report, not in a separate web report, because it is the number that starts the diagnosis of an underperforming campaign. Read it against non-ad traffic: if the page converts from email and brand search but not from paid, the suspect is audience quality; if it converts nowhere, the page or the offer comes first.

---

## Step-by-step procedure

1. **Load context** (Step 0) and gather what is missing (Step 1).
2. **Confirm conversion tracking exists.** If it does not, this is the first deliverable and everything else waits.
3. **Select platform(s)** using the selection table, justified by audience and offer.
4. **Design account structure** with the naming convention and a 70/30 testing allocation.
5. **Write ad copy as complete, ready-to-launch sets** — 3 headline variants, body copy, and CTA per format and platform.
6. **Build the audience brief** — primary audiences, lookalike seeds, retargeting segments, and exclusion lists, per platform.
7. **Run the pre-launch checklist.** Platform-specific items before launch, not after.
8. **Define the measurement plan** — primary metric by objective, attribution cross-check, and the decision trigger for each optimization lever.
9. **Optionally score account health** with `ad_health_scorer.py` to produce a prioritized fix list.

---

## Output artifacts

| Artifact | Description |
|---|---|
| Campaign Architecture | Full account structure: campaign names, ad set targeting, naming conventions, budget allocation |
| Ad Copy Set | 3 headline variants, body copy, and CTA per ad format and platform, ready to launch |
| Audience Targeting Brief | Primary audiences, lookalike seeds, retargeting segments, exclusion lists, per platform |
| Pre-Launch Checklist | Platform-specific tracking verification, landing page audit, UTM setup |
| Optimization Report Template | Metrics structure with CPA/ROAS targets, fatigue signals, decision triggers |
| Ad Health Score Report | Weighted 0-100 score with category breakdown and prioritized quick wins |

---

## Proactive triggers

- **"Why is ROAS dropping?"** → check creative fatigue and ad frequency before adjusting targeting or bids.
- **"We want to launch our first campaign"** → run the pre-launch checklist (tracking, landing page speed, UTMs) before touching creative.
- **"High CTR but low conversions"** → the ad is working enough to earn clicks; before blaming the page, verify conversion tracking, then separate audience quality and offer fit from post-click experience (see Diagnostic levers).
- **"We're scaling budget aggressively"** → warn about learning-phase disruption; recommend 20-30% incremental increases with 3-5 day stabilization windows.
- **"B2B lead gen via ads"** → recommend LinkedIn for job-title targeting and flag the higher CPL / better lead quality trade-off for high-ACV products.
- **A specific ad or campaign is named as failing** → score the account with `ad_health_scorer.py` before advising on that one campaign; the cause is often structural.

---

## Task-specific questions

1. What platform(s) are you currently running, or want to start with?
2. What is your monthly ad budget?
3. What does a successful conversion look like, and what is it worth?
4. Do you have existing creative assets, or do you need to create them?
5. What landing page will the ads point to?
6. Is pixel and conversion tracking set up and verified?

---

## Confidence and unverified claims

Methodology in this skill is internally coherent and operationally executable. The following claims are carried from the source skill and are **not verified here**:

| Claim | Status |
|---|---|
| "50+ conversions" to exit the learning phase | Widely cited platform guidance and a reasonable planning assumption; exact thresholds change by platform and are not published as stable constants. Use as an order-of-magnitude guide. |
| "20-30% budget increases, 3-5 days between increases" | Practitioner convention, not a platform-published rule. Sensible and low-risk; not a guaranteed-optimal schedule. |
| Platform-specific category weights and severity multipliers in the health scorer | A defensible designed rubric, not an empirically calibrated standard. Use it to rank fixes against each other, not to compare accounts externally. |
| Grade bands (A=90-100 ... F=<40) | Deliberately wider than typical scoring bands, per the source, on the reasoning that ad accounts naturally carry more actionable-but-non-critical issues. Directional only. |
| Creative best-practice specifics (native feel outperforms polished, first 3 seconds decide retention) | Consistent with industry practice; not independently measured here. |
| "Platform attribution is inflated" | Directionally well-supported and a sound operating assumption; the exact magnitude varies by platform and measurement method. |
| The three-source diagnostic for high-CTR/low-conversion (post-click, audience quality, offer fit) and its traffic-source discriminator | Practitioner-standard triage, not a measured model. The discriminator assumes a defect in the page or offer shows up across every traffic source and a defect in the audience shows up only where that audience is bought — a strong heuristic that breaks when a page is only ever reached from one source. Use it to order the investigation, not to end it. |

**Removed from this version:** the source skill linked a tools registry (`../../tools/REGISTRY.md`) and per-platform integration guides (`../../tools/integrations/*.md`). Those paths do not resolve in this installation, so the links are removed. Where the user needs to actually connect an ad platform account, ask which platform and work from its current official API or integration documentation rather than assuming a local file exists.

**Also corrected:** the source carried a "keep text overlay under 20%" image-ad rule. That was a Facebook policy that was relaxed years ago and is no longer a platform requirement. It is dropped. Keep text legible and uncluttered because it performs better, not because a rule says so.

**Sibling skill renames:** the source linked `ad-creative` and `analytics-tracking`. Neither name exists in this installation; their merged counterparts are `ad-copy-creation` and `analytics-tracking-setup`, and the links now use those names. The source also linked `copywriting` for landing-page copy; that skill is not present here, so page-copy work routes to `cro` Mode 1, with the ad-copy-vs-page-copy boundary preserved in the Related skills entry.

---

## Related skills

- **marketing-context** — foundation for ICP, positioning, and messaging. Load before writing ad copy or selecting targeting.
- **cro** — Mode 1 (marketing page CRO audit) for the landing page the ads point to; the single most common cause of a "good ad, bad results" report. **Boundary: this covers the page's copy and layout, not the ad copy itself** — ad copy stays in this skill (or `ad-copy-creation` when you need bulk production and platform-review-safe variations). The original skill routed page copy to a separate `copywriting` skill; that skill is not present in this installation, so `cro` Mode 1 is the destination.
- **ad-copy-creation** — for creative production beyond the deployment guidance here: generating, iterating, and validating ad copy and creative matrices at scale across platforms.
- **analytics-tracking-setup** — for conversion tracking pixels, UTM parameters, GTM, and attribution implementation. The pre-launch hard rule depends on this skill's output.
- **campaign-analytics** — for analyzing performance data and building reporting dashboards.
