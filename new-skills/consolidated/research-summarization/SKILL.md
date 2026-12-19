---
name: research-summarization
description: >
  Structured summarization of dense written sources — academic papers, web articles, industry
  reports, whitepapers, and documentation — into actionable research briefs; side-by-side comparison
  of 2-5 sources with synthesis across agreement, disagreement, and gaps; and extraction/formatting
  of citations in APA 7, IEEE, Chicago, Harvard, or MLA. Use whenever the user says "summarize this
  paper", "what are the key findings in this", "compare these sources", "extract the citations from
  this PDF", "give me a research brief on X", "break down this whitepaper", "do a literature review
  on X", "what does this report actually say", "condense this article", or pastes a long document and
  wants structured understanding rather than a paragraph of prose. Works on any text the user can
  paste or that lives as a local file. NOT for videos (use video-summarizer), NOT for writing a new
  published article from sources (use longform-content-production), NOT for quantitative metrics
  analysis (use product-analytics).
license: MIT
version: 2.0.0
metadata:
  category: research
  domain: research-summarization
  source-family: research-summarization
  members-merged:
    - research-summarizer (Alireza Rezvani, claude-skills team)
  consolidated_from: [research-summarizer]
  assets-vendored:
    - scripts/extract_citations.py
    - scripts/format_summary.py
    - references/summary-templates.md
    - references/citation-formats.md
  updated: 2026-09-21
---

# Research Summarization

> Read less. Understand more. Cite correctly.

A repeatable framework that turns dense source material into structured briefs: extract what
matters, compare across sources, assess quality, and format citations properly. Built for product
managers, analysts, founders, researchers, and anyone who reads more than they should have to.

This is not a generic "summarize this" — every output follows a fixed structure so that two different
reads of the same source produce comparable briefs.

## When to use

The user has a *written source* (pasted text, local file, or fetched document) and wants structured
understanding:

- "Summarize this paper / article / report"
- "What are the key findings in this document?"
- "Compare these sources" / "Where do these two disagree?"
- "Extract citations from this PDF"
- "Give me a research brief on [topic]"
- "Break down this whitepaper"
- "Do a literature review on [topic]"
- Any request involving: summarize, research brief, literature review, citation, source comparison,
  key findings, limitations.

## When NOT to use

| Don't use for… | Use instead |
|---|---|
| Understanding a **video** (transcript, frames, timestamps, visual style) | `video-summarizer` — that skill owns extraction from video; this skill owns written sources. If a user pastes a video URL here, redirect. |
| Turning research into a **published article** | `longform-content-production` — this skill produces briefs and comparisons, not publishable prose with SEO and meta tags. It is an input to that skill, not a substitute. |
| **Quantitative product metrics** analysis (funnels, retention, cohort math) | `product-analytics` — this skill is for qualitative source material; numbers from dashboards are not "sources" in its sense. |
| **Market/competitor landscape** mapping as a deliverable | `competitive-intelligence` — this skill will summarize an individual competitor report, but does not build the landscape. |
| **User research** (interviews, usability sessions) | `customer-research` / `product-discovery` — those own primary user-research methods; this skill is desk research over existing documents. |
| **Conversational, human-toned replies** about a source | `human-tone-response` — this skill's output is a structured artifact, by design. |
| De-AI-ifying or line-editing a summary you already wrote | `content-humanization` / `copy-editing` |

**Hard scope line:** input is written text; output is a structured brief, comparison, or bibliography.
If the input is not text, or the output the user wants is prose meant to be published, hand off.

## Modes

Three modes. All three are invocable by naming the mode or by the natural-language triggers above.

### Mode 1 — Summarize (single source)

1. **Identify the source type** and apply the matching structure:
   - Academic paper → IMRAD (Introduction, Methods, Results, Analysis, Discussion)
   - Web article / news / opinion → Claim–Evidence–Implication
   - Technical report / whitepaper / market research → Executive Summary structure
   - Documentation → Reference Summary structure
   (Full templates with quality signals and red flags per type: `references/summary-templates.md`.)
2. **Extract the structured brief.** `scripts/format_summary.py --template <academic|article|report|
   executive>` emits a fill-in-the-blank scaffold matching the structure below:

   ```
   Title: [exact title]
   Author(s): [names]
   Date: [publication date]
   Source Type: [paper | article | report | documentation]

   ## Key Thesis
   [1-2 sentences: the central argument or finding]

   ## Key Findings
   1. [Finding with supporting evidence]
   2. [Finding with supporting evidence]
   3. [Finding with supporting evidence]

   ## Methodology
   [How they arrived at these findings — data sources, sample size, approach]

   ## Limitations
   - [What the source doesn't cover or gets wrong]

   ## Actionable Takeaways
   - [What to do with this information]

   ## Notable Quotes
   > "[Direct quote]" (p. X)
   ```
3. **Assess quality** on the four-dimension rubric below.

### Mode 2 — Compare (2–5 sources)

1. Collect the sources. **Minimum 2** — if the user provides one source and asks for a comparison,
   ask for at least one more rather than fabricating a comparison against nothing.
2. Summarize each using the Mode 1 workflow.
3. Build the comparison matrix:

   | Dimension | Source A | Source B | Source C |
   |---|---|---|---|
   | Central Thesis | … | … | … |
   | Methodology | … | … | … |
   | Key Finding | … | … | … |
   | Sample/Scope | … | … | … |
   | Credibility | High/Med/Low | High/Med/Low | High/Med/Low |

4. Synthesize across the matrix:
   - **Agreement** — where do sources converge? Convergent findings are a stronger signal than any
     single source.
   - **Disagreement** — where do they diverge? State the strongest evidence for each side; do not
     paper over the split.
   - **Gaps** — what do *none* of the sources address?
   - **Weight of evidence** — given the quality ratings, which position is best supported?
5. Produce the synthesis brief:

   ```
   ## Consensus Findings
   [What most sources agree on]

   ## Contested Points
   [Where sources disagree, with strongest evidence for each side]

   ## Gaps
   [What none of the sources address]

   ## Recommendation
   [Based on weight of evidence, what should the reader believe or do?]
   ```

The comparison template (`--template comparison`) and a thematic literature-review template
(`--template literature`) are available in `scripts/format_summary.py`.

### Mode 3 — Cite (citation extraction)

1. Scan the document for references, footnotes, and in-text citations.
2. Extract and format in the requested style — **APA 7 is the default**.
3. Classify each citation: primary (original research, data), secondary (reviews, meta-analyses,
   commentary), tertiary (textbooks, encyclopedias).
4. Output a sorted bibliography with classification tags.

```bash
python3 scripts/extract_citations.py document.txt                      # APA (default)
python3 scripts/extract_citations.py document.txt --format ieee
python3 scripts/extract_citations.py document.txt --format apa --output json
cat paper.txt | python3 scripts/extract_citations.py --stdin
```

Supported formats and their field rules: `references/citation-formats.md` (APA 7, IEEE, Chicago,
Harvard, MLA 9).

## Quality assessment framework

Rate every source on four dimensions:

| Dimension | High | Medium | Low |
|---|---|---|---|
| **Credibility** | Peer-reviewed, established author | Reputable outlet, known author | Blog, unknown author, no review |
| **Evidence** | Large sample, rigorous method | Moderate data, sound approach | Anecdotal, no data, opinion |
| **Recency** | Published within 2 years | 2–5 years old | 5+ years, may be outdated |
| **Objectivity** | No conflicts, balanced view | Minor affiliations disclosed | Funded by interested party, one-sided |

**Overall rating:** 4 Highs = strong source, cite with confidence. 2+ Mediums = adequate, cite with
caveats. 2+ Lows = weak, verify independently before citing.

Recency is **field-relative** — the 2-year / 5-year bands assume a fast-moving field. For
foundational or theoretical work, a 20-year-old paper can be High. The proactive trigger below is the
operational version of this: warn about obsolescence only when the field moves fast.

## Proactive triggers

Flag these without being asked:

- **No date** — undated sources lose credibility points; note it.
- **Contradicts another source** — highlight the contradiction explicitly; never smooth it over.
- **Behind a paywall** — note limited access and suggest alternatives if known.
- **Only one source for a compare request** — ask for at least one more.
- **Incomplete citations** — flag missing fields (year, author, title). **Never invent metadata.**
- **5+ years old in a fast-moving field** — warn about potential obsolescence.
- **Predatory journal signals** — no methodology section, claims without data, funding by a party
  that benefits from the results.

## Decision rules for conflicts

- **"Summarize" with no structure requested** → use Mode 1 with the source-type-appropriate template.
  Do not default to a generic bullet list; the template is the value.
- **User asks for a summary and a comparison at once** → run Mode 1 per source first, then Mode 2.
  The comparison matrix is not fillable without per-source briefs.
- **Citation style requested that is not in the five supported** → say so, use APA 7 as the default,
  and note the limitation rather than approximating an unsupported style.
- **Source is too long to hold in context** → summarize section by section, then synthesize; do not
  silently truncate and report a partial brief as complete.
- **The user wants the summary "in my voice"** → out of scope; produce the structured brief, then
  hand the result to `content-humanization` or `longform-content-production` for voice work.
- **A claim in the source is itself unsupported** → record it under Limitations, not under Key
  Findings. Summarizing a claim faithfully does not mean endorsing it.

## Tooling limits — read before trusting script output

Both vendored scripts are dependency-free local utilities with known, bounded behavior:

- `extract_citations.py` is **regex-based**. It detects DOIs, bare URLs, author-year patterns,
  bracketed numbered references, and footnote-style lines. It will **miss** citations embedded in
  prose without those patterns, and it cannot resolve a bare "Smith 2020" to a full reference if the
  bibliography is absent. Treat its output as a first pass over the document, not a definitive
  bibliography.
- **Primary/secondary classification is keyword- and pattern-based, not semantic.** In smoke testing
  it classified a bare DOI as a "primary source" — a DOI identifies a *pointer* to a source, not a
  source type. Verify classifications before they matter.
- **"Retrieved from" prefixes emitted for URLs follow APA 6 convention.** APA 7 omits "Retrieved
  from" for stable pages and requires a retrieval date only for content designed to change (news
  pages, updating statistics, health guidance). If the target style is genuinely APA 7, strip the
  prefix and add retrieval dates only where the source is unstable. Style rules were not re-verified
  against the official APA style site at consolidation time.
- `format_summary.py` **generates empty scaffolds**. It does not read or analyze your document —
  Claude fills the sections. Do not present its output as if the tool had read the source.
- Both scripts round-trip to JSON for integration with reference managers.

## Output format

- Mode 1 → the structured brief block above, with a one-line quality rating and its justification.
- Mode 2 → the comparison matrix followed by the synthesis brief, ending in a Recommendation.
- Mode 3 → sorted bibliography with per-entry classification tags and a note of any entries with
  missing fields.

Every summary carries the source's own confidence level, propagated: if a finding rests on a
Medium-evidence source, the takeaway says so. Confidence-tag every claim the skill asserts —
verified / medium / assumed — and mark anything unverified as unverified rather than smoothing it.

## Sibling boundaries — do not contradict these

- `video-summarizer` owns video (transcript + frames + timeline). This skill owns written text. The
  boundary is the input medium, and both skills already declare it symmetrically.
- `longform-content-production` consumes this skill's output: summarize sources here, then write
  there. Its Mode 1 source-gathering step is the natural consumer of a Mode 2 synthesis brief.
- `product-analytics` handles quantitative metrics; this skill handles qualitative sources. A
  dashboard export is not a source for Mode 1.
- `competitive-intelligence` builds market landscapes; this skill summarizes individual documents,
  including individual competitor documents.
- `customer-research` / `product-discovery` own primary user research; this skill is desk research.
- `human-tone-response` is for conversational replies; this skill deliberately outputs structured
  artifacts.

## Confidence & unverified claims

- **High** — the three-mode workflow, the per-source-type structures, the comparison matrix +
  consensus/contested/gaps synthesis, the four-dimension quality rubric, and the citation-format
  reference material. All internally consistent and mutually non-contradicting.
- **Medium** — the quality-rubric bands (2-year recency, sample-size thresholds). These are the
  member's calibrated heuristics; they are reasonable defaults, not empirical thresholds, and
  recency in particular is field-relative by design.
- **Low / not asserted** — the completeness and correctness of `extract_citations.py` output
  (regex-based, with a demonstrated misclassification); the APA 7 compliance of emitted web-page
  citations (see *Tooling limits*); and any claim that a summary is *complete* for a source too large
  to hold in context. Flag rather than assert in all three cases.
- **Explicitly not claimed** — this skill does not verify that a cited source says what the
  in-text citation claims it says. It reports the source's claims and the source's quality rating.
  Verification against the primary literature is always the user's call.
- Version note: the upstream member carried conflicting version numbers (SKILL.md metadata 1.0.0 vs
  bundled plugin manifest 2.1.2). The consolidated skill starts at 2.0.0; the discrepancy is recorded
  here rather than silently resolved either way.
