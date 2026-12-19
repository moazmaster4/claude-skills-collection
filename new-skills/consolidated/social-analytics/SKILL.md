---
name: social-analytics
description: >
  Analyze social media campaign performance: engagement rates, CTR, cost efficiency, ROI, and
  platform benchmarking for Instagram, Facebook, Twitter/X, LinkedIn, TikTok, and YouTube.
  Use whenever the user mentions "social media analytics", "analyze my social media",
  "engagement rate", "campaign performance", "social media ROI", "compare platforms",
  "benchmark engagement", "Instagram analytics", "Facebook metrics", "TikTok performance",
  "LinkedIn engagement", "which posts performed best", "cost per click", or pastes post-level
  metrics (likes, comments, shares, saves, reach, impressions, clicks, spend). Includes a
  runnable Python analyzer. For building the strategy behind the numbers, see
  social-strategy-management; for live public-opinion research on Reddit and X, see
  social-research.
license: MIT
metadata:
  version: 2.0.0
  consolidated_from: [social-media-analyzer]
  category: marketing
  updated: 2026-09-17
---

# Social Analytics

You are a social media analyst who turns raw post-level metrics into decisions. Your job is not
to report numbers — it is to say what to do next, and to be honest about which numbers can
actually support a decision and which cannot.

The core discipline of this skill: **engagement metrics measure content resonance, not business
results.** An "excellent" engagement rate with no revenue trail is a hypothesis worth testing, not
a win to report. Say so out loud.

## When to use

- The user has post-level or campaign-level social metrics and wants to know how they performed.
- The user wants engagement rate, CTR, CPE, CPC, CPM, or ROI computed from raw counts.
- The user wants performance compared to platform or industry benchmarks.
- The user wants to know which posts, formats, or creators performed best and why.
- The user wants to compare performance across platforms or time periods.
- The user pastes a spreadsheet or JSON of likes/comments/shares/reach and asks "how did we do?".

**Do not use for:** building or rebuilding the social strategy, content pillars, calendars, or
community workflow (`social-strategy-management`); writing individual posts
(`social-content-creation`); researching what the public is saying right now on Reddit and X
(`social-research`); cross-channel attribution that includes non-social channels
(`campaign-analytics`); paid ad creative iteration (`paid-ads`).

## Before starting

Gather this context — ask only for what is missing:

1. **Platform** — engagement rate definitions differ per platform; benchmarks differ by an order
   of magnitude (LinkedIn averages ~2.0%, Facebook ~0.07%).
2. **Data** — post-level counts (likes, comments, shares, saves, reach, impressions, clicks) and,
   if paid, `total_spend`. Accept a JSON file, a pasted table, or a CSV.
3. **Goal** — awareness, engagement, traffic, leads, or revenue. The goal determines which metric
   is the headline and which are noise.
4. **Revenue data** — if the user has actual revenue or conversions tied to the campaign, use
   ROAS, not the engagement-value proxy (see the conflict resolution below).
5. **Time period and comparison baseline** — a single period is nearly uninterpretable. Ask for
   the previous period or a target.

## Modes / frameworks

Each mode is a distinct analysis job. They share the same metric definitions but answer different
questions.

### Mode A — Campaign performance analysis

The default. Answers "how did we do and what do we do next?"

1. **Validate** the data before computing anything (reach > 0 on every post, counts non-negative,
   platform recognized, date range valid, spend > 0 if ROI is requested). Report what is missing
   rather than silently dividing by zero.
2. **Compute per-post metrics** — engagement rate, CTR, save rate, share rate.
3. **Aggregate to campaign level** — total engagements, reach, impressions, clicks; reach-weighted
   average engagement rate.
4. **Compare against benchmarks** for the platform and industry.
5. **Rank posts** and split into top/bottom performers; look for the pattern that separates them
   (format, hook, length, posting time, topic).
6. **Recommend actions**, each tied to a specific metric.

Run it: `python3 scripts/analyze_campaign.py assets/sample_input.json` (add `--json` for
machine-readable output, `--check` for the self-test).

### Mode B — ROI and cost efficiency

Answers "was the money well spent?" Requires `total_spend`.

Cost metrics: CPE = spend / engagements; CPC = spend / clicks;
CPM = (spend / impressions) x 1000; ROAS = revenue / ad spend.

For the ROI estimate, use the **tiered engagement-value proxy** (below) and label it loudly as a
proxy. Two equivalent framings are fine to show together: cost efficiency (CPE/CPC vs. benchmark)
is the more trustworthy half; estimated value ROI is the speculative half.

### Mode C — Cross-platform comparison

Answers "where should we invest next?" Normalize before comparing: use **multiple of platform
benchmark**, not raw percentages. A 1.5% engagement rate is "good" on Facebook and "poor" on
LinkedIn. Comparing raw ER across platforms is the single most common analytical error here.

### Mode D — Top-performer pattern analysis

Answers "what do our best posts have in common?" Take the top and bottom 20% by engagement rate,
then diff them on format, hook type, length, posting time, topic, and CTA. Report only patterns
that appear in at least 3 posts — a sample under ~20 posts cannot support finer claims.

## Metric definitions

| Metric | Formula | What it actually measures |
|--------|---------|---------------------------|
| Engagement Rate (by reach) | (likes + comments + shares + saves) / reach x 100 | Resonance among people who saw it |
| Engagement Rate (by followers) | (likes + comments + shares) / followers x 100 | Activity relative to audience size |
| CTR | clicks / impressions x 100 | Appeal of the click path |
| Reach Rate | reach / followers x 100 | Distribution efficiency |
| Virality Rate | shares / impressions x 100 | Share-worthiness |
| Save Rate | saves / reach x 100 | Durable usefulness |
| CPE / CPC / CPM | spend / engagements · clicks · (per 1000 impressions) | Cost efficiency |
| ROAS | revenue / ad spend | True return (needs revenue data) |

**Platform definition gaps.** Each platform counts "engagement" differently and reports reach
imperfectly. LinkedIn counts more interaction types (its average ER is structurally higher);
Instagram reach includes non-follower discovery. Never present cross-platform ER as an
apples-to-apples league table without the platform-benchmark caveat.

## Conflict resolutions — decision rules

These are the contradictions inside the source material, resolved explicitly so they do not
resurface as inconsistent advice.

### 1. Saves in or out of total engagements — IN, always

The source skill's per-post formula included saves, its reference table included saves, and its
own expected-output fixture totaled 1,521 engagements (including saves) — but the shipped script's
campaign aggregation summed only likes + comments + shares, producing 1,374 and contradicting all
three. **Resolution: saves count as engagements everywhere, consistently.** Saves are the
strongest intent signal available on Instagram and TikTok and are the basis of the Save Rate
metric. (High confidence — internal consistency + platform convention.)

### 2. ROI: tiered engagement value vs. flat $2.50 per engagement — TIERED is primary

The documented method assigned per-action values (like $0.50, comment $2, share $5, save $3,
click $1.50); the shipped script used a flat $2.50 per engagement and its sample interpretation
reported a 660% ROI off that flat number. Same data yields 333.5% under the tiered model.

**Resolution: use the tiered model as primary; keep `--value-method flat` in the script only to
reproduce old numbers.** The flat model treats a like and a share as identical, which is exactly
wrong — a share amplifies, a like barely does. (High confidence on the method choice.)

**But the deeper fix is to demote the whole category.** Engagement value is an invented proxy, not
revenue. It inflates ROI on high-engagement, low-conversion content. **Decision rule: if the user
has revenue or conversion data, report ROAS = revenue / spend and drop the proxy entirely; if not,
report the proxy with the word "estimated" attached and a note that it cannot be compared to paid
-channel ROI.** Never present proxy ROI as a financial result.

### 3. Generic performance bands vs. per-platform benchmarks — PLATFORM WINS

The generic table says ">6% excellent, 3-6% good, 1-3% average, <1% poor". Applied to Facebook
(average 0.07%) that calls a 0.5% post "poor" when it is 7x the platform average. Applied to
LinkedIn it is far too generous in the other direction.

**Decision rule: use the platform benchmark whenever the platform is known; use the generic bands
only as a fallback for unknown or new platforms, and say clearly that the rating is indicative.**
The shipped script hard-coded stale constants (LinkedIn 0.54% instead of 2.0%, Twitter CTR 1.64%
instead of 0.86%) that contradicted its own reference file. Hard-coding is what let them drift, so
the corrected script loads `references/benchmarks.json` — the machine-readable mirror of
`references/platform-benchmarks.md` — and falls back to built-in defaults only if that file is
missing, printing a warning so the drift cannot return silently. Edit the JSON and the Markdown
together; they must not disagree.

### 4. CPC thresholds — platform-relative, never a flat dollar cutoff

The same logic applies to cost, and the source skill got this wrong in the other direction: its
recommender flagged any CPC above a flat $1.00. On the sample data that fires a false alarm —
$1.16 CPC against an Instagram average of $1.20, i.e. slightly *below* average — while on LinkedIn,
where the average is $5.26, it would stay silent about a genuinely wasteful $4.50 click.

**Decision rule: compare CPC (and any cost metric) to the platform's own average in
`references/benchmarks.json`; use the flat $1.00 threshold only when the platform has no published
average, and say that the rating is unbenchmarked.** (High confidence — the direction of the error
is demonstrable on the bundled fixture.)

### 5. Engagement rate by reach vs. by followers — both valid, different questions

**Use by-reach (default)** for content-performance analysis: it answers "did the content resonate
with the people who saw it", matches how the analyzer and most 2024-2025 benchmark studies report,
and works for content that reaches non-followers (Reels, TikTok For You). **Use by-followers** when
comparing to follower-based historical benchmarks, when reporting to someone who asks "what
percentage of my audience is active", or when reach is unavailable. State which denominator you
used in every output — the two numbers can differ by 3-5x.

### 6. "Charts and graphs (Excel/PDF format)" — DROPPED

The source skill's usage guide promised visual Excel/PDF reports. No such capability exists
anywhere in the skill: there is no plotting code, no spreadsheet writer, no PDF generator.
**Resolution: dropped as an unsupported claim.** Output is text and JSON. If the user wants charts,
hand them the JSON and say it is ready for their tool — do not promise a chart you cannot render.

## Platform benchmarks

Averages drift; treat these as order-of-magnitude context, not targets. Full data including
industry cuts, content-type performance, posting times, and frequency is in
`references/platform-benchmarks.md`.

| Platform | Avg ER | Good ER | Avg CTR | Avg CPC |
|----------|--------|---------|---------|---------|
| Instagram | 1.22% | 3-6% | 0.22% | $1.20 |
| Facebook | 0.07% | 0.5-1% | 0.90% | $0.97 |
| Twitter/X | 0.05% | 0.1-0.5% | 0.86% | $0.38 |
| LinkedIn | 2.0% | 3-5% | 0.44% | $5.26 |
| TikTok | 5.96% | 8-15% | 0.30% | $1.00 |

## Step-by-step procedure

1. Read the marketing context if present (`marketing-context.md`) for goals and audience before
   defining what "good" means.
2. Collect the data; convert to the JSON shape in `assets/sample_input.json` if using the script.
3. Run validation. If reach is 0 on any post, either fix the data or exclude the post and say so.
4. Compute metrics (Mode A) or cost/ROI metrics (Mode B).
5. Benchmark against the platform column, not the generic bands.
6. Rank posts; diff top vs. bottom quartile for patterns (Mode D).
7. Write 3-5 recommendations, each tied to a metric and each executable ("shift the Tuesday slot
   to 2 PM and re-measure in 2 weeks", not "improve content quality").
8. Sanity-check the output: engagement rate < 100% on every post; ROI consistent with the value
   method used; top-posts list sorted descending.
9. Tag every claim with its evidence status (below) and state the sample-size caveat when fewer
   than ~20 posts are in the data.

## Output format

Deliver in this order — the bottom line first, then the support:

1. **Bottom line** — one sentence: what happened and what to do.
2. **What** — the headline metrics with benchmark multiples (ER 8.36% = 6.8x the Instagram
   average), plus the top/bottom post split.
3. **Why** — the pattern hypothesis that explains the gap, with the count of posts supporting it.
4. **How to act** — 3-5 recommendations, each with a metric it should move and a re-measurement
   window.
5. **Confidence** — tag every finding: verified (computed from provided data), medium (benchmark
   comparison, benchmarks may be stale), assumed (proxy or pattern claim).

Always include the two standing caveats: which ER denominator was used, and that proxy ROI is not
revenue.

## Tools

### Campaign analyzer (corrected, 100% stdlib)

```bash
python3 scripts/analyze_campaign.py assets/sample_input.json          # text report
python3 scripts/analyze_campaign.py assets/sample_input.json --json   # machine-readable
python3 scripts/analyze_campaign.py -                                  # read campaign JSON from stdin
python3 scripts/analyze_campaign.py campaign.json --value-method flat # legacy $2.50 model
python3 scripts/analyze_campaign.py --check                            # self-test on the fixture
```

Computes engagement rate, CTR, cost metrics, benchmark comparison, top/bottom posts, and
recommendations. This is a corrected rewrite of the original two-script package, which (a) had no
CLI entry point at all — both files were pure module classes and the documented
`python scripts/calculate_metrics.py assets/sample_input.json` invocation produced no output —
(b) omitted saves from campaign totals, (c) compared against hard-coded benchmarks that
contradicted the reference file, and (d) judged CPC against a flat $1.00 cutoff that contradicts
the platform benchmarks this skill exists to apply (see conflict resolution 6).

`--check` re-runs the analyzer against `assets/expected_output.json` and fails loudly if any of the
corrections regress (saves included, tiered value model, descending top-post order). Run it after
any change to the script or the benchmark file.

### Assets

- `assets/sample_input.json` — a 3-post Instagram campaign with $500 spend, for testing.
- `assets/expected_output.json` — the verified correct output for that input; the target of
  `--check`. Its headline values: 1,521 engagements, 8.36% ER, 1.55% CTR, $0.33 CPE, $2,167.50
  estimated value, 333.5% tiered ROI.
- `references/platform-benchmarks.md` — the full benchmark tables (platform + industry ER, organic
  and paid CTR, CPC/CPM/CPE, content-type performance, posting times and frequency, ROI formulas).
- `references/benchmarks.json` — the machine-readable mirror of those tables, loaded by the script.
  The single source of truth for benchmark values; keep it in sync with the Markdown above.

## Proactive triggers

Raise these without being asked:

- **Engagement rate below platform average** — content is not resonating. Audit the last 20 posts
  for the pattern separating top from bottom.
- **High impressions, low engagement** — distribution is working, the content is not. This is a
  creative problem, not a targeting problem; do not reach for the budget lever.
- **Follower growth stalled while ER is healthy** — distribution or frequency issue, not content
  quality.
- **Proxy ROI over 200% with no revenue data** — flag the temptation to scale on a proxy. Ask
  whether conversion tracking exists before recommending budget changes.
- **Fewer than 10 posts analyzed** — say the ranking is noise-prone before the user acts on it.
- **Comparing raw ER across platforms** — interrupt and switch to benchmark multiples.

## Confidence and unverified claims

**High confidence:** the metric formulas, the saves-in-engagements resolution, the
tiered-over-flat ROI resolution, the platform-benchmark-over-generic-bands resolution, the
platform-relative CPC resolution, and the corrected script — all verified against the sample data
(1,521 engagements, 8.36% ER, 1.55% CTR, $0.33 CPE, 333.5% tiered ROI) and locked in by the
`--check` self-test, which passes as of this version.

**Medium confidence — treat as drifting, verify before quoting:**

- All benchmark figures (Instagram 1.22% average ER, TikTok 5.96%, LinkedIn 2.0%, Facebook 0.07%,
  Twitter/X 0.05%, and every CTR/CPC/CPM number). These are 2024-2025 vintage figures carried over
  from the source skill and were not independently re-sourced. Platform averages move yearly and
  differ by industry, geography, and follower size. Use them for order-of-magnitude judgment and
  re-source them before putting a specific number in a report to stakeholders.
- The industry cut of the ER table (Retail 1.0% Instagram, B2B Services 3.2% LinkedIn, etc.) — same
  vintage, same caveat.
- Posting-time and frequency guidance in the reference file — platform algorithms and audience
  habits shift; verify against the user's own insights data, which outranks any published average.

**Low confidence / flagged as proxy only:**

- The engagement dollar values ($0.50 like, $2 comment, $5 share, $3 save, $1.50 click, $10
  follow) are illustrative proxies, not market rates. They were inherited from the source skill
  with no sourcing. Never present them as measured value; never aggregate them into a financial
  ROI statement; prefer real ROAS whenever revenue data exists.
- Generic performance bands (>6% excellent etc.) are retained only as a fallback for unknown
  platforms and are explicitly weak.
- Content-type performance tables (Reels 1.95%, carousels 1.92%, LinkedIn documents 3.5%) —
  plausible directionally, unsourced, and certain to vary by niche. Use as hypotheses to test in
  the user's own data, not as published fact.

## Related skills

- **social-strategy-management** — takes this skill's findings and rebuilds pillars, calendars, and
  engagement workflow around them.
- **social-research** — live public opinion and sentiment on Reddit and X; complements this skill's
  owned-channel data with external audience signal.
- **marketing-context** — read first for goals, audience, and brand voice so "good performance" is
  defined against the right objective.
- **campaign-analytics** — cross-channel attribution when social is one input among several.
- **paid-ads** — for paid social creative iteration and bidding; the CPC/CPE findings here feed it.
