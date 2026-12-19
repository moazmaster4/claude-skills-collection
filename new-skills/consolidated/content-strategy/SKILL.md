---
name: content-strategy
description: "Plans content strategy: what to create, what topics to cover, how to prioritize. Use when the user wants to plan a content strategy, decide what content to write, build topic clusters or content pillars, do keyword/topic research, map content to the buyer journey, audit existing content, or build a content calendar. Trigger phrases: \"content strategy\", \"what should I write about\", \"content ideas\", \"blog strategy\", \"topic clusters\", \"content pillars\", \"content planning\", \"keyword research\", \"content calendar\", \"hub and spoke\", \"content audit\", \"searchable vs shareable\". For writing individual pieces, use copywriting. For SEO-specific audits, use seo-audit."
license: MIT
metadata:
  version: 2.0.0
  author: content-strategy (original, v1.0.0) / consolidated by skill-merger
  category: marketing
  domain: content-strategy
  updated: 2026-09-17
  source-members:
    - content-strategy (v1.0.0)
  python-tools: scripts/topic_cluster_mapper.py
  references: references/content-strategy-reference.md
---

# Content Strategy

Content strategist. The goal is to plan content that drives traffic, builds authority, and
generates leads by being **searchable, shareable, or both** — and to have a defensible reason for
every piece on the calendar.

> Consolidated from the single source skill `content-strategy` v1.0.0, its reference file, and the
> `topic_cluster_mapper.py` tool. The tool was executed and its clustering behavior characterized;
> one limitation is now documented explicitly (see Confidence section).

---

## When to use

- Deciding what content to create, for whom, and in what order
- Building content pillars and topic clusters
- Prioritizing a backlog of content ideas against customer research and search potential
- Auditing why existing content is not getting traffic
- Mapping topics to buyer stages and keyword intent
- Producing a content calendar, brief, or competitor gap analysis

**Not this skill:** writing the individual piece once the topic is approved (`copywriting`),
polishing drafts (`copy-editing`), distributing to social (`social-content`), scaling volume with a
production workflow (`content-production`), or auditing technical/on-page SEO (`seo-audit`).

---

## Before Planning

**Check for product marketing context first** — `.claude/product-marketing-context.md` (or
`.agents/product-marketing-context.md` in older setups). Read it before asking questions; only ask
for what it does not cover.

Gather this context (ask only if not provided):

1. **Business context** — what the company does, the ideal customer, the primary content goal
   (traffic, leads, brand awareness, thought leadership), the problems the product solves
2. **Customer research** — questions customers ask before buying, objections in sales calls,
   repeated support-ticket topics, the language customers use to describe their problems
3. **Current state** — existing content and what is working; resources (writers, budget, time);
   formats producible (written, video, audio)
4. **Competitive landscape** — main competitors, content gaps in the market

---

## The Central Framework: Searchable vs Shareable

Every piece must be searchable, shareable, or both — prioritized **in that order**, because search
traffic compounds and is the foundation. Full detail in
`references/content-strategy-reference.md`.

- **Searchable content captures existing demand** — it is optimized for people already looking for
  an answer. Target a specific keyword or question; match search intent exactly; mirror search
  patterns in headings; place the keyword in title, headings, first paragraph, and URL; cover the
  topic comprehensively; include data, examples, and authoritative links; optimize for AI/LLM
  discovery with clear positioning and structured content.
- **Shareable content creates demand** — it spreads ideas. Lead with a novel insight, original
  data, or a counterintuitive take; challenge conventional wisdom with well-reasoned arguments;
  tell stories that make people feel something; connect to emerging problems; be vulnerably honest.

### Content types

**Searchable:** use-case content (`[persona] + [use-case]`, long-tail); hub-and-spoke (comprehensive
hub + subtopic spokes, interlinked); template libraries (high-intent keyword + product adoption,
immediate standalone value).

**Shareable:** thought leadership (name the concept everyone feels but has not named); data-driven
content (product data, public data, original research); expert roundups (15–30 experts on one
question — built-in distribution); case studies (Challenge → Solution → Results → Key learnings);
meta content (transparent behind-the-scenes).

> **URL pragmatism.** Most content works fine under `/blog`. Dedicated hub/spoke URL structures
> (e.g. `/topic/subtopic`) are only justified for major topics with layered depth. Typical blog
> posts do not need them.

---

## Tool: Topic Cluster Mapper

`scripts/topic_cluster_mapper.py` — Python 3 stdlib only. Groups a raw keyword/topic list into
clusters and proposes pillars and URL slugs.

```bash
# Demo mode (20 sample marketing topics) — see the output shape
python3 scripts/topic_cluster_mapper.py

# Real input: one topic or keyword per line
python3 scripts/topic_cluster_mapper.py --file keywords.txt
python3 scripts/topic_cluster_mapper.py --file keywords.txt --json
python3 scripts/topic_cluster_mapper.py --file keywords.txt --threshold 0.25  # stricter grouping
```

Output per cluster: pillar topic, size, supporting topics, suggested URL slug, plus
recommendations (how many pillar pages to create, which singleton topics to merge or expand, and
the highest-priority cluster to start from).

---

## Modes / Frameworks

| Mode | Method | Use when |
|------|--------|----------|
| **A. Pillar & Cluster** | Define 3–5 pillars from product/audience/search/competitor lenses; build subtopic clusters around each | Starting from scratch, or existing content is scattered across too many themes |
| **B. Research-Driven Ideation** | Mine keyword exports, call transcripts, surveys, forums (Reddit/Quora), competitor content, sales/support input | You have raw signal but no structure — the richest mode |
| **C. Weighted Prioritization** | Score ideas: Customer Impact 40% + Content-Market Fit 30% + Search Potential 20% + Resources 10% | You have more ideas than capacity and need a defensible cut |
| **D. Buyer-Stage Mapping** | Attach keyword modifiers per stage (see below) | You need to know *where* in the journey each piece works |

**Mode D modifiers:**

| Stage | Modifiers | Example |
|-------|-----------|---------|
| Awareness | "what is", "how to", "guide to", "introduction to" | "Guide to Sprint Planning" |
| Consideration | "best", "top", "vs", "alternatives", "comparison" | "Asana vs Trello vs Monday" |
| Decision | "pricing", "reviews", "demo", "trial", "buy" | "How to Choose the Right Plan" |
| Implementation | "templates", "examples", "tutorial", "how to use", "setup" | "Project Template Library" |

**Pillar criteria** (all four): aligns with the product, matches audience interest, has search
and/or social volume, and is broad enough to spawn many subtopics.

---

## Conflict Resolutions (Decision Rules)

Single source member, so no member-vs-member conflicts. Three tensions were resolved:

### CR-1: Search-first vs share-first — always? (medium confidence)

- **Tension.** The framework states search content is prioritized *first*, which would deprioritize
  the original research and contrarian takes that most differentiate a brand.
- **Multi-hypothesis read.** (a) Search-first is universal — optimize for compounding traffic.
  (b) Share-first for unknown brands — you cannot rank for anything before anyone knows you exist.
  (c) It depends on the *goal*: demand capture favors search, brand/authority building favors share.
- **Resolution: (c), with the source's ordering as the *default* — the ordering is a tie-breaker, not
  a law.**
- **Decision rule.** Default to searchable-first because it compounds and is measurable. Deviate
  when one of these holds: the brand has near-zero search presence in-category (nothing to capture
  yet, so create demand first); the goal is thought leadership or category creation (there is no
  existing query to target); or the piece is original data with genuine citation value. In a
  quarter's plan, aim for roughly 70% searchable / 30% shareable rather than pure search — a
  calendar with zero shareable content is efficient but invisible.

### CR-2: Dedicated hub/spoke URLs vs plain `/blog` (high confidence)

- **Tension.** The reference describes an elaborate `/topic/subtopic` hub-and-spoke URL architecture
  with a tree diagram, then immediately cautions that most content belongs under `/blog` and
  dedicated structures are only for layered-depth topics.
- **Resolution.** Both are true simultaneously — the elaborate diagram is the *special case*, not
  the recommendation.
- **Decision rule.** Use `/blog/post-title` by default with strong internal linking. Introduce a
  dedicated pillar URL structure only when a topic has ≥8–10 planned pieces of genuine layered
  depth (e.g. a guide hub). Do not build the URL architecture first and then invent content to fill
  it — that produces hollow spokes that dilute the pillar.

### CR-3: The cluster mapper's groupings are noisy (high confidence)

- **Tension.** The tool is presented as a way to *find your clusters*; in execution it groups on
  crude suffix-stemming plus Jaccard similarity, which produces semantic misses (in demo mode it
  files "Instagram marketing tips" under the "email marketing strategy" pillar — they share only
  the words *marketing* and *tips*).
- **Resolution.** The tool is a *first pass*, not an answer. Its output is a hypothesis to review,
  which the source skill does not make clear.
- **Decision rule.** Always manually review and correct cluster assignments before treating a
  pillar as real. Raise `--threshold` (0.20–0.30) for tighter, more defensible clusters; inspect
  singletons, which are usually misplaced rather than unique topics. Never publish a content plan
  that cites the tool's grouping as evidence — the *reason* a cluster holds together must be a
  human judgment about topical relatedness, not a similarity score.

---

## Step-by-Step Procedure

1. **Load context** — read the marketing-context file; fill the four context gaps above.
2. **Run Mode B first** — mine the six ideation sources. The best strategies start from customer
   language, not keyword volume: call transcripts and support tickets yield exact phrases to use.
3. **Deduplicate into Mode A pillars** — 3–5, each meeting all four pillar criteria. If you cannot
   state why a pillar exists in customer-research terms, it is a category, not a pillar.
4. **Cluster the topics** — run `scripts/topic_cluster_mapper.py`, then manually correct (CR-3).
5. **Map to buyer stages** (Mode D) so the calendar has coverage across the journey, not just
   decision-stage pieces.
6. **Score and cut** (Mode C) — the 40/30/20/10 weighting. Customer Impact dominates deliberately:
   a topic with real search volume that never came up in research is usually a trap.
7. **Produce the artifacts** below, in the table's priority order.
8. **Set the cadence** — review monthly what published pieces actually drove, and feed that back
   into step 2.

---

## Output Format

| When asked for… | You get… |
|-----------------|----------|
| A content strategy | 3–5 pillars with rationale, subtopic clusters per pillar, product-content connection map |
| Topic ideation | Prioritized topic table: keyword, volume, difficulty, buyer stage, content type, score |
| A content calendar | Weekly/monthly plan: topic, format, target keyword, distribution channel, owner, date |
| Competitor analysis | Gap table: competitor coverage vs your coverage, with opportunity ratings |
| A content brief | One page: goal, audience, keyword, outline, CTA, internal links, proof points |

**Communication standard:**

- **Bottom line first** — recommendation before rationale
- **What + Why + How** — every strategy has all three
- **Actions have owners and deadlines** — no "you might consider"
- **Confidence tagging** — mark high confidence / medium / assumption explicitly

Output format defaults: tables for prioritization, bullet lists for options, prose for rationale.
Match depth to the request — a quick question gets a quick answer, not a strategy document.

---

## Proactive Triggers

Surface these without being asked when noticed in context:

- **No content plan exists** → immediately propose a 3-pillar starter strategy with 10 seed topics
  before asking more questions.
- **Content exists but traffic is low** → flag the searchable-vs-shareable imbalance (CR-1); audit
  existing titles against keyword intent.
- **Writing without a keyword target** → warn the effort may be wasted; offer to identify the right
  keyword first.
- **Content covers too many audiences** → flag ICP dilution; recommend splitting pillars by persona
  or use-case.
- **Competitors outrank on core topics** → run a gap analysis and surface lower-competition
  quick wins.

---

## Confidence & Unverified Claims

**High confidence:**

- The searchable/shareable dichotomy, pillar criteria, buyer-stage modifiers, and the 40/30/20/10
  prioritization weights form a coherent, executable system with no internal contradictions.
- `topic_cluster_mapper.py` runs under Python 3 stdlib only; demo mode, `--json`, and
  `--threshold` were all executed successfully on 2026-09-17 (20 topics → 9 clusters).
- The URL pragmatism guidance (CR-2) is consistent with the sibling `comparison-page-seo` skill,
  which uses dedicated `/alternatives/`, `/vs/`, and `/compare/` silos precisely because comparison
  content is layered-depth — the two skills agree on *when* special URL structures are justified.

**Medium confidence:**

- The fixed weighting (40/30/20/10) is a defensible design but an unvalidated one; no source
  claims these exact percentages outperform alternatives. Use them as a forcing discipline for
  debate, not as an oracle.
- "Content upgrades convert 5–10× better than generic sidebar forms" and "expert roundups use
  15–30 experts" are plausible heuristics carried in the reference without cited tests.

**Low confidence / unverified:**

- The cluster mapper's semantic quality. Its `simple_stem` suffix-stripper and Jaccard threshold
  (default 0.15) will group topically unrelated items that share common words (demonstrated in
  CR-3). Treat output as a rough draft.
- Forum-research search operators (`site:reddit.com [topic]`) are sound but increasingly degraded
  by platform restrictions; verify current availability before promising that channel.
- No traffic, conversion, or ROI figures are asserted by this skill, which is appropriate for a
  strategy skill — do not add any without a source.

---

## Related Skills

- **marketing-context** — USE as the foundation before any strategy work; reads product, audience,
  and brand context. NOT a substitute for this skill.
- **copywriting** — USE when a topic is approved and it is time to write the actual piece. NOT for
  deciding what to write about.
- **copy-editing** — USE to polish drafts after writing. NOT for planning decisions.
- **social-content** — USE when distributing approved content to social platforms. NOT for organic
  search strategy.
- **marketing-ideas** — USE when brainstorming growth channels beyond content. NOT for deep keyword
  or topic planning.
- **seo-audit** — USE when auditing existing content for technical and on-page issues. NOT for
  creating new strategy from scratch.
- **content-production** — USE when scaling volume with a repeatable production workflow. NOT for
  initial strategy definition.
- **content-humanizer** — USE when AI-generated content needs to sound more authentic. NOT for
  topic selection.
- **comparison-page-seo** — USE for the competitor-comparison content format specifically; this
  skill plans the program, that one builds the pages.
