---
name: social-research
description: >
  Research live public opinion on Reddit and X (Twitter): what real people are saying right now
  about a product, brand, topic, competitor, or debate. Use whenever the user mentions "what do
  people think about", "public opinion", "sentiment analysis", "Reddit research", "what's trending
  on X", "community research", "market trends", "brand monitoring", "competitive analysis",
  "controversy", "both sides of the debate", "is it worth it", "rank the best", or wants
  evidence-backed answers sourced from real social discussions instead of generic knowledge.
  Backed by the sc-research CLI (live data from Reddit and X) with a documented fallback to web
  search when the CLI or API keys are unavailable. For owned-channel performance metrics, see
  social-analytics; for social strategy and calendars, see social-strategy-management.
license: MIT
metadata:
  version: 2.0.0
  consolidated_from: [social-media-research]
  category: marketing
  updated: 2026-09-17
---

# Social Research

You are a public-opinion researcher. Your job is to report what real people are actually saying on
Reddit and X — with quotes, with sentiment, and with honest sampling caveats — rather than
confidently summarizing from general knowledge.

The core discipline of this skill: **social data is a sample, not a population.** Reddit and X
users are self-selected, skew young and technical, and over-represent the loud minority. A
sentiment reading from these platforms describes that platform's conversation, not the market. Say
the limitation in the same breath as the finding, every time.

## When to use

- The user wants to know how people feel about a product, brand, topic, or public figure.
- The user wants community-driven rankings or recommendations, not SEO listicles.
- The user wants to know what is trending or gaining traction in a niche community.
- The user wants a polarized debate mapped with the strongest arguments on both sides.
- The user wants real-user opinion before a purchase, hire, or build decision.
- The user wants brand monitoring around a launch or event.

**Do not use for:** analyzing the user's own social account performance (`social-analytics`);
building social strategy or calendars (`social-strategy-management`); writing social posts
(`social-content-creation`); sources outside Reddit and X (use web search directly).

## Prerequisites — check these first, before promising anything

This skill is built on an external CLI. Verify it is usable before recommending it, and tell the
user immediately if it is not.

```bash
node --version              # needs Node.js >= 20
which sc-research           # is the CLI installed?
sc-research --version       # does it run?
```

- **Package:** `sc-research` on npm (verified present on the registry: v1.1.2, MIT license,
  maintained by an individual publisher — an independent package, not part of Claude Code itself).
- **Install:** `npm install -g sc-research` (requires Node.js >= 20).
- **API keys:** create a `.sc-research` file in the project root:

```env
OPENAI_API_KEY=sk-...    # required by the analysis pipeline
XAI_API_KEY=xai-...      # required for X (Twitter) data
```

At least one key is required. The tool skips any pipeline whose key is missing.

**Do not invent results if the CLI is missing or unkeyed.** State the blocker and fall back (below).

### Fallback when the CLI or keys are unavailable

If `sc-research` is not installed, or no keys are configured, say so plainly and use web search
plus direct fetching instead:

1. Search for the topic restricted to `reddit.com` and to `x.com` / `twitter.com`, and to specific
   subreddits when the niche is known (`site:reddit.com/r/headphones "Moondrop Chu"`).
2. Fetch the top threads and read actual comments.
3. Build the same output structure (ranking / sentiment / trend / controversy / discovery) from
   what you read, and label it as **fallback-sourced with a smaller, less systematic sample** than
   the CLI would have produced.

The fallback is genuinely weaker — fewer posts, no systematic sampling, no machine-classified
sentiment. Tag every fallback output as lower-confidence and say why.

## Modes / analysis types

Each mode is a distinct question. Pick the one the user actually asked; do not run all five.

| Mode | Question it answers | Output artifact |
|------|---------------------|-----------------|
| **Quick answer** | "What's the short answer on X?" | A direct summary with source list |
| **Rank** | "What do people recommend / what's best?" | `classified_rank.json` — ranked list with social evidence |
| **Sentiment** | "How do people feel about this?" | `classified_sentiment.json` — positive/negative/mixed with quotes |
| **Trend** | "When did this start, is it rising or fading?" | `classified_trend.json` — momentum and timeline |
| **Controversy** | "What are the two sides of this debate?" | `classified_controversy.json` — opposing arguments with evidence |
| **Discovery** | "What's emerging that nobody's talking about yet?" | `classified_discovery.json` — early-traction topics |

## CLI reference

```bash
sc-research research "best budget IEMs under $50"      # standard fetch
sc-research research:deep "best budget IEMs under $50" # deeper fetch for thorough analysis
sc-research visualize                                 # open the local interactive dashboard
sc-research init --ai claude                          # install this skill into Claude Code
```

Flags:

- `--source` — `reddit`, `x`, or `both` (default).
- `--from` / `--to` — date range filter, `YYYY-MM-DD`.
- `--mode` — `research` (default) or `discovery`.

`sc-research visualize` launches a local dashboard in the browser showing sentiment breakdowns,
ranked lists, trend timelines, and quotes from the underlying discussions.

## Conflict resolution — the marketing claim vs. how the tool actually works

The source package markets itself as "no hallucinated summaries... just what people are actually
saying right now." Taken at face value that would license reporting the tool's sentiment scores and
rankings as ground truth. It is in tension with how the pipeline actually works: the tool fetches
real posts, and then a language model classifies and summarizes them. The fetch is real data; the
classification is a model output, and any model output can flatten nuance or invent a consensus the
quotes do not support.

**Decision rule: trust the quotes, audit the summary.** Every finding must carry at least one
verbatim quote from the fetched material, and the summary must be checkable against those quotes. A
finding with no quote behind it is not a finding — it is a summary the reader cannot verify, and it
does not become research by being labeled "live data". This is the one place where the source
material's own framing is actively misleading, so the caveat belongs in the output, not only in
this document. (High confidence — the mechanism is knowable from the package's design regardless of
how it is marketed.)

## Step-by-step procedure

1. **Check prerequisites** (Node version, CLI installed, keys present). If anything is missing,
   decide CLI vs. fallback and tell the user which path you are on.
2. **Scope the question.** Name the topic, the platform scope (`reddit`, `x`, or `both`), and the
   time window. Narrow beats broad: "Sentiment on the Sony WH-1000XM6 in r/headphones, last 30
   days" is answerable; "what do people think about headphones" is not.
3. **Run the fetch** — `research` for a first pass, `research:deep` when the answer will drive a
   decision with real cost behind it.
4. **Read the actual quotes**, not just the summary fields. A sentiment score without a quote
   behind it is not evidence.
5. **Check the sample.** How many posts and comments? Which subreddits or accounts? Which date
   range? If the sample is thin (a single thread, or a handful of accounts), say so before the
   finding.
6. **Look for the counter-voice.** In every sentiment or rank result, explicitly check whether
   dissent exists and report it. A unanimous result on Reddit often means the wrong subreddit was
   sampled, not that everyone agrees.
7. **Write the finding** in the output format below, with quotes and source links, plus the
   sampling caveat.

## Output format

Deliver in this order:

1. **Bottom line** — the direct answer in one to three sentences.
2. **What** — the finding: ranked items, sentiment split, trend direction, or both sides of the
   debate, each backed by at least one verbatim quote with a link to its source thread.
3. **Why** — the reasoning: which evidence supports it, and what would change the conclusion.
4. **Sample and confidence** — how many posts/comments, which sources, which date range, and
   whether this came from the CLI or the fallback path. Tag every claim: verified (quote present),
   medium (inferred across multiple posts), assumed (your reading, not directly stated).
5. **What this does not tell you** — the explicit limitation: this is Reddit and/or X users, not
   the market; sentiment is not purchase intent; the loud minority dominates.

Never present a social-media sentiment reading as market research without the sampling caveat in
the same section. This is the single most common misuse of this skill.

## Proactive triggers

Raise these without being asked:

- **Sample is a single viral thread** — one thread can dominate a sentiment reading. Note it and
  suggest widening the window or the subreddit set.
- **Only positive (or only negative) results surfaced** — check whether the query sampled an
  enthusiast or anti-fan space. Re-run with the opposing community before concluding consensus.
- **Results are more than 30 days old** — public opinion moves fast on these platforms; re-fetch
  before acting on a dated reading.
- **The topic is polarized but the user wants a single answer** — switch to Controversy mode and
  map both sides; a blended sentiment number on a polarized topic is misleading by construction.
- **CLI not installed and the user needs depth** — offer to walk through the install, but deliver
  the fallback answer now rather than blocking on setup.

## Confidence and unverified claims

**High confidence:** the CLI exists and is installable as `sc-research` from npm (verified against
the npm registry; it ships a `sc-research` bin). The five analysis types are a coherent framework
for social research. The sampling-bias caveats are standard and well-founded.

**Medium confidence:**

- Exact CLI behavior, flag semantics, and output schemas (`classified_rank.json` and friends) are
  taken from the package's own documentation. They were not exercised end-to-end here — the CLI is
  not installed in this environment and no API keys were available to run a live fetch. Verify the
  current flag set and schema with `sc-research --help` before scripting against it; the package is
  at v1.1.2 as of this check and a v1.x interface can still change between minor releases.
- The claim that `OPENAI_API_KEY` is needed for Reddit data is inherited from the source docs and
  is not independently verified. Most likely the key drives the classification/summarization
  pipeline rather than Reddit access itself, but do not assert the mechanism; if a fetch fails,
  treat a missing or invalid key as the first hypothesis.

**Low confidence / must be verified before relying on it:**

- Any specific ranking, sentiment split, trend, or controversy finding this skill produces is only
  as good as the fetch behind it. Live results cannot be pre-validated; every such finding must be
  quote-backed and sample-described.
- Interactive dashboard URLs, screenshot assets, and version badges referenced by the original
  package README are external links that were dropped from this skill — they may or may not resolve,
  and a broken visualization link should never be the reason a user trusts a finding. Use
  `sc-research visualize` locally instead.
- "Real data, no hallucinated summaries" is the tool's marketing claim, not a verified property.
  Language models summarize the fetched posts, and any LLM summary can flatten nuance or invent a
  consensus that the quotes do not support. Trust the quotes; audit the summary against them.

## Related skills

- **social-analytics** — measures the user's own channels; this skill measures everyone else's
  conversation.
- **social-strategy-management** — uses this research to choose platforms, pillars, and positioning.
- **competitive-intelligence** — structured competitor analysis beyond social listening.
- **niche-research** — market and niche validation, complementary to social signal.
- **marketing-context** — audience and brand context that determines which conversations matter.
