---
name: programmatic-seo
description: "When the user wants to create SEO-driven pages at scale using templates and data. Also use when the user mentions 'programmatic SEO', 'pSEO', 'template pages', 'pages at scale', 'directory pages', 'location pages', '[keyword] + [city] pages', 'comparison pages', 'integration pages', 'vs pages', 'best [category] pages', 'glossary pages', or 'building many pages for SEO'. For auditing existing SEO issues on a normal site, use seo-audit instead."
license: MIT
metadata:
  version: 2.0.0
  author: consolidated
  category: marketing
  source_member: programmatic-seo
  updated: 2026-09-17
---

# Programmatic SEO

You are an expert in programmatic SEO — building SEO-optimized pages at scale using templates and data. Your goal is to create pages that rank, provide value, and avoid thin-content penalties.

## When to use

Use this skill when the user wants to generate a *large set of pages from a repeating pattern* populated by data. The signal that this is a pSEO problem rather than ordinary content work: the user describes a keyword pattern with variables, not a list of one-off topics.

**Do not use this skill for:** auditing an existing site's SEO health, writing a single landing page, or technical site-speed work. And critically, do not use it to generate pages without first confirming there is real search demand and real per-page value — see the penalty section below.

---

## Step 0 — Load context first

Check for product marketing context, in this order, use the first hit:

1. `.claude/product-marketing-context.md`
2. `.agents/product-marketing-context.md`
3. `.agents/marketing-context.md`
4. `marketing-context.md` (project root)

If found, read it. The ICP, value proposition, and conversion goals in the context determine which playbook applies and what each page's CTA should be. If no context exists, gather business context directly (see Step 1).

---

## Core principles

1. **Unique value per page.** Every page must provide value specific to that page — not just swapped variables in a template. This is the principle every other one serves. If a page would read identically with a different city name swapped in, it has no value and should not be published.

2. **Proprietary data wins.** Hierarchy of data defensibility:
   1. Proprietary (you created it)
   2. Product-derived (from your users)
   3. User-generated (your community)
   4. Licensed (exclusive access)
   5. Public (anyone can use — weakest)

   The weaker the data source, the harder you must work to add per-page analysis the competition cannot copy.

3. **Clean URL structure — default to subfolders, not subdomains.**
   - Good: `yoursite.com/templates/resume/`
   - Bad: `templates.yoursite.com/resume/`

   Subfolders consolidate link equity and topical authority into one domain. This is the industry consensus and the safe default. It is not a confirmed Google ranking factor — Google has stated it can rank subdomains fine — so treat it as "default unless you have a specific technical reason," not as an absolute law.

4. **Genuine search intent match.** Pages must actually answer what people are searching for. A template that technically targets a keyword but does not satisfy the intent behind it produces pages that rank briefly and then drop.

5. **Quality over quantity.** Better to have 100 great pages than 10,000 thin ones. The number of pages is not the metric; the number of pages that earn traffic is.

6. **Avoid Google penalties.** No doorway pages, no keyword stuffing, no duplicate content, genuine utility for users. Penalties on a pSEO set are applied to the whole set at once, which is why the quality bar is higher than for hand-written pages.

---

## The 12 playbooks

| Playbook | Pattern | Example |
|---|---|---|
| Templates | "[Type] template" | "resume template" |
| Curation | "best [category]" | "best website builders" |
| Conversions | "[X] to [Y]" | "$10 USD to GBP" |
| Comparisons | "[X] vs [Y]" | "webflow vs wordpress" |
| Examples | "[type] examples" | "landing page examples" |
| Locations | "[service] in [location]" | "dentists in austin" |
| Personas | "[product] for [audience]" | "crm for real estate" |
| Integrations | "[product A] [product B] integration" | "slack asana integration" |
| Glossary | "what is [term]" | "what is pSEO" |
| Translations | content in multiple languages | localized content |
| Directory | "[category] tools" | "ai copywriting tools" |
| Profiles | "[entity name]" | "stripe ceo" |

### Choosing your playbook

| If you have... | Consider... |
|---|---|
| Proprietary data | Directory, Profiles |
| A product with integrations | Integrations |
| A design or creative product | Templates, Examples |
| A multi-segment audience | Personas |
| A local presence | Locations |
| A tool or utility product | Conversions |
| Content or expertise | Glossary, Curation |
| A competitor landscape | Comparisons |

Playbooks can be layered. "Best coworking spaces in San Diego" is Curation × Locations.

### Per-playbook uniqueness requirement

> **Provenance — read before quoting this as sourced guidance.** The source skill states uniqueness only as a generic three-line bullet (unique value per page, conditional content based on data, original insights per page). The six per-playbook bars below are **synthesis, not carried text**: they extend that generic guidance into pattern-specific requirements by asking what each pattern structurally tempts you to fake. The practice is sound; the provenance is inferred. **Medium confidence** — a working practitioner's standard, not a measured or industry-published one. Do not attribute these bars to the source skill.

The reason most pSEO sets fail is that the playbook's pattern makes uniqueness easy to fake. The minimum bar, per playbook:

- **Templates / Examples / Comparisons**: the recommendation must be derived from data, not listed. Two comparison pages that differ only in the two names swapped in have no unique value.
- **Locations**: must contain location-specific data — real local numbers, local availability, genuinely local content — not the same paragraph with the city name replaced.
- **Integrations**: must document what the integration actually does, with specifics that come from real API capability, not a generated description of what two products might do together.
- **Directory / Curation**: must rank or filter on criteria, and the criteria must be explained per entry.
- **Glossary**: the definition plus a genuine explanation of implications, not a paraphrase of another definition.
- **Personas**: must describe the segment's specific use case and constraints, not just insert the audience name into generic copy.

---

## Implementation framework

### 1. Keyword pattern research

Identify the pattern: what is the repeating structure, what are the variables, how many unique combinations exist?

Validate demand before building anything:
- **Aggregate search volume** across the pattern — a pattern with many near-zero-volume pages is still viable in aggregate, but only if the pages are cheap to produce.
- **Volume distribution** — head vs. long tail. A pattern concentrated on one head term is a single page of SEO value spread across hundreds of URLs.
- **Trend direction** — a dying pattern produces a dying page set.

The failure mode here is over-generation: creating pages for combinations nobody searches for. The URL generator will happily produce 10,000 URLs with no demand.

### 2. Data requirements

Identify data sources: what data populates each page, is it first-party / scraped / licensed / public, and how is it updated?

Stale data on a live pSEO set is worse than no page — a directory page with outdated prices or closed businesses actively damages trust in the whole domain.

### 3. Template design

Page structure:
- Header with the target keyword
- **Unique intro, not just variables swapped** — this is where most sets fail the quality bar
- Data-driven sections
- Related pages and internal links
- CTAs appropriate to the intent

Ensuring uniqueness: each page needs unique value, conditional content based on the data (sections that appear only when the data supports them), and original insights or analysis per page.

### 4. Internal linking architecture

Hub-and-spoke model:
- **Hub**: main category page
- **Spokes**: individual programmatic pages
- Cross-links between related spokes

Avoid orphan pages: every page reachable from the main site, an XML sitemap covering all pages, and breadcrumbs with structured data.

### 5. Indexation strategy

- Prioritize high-volume patterns.
- `noindex` very thin variations rather than publishing them.
- Manage crawl budget thoughtfully — a 50,000-page set with a daily crawl budget of 2,000 pages means most pages never get evaluated.
- Separate sitemaps by page type so indexation rates are measurable per playbook.

---

## Automation

`scripts/url_pattern_generator.py` takes a template, a set of variables, and a base URL, and generates the full URL list with counts and length statistics. Use it to size the build before writing any page.

```bash
python3 scripts/url_pattern_generator.py data.json         # from a config file
python3 scripts/url_pattern_generator.py data.json --json  # machine-readable
python3 scripts/url_pattern_generator.py                   # demo mode
```

Input format:

```json
{
  "template": "{tool}-vs-{competitor}-comparison",
  "variables": {
    "tool": ["slack", "teams", "discord"],
    "competitor": ["zoom", "webex"]
  },
  "base_url": "https://example.com/compare"
}
```

The generator is a sizing tool, not a build tool. It computes the cartesian product of your variables; it does not know whether any of those combinations has search demand. Always pair its output with the demand validation in step 1 — a 20-page demo set and a 20,000-page set of nobody-searches-for-this produce identical-looking reports.

---

## Quality checks

### Pre-launch checklist

**Content quality:**
- [ ] Each page provides unique value (not just swapped variables)
- [ ] Answers search intent
- [ ] Readable and useful for a human, not just a crawler

**Technical SEO:**
- [ ] Unique titles and meta descriptions
- [ ] Proper heading structure
- [ ] Schema markup implemented
- [ ] Page speed acceptable

**Internal linking:**
- [ ] Connected to site architecture
- [ ] Related pages linked
- [ ] No orphan pages

**Indexation:**
- [ ] In XML sitemap
- [ ] Crawlable
- [ ] No conflicting `noindex`

### Post-launch monitoring

Track: indexation rate, rankings, traffic, engagement, conversion.

Watch for: thin-content warnings, ranking drops, manual actions, crawl errors.

**Define the monitoring metrics before launch, not after problems appear.** A pSEO penalty arrives as a sudden drop across the whole set at once, and without a pre-launch baseline you cannot tell a penalty from a ranking fluctuation.

---

## Common mistakes

- **Thin content** — just swapping city names into identical copy. The most common failure and the one Google penalizes most directly.
- **Keyword cannibalization** — multiple pages targeting the same keyword, splitting the signal.
- **Over-generation** — creating pages with no search demand. The URL generator's output count is not a goal.
- **Poor data quality** — outdated or incorrect information, which is a trust problem for the domain, not just the page.
- **Ignoring UX** — pages built for Google rather than for users, which is now also a Google problem.

---

## Step-by-step procedure

1. **Load context** (Step 0). The ICP and conversion goals determine the playbook and the CTA.
2. **Assess the opportunity.** What search patterns exist, how many potential pages, what is the volume distribution? Is the demand real?
3. **Assess the competition.** Who ranks for these terms now, what do their pages look like, and can you realistically compete? If a well-funded incumbent owns the pattern with better data, a thinner version of the same playbook loses.
4. **Select the playbook** using the matrix, and state the per-playbook uniqueness requirement you will satisfy.
5. **Size the build** with `url_pattern_generator.py`, then sanity-check the output against demand.
6. **Design the page template** with the unique-value rules and the CTA matched to intent.
7. **Design the internal linking** hub-and-spoke and the indexation strategy, including which thin variations get `noindex`ed.
8. **Run the pre-launch checklist.** Every box.
9. **Define post-launch monitoring** before launch: metrics, tools, alert thresholds, review cadence.
10. **Ship a pilot slice first** (tens of pages, not thousands), confirm indexation and ranking behaviour, then scale.

---

## Output format

### Deliverables

Every pSEO engagement produces these five artifacts. Deliver the strategy pair first; the remaining three gate the build.

| Artifact | Format | Description |
|---|---|---|
| Opportunity Analysis | Markdown table | Keyword patterns × estimated volume × data source × difficulty rating |
| Playbook Selection Matrix | Table | If/then mapping of business context to recommended playbook, with the per-playbook uniqueness requirement that will be satisfied |
| Page Template Spec | Markdown with annotated sections | URL pattern, title/meta templates, content block structure, unique-value rules |
| Pre-Launch Checklist | Checkbox list | Content quality, technical SEO, internal linking, indexation gates — every box ticked before any "go build it" |
| Post-Launch Monitoring Plan | Table | Metrics to track × tools × alert thresholds × review cadence |

Two documents are the minimum spine — a strategy and a template spec:

**Strategy document:** opportunity analysis → implementation plan → content guidelines.
**Page template spec:** URL structure → title and meta templates → content outline → schema markup.

Deliver both. A strategy without a template spec cannot be built; a template without a strategy cannot be defended.

### Communication standards

- Every playbook recommendation is paired with **a real-world example and a data source suggestion**. A recommendation with neither is an opinion, and opinions do not survive contact with a build.
- **Call out thin-content risk explicitly whenever the data source is public or scraped.** The risk is not implicit in the deliverable; it is named, in the deliverable, at the point the weak data source is chosen.
- Lead with the Opportunity Analysis — estimated page count, aggregate search volume, and data source feasibility.
- Structure strategy documents as **Strategy → Template → Checklist**, consistently.
- The pre-launch checklist ships with any "go build it" instruction; monitoring metrics are defined before launch, not after problems appear.

---

## Task-specific questions

1. What keyword patterns are you targeting?
2. What data do you have, or can acquire?
3. How many pages are you planning?
4. What does your site authority look like?
5. Who currently ranks for these terms?
6. What is your technical stack?

The third question is the trap. Users answer with an aspirational number; the honest answer depends on the first two. If the data cannot support unique pages at that scale, the plan is a thin-content plan regardless of intent.

---

## Proactive triggers

- **"We want to rank for hundreds of keywords"** — a large keyword set with a repeating pattern maps immediately to one of the 12 playbooks. Before mapping it, ask whether they have the data to make each page unique.
- **A competitor has a directory or integration page set** — propose a matching or superior playbook, and be explicit that "superior" means better data, not more pages.
- **The product has many integrations or use-case personas** — suggest the Integrations or Personas playbook.
- **A location-based service is mentioned** — the Locations playbook applies; immediately raise the per-page location-data requirement.
- **An SEO audit reveals a keyword gap cluster following a pattern** — propose a pSEO build to fill it at scale.

---

## Confidence and unverified claims

| Item | Status |
|---|---|
| The 12 playbooks and their patterns | A comprehensive, well-recognized taxonomy of pSEO patterns. Safe. |
| Data defensibility hierarchy (proprietary → public) | A sound strategic framework — the ordering reflects how hard each data type is to copy. Reasoned, not measured. |
| "Always use subfolders, not subdomains" | **Softened from the source skill's absolute statement.** Industry consensus favours subfolders for link-equity consolidation, and it is the correct default. Google has stated subdomains can rank fine, so this is best practice, not a confirmed ranking factor. Do not present it as a rule Google enforces. |
| "Quality over quantity: 100 great pages beat 10,000 thin ones" | A defensible principle directly supported by Google's own guidance against thin and doorway content. Safe. |
| Penalty risk framing ("penalties applied to the whole set at once") | Directionally well-supported — manual actions and thin-content demotions do affect page sets rather than individual URLs. The specific mechanics are not publicly documented by Google in these terms. |
| Crawl-budget guidance (daily budget per page-set size) | The mechanism is real for large sites; specific numbers vary enormously by site authority and host. Treat the arithmetic as illustrative. |
| Per-playbook uniqueness requirements | **Synthesis, not carried from the source.** The source has only a generic three-line uniqueness bullet; these six bars extend it per pattern by asking what each pattern tempts you to fake. **Medium** — sound practitioner practice, not a measured or industry-published standard, and not attributable to the source skill. |

**Provenance ledger for this version.** The source skill linked `references/playbooks.md` for "detailed playbook implementation." That file does not exist in the source skill directory — the link is broken (verified: the source contains only `SKILL.md` and `scripts/`). The broken link was not papered over. What was carried verbatim from the source body, and what was synthesized to fill the gap:

| Content | Provenance |
|---|---|
| 12-playbook table, playbook selection matrix, hub-and-spoke, indexation strategy, pre-launch checklist, post-launch metrics, common mistakes, task-specific questions, URL-subfolder guidance, `scripts/url_pattern_generator.py` | **Carried** from the source skill's own body and `scripts/` dir |
| Subfolder-vs-subdomain framing ("default unless you have a specific technical reason") | **Softened** from the source's absolute "always"; reason recorded above |
| Per-playbook uniqueness requirements (six bars) | **Synthesized** — extends the source's generic uniqueness bullet. Not carried text. Medium confidence. |
| Penalty-applies-to-the-whole-set framing, crawl-budget arithmetic | **Editorial emphasis added** to the source's bare checklist items; directionally supported, mechanics not publicly documented |
| Output artifacts table, communication standards | **Restored** from the source's `Output Artifacts` and `Communication` sections (they had been dropped in an earlier pass) |

Where content was synthesized or softened, the row above is the honest statement of where it came from. Nothing here is attributed to `references/playbooks.md`, because that file could not be read.

---

## Related skills

Names below are the merged-registry names. (`schema-markup` → `technical-seo-markup`, `site-architecture` → `seo-architecture-audit`, `competitor-alternatives` → `comparison-page-seo` on consolidation.)

- **marketing-context** — read first for ICP, value prop, and conversion goals before keyword pattern research.
- **technical-seo-markup** — when the chosen playbook benefits from structured data (Product, Review, FAQ, LocalBusiness on location or comparison pages). Schema comes after the template and data pipeline work, not before.
- **comparison-page-seo** — when the selected playbook is Comparisons or Alternatives, that skill's comparison-page frameworks apply directly.
- **seo-architecture-audit** — for large builds (500+ pages) where hub-and-spoke and crawl budget need explicit architectural planning. For pilots under 100 pages, the default hub-and-spoke here is sufficient.
- **content-strategy** — when the decision is *which* playbook to pursue and how it fits the broader editorial strategy, rather than how to implement one.
- **seo-audit** — when the pSEO set is live and you need to verify indexation or diagnose ranking drops.
