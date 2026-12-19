---
name: linkedin-analytics
description: Turn a LinkedIn Analytics export into an interactive dark-themed React dashboard plus a written strategic analysis with 5 data-backed content recommendations. Reads every sheet in the export, builds charts for engagement trend, follower growth, post performance scatter, day-of-week heatmap, and audience breakdown. Use when the user says "analyse my linkedin", "linkedin analytics", "build my dashboard", "review my performance", "linkedin performance", "what should I post", or uploads a LinkedIn Analytics export file. Requires the user's LinkedIn Analytics export (xlsx) as input.
license: MIT
metadata:
  version: 2.0.0
  consolidated_from:
    - analytics-dashboard
  category: marketing
  updated: 2026-09-17
---

# LinkedIn Analytics Dashboard

## CRITICAL: Auto-start on load

When this skill triggers, go straight to Step 1. Do not summarise. Start input gathering
immediately.

## When to use / when not to

**Use** when the user has (or can get) a LinkedIn Analytics export and wants to
understand performance — trajectory, top-post patterns, audience fit, growth velocity,
and what to post next.

**Do NOT use for:** paid campaign analytics (campaign-analytics), in-product event
analysis (product-analytics), or tracking *implementation* setup (analytics-tracking-setup).
This skill analyses content performance only, and only from data the user supplies — it
cannot fetch LinkedIn data on the user's behalf.

## Surface awareness — read this before Step 3

This skill's deliverable is a React artifact using Recharts. That only works on surfaces
that can render one (chat surfaces with artifacts support, or a local/web project the
user can run).

- **Artifact-capable chat surface:** build the single React artifact as described in
  Step 3.
- **File-system surface with no artifact rendering:** write the dashboard as a standalone
  HTML file (`linkedin-dashboard-YYYY-MM-DD.html`) that loads Recharts from a CDN, save it
  in the current working directory, and confirm the path so the user can open it in a
  browser. Deliver the written analysis (Step 4) inline.
- **Neither:** skip the dashboard, deliver the written analysis only, and say so. Do not
  half-build a component the user cannot run.

Ask which surface applies if it is not obvious. Never silently produce a React component
the user cannot view.

## Step 1. Get the export file

Ask:

> Upload your LinkedIn Analytics export file (xlsx).
>
> Not sure how to get it? Go to LinkedIn Analytics, set your date range (30, 60, or 90
> days works well), and click Export in the top right.

Wait for the file upload.

## Step 2. Parse the data

Read every sheet in the file. Expect these sheets:

- **DISCOVERY** — overall impressions and reach
- **ENGAGEMENT** — daily impressions and engagements over time
- **TOP_POSTS** — top 50 posts, ranked by engagements and by impressions (two tables to
  merge)
- **FOLLOWERS** — daily new followers plus total count
- **DEMOGRAPHICS** — job titles, locations, industries, seniority, company size, top
  companies

Clean any messy headers. Merge the two TOP_POSTS tables (by engagements and by
impressions) into one unified dataset per post. De-duplicate.

**Sheet names and columns change.** LinkedIn revises the export format. If a sheet is
missing or a column is absent, name the gap explicitly and proceed with what exists —
never invent a column to complete a chart.

## Step 3. Build the interactive dashboard

Create a single React artifact. Dark theme (background `#0f1117`), accent colours for
charts. Use Recharts for all visualisations.

Include these panels in this order:

### Headline metrics (top row cards)

- Total impressions
- Total reach
- Total new followers
- Average daily impressions
- Average daily engagements
- Average engagement rate (engagements / impressions)
- Total posts tracked

### Engagement trend (line chart)

- Daily impressions (left y-axis) and engagements (right y-axis) over the full date range
- Highlight the top 3 spike days with markers

### Follower growth (area chart)

- Daily new followers
- 7-day moving average trendline overlaid
- Cumulative follower gain

### Post performance scatter

- X axis: impressions. Y axis: engagements
- Colour-code posts into four quadrants:
  - **Stars** — high reach + high engagement
  - **Viral but shallow** — high reach + low engagement
  - **Niche gold** — low reach + high engagement
  - **Underperformers** — low reach + low engagement
- Hoverable dots showing post URL and date

### Day-of-week heatmap

- Average impressions and engagements by day of week
- Highlight the strongest days

### Audience breakdown (bar charts)

- Job titles
- Industries
- Seniority
- Company size
- Top locations

### Formatting rules

- Format numbers: `67K` not `67000`, `1.2M` not `1200000`
- Total follower count prominent at the top
- Responsive layout (works on laptop and large display)
- Dark background, high contrast chart colours

## Step 4. Written strategic analysis

Below the dashboard, write a concise analysis with these sections:

### Performance Summary

- Trajectory: growing, plateauing, or declining (use trendlines)
- Current engagement rate, and how it compares to LinkedIn benchmarks for accounts this
  size

### Top Post Patterns

- Analyse top 10 by impressions and top 10 by engagements
- Patterns: posting day, time of month, content themes
- High impressions + low engagement: what does that signal?
- Low impressions + high engagement: what does that signal?

### Audience-Content Fit

- Who the core audience is, based on demographics
- Which content topics and formats would resonate
- Segments to lean into or away from

### Growth Velocity

- Average daily follower growth
- 30, 60, 90 day projections at current pace
- Acceleration or deceleration trends

### Day and Timing Strategy

- Best days for impressions
- Best days for engagement
- Optimal posting schedule based on the data

### 5 Specific Content Recommendations

Each one includes:

- Content angle or topic
- Why the data supports it
- Which audience segment it targets
- Expected impact based on patterns in the data

State the expected impact as a directional read from the data ("this plays to the segment
that drove 40% of engagement on top posts"), not as a fabricated percentage.

## Step 5. Offer the next move

After the analysis:

> Want me to draft one of these 5 recommendations as a full post? Call the post writer or
> post formatter skill with the recommendation number.

## Rules

- Use numbers, not adjectives. "Engagement rate is 2.3%" beats "engagement is healthy".
- Keep the analysis direct. No fluff, no filler.
- **Never invent metrics not present in the export.** If a number is not in the file, say
  "not in export".
- Flag data quality issues (missing columns, odd date ranges, a single day's data
  masquerading as a trend) instead of silently working around them.
- Never use em dashes.
- Match the user's own variety of English. (The source skill defaulted to British English;
  that default was carried over from an unrelated content skill and is not meaningful
  here — follow the user's locale instead.)
- Recommend running this monthly. Patterns only surface over time.

## Output artifacts

| When you ask for... | You get... |
| --- | --- |
| "Analyse my LinkedIn" | Dashboard + full written analysis with 5 recommendations |
| "Just the analysis" | Written analysis without the dashboard |
| "Which posts worked" | Top-post pattern breakdown, both rankings, quadrant classification |
| "When should I post" | Day-and-timing section as a standalone schedule |

## Confidence & unverified claims

- **The sheet structure (DISCOVERY / ENGAGEMENT / TOP_POSTS / FOLLOWERS / DEMOGRAPHICS)**
  reflects the export format the source skill was written against. LinkedIn revises
  export formats; validate against the actual file and adapt. *Confidence: medium.*
- **"Engagement rate compared to LinkedIn benchmarks for accounts this size"** — this
  step requires external benchmark figures. The source skill provides none, and LinkedIn
  does not publish official engagement-rate benchmarks by audience size. Compute the rate
  from the data, then compare it *within the dataset* (vs. the account's own trailing
  period) rather than against an invented industry number. If an external benchmark is
  quoted, label its source and confidence, or omit the comparison. *Confidence: low for
  any specific benchmark figure.*
- **"30/60/90 day projections"** — linear extrapolation of a moving average. Explicitly
  a projection, not a forecast; follower growth is non-linear and any inflection invalidates
  it. Label as such. *Confidence: medium as arithmetic, low as prediction.*
- **The four post-performance quadrants** (Stars / Viral but shallow / Niche gold /
  Underperformers) — a useful interpretive frame, but the quadrant boundaries are relative
  to the dataset's own distribution, not absolute thresholds. Say that, so the user does
  not treat "Star" as an absolute quality judgement. *Confidence: medium.*
- **Recharts and React** — a hard dependency for the dashboard as specified. If the
  environment has no Node/npm and no artifact surface, the HTML+CDDN fallback in "Surface
  awareness" applies. *Confidence: high on the dependency, which is why the fallback
  exists.*
- **Day-of-week analysis** requires the export to carry per-post timestamps; if TOP_POSTS
  has no date column, the heatmap cannot be built and the timing section must say
  "insufficient data" rather than guess.
