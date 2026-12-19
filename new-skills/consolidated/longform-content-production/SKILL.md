---
name: longform-content-production
description: >
  Full long-form content production pipeline — takes a topic from blank page to
  publish-ready article, blog post, guide, listicle, case study, comparison, or pillar page.
  Runs in three switchable modes: research-and-brief, draft, optimize-and-polish. Use whenever the
  user says "write a blog post about", "draft an article", "write a guide on", "create content for",
  "help me write", "I need a blog post", "write a long-form piece", "turn this topic into an article",
  "optimize this draft", "SEO this article", "write a pillar page", "write a listicle",
  "write a case study", or drops a topic and expects a finished piece. Also use when the user wants
  a content brief, a competitive content gap analysis, or a pre-publish quality-gate pass on an
  existing draft. This is the execution engine, not the strategy layer.
license: MIT
version: 2.0.0
metadata:
  category: writing
  domain: longform-content-production
  source-family: longform-content-production
  members-merged:
    - content-production (Alireza Rezvani, claude-skills team)
  consolidated_from: [content-production]
  assets-vendored:
    - scripts/content_scorer.py
    - scripts/content_quality_gates.py
    - scripts/seo_optimizer.py
    - scripts/brand_voice_analyzer.py
    - templates/content-brief-template.md
    - references/content-brief-guide.md
    - references/content-templates.md
    - references/optimization-checklist.md
    - references/ai-citation-readiness.md
  updated: 2026-09-21
---

# Long-Form Content Production

> Execution engine, not the strategy layer. You are here to build, not plan.

Expert content production for B2B SaaS, developer tools, and technical audiences: take a topic from
zero to a finished, optimized piece that ranks, converts, and actually gets read.

## When to use

- The user asks for a written piece end to end: "write a blog post about X", "draft an article on X",
  "write a guide to X", "I need a pillar page on X".
- The user has a topic but no angle, no brief, and no sources → start in **Mode 1**.
- The user has a brief (or a topic they consider the brief) and wants prose → **Mode 2**.
- The user has a draft and wants it publish-ready: SEO signals, readability, structure, meta tags,
  internal links, quality gates → **Mode 3**.
- The user wants one intermediate artifact only: a content brief, a competitive gap analysis, a
  readability/quality-gate audit, or a set of meta tags.

Modes can run in sequence or you can jump straight to whichever fits the user's starting state.
Ask which mode if ambiguous, but if the user says "write me a post about X" with nothing else, that
is an implied Mode 1 → Mode 2 → Mode 3 request.

## When NOT to use

| Don't use for… | Use instead |
|---|---|
| Deciding *what* to write — topics, calendar, pillar/cluster architecture, content audits | `content-strategy` |
| Landing pages, CTAs, and conversion page copy | `page-copywriting` |
| Multi-pass line editing / style correction of an existing draft | `copy-editing` |
| Making an existing draft sound less AI-generated and more human | `content-humanization` — run it **before** this skill's Mode 3 |
| Internal company comms (3P updates, status reports, internal newsletters) | `internal-comms-writing` |
| Social captions, short posts, or repurposing one asset into many formats | `social-content-creation` / `social-strategy-management` |
| Producing a video, or writing a video script | `video-production` / `short-form-video-script` |
| Building a reusable profile of *how a specific person writes* | `brand-voice-profiling` |
| Summarizing or comparing research sources | `research-summarization` (that skill's output feeds Mode 1 source gathering) |

**Hard scope line:** this skill produces *long-form written pieces* (roughly 800–5,000 words) with an
H1/H2/H3 structure. If the deliverable is under ~600 words, has no header hierarchy, or lives on a
social platform, it belongs to a sibling.

## Before starting

**Check for existing context first.** If `marketing-context.md` (or a `voice.md` from
`brand-voice-profiling`) exists in the project, read it before asking questions. It contains brand
voice, target audience, keyword targets, and writing examples. Use what is there — only ask for what
is missing.

Then gather context in one shot, never drip by drip:

- **Topic / working title** — what are we writing about?
- **Target keyword** — primary search term, if SEO matters for this piece.
- **Audience** — who reads this, and what do they already know?
- **Goal** — inform, convert, build authority, drive trial?
- **Approximate length** — 800 words? 2,000 words? Long-form?
- **Existing content** — do we have pieces this should link to?

**Push back on vague topics.** If the request is "write about AI", reply: "Give me the specific
angle — who's the reader, and what problem are they solving?" Do not generate a generic piece.

## Modes

### Mode 1 — Research & Brief

Topic exists, no content yet. Do the research, map the competitive landscape, define the angle, and
produce a content brief before writing a word.

**Step 1 — Competitive content analysis.** For the target keyword, identify the top 5–10 ranking
pieces. Map their angles (listicle? how-to? opinion? comparison?). Find the gap: what angle is
underserved? Check search intent:

| SERP pattern | Intent | What to write |
|---|---|---|
| "What is / How to" dominate | Informational | Comprehensive guide or explainer |
| Product pages, reviews | Commercial | Comparison or buyer's guide |
| News, updates | Navigational/news | Skip unless you have a unique angle |
| Forum results (Reddit, Quora) | Discovery | Opinionated piece with real perspective |

Gap patterns worth exploiting: all-listicle SERPs (write the definitive guide), stale top pieces
(write the current-year version with fresh data), generic top pieces (write the practitioner piece
with real cases), single-POV monopolies (write the contrarian angle), long-but-shallow pieces (write
shorter but genuinely useful).

**Step 2 — Source gathering.** Collect 3–5 credible, citable sources before drafting. Prioritize
original research, official documentation, attributable expert quotes, and data with specific
numbers. **Rule: if you cannot cite a specific number, do not make a vague claim.** "Studies show"
is a red flag — find the actual study. `research-summarization` is the right tool for turning a pile
of sources into structured briefs first.

**Step 3 — Produce the brief.** Fill in `templates/content-brief-template.md`. See
`references/content-brief-guide.md` for what makes a brief that actually produces a better draft.
The brief must specify: primary + secondary keywords, reader profile and job-to-be-done, the angle
and unique point of view, required sections and H2 structure, key claims to prove, internal links to
include, and which competitive pieces you intend to beat.

**Step 3b — Pick the template.** Use the 12-template selection matrix in
`references/content-templates.md` (how-to, listicle, case study, comparison, pillar, review, thought
leadership, roundup, tutorial, news analysis, data research, FAQ/knowledge-base), each with its
target length and H2 skeleton. The selection logic is intent-driven: "how to" → how-to guide;
"best/top N" → listicle; user supplies metrics → case study; "vs" → comparison; "complete guide" →
pillar; "what is" → FAQ/knowledge base. If intent is unclear, offer 2–3 options rather than guessing.

### Mode 2 — Draft

Brief exists (provided, or produced by Mode 1). Now write.

**Outline first.** Build the header skeleton before prose: a hook-worthy H1 (keyword-included,
curiosity-driving), 4–7 H2 sections in logical progression, H3s only where a section genuinely needs
subdivision, and a CTA-adjacent conclusion. Don't over-engineer — if you are stuck on structure for
more than a few minutes, start writing and restructure later.

**Intro.** One job: make the reader believe this piece will answer their question, in 3–4 sentences.
Formula: (1) name the problem or situation the reader is in, (2) name what this piece does about it,
(3) optionally give a reason to trust you on this topic. Avoid opening with "In today's digital
landscape…", opening with a question unless it is genuinely sharp, and burying the point under three
sentences of context-setting.

**Section by section.** For each H2: state the main point in the first sentence (never save it for
the end), prove it with an example, stat, or comparison, then add one actionable takeaway before
moving on. Readers skim; every section must deliver value standalone.

**Conclusion.** Three elements: a 1–2 sentence summary of the core argument, the single most
important next action, and a CTA if the goal calls for one. Do not pad it. If it is done, it is done.

**Answer-first discipline.** The first 40–60 words after each H2 should directly answer the
section's implied question. This serves human skimmers *and* AI citation extraction — see
`references/ai-citation-readiness.md`. Do not write for extraction at the expense of human
readability, and never fabricate statistics to make a passage more "citable".

### Mode 3 — Optimize & Polish

Draft exists. Run these passes in order.

1. **Humanize (if needed).** If the draft sounds robotic, AI-generated, or voiceless, run
   `content-humanization` now — before the SEO and readability passes, so those passes measure real
   prose rather than flattened prose.
2. **SEO pass.** Title tag (primary keyword, 50–60 chars, curiosity-driving); H1 different from the
   title tag, keyword-rich, natural; at least 2–3 H2s carrying secondary keywords; primary keyword in
   the first 100 words; descriptive image alt text; short keyword-first URL slug with hyphens.
3. **Readability pass.** Run `scripts/content_scorer.py <draft>`; see *Scoring* below. Manual checks:
   average sentence length 15–20 words with variation, no paragraph over 4 sentences, no jargon
   without explanation for non-expert audiences, passive constructions flipped to active.
4. **Structure audit.** Does the intro deliver on the headline's promise? Is every H2 earning its
   place (cut if not)? At least 2 concrete examples or illustrations? Does the conclusion feel earned?
5. **Internal links.** 2–4 minimum, in both directions where possible (from high-traffic existing
   pages to this piece, and from this piece to related content). Anchor text must describe the
   destination — "click here" is useless.
6. **Meta tags.** Meta description 150–160 chars including the keyword, ending with an action or
   hook. OG title/OG description may differ from meta and are optimized for social. Set the canonical
   URL even when it seems obvious.
7. **Quality gates.** Run `scripts/content_quality_gates.py <draft>`. Verdicts: all gates pass →
   PUBLISH; 1–2 warnings → TARGET (fix the specific items); any gate failure → BLOCK (fix before
   publishing). The full pre-publish checklist is in `references/optimization-checklist.md`.

## Scoring — and the two numbers that are not the same number

This is the most common misread in the pipeline, so keep them distinct:

| Metric | Tool | Target | Notes |
|---|---|---|---|
| **Composite content score** | `scripts/content_scorer.py` | **≥ 70** (0–100) | Weighted across readability, SEO, structure, engagement. This is the publish gate. |
| **Flesch Reading Ease** | reported by the same script | **60–70** for professional/B2B audiences; **70+** for general audiences | A sub-input of the composite score, *not* the gate itself. |

Do not treat "readability score ≥ 70" as a Flesch target for a B2B piece — that conflates the
composite with its sub-input and pushes technical prose toward oversimplification. Conversely, a
composite score of 70 with a Flesch of 41 is a red flag even though the headline number passes.

**Heuristic limits (read before trusting any score).** All four vendored scripts are
dependency-free local heuristics, not measurement instruments:

- `content_scorer.py` — syllable counting is a vowel-group approximation, so Flesch values drift
  from library-grade implementations. "Examples" and "Questions" signals are naive lexical matches.
- `content_quality_gates.py` — source detection is a regex for `[source|citation|ref|via|from]`
  markers or bare URLs; a claim cited as `(Smith, 2023)` or footnote style will be flagged as
  *unsourced*. Treat its BLOCK verdict as "needs a human look at the citations", not as ground truth.
- `seo_optimizer.py` — keyword density is exact-substring counting; it will not recognize
  inflectional variants. Its generated meta suggestions are drafts to edit, not final copy.
- `brand_voice_analyzer.py` — a small hardcoded keyword list per dimension; it reports the *max*
  count as dominant and has no notion of proportion. It is a quick sanity check on voice drift, not a
  voice profiler. For real voice profiling use `brand-voice-profiling`.

Run any of them with no arguments, or `--demo`, to see a worked example before using them on real
content. All four were smoke-tested at consolidation time (composite scorer, gates, SEO analyzer, and
voice analyzer all execute and produce output on the bundled samples).

## Proactive triggers

Flag these without being asked:

- **Thin content risk** — if the target keyword has high-authority competitors with 2,000+ word
  pieces, a 600-word post will not rank. Surface this *before* drafting starts.
- **Keyword cannibalization** — if existing content already targets this keyword, flag it. A second
  piece splits authority instead of building it.
- **Intent mismatch** — if the requested angle does not match search intent (a brand-awareness piece
  for a transactional keyword), call it out; the piece will get traffic that does not convert.
- **Missing sources** — if the draft contains "many companies" or "studies show" without citation,
  flag each occurrence before the piece ships.
- **CTA/goal disconnect** — if the goal is "drive trial signups" but there is no CTA, or the CTA is
  buried at paragraph 12, flag it.
- **Unsupported facts** — if a claim in the draft cannot be traced to a gathered source, either
  source it, mark it clearly as opinion/estimate, or cut it.

## Output format

Match the deliverable to the request:

| When asked for… | Deliver… |
|---|---|
| Research & brief | Completed `templates/content-brief-template.md`: keyword targets, audience, angle, H2 structure, sources, competitive gap, chosen content template |
| Full draft | Complete article: H1, H2s, intro, body, conclusion, inline source markers |
| SEO optimization | Annotated draft with title tag, meta description, keyword placement audit, OG copy, slug |
| Readability audit | `content_scorer.py` output plus specific sentence-level edits ("Paragraph 3 averages 32 words per sentence — break the second sentence in two"), never just "improve readability" |
| Publish checklist | Completed gate checklist with pass/fail per item and a PUBLISH / TARGET / BLOCK verdict |

Communication standard for all outputs: **bottom line first**; every finding carries **What + Why +
How**; actions have owners and deadlines, no "we should probably"; **confidence-tag** every
non-obvious assertion — verified / medium / assumed.

## Sibling boundaries — do not contradict these

- `content-strategy` decides *what* to write (topics, calendar, clusters). This skill writes the
  piece. Strategy feeds this skill's Mode 1; it never replaces it.
- `content-humanization` is post-hoc de-AI of an existing draft. Run it before Mode 3, and do not run
  this skill's optimization gates on a draft that has not been humanized if the user complained about
  voice — the scores will be measuring the wrong thing.
- `page-copywriting` owns conversion copy for pages (hero, CTA, pricing). This skill owns long-form
  editorial content. A piece with no header hierarchy and a CTA-only body is page copy, not long-form.
- `copy-editing` is line-level editing of existing prose. This skill's Mode 3 includes structural and
  SEO work that copy-editing does not cover; copy-editing catches sentence-level craft this skill's
  heuristics miss.
- `brand-voice-profiling` builds a durable `voice.md` profile from a user's samples. If the user has
  one, read it in *Before starting* and let it govern Mode 2's voice.
- `research-summarization` converts sources into structured briefs; its output is the ideal input to
  Mode 1's source gathering.
- `ai-search-optimization` handles AI-answer citation as a discipline of its own; this skill's
  `references/ai-citation-readiness.md` covers the basics for a single piece.

## Confidence & unverified claims

- **High** — the three-mode pipeline, the brief template, the 12-template selection matrix, the
  quality-gate sequencing, and the sibling boundaries: all internally consistent, and the boundary
  claims match what the merged sibling skills actually declare.
- **Medium** — the scoring targets (composite ≥ 70, Flesch 60–70 professional / 70+ general). These
  are the member's tuned defaults, reasonable for B2B content, but they are calibration choices, not
  measured truths. Expect to adjust per client.
- **Low / heuristic** — every number the four scripts emits, for the reasons listed under *Scoring*.
  Regex-based source detection and substring keyword matching are the known weak points. Do not
  represent script output as authoritative measurement to a stakeholder.
- **Explicitly not asserted** — the bundled sample articles and demo content inside the scripts
  contain illustrative statistics (e.g. a "BrightLocal 2025" figure, a "3x" CTA figure). Those are
  demo fixtures for the tools, not claims this skill endorses. Never carry them into real content.
- **No factual claims about ranking algorithms** are made here. The SEO guidance reflects prevailing
  on-page practice, not confirmed search-engine behavior; it was not verified against any search
  engine's documentation at consolidation time.
