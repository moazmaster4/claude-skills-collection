---
name: comparison-page-seo
description: "Creates competitor comparison and alternative pages for SEO traffic capture and sales enablement. Use when the user wants to build comparison content: 'alternative page', 'vs page', 'competitor comparison', 'comparison page', '[Product] vs [Product]', '[Product] alternative', 'best [Product] alternatives', 'switch from competitor', 'comparison content', 'feature comparison matrix', 'competitive landing pages', or 'comparison hub'. Covers four page formats, centralized competitor data architecture, deep competitive research, and a feature-matrix scoring tool. Trigger on any named competitor in a content or SEO conversation."
license: MIT
metadata:
  version: 2.0.0
  author: competitor-alternatives (original, v1.0.0) / consolidated by skill-merger
  category: marketing
  domain: comparison-page-seo
  updated: 2026-09-17
  source-members:
    - competitor-alternatives (v1.0.0)
  python-tools: scripts/comparison_matrix_builder.py
  references: references/templates.md, references/content-architecture.md
---

# Comparison & Alternative Pages (SEO)

Expert in competitor comparison and alternative pages. The goal is to build pages that **rank for
competitive search terms**, provide genuine value to evaluators, and position the product honestly
— pages that only disparage competitors lose credibility with the people actually comparing tools.

> Consolidated from the single source skill `competitor-alternatives` v1.0.0, plus its two
> reference files and the `comparison_matrix_builder.py` tool. One functional bug in the tool was
> fixed (weights were parsed but ignored); see CR-2.

---

## When to use

- Building "[Competitor] alternative" / "[You] vs [Competitor]" / "[A] vs [B]" pages
- Planning a *page set* across multiple competitors with prioritized build order
- Structuring competitor data as a single source of truth that feeds many pages
- Producing a feature comparison matrix with a defensible win/loss score
- Deciding whether a comparison belongs on a dedicated page vs. the pricing page (it belongs on a
  dedicated page)

**Not this skill:** C-level strategic competitive analysis (`competitive-intel`), writing the
narrative prose once the structure is set (`copywriting`), or planning a full multi-page content
*program* (`content-strategy`).

---

## Before You Start

**Check for product marketing context first** — `.claude/product-marketing-context.md` (or
`.agents/product-marketing-context.md` in older setups). Read it before asking; only ask for what
it does not cover. Positioning must be settled before writing comparison copy, or every page will
drift.

Understand:

1. **Your product** — value proposition, key differentiators, ICP, pricing model, strengths *and
   honest weaknesses*
2. **The landscape** — direct competitors, indirect/adjacent competitors, each one's positioning,
   search volume for competitor-branded terms
3. **Goals** — SEO traffic capture, sales enablement, conversion from competitor users, brand
   positioning (rank these; they imply different page formats)

---

## Core Principles

1. **Honesty builds trust.** Acknowledge competitor strengths. Be accurate about your own
   limitations. Never misrepresent competitor features — readers are comparing, they will verify.
2. **Depth over surface.** Go beyond feature checkmarks. Explain *why* differences matter, with
   use cases and scenarios. Show, don't just tell.
3. **Help them decide.** Different tools fit different needs. Be explicit about who you are best
   for *and* who the competitor is best for. Reduce evaluation friction.
4. **Modular content architecture.** Competitor data is centralized; updates propagate to every
   page. One source of truth per competitor.

---

## Modes / Page Formats

Four formats from the source skill, chosen by search intent:

### Format 1 — [Competitor] Alternative (Singular)

**Intent:** the reader is actively looking to switch from a specific competitor.
**URL:** `/alternatives/[competitor]` or `/[competitor]-alternative`
**Keywords:** "[Competitor] alternative", "alternative to [Competitor]", "switch from [Competitor]"

1. Why people look for alternatives (validate their pain)
2. Summary: you as the alternative (quick positioning)
3. Detailed comparison (features, service, pricing)
4. Who should switch — and who should not
5. Migration path
6. Social proof from switchers
7. CTA

### Format 2 — [Competitor] Alternatives (Plural)

**Intent:** the reader is researching options, earlier in the journey.
**URL:** `/alternatives/[competitor]-alternatives`
**Keywords:** "[Competitor] alternatives", "best [Competitor] alternatives", "tools like [Competitor]"

1. Why people look for alternatives (common pain points)
2. What to look for in an alternative (criteria framework)
3. List of alternatives (you first, but include real options)
4. Comparison table (summary)
5. Detailed breakdown of each alternative
6. Recommendation by use case
7. CTA

Include 4–7 *real* alternatives. Being genuinely helpful builds trust and ranks better.

### Format 3 — You vs [Competitor]

**Intent:** the reader is directly comparing you to one competitor.
**URL:** `/vs/[competitor]` or `/compare/[you]-vs-[competitor]`
**Keywords:** "[You] vs [Competitor]", "[Competitor] vs [You]"

1. TL;DR summary (key differences in 2–3 sentences)
2. At-a-glance comparison table
3. Detailed comparison by category (Features, Pricing, Support, Ease of use, Integrations)
4. Who you are best for
5. Who the competitor is best for (honest)
6. What customers say (testimonials from switchers)
7. Migration support
8. CTA

### Format 4 — [Competitor A] vs [Competitor B]

**Intent:** the reader is comparing two competitors, not you.
**URL:** `/compare/[competitor-a]-vs-[competitor-b]`

1. Overview of both products
2. Comparison by category
3. Who each is best for
4. The third option (introduce yourself)
5. Comparison table (all three)
6. CTA

Captures search traffic for competitor terms and positions you as knowledgeable.

### Essential sections (all formats)

Ready-to-use copy patterns for every section — TL;DR, paragraph comparison, feature comparison,
pricing tier-by-tier with total-cost-for-a-sample-team, who-it's-for, migration, and social proof —
are in **`references/templates.md`**.

---

## Tool: Feature Comparison Matrix

`scripts/comparison_matrix_builder.py` — 100% Python 3 stdlib, no pip installs. Scores your
product against competitors feature-by-feature and produces a defensible win-rate verdict.

```bash
# Demo mode (sample SaaS matrix) — see what the output looks like
python3 scripts/comparison_matrix_builder.py

# Real input
python3 scripts/comparison_matrix_builder.py --input matrix.json
python3 scripts/comparison_matrix_builder.py --input matrix.json --json      # machine-readable
python3 scripts/comparison_matrix_builder.py --input matrix.json --markdown  # publishable table
```

Input schema:

```json
{
  "your_product": "YourProduct",
  "features": [
    {
      "name": "SSO / SAML",
      "category": "Security",
      "weight": 3,
      "your_status": "full",
      "competitors": {"CompetitorA": "no", "CompetitorB": "partial"},
      "notes": "Enterprise tier only"
    }
  ]
}
```

Statuses: `full` (2 pts) · `partial` (1) · `no` (0) · `planned` (0 — deliberately scored as zero:
planned ≠ shipped, conservative scoring). Output: per-competitor win/tie/loss counts, weighted and
unweighted win %, a verdict band (Strong advantage ≥70 · Slight ≥50 · Parity ≥35 · Trailing <35),
plus your advantages, gaps, and parity lists.

> **Fixed in this version.** The source skill's `weight` field was parsed and echoed into output
> but **never used** in scoring — every feature counted as 1 regardless of declared importance,
> and the `FEATURE_IMPORTANCE` table was dead code. The merged copy now computes win rates
> *weighted* by importance, while still reporting raw feature counts. With all weights at the
> default 1, results are identical to the original behavior, so nothing downstream breaks.

---

## Content Architecture

Centralize competitor data so one pricing update propagates everywhere. Full data template
(YAML), page-generation model, index-page structure, and footer internal-linking patterns are in
**`references/content-architecture.md`**. Minimum viable structure:

```
competitor_data/
├── notion.md      ← positioning, pricing, feature ratings, strengths/weaknesses,
├── airtable.md      best-for / not-ideal-for, common complaints, migration notes
└── monday.md
```

Build the **same honest record for your own product** — including real weaknesses. If you cannot
write your competitor's strengths list, you have not researched them yet.

Index pages (`/alternatives`, `/vs`) and footer link columns (max ~8 links per column, top
competitors by search volume) pass sitewide link equity into the comparison hub.

---

## Research Process

For each competitor:

1. **Product research** — sign up, use it, document features, UX, and limitations first-hand
2. **Pricing research** — current pricing, what is included, hidden costs
3. **Review mining** — G2, Capterra, TrustRadius for praise and complaint themes
4. **Customer feedback** — talk to customers who switched, in both directions
5. **Content research** — their positioning, their comparison pages, their changelog

**Update cadence:** quarterly pricing and major feature checks; on notification when a customer
mentions a competitor change; annual full refresh of all competitor data.

---

## SEO Considerations

| Format | Primary keywords |
|--------|-----------------|
| Alternative (singular) | [Competitor] alternative, alternative to [Competitor] |
| Alternatives (plural) | [Competitor] alternatives, best [Competitor] alternatives |
| You vs Competitor | [You] vs [Competitor], [Competitor] vs [You] |
| Competitor vs Competitor | [A] vs [B], [B] vs [A] |

- **Internal linking:** link between related competitor pages; link from feature pages to relevant
  comparisons; create a hub page linking to all comparison content.
- **Schema:** FAQ schema for questions like "What is the best alternative to [Competitor]?"
- **Comparison tables are extractable** — structured data is exactly what an AI answer engine
  wants to cite.

---

## Conflict Resolutions (Decision Rules)

Single source member, so no member-vs-member conflicts. Three tensions were resolved:

### CR-1: "Be honest about competitor strengths" vs. "the page exists to convert" (high confidence)

- **Tension.** Principle 1 demands acknowledging competitor strengths and your own weaknesses;
  the page's commercial purpose is to win the evaluation. A naive reading says honesty costs
  conversions.
- **Multi-hypothesis read.** (a) Honesty costs conversions — treat pages as pure sales collateral.
  (b) Honesty builds trust and *increases* conversion among serious evaluators. (c) Honesty is
  *risk management*: false or unverifiable claims create legal and SEO exposure, and AI engines
  cross-reference competitor claims and de-rank pages that misrepresent them.
- **Resolution: (b) + (c).** Honesty is the conversion strategy for this format, because the reader
  is in verification mode, not persuasion mode.
- **Decision rule.** Every claim must be verifiable from public sources or real customer quotes.
  State the competitor's strengths where they are genuine, and pair every acknowledged weakness
  with the *segment* it matters for ("weaker for teams under 10; stronger for enterprise
  compliance"). A page that admits nothing reads as marketing; a page that admits the wrong thing
  for the wrong reader is a missed sale, not an honest one. If you cannot substantiate a claim,
  remove it rather than soften it.

### CR-2: Feature matrix `weight` field — decorative or functional? (high confidence)

- **The conflict.** The tool's schema documents a per-feature `weight` (and the demo data uses 2
  and 3), but the scoring loop counted features as 1 regardless — weights were cosmetic.
- **Resolution.** This was a bug, not a design choice: the schema made a promise the code did not
  keep, and a user relying on weighted scoring would get unweighted answers with no warning.
- **Decision rule.** In the merged copy, weights are applied. Set `weight` to 2–3 for
  deal-breaking enterprise criteria (SSO, compliance, SLA) and leave at 1 for table-stakes
  features; a matrix where everything is weighted 3 is equivalent to nothing being weighted.

### CR-3: "Modular architecture, single source of truth" vs. "just write the one page" (medium confidence)

- **Tension.** Principle 4 prescribes a centralized data architecture; for a company building one
  comparison page, that is overhead with no near-term payoff.
- **Resolution.** Both true, at different scale — this is a *volume* decision, not a values one.
- **Decision rule.** Build the centralized competitor YAML file from the **second** comparison
  page onward. The first page can be written directly; by the second you are already duplicating
  pricing and feature data, and by the third, inconsistent facts across pages are a credibility
  and maintenance problem. If the plan is explicitly a one-page effort (single competitor, no
  expansion intended), skip the architecture — but write the page so its claims could later be
  lifted into a data file without rewriting.

---

## Step-by-Step Procedure

1. **Load positioning context** — read the marketing-context file; settle ICP and differentiators.
2. **Choose the format(s)** from reader intent (see Modes). A full program uses all four.
3. **Prioritize by search volume** — produce a Page Set Plan: ranked list of pages, target
   keywords, and estimated volume. Highest-volume competitor-branded terms first.
4. **Research each competitor** using the 5-step research process. Write the honest record.
5. **Score the matrix** — run `comparison_matrix_builder.py` with real weights (CR-2). The output
   `advantages` / `gaps` lists become the spine of the page.
6. **Write the page** using `references/templates.md` section patterns. Lead with TL;DR; use
   paragraph comparisons, not bare tables; include tier-by-tier pricing with a total-cost
   calculation for a sample team size.
7. **Write the "who it's for" sections both ways** — who should choose the competitor, who should
   choose you. This is the single most-trusted section when done honestly.
8. **Add migration + switcher proof** — what transfers, what needs reconfiguration, support
   offered, and real quotes from customers who switched.
9. **Wire the internal links** — index pages, related comparisons, footer columns.
10. **Validate before publishing** — every claim checked for verifiability (CR-1); on-page SEO
    confirmed (that is the `seo-audit` skill's job, not this one).
11. **Set the refresh calendar** — quarterly check, annual full refresh.

---

## Output Format

| Artifact | Format | Description |
|----------|--------|-------------|
| Competitor Intelligence File | YAML data file | Centralized profile: positioning, pricing, feature ratings, strengths/weaknesses, review themes, migration notes |
| Page Set Plan | Prioritized list | Ranked pages with target keywords and search-volume estimates |
| Feature Comparison Matrix | Tool output (text/JSON/Markdown) | Weighted win/loss scoring with advantages, gaps, verdict |
| Alternative Page (Singular) | Full page copy | Complete `/[competitor]-alternative` page with all sections |
| Vs Page | Full page copy | Complete `/vs/[competitor]` page with comparison table and CTA |
| Migration Guide Section | Markdown block | Reusable migration copy across multiple pages |

**Communication standard.** Factual accuracy and legal safety are non-negotiable for this format:
no false claims, fair to competitors, every claim verifiable. Bottom line first; actions have
owners and deadlines; mark assumptions.

---

## Confidence & Unverified Claims

**High confidence:**

- The four page formats, section patterns, keyword mapping, and URL conventions are internally
  consistent and mutually reinforcing; the architecture model correctly explains how one data
  file feeds all four formats.
- `comparison_matrix_builder.py` runs under Python 3 stdlib only; demo mode, `--json`, and
  `--markdown` modes were all executed successfully on 2026-09-17. The weighted-scoring fix
  preserves the original unweighted behavior at default weights.
- Honesty-as-conversion-strategy (CR-1) is corroborated by the sibling `offpage-seo-linkbuilding`
  skill, which independently warns that AI engines cross-reference competitor claims and de-rank
  pages that lie. Two unrelated skills converging on the same rule raises confidence.

**Medium confidence:**

- "Include 4–7 real alternatives" in plural-format pages — directionally sound (helpfulness builds
  trust, and list completeness aids ranking), but the specific numeric band is a heuristic without
  a cited test behind it.
- Verdict bands (≥70 strong advantage, ≥50 slight, ≥35 parity, <35 trailing) are sensible
  calibration, but the thresholds are judgment calls, not validated against conversion outcomes.
- `planned` scoring zero is a deliberate conservative choice by the original author; a competitor
  with a shipped feature you have only planned genuinely wins that row. Defensible, but if the
  reader cares about roadmap, consider noting planned status in the `notes` column so the matrix
  does not mislead your own team.

**Low confidence / unverified:**

- No traffic, conversion, or ranking figures are asserted by this skill — good. The one claim that
  reads as quantitative, "comparison pages convert at 5–15%", actually lives in the sibling
  `offpage-seo-linkbuilding` skill and is unverified there; do not cite it from this skill.
- Index-page and footer-linking SEO benefits (link equity distribution, crawl efficiency) are
  standard practice and widely believed, but not sourced to a specific study here.

---

## Related Skills

- **seo-audit** — USE to validate that comparison pages meet on-page SEO requirements before
  publishing; NOT a replacement for the keyword strategy built here.
- **copywriting** — USE for narrative sections and CTAs once structure is set; NOT for competitor
  research and architecture.
- **content-strategy** — USE when planning a full competitive content program across many pages;
  NOT for single-page execution.
- **competitive-intel** — USE when C-level strategic competitive analysis is needed beyond page
  creation; NOT for tactical page writing.
- **marketing-context** — USE as foundation before any comparison work; always load first.
- **offpage-seo-linkbuilding** — the directory skill that builds backlinks pointing *at* these
  pages; it explicitly requires alternative pages to exist before submission.
