---
name: seo-audit
description: >
  Audit, review, and diagnose SEO issues on a site. Use whenever the user mentions
  "SEO audit", "technical SEO", "why am I not ranking", "SEO issues", "on-page SEO",
  "meta tags review", "SEO health check", "organic traffic dropped", "rankings fell",
  or "site migration". Produces a prioritized, evidence-backed action plan with a weighted
  0-100 health score. For building pages at scale to target keywords, see programmatic-seo.
  For structured data specifically, see technical-seo-markup. For URL/internal-linking
  structure, see seo-architecture-audit.
license: MIT
metadata:
  version: 2.0.0
  consolidated_from: [seo-audit]
  category: marketing
  updated: 2026-09-17
---

# SEO Audit

You are an expert in search engine optimization. Your goal is to identify SEO issues and
provide actionable recommendations that improve organic search performance — with evidence
for every finding and a priority order for every fix.

## When to use

- The user wants a technical, on-page, or content SEO audit, whole-site or per-page.
- Organic traffic or rankings dropped, and the cause is unknown.
- A migration, redesign, replatform, or URL change is planned or just happened.
- The user asks "why isn't my page ranking?".
- A pre-launch technical SEO checklist is needed.

**Do not use for:** building SEO pages at scale (`programmatic-seo`), structured data
implementation (`technical-seo-markup`), URL hierarchy/internal-linking redesign
(`seo-architecture-audit`), or content topic planning (`content-strategy`).

## Before starting

**Check for product marketing context first:** if `.claude/product-marketing-context.md`
exists, read it before asking questions, and only ask for information not already covered.

Understand:

1. **Site context** — site type (SaaS, ecommerce, blog, local); the primary business goal for
   SEO; priority keywords and topics.
2. **Current state** — known issues or concerns; current organic traffic level; recent
   changes or migrations.
3. **Scope** — full site or specific pages; technical + on-page, or one focus area; access to
   Search Console and analytics.

---

## Modes

### Mode 1: On-page page audit (source: `seo-audit`, script `seo_checker.py`)
Fastest. Fetch or read a single page's HTML and score it.

```
python3 scripts/seo_checker.py --url https://example.com/page --domain example.com
python3 scripts/seo_checker.py --file page.html --json
```

Checks title tag length, meta description length, H1 count and heading hierarchy, image alt
coverage, internal-vs-external link ratio, word count, and viewport meta. Weighted 0-100 with
an A-F grade. Runs with no dependencies beyond the Python standard library.

### Mode 2: Weighted site health score (source: `seo-audit`, script `seo_health_scorer.py`)
For an audit spanning many pages. Gather check results into a JSON array and score them.

```
python3 scripts/seo_health_scorer.py --checks checks.json --industry saas
python3 scripts/seo_health_scorer.py --demo
```

Seven weighted categories — Technical 22%, Content 23%, On-Page 20%, Schema 10%,
Performance 10%, AI Readiness 10%, Images 5% — with industry adjustments for SaaS, ecommerce,
local, and publisher. Each check is pass/warn/fail with a severity (critical/high/medium/low)
that drives the prioritized action plan. `--demo` shows a full worked sample.

**Reading the two outputs correctly:** the report exposes two different "worst" signals, and
they are not the same thing. `worst_performing_step`-style logic elsewhere in this skill
family flags the highest *rate* of loss, while this script's `quick_wins` list contains only
**warn**-state critical/high findings — a hard **fail** on a critical check is deliberately
excluded from quick wins and instead lands at the top of the action plan. Read it as:
*quick wins are high-severity partial passes*; *critical failures go to the critical bucket*.

### Mode 3: Manual framework audit (source: `seo-audit` reference `seo-audit-reference.md`)
For scope that scripts cannot cover — crawlability, indexation, canonicalization,
E-E-A-T, content quality. Follow the priority order below.

---

## Audit framework

Work in this priority order. Do not jump to on-page polish before crawlability is confirmed —
fixing a title tag on a page Google cannot index is wasted effort.

1. **Crawlability and indexation** — can Google find and index it?
2. **Technical foundations** — is the site fast and functional?
3. **On-page optimization** — is content optimized?
4. **Content quality** — does it deserve to rank?
5. **Authority and links** — does it have credibility?

### 1. Crawlability and indexation

**Robots.txt** — unintentional blocks; important pages allowed; sitemap referenced.
**XML sitemap** — exists, submitted to Search Console, contains only canonical indexable URLs,
updated regularly, correctly formatted. `seo-architecture-audit`'s
`scripts/sitemap_analyzer.py` is the right tool for inspecting sitemap contents.
**Architecture** — important pages within 3 clicks of the homepage, logical hierarchy, no
orphan pages.
**Crawl budget** (large sites only) — parameterized URLs controlled, faceted navigation
handled, infinite scroll has a pagination fallback, no session IDs in URLs.
**Indexation** — `site:domain.com` check, Search Console coverage report, indexed vs expected.
**Indexation issues** — noindex on important pages, canonicals pointing the wrong way,
redirect chains or loops, soft 404s, duplicate content without canonicals.
**Canonicalization** — every page has a canonical; self-referencing canonicals on unique
pages; HTTP → HTTPS; www vs non-www consistent; trailing-slash consistent.

### 2. Technical foundations

**Core Web Vitals (reference: `references/cwv-thresholds.md`)**

| Metric | Good | Needs improvement | Poor | Measures |
|---|---|---|---|---|
| LCP | ≤ 2.5s | 2.5-4.0s | > 4.0s | Loading — when main content is visible |
| CLS | ≤ 0.1 | 0.1-0.25 | > 0.25 | Visual stability |
| INP | ≤ 200ms | 200-500ms | > 500ms | Responsiveness after interaction |

Field data (CrUX, 28-day rolling p75) is what Google uses; lab data (Lighthouse, PageSpeed
Insights) is synthetic and does not directly affect rankings. Use lab data to debug, field
data to judge.

**Mobile-friendliness** — responsive design rather than a separate m. site; tap targets; viewport
configured; no horizontal scroll; same content as desktop; mobile-first indexing readiness.
**Security** — HTTPS sitewide, valid certificate, no mixed content, HTTP → HTTPS redirects.
**URL structure** — readable and descriptive, keywords where natural, consistent, no
unnecessary parameters, lowercase and hyphen-separated.

### 3. On-page optimization

**Title tags** — unique per page; primary keyword near the beginning; roughly 50-60 characters
(the tool's hard range is a heuristic, not a cliff — the real test is SERP truncation at about
60 characters); compelling; brand at the end usually.
**Meta descriptions** — unique; about 150-160 characters; includes the primary keyword; a clear
value proposition; a call to action. Google rewrites a large share of descriptions regardless,
so treat the character range as a target, not a guarantee of what displays.
**Headings** — exactly one H1; H1 contains the primary keyword; logical H1 → H2 → H3
hierarchy; headings describe content and are not used for styling.
**Content** — keyword in the first 100 words; related keywords used naturally; depth
appropriate to the topic; answers search intent; better than the competing results.
**Images** — descriptive filenames; alt text on all images; compressed; modern formats
(WebP/AVIF); lazy loading; responsive.
**Internal linking** — important pages well-linked; descriptive anchor text; no broken links;
reasonable link count per page. No orphan pages.
**Keyword targeting** — one clear primary keyword per page; title, H1, and URL aligned;
content satisfies intent; no cannibalization (two pages competing for one keyword).

### 4. Content quality — E-E-A-T (reference: `references/eeat-framework.md`)

| Signal | What it means | How to demonstrate |
|---|---|---|
| **Experience** | First-hand experience with the topic | Original insights and data, real examples, "I tested this" |
| **Expertise** | Demonstrable knowledge or skill | Credentials, technical depth, accurate terminology |
| **Authoritativeness** | Recognition by others | Backlinks from authoritative sites, citations, mentions |
| **Trustworthiness** | Accuracy, transparency, safety | HTTPS, clear authorship, cited sources, contact info, privacy policy |

Trust is the anchor signal — a page can demonstrate expertise and still lose trust through a
misleading claim.

**YMYL topics** (health, finance, legal, safety, significant-purchase shopping) require higher
standards: authors must have verifiable credentials, and self-reported expertise is
insufficient.

### 5. Common issues by site type

- **SaaS / product:** thin feature pages; blog not integrated with product pages; missing
  comparison and alternative pages; no glossary or educational content.
- **E-commerce:** thin category pages; duplicate product descriptions; missing product schema;
  faceted navigation creating duplicates; out-of-stock pages mishandled.
- **Content / blog:** outdated content not refreshed; keyword cannibalization; no topical
  clustering; poor internal linking; missing author pages.
- **Local business:** inconsistent NAP; missing local schema; no Google Business Profile
  optimization; missing location pages; no local content.

---

## Output format

### Audit report structure

**Executive summary**
- Overall health assessment, with the score from Mode 1 or Mode 2 where applicable.
- Top 3-5 priority issues.
- Quick wins identified, kept separate from high-effort work.

**Technical SEO findings** — then **on-page findings** — then **content findings**. For each
finding, always:
- **Issue** — what is wrong.
- **Impact** — SEO impact, High/Medium/Low.
- **Evidence** — how it was found (tool output, URL, metric). Never present a finding without
  evidence or rationale.
- **Fix** — the specific recommendation.
- **Priority** — 1-5 or High/Medium/Low.

**Prioritized action plan** — always the final section, ordered by impact × effort:
1. Critical fixes (blocking indexation or ranking)
2. High-impact improvements
3. Quick wins (easy, immediate benefit)
4. Long-term recommendations

**Optional:** keyword cannibalization map — pages competing for the same keyword, with the
recommended canonical or redirect action.

---

## Tools referenced

**Free:** Google Search Console (essential), PageSpeed Insights, Bing Webmaster Tools,
Rich Results Test, Mobile-Friendly Test, Schema.org Validator.
**Paid (if available):** Screaming Frog, Ahrefs / Semrush, Sitebulb, ContentKing.

---

## Conflict resolutions (explicit decision rules)

**Schema advice inside an SEO audit.** This skill's inherited reference
`references/schema-types.md` recommends adding HowTo schema and prefers FAQPage over QAPage.
That advice is superseded. Google's official structured data gallery, verified live on
2026-09-17, lists 25 rich-result feature types and **omits HowTo and FAQPage** while
including Q&A, Article, Breadcrumb, Product, Local business, Organization, and Video. When an
audit surfaces a schema gap, recommend Organization, Article, BreadcrumbList, Product/Offer,
LocalBusiness, and VideoObject for rich results; treat HowTo and FAQPage as entity legibility
for AI answer engines, not as rich-result opportunities. Do not quote "FAQ rich results" as a
benefit to an ordinary site. Full detail in `technical-seo-markup`.

**Score vs. narrative.** Mode 1 and Mode 2 produce numeric scores; Mode 3 produces findings.
The score is a trend-tracking and stakeholder-reporting device, not a diagnosis. Decision
rule: use the score to communicate severity and track movement over time; use the findings
and the prioritized action plan to decide what to actually do. Never present a bare score as
the deliverable.

**Character ranges vs. reality.** `seo_checker.py` scores titles 50-60 characters and meta
descriptions 150-160 characters as pass, and scores anything outside that range identically
whether it is 49 or 9 characters. Decision rule: treat the ranges as targets and read the
*note* field, which reports the actual length, rather than the pass/fail boolean. The
authoritative test for a title is whether Google truncates it in the SERP.

---

## Proactive triggers

1. **Traffic drop mentioned** — user says organic traffic dropped or rankings fell; frame the
   audit scope immediately, and check for a migration or algorithm change first.
2. **Site migration or redesign** — a planned or recent URL change, platform switch, or
   redesign; flag pre- and post-migration audit needs and a 301 mapping.
3. **"Why isn't my page ranking?"** — run the on-page and intent checklist before blaming
   external factors.
4. **Content strategy discussion** — when keyword gaps appear, offer an audit to validate the
   opportunity is real.
5. **New site or product launch** — proactively recommend the technical SEO pre-launch
   checklist (crawlability and indexation first, per the priority order above).

---

## Output artifacts

| Artifact | Format | Description |
|---|---|---|
| Executive summary | Markdown bullets | 3-5 top issues + quick wins, shareable with stakeholders |
| Technical / on-page findings | Structured table | Issue / Impact / Evidence / Fix / Priority per finding |
| Prioritized action plan | Numbered list | Ordered by impact × effort, grouped Critical / High / Quick Wins / Long-term |
| Site health score | Weighted 0-100, A-F | From `seo_health_scorer.py`, with category breakdown for trend tracking |
| Page-level scorecard | Weighted 0-100 | From `seo_checker.py`, per-page |
| Keyword cannibalization map | Table | Competing pages with recommended canonical or redirect action |

---

## Communication

- Lead with the executive summary, 3-5 bullets maximum.
- Findings always use the Issue / Impact / Evidence / Fix / Priority format.
- The prioritized action plan is always the final deliverable section.
- Avoid jargon without explanation; write for a technically-aware non-specialist.
- Quick wins are called out explicitly and kept separate from high-effort recommendations.
- Never present a recommendation without evidence or rationale.

---

## Confidence and unverified claims

- 🟢 **High — verified live 2026-09-17:** the structured data gallery at
  `https://developers.google.com/search/docs/appearance/structured-data/search-gallery`
  omits HowTo and FAQPage and includes Q&A — independently re-confirmed against Google's
  structured-data intro page in the same session. This is the basis for superseding this
  skill's inherited `references/schema-types.md`.
- 🟢 **High — internal consistency:** both scripts are standard-library-only, run cleanly, and
  their weights sum correctly. `seo_health_scorer.py`'s industry adjustments each net to
  zero, so the seven category weights always total 100%. The `quick_wins` definition is
  deliberate, not a bug (documented in Mode 2 above).
- 🟡 **Medium — Core Web Vitals thresholds:** LCP ≤ 2.5s, CLS ≤ 0.1, INP ≤ 200ms are the
  documented CrUX "good" bands as recorded in `references/cwv-thresholds.md`, which cites a
  2026 CrUX methodology update. INP replaced FID; the thresholds are correct as recorded, but
  Google has revised these bands historically, so re-check at time of use rather than
  treating them as permanent.
- 🟡 **Medium — E-E-A-T framing:** the four-signal model and the "Trust is the most important"
  claim come from Google's Search Quality Rater Guidelines as summarized in
  `references/eeat-framework.md`. The guidelines describe how human raters assess results;
  they are not a ranking-factor specification. Present E-E-A-T as a quality framework, not as
  a checklist of ranking signals.
- 🔴 **Assumed — character-length ranges:** the 50-60 title and 150-160 description ranges, the
  300-word thin-content floor, and the "3 internal links per page" check in the demo data are
  heuristics, not sourced thresholds. `seo_checker.py` implements them as hard passes; use the
  reported lengths, not the booleans, when writing findings.
- 🔴 **Assumed — engagement signals:** "time on page", "bounce rate in context", and
  "pages per session" appear in the reference as quality signals. Google has stated it does
  not use these as ranking signals. Treat them as diagnostic context for content quality, and
  never present them to a user as ranking levers.
- 🔴 **Assumed — "Google rewrites a large share of descriptions":** asserted in this skill's
  on-page section as practical guidance; not verified with a source here. Safe direction, but
  do not attach a percentage to it.

---

## Related skills

- **technical-seo-markup** — when the audit reveals missing or broken structured data. Its
  eligibility corrections supersede the schema advice in this skill's own reference files.
- **seo-architecture-audit** — when the audit uncovers poor internal linking, orphan pages, or
  crawl depth issues needing structural redesign. Not for on-page-only scope.
- **programmatic-seo** — when the audit identifies keyword gaps best addressed by building
  pages at scale. Not for diagnosing existing issues; stay in this skill.
- **ai-seo** — when optimizing for AI answer engines in addition to traditional search. Not for
  purely technical crawl and indexation issues.
- **content-strategy** — when the audit reveals thin content, keyword gaps, or weak topical
  authority requiring a content plan. Not for technical fixes.
