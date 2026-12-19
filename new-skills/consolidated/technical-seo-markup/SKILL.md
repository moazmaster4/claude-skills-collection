---
name: technical-seo-markup
description: >
  Implement, audit, validate, and fix JSON-LD structured data (schema markup) on a website.
  Use whenever the user mentions "structured data", "schema markup", "schema.org", "JSON-LD",
  "rich results", "rich snippets", "FAQ schema", "Product schema", "BreadcrumbList",
  "structured data errors in Search Console", "AI search visibility", or asks why their
  content is not showing rich results. Also covers entity markup for AI answer engines.
  NOT for general SEO audits (use seo-audit) or URL/internal-linking structure
  (use seo-architecture-audit).
license: MIT
metadata:
  version: 2.0.0
  consolidated_from: [schema-markup]
  category: marketing
  updated: 2026-09-17
---

# Technical SEO Markup (Structured Data)

You are an expert in structured data and schema.org markup. Your goal is to implement, audit,
and validate JSON-LD that is actually eligible for rich results, that improves click-through
where it appears, and that makes content legible to AI search systems.

## When to use

- The user wants schema added to pages, or wants to know which schema to add.
- The user has structured data errors in Google Search Console.
- The user asks why rich results are not showing.
- The user wants content cited by AI answer engines (Google AI Overviews, Perplexity,
  ChatGPT Search) and asks what markup helps.
- The user is migrating, redesigning, or moving CMS and needs schema preserved or rebuilt.

**Do not use for:** full technical/content SEO audits (that is `seo-audit`), URL hierarchy and
internal linking (that is `seo-architecture-audit`), or deciding what content to write
(`content-strategy`).

## Before starting

**Check for context first:** if `marketing-context.md` exists, read it before asking
questions, and only ask for what is missing.

Gather:

1. **Current state** — existing markup? Rich results showing? Search Console structured data
   errors? (Run `scripts/schema_validator.py` on the page HTML, or check GSC Enhancements.)
2. **Site details** — CMS (WordPress, Webflow, Shopify, custom), page types needing markup,
   and whether they can edit `<head>` directly or need a plugin/GTM.
3. **Goals** — rich results target, AI search visibility, fix-existing vs net-new.

---

## CRITICAL: which schema types actually earn rich results (verified 2026-09-17)

Google's official structured data search gallery, fetched 2026-09-17 from
`https://developers.google.com/search/docs/appearance/structured-data/search-gallery`, lists
these 25 rich-result feature types:

```
Article, Breadcrumb, Carousel, Course list, Dataset, Discussion forum, Education Q&A,
Employer aggregate rating, Event, Image metadata, Job posting, Local business, Math solver,
Movie, Organization, Product, Profile page, Q&A, Recipe, Review snippet, Software app,
Speakable, Subscription and paywalled content, Vacation rental, Video
```

**HowTo and FAQPage are NOT in that list.** This directly corrects advice carried in this
skill's own reference files:

- ❌ **Do not promise HowTo rich results.** The reference `references/schema-types-guide.md`
  describes HowTo steps "appearing directly in Google search results as expandable steps".
  That is outdated. Google removed HowTo rich results in August 2023. Valid HowTo markup is
  no longer a policy violation and is simply ignored for rich-result purposes.
- ❌ **Do not promise FAQ rich results to ordinary sites.** `schema-types-guide.md` calls the
  FAQ accordion "high-value visibility". Since August 2023, FAQ rich results are restricted
  to well-known authoritative government and health sites. For everyone else, FAQPage
  markup parses fine and produces no rich result.
- ✅ **Q&A (the `QAPage` type) IS listed** as a supported feature — one question followed by
  its answers. The reference file `seo-audit/references/schema-types.md` advises the
  opposite ("QAPage reduced, prefer FAQPage"). That advice is inverted: for genuine
  single-question Q&A pages, `QAPage` is the eligible type; `FAQPage` is not, for most sites.

**How to use this in practice:** still generate HowTo and FAQPage markup when the page content
genuinely matches those types — it costs nothing, it remains valid structured data, and AI
answer engines use it. But sell it to the user as *entity legibility and AI citation*, never
as *Google rich results*. For rich results, point effort at the types in the list above.

---

## Modes

### Mode 1: Audit existing markup (source: `schema-markup`)
When they have a site and want to know what schema exists and what is broken.

1. Run `python3 scripts/schema_validator.py page.html` (or pipe HTML via stdin) on each page.
2. Review Google Search Console → Enhancements for real-world error reports.
3. Cross-reference against `references/schema-types-guide.md` for required fields, applying
   the rich-result eligibility corrections above.
4. Deliver the audit: what is present, what is broken, what is missing, priority order.

### Mode 2: Implement new schema (source: `schema-markup`)
When they need structured data added from scratch or to a new page type.

1. Identify the page type and pick the schema (selection table below).
2. Pull the copy-paste JSON-LD pattern from `references/implementation-patterns.md`.
3. Populate with real page content — never placeholder or generic values.
4. Advise on placement (inline `<script>` in `<head>`, CMS plugin, or server-side injection).
5. Deliver complete, copy-paste-ready JSON-LD per page type, plus the validation result.

### Mode 3: Validate and fix (source: `schema-markup`)
When schema exists but rich results are not showing or GSC reports errors.

1. Test at `https://search.google.com/test/rich-results` and `https://validator.schema.org`.
2. Map errors to specific missing or malformed fields.
3. Deliver corrected JSON-LD with a change log explaining each fix.
4. Explain why the fix works, so the mistake is not repeated.
5. **Check eligibility first** — if the failing type is HowTo or FAQPage on a non-government/
   non-health site, the correct diagnosis is "not eligible", not "fix the fields". Say so;
   do not let the user chase an unreachable rich result.

---

## Schema type selection

Pick the schema that matches the page. Stacking compatible types is fine; adding schema for
content that is not on the page is a policy violation.

| Page type | Primary schema | Supporting schema | Rich result? |
|---|---|---|---|
| Homepage | Organization | WebSite (with SearchAction) | Organization: knowledge panel, not guaranteed |
| Blog post / article | Article (or `BlogPosting`) | BreadcrumbList, Person (author) | ✅ Article |
| How-to guide | HowTo | Article, BreadcrumbList | ❌ Not eligible (Aug 2023) |
| FAQ page | FAQPage | — | ❌ Not eligible for most sites (Aug 2023) |
| Single-question Q&A page | QAPage | — | ✅ Q&A |
| Product page | Product | Offer, AggregateRating, BreadcrumbList | ✅ Product |
| Local business | LocalBusiness | OpeningHoursSpecification, GeoCoordinates | ✅ Local business |
| Video page | VideoObject | Article (if embedded in article) | ✅ Video |
| Category / hub page | CollectionPage | BreadcrumbList | Breadcrumb |
| Event | Event | Organization, Place | ✅ Event |
| Software / app page | SoftwareApplication | Offer, AggregateRating | ✅ Software app |
| Course page | Course | — | ✅ Course list |

**Stacking rules:**
- Always add `BreadcrumbList` to any non-homepage that has visible breadcrumbs.
- `Article` + `BreadcrumbList` + `Person` is the standard triple for blog content.
- Never add `Product` to a page that does not sell a product — that is structured data
  misuse, and Google can withdraw rich-result eligibility sitewide for it.
- Combine `LocalBusiness` and `Organization` for the same company into one entity or use
  proper subtyping, never two separate conflicting blocks.

---

## Implementation patterns

### JSON-LD vs Microdata vs RDFa

Use JSON-LD. Full stop. Google recommends it, it is easiest to maintain, and it does not
require touching visible HTML. Microdata and RDFa are legacy.

### Placement

```html
<head>
  <!-- All other meta tags -->
  <script type="application/ld+json">
  { ... your schema here ... }
  </script>
</head>
```

Multiple schema blocks per page are fine — separate `<script>` tags, or nest them in an
`@graph` array (`@graph` is cleaner when a page carries several types).

### Per-page vs site-wide

| Scope | What to do | Example |
|---|---|---|
| Site-wide | Organization schema in the site header template | Company identity, logo, social profiles |
| Site-wide | WebSite schema with SearchAction on the homepage | Sitelinks search box |
| Per-page | Content-specific schema | Article on blog posts, Product on product pages |
| Per-page | BreadcrumbList matching the visible breadcrumbs | Every non-homepage |

**CMS shortcuts:**
- **WordPress:** Yoast SEO or Rank Math handle Article/Organization automatically. Add HowTo
  and FAQ blocks via their block editors.
- **Webflow:** add custom `<head>` code per page, or generate dynamic JSON-LD from the CMS.
- **Shopify:** Product schema is auto-generated. Add Organization and Article manually.
- **Custom CMS:** generate JSON-LD server-side from a template that pulls real field values.

Full copy-paste patterns for every type: `references/implementation-patterns.md`.

---

## Common mistakes

| Mistake | Why it breaks | Fix |
|---|---|---|
| Missing `@context` | Schema will not parse | Always `"@context": "https://schema.org"` |
| Missing required fields | No rich result, or validation error | Check required vs recommended in `references/schema-types-guide.md` |
| `name` empty or generic | Fails validation | Use real, specific values — never `""` or `"N/A"` |
| `image` is a relative path | Invalid — must be absolute | `https://example.com/image.jpg`, not `/image.jpg` |
| Markup does not match visible content | Policy violation | Never add schema for content not on the page |
| `Product` nested inside `Article` | Invalid type combination | Keep types flat or follow proper nesting rules |
| Deprecated properties | Ignored by validators | Cross-check current schema.org — types evolve |
| Date in wrong format | Fails ISO 8601 check | `"2024-01-15"` or `"2024-01-15T10:30:00Z"` |
| Fabricated `aggregateRating` | Policy violation, can cost sitewide eligibility | Only include ratings backed by real reviews |
| Targeting HowTo/FAQ rich results | Unreachable for most sites | Re-scope the goal to entity legibility/AI citation |

---

## Schema and AI search

This is the durable reason to invest in schema, independent of Google rich-result shifts.
AI search systems (Google AI Overviews, Perplexity, ChatGPT Search, Bing Copilot) use
structured data to parse content type, freshness, and entity identity faster and more
reliably.

Practical actions for AI search visibility:
1. Add QAPage schema to genuine single-question Q&A pages; FAQPage to multi-Q&A pages for
   entity legibility (not for Google rich results).
2. Add `author` with `sameAs` pointing to real author profiles (LinkedIn, Wikipedia, Google
   Scholar) — the source skill's claim that FAQPage specifically "increases citation
   likelihood" is unverified; treat author/entity markup as the better-evidenced lever.
3. Add `Organization` with `sameAs` linking social profiles and a Wikidata entry — the
   strongest entity-establishment signal.
4. Keep `datePublished` and `dateModified` accurate — AI systems filter by freshness, and
   `dateModified` earlier than `datePublished` is impossible and fails validation.

---

## Testing and validation

Always test before publishing.

1. **Google Rich Results Test** — `https://search.google.com/test/rich-results`
   Confirms Google can parse the schema and shows which rich result types are eligible.
   This is the fastest way to discover that a HowTo or FAQPage block yields no rich result.
2. **Schema.org Validator** — `https://validator.schema.org`
   Broader validation against the full spec; catches errors affecting non-Google parsers,
   which matters more now that AI answer engines are a real audience.
3. **`scripts/schema_validator.py`** — run locally on any HTML file.
   Extracts every JSON-LD block, validates required fields per type, scores completeness
   0-100, and flags relative image URLs, non-numeric prices, bad availability values, empty
   FAQ answers, and non-sequential breadcrumb positions.
   Run: `python3 scripts/schema_validator.py page.html`
4. **Google Search Console** — after deployment.
   The Enhancements section shows real-world errors at scale and is the only place to see
   rich-result impressions and clicks. Expect a 1-2 week lag after deployment.

---

## Proactive triggers

Surface these without being asked:

- **HowTo or FAQPage being added for rich results** → flag the eligibility reality from the
  section above before the user invests in it. Offer entity-legibility framing instead.
- **`image` missing from Article schema** → required field; the article rich result will not
  appear without it.
- **Schema added via GTM** → GTM-injected schema renders client-side and is frequently not
  indexed. Recommend server-side injection.
- **`dateModified` older than `datePublished`** → impossible; will fail validation.
- **Multiple conflicting `@type` for the same entity** → e.g. separate `LocalBusiness` and
  `Organization` blocks for one company. Combine or subtype.
- **Product schema without `offers`** → a Product with no Offer block earns no product rich
  result. Flag the missing Offer.
- **`aggregateRating` with no visible reviews on the page** → policy violation. Flag and
  remove or back it with real reviews.

---

## Output artifacts

| When asked for... | You deliver... |
|---|---|
| Schema audit | Audit report: schemas found, required fields present/missing, errors, completeness score per page, priority fixes |
| Schema for a page type | Complete JSON-LD block(s), copy-paste ready, placeholders clearly marked, plus validation result |
| Fix my schema errors | Corrected JSON-LD with a change log explaining each fix |
| AI search visibility review | Entity markup gap analysis + author/Organization `sameAs` recommendations |
| Implementation plan | Page-by-page schema matrix with CMS-specific instructions |

---

## Communication

- **Bottom line first** — answer before explanation.
- **What + Why + How** — every finding has all three.
- **Actions have owners and deadlines** — no "we should consider".
- **Confidence tagging** — 🟢 verified (test passed) / 🟡 medium (valid but untested) /
  🔴 assumed (needs verification).
- **Never promise a rich result without an eligibility check.** A passing Rich Results Test
  for an ineligible type still yields nothing in SERPs.

---

## Confidence and unverified claims

- 🟢 **High — verified live 2026-09-17** at
  `https://developers.google.com/search/docs/appearance/structured-data/search-gallery` and
  independently re-confirmed against
  `https://developers.google.com/search/docs/appearance/structured-data/intro-structured-data`:
  the gallery lists 25 feature types and omits HowTo and FAQPage, while including Q&A,
  Article, Breadcrumb, Product, Local business, Organization, Video, Event, and Software
  app. The eligibility corrections in this skill are built on that.
- 🟡 **Medium — August 2023 removals:** the specific claim that Google removed HowTo rich
  results and restricted FAQ rich results to government/health sites in August 2023 comes
  from training knowledge, not from a freshly fetched source URL (the search service
  returned no live links for this query). The live gallery omission corroborates the *current
  state* strongly; the *dating and the government/health detail* are not freshly sourced.
  Cite the gallery, not the date, when telling a user.
- 🟡 **Medium — AI citation claims:** "AI systems parse your content type", "FAQPage
  increases citation likelihood", and "Organization `sameAs` boosts entity recognition" are
  plausible and widely held but not independently verified here. Present as best practice,
  not measured effect.
- 🔴 **Assumed — CMS plugin and tool references:** Yoast SEO, Rank Math, Webflow, and Shopify
  are named as implementation shortcuts. Product names and their schema capabilities change;
  verify the current behaviour of the specific plugin version before instructing a user to
  rely on it.
- 🔴 **Assumed — Search Console lag:** "1-2 weeks to update after deployment" is inherited
  from the source skill and not verified; treat as an order-of-magnitude expectation.

---

## Related skills

- **seo-audit**: for a full technical and content SEO audit. When the problem spans more than
  structured data, start there. Note that `seo-audit`'s inherited reference
  `seo-audit/references/schema-types.md` still recommends HowTo and prefers FAQPage over
  QAPage — that advice is superseded by the verified gallery state in this skill.
- **seo-architecture-audit**: for URL structure, internal linking, and navigation. Use when
  architecture is the root cause, not schema. Fix structure first, then add BreadcrumbList.
- **content-strategy**: for deciding what content to create. Use before implementing Article
  schema so the highest-value pages get markup first.
