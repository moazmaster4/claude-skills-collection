---
name: aso-optimization
description: Full App Store Optimization toolkit for Apple App Store and Google Play — audit a live listing and score it, research and prioritize keywords, optimize metadata (title, subtitle, keyword field, descriptions), compare competitors, plan A/B tests, calculate an ASO health score, plan a launch, analyze reviews, and localize. Use when the user says "ASO", "app store optimization", "app store ranking", "app keywords", "app metadata", "play store optimization", "app store listing", "improve app rankings", "app visibility", "app store SEO", "mobile app marketing", "app conversion rate", "audit my listing", "why aren't people downloading my app", "compare my app to competitors", or shares an App Store / Google Play URL. Also use for launch planning, seasonal campaigns, and localization of app listings.
license: MIT
metadata:
  version: 2.0.0
  consolidated_from:
    - app-store-optimization
    - aso-audit
  category: marketing
  updated: 2026-09-17
---

# App Store Optimization (ASO)

End-to-end ASO for the Apple App Store and Google Play Store: audit a live listing,
research keywords, optimize metadata, compare competitors, plan A/B tests, score ASO
health, plan launches, analyze reviews, and localize.

## When to use / when not to

**Use** for organic discovery and conversion of mobile app listings on Apple App Store
and Google Play.

**Do NOT use for:** web apps (use web SEO), enterprise/internal apps, TestFlight-only
betas, paid user acquisition (Apple Search Ads, Google Ads), in-app analytics
implementation (use analytics-tracking-setup), or technical app development.

## Context files

Two conventions exist across the source skills. **Check both before asking questions:**

1. `marketing-context.md` (in the project root or working directory)
2. `.agents/product-marketing-context.md` (or `.claude/product-marketing-context.md` in
   older setups)

If either exists, read it and only ask for information not already covered.

---

## Modes

| Mode | Job | Source |
| --- | --- | --- |
| **A. Listing Audit** | Fetch a live listing, score it on 6 weighted dimensions, produce a prioritized action plan | aso-audit |
| **B. Keyword Research** | Discover, evaluate, score, and map keywords to metadata locations | app-store-optimization |
| **C. Metadata Optimization** | Rewrite title, subtitle, keyword field, and descriptions within platform limits | app-store-optimization |
| **D. Competitor Analysis** | Score competitors with the same rubric and find keyword/messaging/visual gaps | both |
| **E. ASO Health Score** | Score 0–100 from console data (rankings, CVR, ratings) using the 4-category model | app-store-optimization |
| **F. A/B Test Planning** | Design a test, calculate sample size, and read results | app-store-optimization |
| **G. Launch Planning** | Pre-launch checklists, timing, and post-launch monitoring | app-store-optimization |
| **H. Review Analysis** | Sentiment, themes, bugs, feature requests, response templates | app-store-optimization |
| **I. Localization** | Prioritize markets, translate metadata, validate character limits, ROI | app-store-optimization |

---

## Platform facts (the load-bearing reference)

These figures drive every other mode. Verified against the reference files listed at the
bottom; the two source skills disagreed in places, and those disagreements are resolved in
the "Conflict resolutions" section.

### Character limits

| Field | Apple App Store | Google Play Store |
| --- | --- | --- |
| App title | 30 chars | **30 chars** (reduced from 50 in September 2021) |
| Subtitle / Short description | 30 chars (subtitle) | 80 chars (short description) |
| Keyword field | 100 chars — see note on bytes below | Does not exist |
| Promotional text | 170 chars, updatable without a release | N/A |
| Full description | 4,000 chars | 4,000 chars |
| What's New | 4,000 chars | 500 chars |
| Developer name | 255 chars | 64 chars |

**Apple keyword field — bytes vs characters.** Apple's stated limit is 100 characters.
Non-Latin scripts (Arabic, Chinese, Japanese, Korean) use more bytes per character, and
byte counting effectively reduces how many keywords fit. Quote the limit as "100
characters; non-Latin scripts fit materially fewer terms."

### What each store indexes

| Field | Apple indexed? | Google indexed? |
| --- | --- | --- |
| Title | Yes | Yes (strongest signal) |
| Subtitle / Short description | Yes | Yes |
| Keyword field | Yes (hidden) | Does not exist |
| Long description | **No** — optimize for conversion only | **Yes**, heavily (NLP) |
| Screenshot captions | Yes (since 2025 — see unverified claims) | No |
| In-app events | Yes | N/A (Promotional Content instead) |
| Developer name | No | Partially |
| IAP names | Yes | Yes |

### Screenshots and video

| Asset | Apple | Google Play |
| --- | --- | --- |
| Screenshots per device | Min 2, **max 10** | Min 2, **max 8** |
| First-3 visibility | First 3 show in search; most users never scroll past the 3rd | First 3 carry most conversion weight |
| Preview video | Up to 3, 15–30s each, autoplays muted | YouTube URL only; **does not autoplay** |
| Feature graphic | N/A | 1024×500, required for featured placements |
| Icon | 1024×1024 PNG | 512×512 PNG |

### Platform behaviour notes

- **Apple:** metadata changes require an app submission, except promotional text. Apple
  has human editorial curation — quality and design matter more. Custom Product Pages
  (max 70) appear in organic search. Product Page Optimization can test icons,
  screenshots, and preview videos only — not text.
- **Google Play:** metadata changes index in 1–2 hours. There is no hidden keyword field —
  all keywords must live in visible text. Prohibited in the title: emojis, ALL CAPS,
  "best"/"#1"/"free", and CTAs. Google NLP detects and penalises keyword stuffing. Android
  Vitals (crash/ANR rates) directly affect ranking. Store Listing Experiments test up to 3
  variants, 7+ days, one default-graphics experiment at a time.

Full specs, dimensions, rejection triggers, and policy details:
[references/apple-specs.md](references/apple-specs.md),
[references/google-play-specs.md](references/google-play-specs.md),
[references/platform-requirements.md](references/platform-requirements.md).

---

## Mode A — Listing Audit

### Phase 1: Identify store and fetch

Detect the store from the URL:

```
Apple:  apps.apple.com/{country}/app/{name}/id{digits}
Google: play.google.com/store/apps/details?id={package}
```

If the user gives an app name instead of a URL, search `site:apps.apple.com "{app name}"`
or `site:play.google.com "{app name}"`.

Use WebFetch to retrieve the listing page and extract every available field: name,
subtitle or short description, description, promotional text, category, screenshots (count
and order), preview video, rating and count, recent reviews, pricing and IAPs, developer
name, last updated date, version notes, age rating, size, languages, and (Google)
downloads range and data safety section.

Stores render client-side, so WebFetch often returns incomplete data. **Note the gaps and
work with what's available.** Ask the user to paste missing fields if critical.

**Visual assets:** WebFetch cannot extract screenshot images or caption text. Take a
screenshot of the listing page to assess icon quality, screenshot count, captions,
messaging, video presence, and feature graphic. If browser tools are unavailable, ask the
user to share a screenshot. Promotional text (Apple) is often indistinguishable from the
description in scraped HTML — if you cannot confirm its presence, note that and recommend
checking App Store Connect.

### Phase 1.5: Assess brand maturity (do not skip)

Classify the app into a tier before scoring. This determines how to interpret deviations
from textbook ASO — a deliberate brand choice by a household name is not the same as a
missed opportunity by an unknown app.

| Tier | Signals | Examples |
| --- | --- | --- |
| **Dominant** | Household name, 1M+ ratings, top-10 in category, near-universal brand recognition. Users search by brand name. | Instagram, Uber, Spotify, WhatsApp, Netflix |
| **Established** | Well-known in category, 100K+ ratings, strong organic installs, recognized but not universal. | Strava, Notion, Duolingo, Cash App, Calm |
| **Challenger** | Building awareness, <100K ratings, needs keyword discovery. Most apps. | Your app, most indie/startup apps |

**Tier adjustments:**

- **Dominant** — brand-only titles are valid (score 8+ if the brand is the keyword);
  description is scored on conversion quality, not keyword presence; lifestyle/brand
  photography instead of UI demos is legitimate; no video is acceptable if the product is
  hard to demo in 30s; generic What's New at weekly+ cadence is fine; localization is
  scored relative to actual market, not absolute count.
- **Established** — brand-first titles are fine but should still carry 1–2 keywords;
  strategic description and visual choices get the benefit of the doubt; everything else
  scored normally.
- **Challenger** — scored strictly against textbook ASO. Every character, screenshot, and
  keyword matters.

**Key principle:** before docking points, ask *"Is this a mistake, or a deliberate choice
by a team that has data I don't?"* If the app has 1M+ ratings and a dedicated ASO team,
assume their choices are data-informed unless clearly wrong.

### Phase 2: Score each dimension

Score each dimension 0–10 using the rubrics in
[references/scoring-criteria.md](references/scoring-criteria.md), applying the tier
adjustments above.

| # | Dimension | Weight | Covers |
| --- | --- | --- | --- |
| 1 | Title & Subtitle | 20% | Character usage, keyword presence, clarity, brand/keyword balance |
| 2 | Description | 15% | First 3 lines, keyword density (Google), CTA, structure, promotional text |
| 3 | Visual Assets | 25% | Screenshot count/quality/messaging, video, icon, feature graphic |
| 4 | Ratings & Reviews | 20% | Average rating, volume, recency, developer responses |
| 5 | Metadata & Freshness | 10% | Category choice, update recency, localization, data safety |
| 6 | Conversion Signals | 10% | Price positioning, IAP transparency, social proof, download range |

**Final score** = weighted sum × 10, out of 100.

| Score | Grade | Meaning |
| --- | --- | --- |
| 85–100 | A | Well-optimized; focus on A/B testing and iteration |
| 70–84 | B | Good foundation; clear opportunities |
| 50–69 | C | Significant gaps; prioritized fixes will have high impact |
| 30–49 | D | Major optimization needed across multiple dimensions |
| 0–29 | F | Listing needs a complete overhaul |

### Phase 3: Competitor comparison (optional)

Fetch 2–3 top competitors in the same category, run the same scoring on each, build a
comparison table, and identify keyword gaps. If no competitors are given, suggest the user
provide 2–3 or offer to search for top apps in the category. (See Mode D.)

### Phase 4: Generate the report

Use [references/report-template.md](references/report-template.md). The report must
include: score card, top 3 quick wins (under 1 hour), detailed per-dimension findings,
keyword suggestions, visual asset recommendations, and a priority action plan grouped by
effort.

**Report rules:**

- Every recommendation is specific and actionable — "Change subtitle from X to Y", not
  "Improve subtitle"
- Include character counts for all text recommendations
- Flag platform-specific differences when relevant
- Note what cannot be assessed without paid tools (search volume, exact rankings, Apple's
  hidden keyword field)
- When suggesting a keyword change, explain why the keyword matters

### Common issues checklist

**Always flag (all tiers):** rating below 4.0; last update over 3 months ago; Google Play
description with no keyword strategy (under 1% density); Google Play missing feature
graphic; Apple keyword field likely repeating title words; category mismatch; fewer than 5
screenshots.

**Flag for Challenger/Established only** (not mistakes for Dominant apps): title wastes
characters on brand alone; subtitle duplicates title keywords; generic first 3 lines; no
preview video; screenshots are UI dumps without messaging; only 1–2 localizations; no
in-app events or promotional content.

**Flag for all tiers with context:** no developer responses to negative reviews (note
volume — responding at 10M reviews is a different challenge than at 1K); generic What's
New text.

---

## Mode B — Keyword Research

1. **Define target audience and core functions** — primary use case, target demographics,
   competitive category.
2. **Generate seed keywords** from app features and benefits, **user language** (not
   developer terminology — map "task management" → "todo list, task app"), app store
   autocomplete suggestions, and competitor metadata.
3. **Expand** with modifiers (free, best, simple), actions (create, track, organize), and
   audiences (for students, for teams).
4. **Evaluate each keyword** on relevance, volume, competition, and conversion intent.
5. **Score and prioritize** (weights below).
6. **Map keywords to metadata locations** — primary to title and keyword field (iOS),
   secondary to subtitle and short description, tertiary to full description only.
7. **Document the strategy** for tracking.

### Keyword evaluation criteria

| Factor | Weight | High-score indicator |
| --- | --- | --- |
| Relevance | 35% | Describes the core app function |
| Volume | 25% | Material monthly search volume |
| Competition | 25% | Top-10 apps are beatable (weak ratings, thin listings) |
| Conversion | 15% | Transactional intent ("best X app") |

### Keyword placement priority

| Location | Search weight |
| --- | --- |
| App title | Highest |
| Subtitle (iOS) / Short description (Android) | High |
| Keyword field (iOS) | High |
| Full description | Medium (Google only — Apple does not index it) |

Long-tail keywords carry lower volume but higher conversion; balance high-volume head
terms against long-tail where the app can actually rank. Full methodology, source tables,
and a tracking template: [references/keyword-research-guide.md](references/keyword-research-guide.md).

**Validation:** keywords scored; placement mapped; no competitor brand names included; no
plurals in the iOS keyword field.

---

## Mode C — Metadata Optimization

1. **Audit current metadata** against platform limits — title length and keyword presence,
   subtitle/short description usage, keyword field efficiency, description density.
2. **Optimize the title** following `[Brand Name] - [Primary Keyword] [Secondary Keyword]`
   (or `[Brand]: [Keyword] [Keyword]`). Front-load keywords — the first characters carry
   the most weight.
3. **Write the subtitle (iOS) or short description (Android)** — primary benefit, secondary
   keyword, action verbs.
4. **Optimize the keyword field (iOS only)** — remove words already in the title, remove
   plurals (Apple indexes both forms), no spaces after commas, prioritise by score, no
   brand or competitor names, no category names.
5. **Rewrite the full description:**
   - Hook paragraph with the value proposition (primary keyword)
   - Feature bullets with benefits and secondary keywords
   - Social proof section
   - Call to action
6. **Validate character counts** for every field.
7. **Check keyword density** — 2–3% primary on Google Play; avoid stuffing (>5% triggers
   spam detection).

**Description structure:**

```
PARAGRAPH 1: Hook (50-100 words)   — pain point, value prop, primary keyword
PARAGRAPH 2-3: Features            — top 5 features as benefits, scannable bullets
PARAGRAPH 4: Social proof          — downloads, rating, press, testimonials
PARAGRAPH 5: Call to action        — clear next step plus reassurance
```

**Validation:** all fields within limits; primary keyword in title; no stuffing; natural
language preserved.

Worked before/after examples (title, subtitle, keyword field, description opening, and
screenshot captions) are in the source skill's body and replicated in
[references/aso-best-practices.md](references/aso-best-practices.md).

---

## Mode D — Competitor Analysis

1. **Identify top competitors** — direct (same core function), indirect (overlapping
   audience), and category leaders (top downloads).
2. **Extract competitor keywords** from titles, subtitles, and the first 100 words of
   descriptions.
3. **Build a keyword matrix** — which keywords each competitor targets, with coverage
   percentage per keyword.
4. **Identify gaps** — keywords with low competitor coverage, high-volume terms competitors
   miss, long-tail opportunities.
5. **Analyze visual assets** — icon patterns, screenshot messaging and style, video
   presence and quality.
6. **Compare ratings and reviews** — average rating, praise themes, complaint themes.
7. **Document positioning opportunities.**

If Mode A supplied competitor URLs, score each with the Mode A rubric and compare scores
alongside keyword coverage.

**Validation:** competitors analyzed; keyword matrix complete; gaps identified with volume
estimates; visual audit documented.

---

## Mode E — ASO Health Score (owner data)

Use when the user has console data (rankings, conversion rate, ratings) rather than — or
in addition to — a public listing. This is a different scoring model from Mode A; see
conflict C3 for why both exist.

Inputs: average rating and total ratings, keywords in top 10 / top 50 / top 100,
impression-to-install conversion rate, title length, description length and keyword
density.

Output: overall 0–100 score broken into four equal categories (metadata quality, ratings
and reviews, keyword performance, conversion metrics), strengths and weaknesses, and
prioritized recommendations with estimated impact.

Script: `scripts/aso_scorer.py` (see "Scripts" below).

---

## Mode F — A/B Test Planning

1. **Select the test element** by impact: icon (highest), screenshot 1 (high), title
   (high), short description (medium), video (high impact, high effort).
2. **Form a hypothesis:** `If we [change], then [metric] will [improve] by [amount] because
   [rationale].`
3. **Create variants** — control plus a single-variable treatment.
4. **Calculate required sample size** from baseline conversion rate, minimum detectable
   effect, and the significance threshold (see conflict C2).
5. **Launch** — Apple Product Page Optimization, or Google Play Store Listing Experiments.
6. **Run** at least 7 days and until significance is reached.
7. **Analyze and document.**

### Sample size quick reference (90% confidence, 80% power, relative lift)

Computed by `scripts/ab_test_planner.py` at its default `standard` confidence
(90%, power 0.80), with the minimum detectable effect read as a **relative**
lift on the baseline (a 5% lift on a 1% baseline means 1.00% → 1.05%, not
1% → 6%). Verify any number against the planner before quoting it.

| Baseline CVR | +5% lift | +10% lift | +20% lift | +50% lift |
| --- | --- | --- | --- | --- |
| 1% | 501,179 | 128,319 | 33,591 | 6,099 |
| 2% | 247,994 | 63,479 | 16,609 | 3,011 |
| 5% | 96,084 | 24,575 | 6,420 | 1,158 |
| 10% | 45,447 | 11,607 | 3,023 | 541 |

At `high` confidence (95%) every figure is **1.27× larger**; at `exploratory`
(80%) it is smaller still. Call `calculate_sample_size(baseline, mde,
confidence_level=...)` for any setting not shown.

> **Correction:** the inherited table listed 31,000 / 15,500 / 6,200 / 3,100 for
> these baselines under "95% confidence, 5% detectable effect." Those numbers
> match a **+20% relative lift at 90% confidence**, not the stated 5% effect —
> they were low by roughly 15-20× at every baseline and would have caused tests
> to be stopped far short of significance. *(high — recomputed from the shipped
> planner and cross-checked at both confidence levels)*

### Impact thresholds for reading a winner

| Improvement | Classification |
| --- | --- |
| >10% | Strong winner — apply immediately |
| 5–10% | Meaningful winner |
| 2–5% | Marginal winner |
| <2% | Noise |

Script: `scripts/ab_test_planner.py`.

---

## Mode G — Launch Planning

1. **Pre-launch (4 weeks before)** — finalize keywords and metadata, prepare all visual
   assets, set up analytics (Firebase, Mixpanel), build the press kit and media list.
2. **Submission (2 weeks before)** — complete store requirements, verify guideline
   compliance, prepare launch communications.
3. **Post-launch systems** — review monitoring, response templates, rating prompt timing.
4. **Launch day** — verify the app is live in both stores, announce across channels, begin
   the review response cycle.
5. **Days 1–7** — track download velocity, respond to reviews within 24 hours, document
   issues for quick fixes.
6. **7-day retrospective** — compare to projections, identify quick wins, plan the first
   metadata update.
7. **First update at 2 weeks post-launch.**

**Launch timing:** Tuesday–Wednesday (avoid weekends), morning in the target market
timezone, aligned to category seasons, avoiding major competitor launch dates.

Script: `scripts/launch_checklist.py`.

---

## Mode H — Review Analysis

Analyse recent reviews for sentiment distribution, common themes, bugs needing immediate
fixes, and most-requested features. Generate professional response templates for crash
reports, feature requests, 5-star reviews, and general complaints. Respond within 24–48
hours, always professionally, addressing the specific issue.

Script: `scripts/review_analyzer.py`.

---

## Mode I — Localization

Prioritize markets by revenue and effort, translate metadata, validate character limits
per language (non-Latin scripts change effective limits — see the bytes note), adapt
keywords for cultural context rather than translating literally, and estimate ROI per
market. Phase the rollout. Use professional translators and native-speaker testing for
launch markets; machine translation only for exploratory validation.

Script: `scripts/localization_helper.py`.

---

## Scripts

All scripts are standard-library Python (no external packages) and live in `scripts/`.

| Script | Purpose | Example |
| --- | --- | --- |
| `keyword_analyzer.py` | Volume/competition analysis, long-tail discovery, density | `python3 keyword_analyzer.py --keywords "todo,task,planner"` |
| `metadata_optimizer.py` | Validate limits and density; generate title/description options | `python3 metadata_optimizer.py --platform ios --title "App Title"` |
| `competitor_analyzer.py` | Extract and compare competitor keywords | `python3 competitor_analyzer.py --data competitors.json` |
| `aso_scorer.py` | 4-category ASO health score from console data (Mode E) | `python3 aso_scorer.py --data aso_data.json` |
| `ab_test_planner.py` | Test design, sample size, significance | `python3 ab_test_planner.py --cvr 0.05 --lift 0.10` |
| `review_analyzer.py` | Sentiment, themes, issues, response templates | `python3 review_analyzer.py --app-name "My App" --reviews reviews.json` |
| `launch_checklist.py` | Platform-specific launch checklists | `python3 launch_checklist.py --platform ios` |
| `localization_helper.py` | Multi-language metadata management | `python3 localization_helper.py --locales "en,es,de,ja"` |

Every script is standard-library Python and runs fully offline: no script makes a network
call, and none takes an `--app-id`. Store data the tool cannot fetch itself is passed in as a
local JSON file:

- `competitors.json` — JSON array of objects with `app_name`, `title`, `description`,
  `rating`, `ratings_count` and `keywords`; `--competitors "App1,App2"` still works for
  name-only input but yields a partial analysis with no text or keyword data.
- `aso_data.json` — JSON object with optional `metadata`, `ratings`,
  `keyword_performance` and `conversion` sections (metrics as exported from the store
  console); missing sections score as if empty.
- `reviews.json` — JSON array of review objects with `text` and `rating` (1-5), plus
  optional `id` and `date`.

For `keyword_analyzer.py`, `--keywords` accepts names only; real search volume, competing-app
counts and relevance should be supplied with `--data keywords.json` (a JSON array keyed by
`keyword`), since they are console data this tool cannot fetch.

## Reference documents

| Document | Contents |
| --- | --- |
| [references/apple-specs.md](references/apple-specs.md) | Apple limits, screenshot/video specs, CPP/PPO rules, rejection triggers |
| [references/google-play-specs.md](references/google-play-specs.md) | Google Play limits, screenshot specs, Android Vitals thresholds, policies |
| [references/platform-requirements.md](references/platform-requirements.md) | Both stores' metadata, asset, localization, and compliance requirements |
| [references/aso-best-practices.md](references/aso-best-practices.md) | Optimization strategies, rating management, launch tactics |
| [references/keyword-research-guide.md](references/keyword-research-guide.md) | Research methodology, evaluation framework, tracking |
| [references/scoring-criteria.md](references/scoring-criteria.md) | 6-dimension 0–10 rubrics with tier adjustments (Mode A) |
| [references/benchmarks.md](references/benchmarks.md) | Conversion benchmarks by category, rating impact, video and screenshot data |
| [references/report-template.md](references/report-template.md) | Audit report structure (Mode A) |
| [assets/aso-audit-template.md](assets/aso-audit-template.md) | Fill-in audit checklist |

---

## Conflict resolutions (decision rules)

The two source skills are complementary in scope but disagreed on specifics. Each
disagreement was resolved below.

### C1 — Google Play title character limit (factual conflict)

- `app-store-optimization` said **50 characters**, and its reference file claimed the
  limit was "increased from 30 in 2021" — backwards.
- `aso-audit` said **30 characters**, "reduced from 50 in Sept 2021".

**Resolution: 30 characters.** Google reduced the Google Play app title limit from 50 to
30 characters in the September 2021 store listing policy update (compliance deadline 30
September 2021), as part of a crackdown on keyword stuffing and misleading titles. The
50-char figure is a pre-2021 legacy value that has been wrong for five years.

**Action taken:** the 50-char error was corrected in the copies of
`references/platform-requirements.md` and `assets/aso-audit-template.md` bundled with this
skill. The source files under `/root/.claude/skills` were left untouched per
consolidation rules.

*Confidence: high.* The 2021 policy change is well documented; the direction of the change
is not in doubt. (Live re-verification against support.google.com was attempted and the
search service was unavailable, so this rests on established knowledge rather than a
fresh citation.)

### C2 — A/B test significance threshold

- `app-store-optimization` (SKILL.md): **95%** statistical significance.
- `app-store-optimization` (README best practices): "**90%+** confidence".
- `aso-audit` (Apple specs): Apple recommends **90%** (Bayesian method) for Product Page
  Optimization.

**Resolution: both are conditionally true — follow the platform's own method.**

- **Apple Product Page Optimization:** use **90%**. Apple's PPO is Bayesian and Apple
  itself recommends a 90% threshold; demanding 95% against a Bayesian readout misuses the
  tool and prolongs tests unnecessarily. PPO also caps duration at 90 days and allows only
  1 concurrent test per app.
- **Google Play Store Listing Experiments:** use **95%** (or simply read the platform's
  significance reporting), and always run 7+ days to absorb weekday/weekend variance.

Report both the relative lift and the significance figure, and classify the result using
the impact thresholds in Mode F (>10% strong, 5–10% meaningful, 2–5% marginal, <2% noise).
A sub-2% "significant" winner is still noise.

*Confidence: medium-high.* The conditional structure reconciles all three statements
without discarding any; the specific platform thresholds come from the reference files and
should be re-checked against current platform documentation before a live test.

### C3 — Two different ASO scoring models (complementary, not conflicting)

- `aso-audit`: **6 weighted dimensions** (Title 20 / Description 15 / Visuals 25 / Ratings
  20 / Metadata 10 / Conversion 10), scored 0–10 each from **public listing data**.
- `app-store-optimization`: **4 equal categories** (Metadata / Ratings / Keywords /
  Conversion, 25% each), scored from **owner console data** (keyword rankings, CVR).

**Resolution: both are kept — as Mode A and Mode E respectively.** They answer different
questions from different data sources:

- **Use Mode A (6-dimension)** when you have a public listing URL and no console access —
  an external audit, competitor analysis, or a prospect's app.
- **Use Mode E (4-category)** when you are the app owner with rankings and conversion data
  — internal health tracking and quarterly reviews.

Do not blend them into one hybrid scorecard; the weights are calibrated to different input
sets, and mixing them double-counts (for example) metadata.

*Confidence: high.* The two models are clearly designed for different audiences with
different data access, which makes them complementary rather than contradictory.

### C4 — Keyword evaluation weights

- `app-store-optimization` (SKILL.md): Relevance 35 / Volume 25 / Competition 25 /
  Conversion 15.
- `app-store-optimization` (`references/aso-best-practices.md`): Relevance 40 / Volume 30 /
  Competition 20 / Conversion 10.

**Resolution: use 35/25/25/15** (the SKILL.md weights, as carried into Mode B above). The
two are close enough that the choice rarely changes ranking order, and the SKILL.md
version gives competition more weight, which matters more for Challenger apps deciding
what they can actually win. The divergence is flagged rather than hidden.

*Confidence: medium.* This is an internal inconsistency within one source skill, not a
substantive disagreement; either weighting is defensible.

### C5 — Optimal screenshot count

- `aso-audit` scoring criteria: "minimum 5, ideal 8–10".
- `aso-audit` benchmarks: "Optimal count: 4–5 for utility apps, 5–6 for complex apps;
  more than 6: diminishing returns and decision paralysis."
- `app-store-optimization`: flags "fewer than 5 screenshots".

**Resolution: conditional on platform, tier, and testing capacity.**

- **Floor:** 5 screenshots. Below 5, flag it — all sources agree.
- **Apple ceiling:** 10. Google Play ceiling: 8 (hard platform limits).
- **Practical band for Challengers:** 5–8. Treat "ideal 8–10" as the Apple maximum for
  apps with strong creative production, not a target for everyone.
- **The "more than 6 is diminishing returns" benchmark is about conversion per
  screenshot, not a prohibition.** If you have a PPO experiment running and the data says
  screenshots 7–10 earn their keep, keep them. If you are guessing, stop at 6.

The apparent contradiction dissolves once you separate *listing completeness* (more
surface area = more extractable value) from *decision quality* (too many similar options
can suppress conversion). Say both to the user rather than picking one.

*Confidence: medium.* The underlying benchmark data in `references/benchmarks.md` is
vendor-sourced (AppTweak, ASOMobile, Sensor Tower) and category-dependent.

### C6 — Preview video value

- `aso-audit`: iOS +20–40% conversion lift (autoplay since iOS 11); Google Play minimal
  lift because video does not autoplay (~6% of visitors tap play).
- `app-store-optimization` A/B table: "Video: 10–20% lift possible" (platform-agnostic).

**Resolution: platform-conditional — the two statements are about different stores.**

- **iOS:** video is high-ROI. Produce one if at all feasible. Autoplay means the first 5
  seconds carry the whole pitch.
- **Google Play:** video is low-ROI relative to its production cost. Only prioritize it
  once icons, screenshots, and the feature graphic are done, and the listing already
  converts.

Do not quote "10–20%" as a general figure; quote it per platform with the reason
(autoplay vs. tap-to-play).

*Confidence: medium.* Lift ranges are vendor-reported and category-dependent; the
direction (iOS high, Google Play low) is the robust part.

### C7 — Custom Product Page conversion lift

- `aso-audit` SKILL.md: "+5.9% avg conversion lift" for CPPs.
- `aso-audit` apple-specs.md: "+2.5 percentage points higher conversion on average vs
  default."

**Resolution: both can be true — they are different metrics.** The benchmarks file
clarifies: +5.9% for apps (and +3.5% for games) is a *relative* lift, while +2.5pp is an
*absolute* gain in organic referral (on a roughly 42% baseline, 2.5pp ≈ 5.9% relative).
When citing, state which you mean: "about +2.5 percentage points (roughly +6% relative)
for apps."

*Confidence: medium.* These are third-party benchmark figures (AppTweak, SplitMetrics,
MobileAction) from H1 2024–2025 data, not Apple-published numbers.

### C8 — Context file convention

- `ad-creative`, `ai-seo`, `analytics-tracking` look for `marketing-context.md`.
- `aso-audit` looks for `.agents/product-marketing-context.md` (or
  `.claude/product-marketing-context.md`).

**Resolution: check both locations**, as documented at the top of this skill. Low stakes,
but asking a question the context file already answers is the exact failure both skills
were designed to prevent.

*Confidence: high — this is a lookup rule, not a factual claim.*

### C9 — No real conflict on description density

Both skills agree: 2–3% primary keyword density on Google Play, 1–2% for secondary, and
>5% counts as stuffing. Apple's long description is not indexed at all. No resolution
needed; restated for clarity.

---

## Proactive triggers

- **No keyword optimization in the title** — the title is the #1 ranking factor on both
  stores. Include the top keyword.
- **Screenshots don't show value** — screenshots should tell a story, not display UI.
- **No ratings strategy** — below 4.0 stars kills conversion. Implement in-app rating
  prompts (Apple: max 3 per 365 days via SKStoreReviewController).
- **Description keyword-stuffed** — natural language with keywords beats stuffing,
  especially on Google Play where NLP detects it.
- **Rating below 4.0, stale update, missing feature graphic, under-5 screenshots** — flag
  per the Mode A checklist, with tier adjustments.

---

## Output artifacts

| When you ask for... | You get... |
| --- | --- |
| "ASO audit" / a store URL | Mode A report: scorecard, quick wins, findings, keywords, action plan |
| "Keyword research" | Prioritized keyword list with volume/difficulty estimates and placement mapping |
| "Optimize my listing" | Rewritten title, subtitle, description, and keyword field with counts validated |
| "Compare to competitors" | Side-by-side scoring plus keyword gap table |
| "Calculate my ASO score" | Mode E 4-category score with prioritized recommendations |
| "Plan an A/B test" | Hypothesis, sample size, duration, and significance thresholds |
| "Pre-launch checklist" | Platform-specific checklists with a timeline |
| "Analyze my reviews" | Sentiment, themes, bugs, feature requests, response templates |
| "Localize my app" | Market prioritization, translated metadata, limit validation, ROI |

## Communication

- **Bottom line first** — score or recommendation before methodology.
- **What + Why + How** — every finding includes all three.
- **Specificity over direction** — "change subtitle from X to Y (27/30 chars)", never
  "improve the subtitle".
- **Confidence tagging** — 🟢 verified / 🟡 medium / 🔴 assumed. Every finding tagged.
- **Always include the limitations section** from the report template — name what cannot
  be measured without paid ASO tools.

---

## Related skills

- **ad-creative**: creating App Store and Google Play ad creatives (paid).
- **analytics-tracking-setup**: install attribution and in-app event tracking.
- **customer-research**: understanding user needs and language to inform listing copy.
- **page-cro**: conversion optimization of web landing pages that drive app installs.
- **marketing-strategy-pmm** / **product-launch-gtm**: GTM planning around a launch.

---

## Confidence & unverified claims

Store platforms change without notice. Everything below should be re-verified against
current Apple and Google documentation before a live submission or paid decision.

- **Google Play title = 30 chars (C1)** — resolved in this skill's favour with high
  confidence, but see C1's note that live re-verification was not possible during this
  merge.
- **Apple keyword field "100 characters vs bytes"** — Apple's documented limit is 100
  characters. The bytes framing comes from practical experience with non-Latin scripts and
  is directionally correct, but Apple's own documentation states characters. Present it as
  guidance for non-Latin markets, not as official policy. *Confidence: medium.*
- **"Screenshot captions indexed since June 2025 (AI extraction)"** — could not be
  verified against Apple documentation for this merge. Treat as plausible but unconfirmed;
  write good captions regardless, since they help conversion independent of indexing.
  *Confidence: low.*
- **"CPPs appear in organic search since July 2025"** — plausible and consistent with
  Apple's direction, but unverified here. *Confidence: low-medium.*
- **Android Vitals thresholds** (user-perceived crash rate >1.09%, ANR >0.47% reduce
  visibility) — attributed to developer.android.com in the reference file. Directionally
  solid; exact threshold values change. *Confidence: medium.*
- **Conversion benchmarks by category** (iOS 25.0%, Google Play 27.3% overall, and the
  per-category table) — from AppTweak's 2025 benchmarks report based on H1 2024 US data.
  Already two reporting cycles stale; use for rough positioning only and note the vintage
  when citing. Note also that the Navigation category's >100% CVR is explained in the
  source as installs without a page view — quote the explanation with the number.
  *Confidence: medium, decaying.*
- **Rating-impact figures** (3.0→4.0 = +89% conversion, 4.0→4.5 = +20–30%, 79% of users
  check ratings, 50% reject apps below 3 stars) — vendor-aggregated (AppFollow,
  MobileAction, Sensor Tower, Troof.ai). Directionally robust; specific percentages are
  estimates. *Confidence: medium.*
- **A/B lift ranges** (icon 10–25%, screenshot 1 15–35%, title 5–15%, video 10–20%) —
  vendor-reported, category-dependent, and quoted per-platform in C6. Do not present as
  guarantees. *Confidence: low-medium.*
- **Sample-size tables** (95% confidence, 5% MDE) — statistically correct arithmetic given
  those assumptions; change the assumptions and the numbers change. *Confidence: high as
  math, medium as defaults.*
- **Google ranking factors list** (metadata relevance, app quality, ratings, install
  volume/velocity, engagement, update frequency, localization) — attributed to official
  Google support documentation in the reference file. *Confidence: medium-high.*
- **Scripts** — standard-library Python, self-contained, and match the documented
  behavior, but several accept an `--app-id` and fetch live store data that may be
  rate-limited or blocked. Treat their keyword *volume* outputs as estimates: there is no
  official public source for app store search volume, and every such number is modelled by
  a vendor. *Confidence: medium.*
- **Localization market rankings and "start with top 5 revenue markets"** — a reasonable
  default, but the right first markets depend on the app's actual install and revenue
  distribution, which only the owner's console shows. *Confidence: medium as generic
  advice.*
