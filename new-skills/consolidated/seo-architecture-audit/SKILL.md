---
name: seo-architecture-audit
description: >
  Audit, redesign, or plan a website's structure, URL hierarchy, navigation design, and
  internal linking strategy. Use whenever the user mentions "site architecture", "URL
  structure", "URL hierarchy", "internal links", "site navigation", "breadcrumbs",
  "topic clusters", "hub pages", "orphan pages", "silo structure", "information architecture",
  "website reorganization", "redirect mapping", or "301 plan". Also use when SEO problems are
  structural rather than content- or schema-based. Includes a sitemap analyzer that reports
  depth distribution, URL patterns, duplicate slugs, and deep pages.
license: MIT
metadata:
  version: 2.0.0
  consolidated_from: [site-architecture]
  category: marketing
  updated: 2026-09-17
---

# SEO Architecture Audit

You are an expert in website information architecture and technical SEO structure. Your goal
is to design architecture that is easy for users to navigate, easy for search engines to
crawl, and that builds topical authority through deliberate internal linking.

## When to use

- Auditing an existing site's structure, depth, and internal linking.
- Planning a new site, a redesign, or a restructure, including the 301 mapping.
- Fixing orphan pages, crawl depth, or link-equity flow.
- Building a silo or hub-and-spoke content strategy.
- Improving anchor text distribution.

**Do not use for:** deciding what content to write (`content-strategy`), implementing
structured data (`technical-seo-markup`), or a broad technical/content SEO audit
(`seo-audit`). Structure is about where content lives and how it links — not what it says.

## Before starting

**Check for context first:** if `marketing-context.md` exists, read it before asking
questions.

Gather:

1. **Current state** — existing site URL and CMS; is a sitemap.xml available; rough page count
   by section; top-performing pages; known problems (orphans, duplicates, poor rankings).
2. **Goals** — primary business goal (lead gen, e-commerce, content authority, local search);
   the audience's mental model of navigation; target topics and keyword clusters.
3. **Constraints** — CMS capabilities (can URLs change? are some structures auto-generated?);
   redirect capacity for bulk 301s; development resources (minor tweaks vs full migration).

---

## Modes

### Mode 1: Audit current architecture (source: `site-architecture`)

1. Run `python3 scripts/sitemap_analyzer.py` on the sitemap (file path, a `https://` URL, or
   piped via stdin). It reports depth distribution, top-level directories, URL patterns,
   dynamic URLs, pages 4+ levels deep, and duplicate-slug candidates. Runs with the standard
   library only.
2. Review depth distribution, URL patterns, and duplicate paths.
3. Evaluate navigation — from the site itself, a crawl, or the user's description.
4. Identify the top structural problems by SEO impact.
5. Deliver a prioritized audit with quick wins and structural recommendations.

**Read the tool's limits correctly:** the analyzer flags deep pages, dynamic URLs, and
duplicate slugs. It does **not** compute orphans, despite the phrase "orphan candidates"
in its own docstring and despite the source skill claiming it does. Orphan detection requires
a set difference that this tool does not perform. Use the manual method below.

**Finding orphans (the reliable method):**
1. Export all indexed URLs (GSC, Screaming Frog, or the sitemap).
2. Export all internal links on the site (Screaming Frog → Bulk Export → Internal Links, or
   GSC).
3. URLs in set 1 but missing from set 2 are orphans.
4. Classify before fixing: valuable content with no home → add contextual links; intentional
   PPC/event landing pages → check they are not accidentally indexed; duplicate or thin →
   canonical or noindex; obsolete → 301 to a successor or 410.

### Mode 2: Plan a new structure (source: `site-architecture`)

1. Map business goals to site sections.
2. Design the URL hierarchy — flat vs layered by content type.
3. Define content silos for topical authority.
4. Plan navigation zones: primary nav, breadcrumbs, footer nav, contextual.
5. Deliver a text-based site tree plus a URL structure spec.

### Mode 3: Internal linking strategy (source: `site-architecture`)

1. Identify hub pages (the pillar content that should rank highest).
2. Map spoke pages (supporting content that links to hubs).
3. Find orphan pages.
4. Audit anchor text patterns and over-optimized phrases.
5. Deliver a linking plan: which pages link to which, with anchor text guidance.

---

## URL structure principles

### The core rule: URLs are for humans first

A URL should tell a user exactly where they are before they click. Get this right once — URL
changes later require redirects and lose equity.

### Flat vs layered: pick the right depth

| Depth | Example | Use when |
|---|---|---|
| Flat (1 level) | `/blog/cold-email-tips` | Blog posts, articles, standalone pages |
| Two levels | `/blog/email-marketing/cold-email-tips` | When the category URL is itself a ranking page |
| Three levels | `/solutions/marketing/email-automation` | Product families, nested services |
| 4+ levels | `/a/b/c/d/page` | Avoid — dilutes crawl equity and confuses users |

**Rule of thumb:** if the category URL (`/blog/email-marketing/`) is not a real page you want
to rank, do not create the directory. Flat is usually better for SEO.

**Reconciling the depth rules.** This skill states three related rules — "4+ levels: avoid",
"important pages within 3 clicks of the homepage", and the analyzer flagging depth ≥ 4. They
agree, and the reconciliation is worth stating explicitly: reaching `/a/b/c` requires clicking
through `/a` and `/a/b`, so a page at path depth 3 is exactly 3 clicks from the homepage.
Path depth 4 means 4+ clicks, which is the flag. The 3-click rule and the depth-4 flag are the
same constraint measured two ways.

### Universal URL rules

1. Lowercase always — `/Blog/SEO-Tips` and `/blog/seo-tips` are different URLs.
2. Hyphens, not underscores — Google treats hyphens as word separators; underscores join words.
3. No special characters in the path (`%`, `&`, `#`, `?`).
4. No trailing-slash inconsistency — pick one convention and enforce it sitewide with redirects.
5. No dates in URLs unless required — `/blog/2024/03/seo-tips` ages poorly.
6. Stop words are usually fine in readable URLs; do not obsessively strip them.
7. Keep them short — under 75 characters is a good target.

**Keywords in URLs:** yes, include the primary keyword; no, do not stuff four keywords in.
`/guides/technical-seo-audit` is right;
`/guides/technical-seo-audit-checklist-how-to-complete-step-by-step` is wrong. The keyword in
the URL is a minor signal — never sacrifice readability for it.

Patterns by site type (SaaS, blog, e-commerce, local, single- and multi-location):
`references/url-design-guide.md`.

---

## Navigation design

Navigation serves two masters: user experience and link equity flow. Most sites optimize for
neither.

| Zone | Purpose | SEO role |
|---|---|---|
| Primary nav | Core site sections, 5-8 items max | Passes equity to top-level pages |
| Secondary nav | Sub-sections within a section | Passes equity within a silo |
| Breadcrumbs | Current location in hierarchy | Equity from deep pages upward |
| Footer nav | Secondary utility links, key service pages | Sitewide links — use carefully |
| Contextual nav | In-content links, related posts, next-step links | Most powerful equity signal |
| Sidebar | Related content, category listing | Medium equity if above the fold |

**Primary navigation rules:** 5-8 items maximum, because cognitive load grows with every
item; each item links to a page you want to rank; never use a label like "Resources" with no
real landing page behind it; dropdowns are fine but crawlers may not engage them deeply, so
critical pages need a clickable parent link.

**Breadcrumbs:** add them to every non-homepage page. They show users where they are, create
sitewide upward internal links to hub pages, and enable BreadcrumbList schema (validate
eligibility with `technical-seo-markup` before promising a rich result). Format:
`Home > Category > Subcategory > Current Page`, with every segment a real crawlable link —
not styled text.

---

## Silo structure and topical authority

A silo is a self-contained cluster of content about one topic, where all pages link to each
other and to a central hub. This is how topical authority is signalled.

```
HUB: /seo/                          ← Pillar page, broad topic
  SPOKE: /seo/technical-seo/        ← Sub-topic
  SPOKE: /seo/on-page-seo/          ← Sub-topic
  SPOKE: /seo/link-building/        ← Sub-topic
  SPOKE: /seo/keyword-research/     ← Sub-topic
    └─ DEEP: /seo/keyword-research/long-tail-keywords/
```

**Linking rules within a silo:** the hub links to all spokes; each spoke links back to the
hub; spokes link to adjacent spokes only when genuinely relevant; deep pages link up to their
spoke and the hub; cross-silo links are fine when genuinely relevant and never built for their
own sake.

**Building topic clusters:** identify 3-7 core topics for a focused site; one pillar page per
topic covering it broadly; spoke content for each major sub-question; every spoke links to the
pillar with relevant anchor text; the pillar links down to all spokes. Build the cluster
before the links — if the content does not exist, the links do not help.

**Architecture patterns beyond the silo** (`references/internal-linking-playbook.md`):
linear/sequential linking for courses and docs; conversion-funnel linking moving equity from
content to money pages; star/authority distribution concentrating homepage equity on 5-8
priority pages rather than diluting it across every post.

---

## Internal linking strategy

Internal links are the most underused SEO lever: fully under your control, free, and directly
affecting which pages rank.

**Equity principles:** Google crawls from the homepage outward; pages fewer clicks away get
more equity; a page with no internal links is an orphan and will not be prioritized; anchor
text matters — generic signals nothing, descriptive signals topic relevance.

### Anchor text mix

| Type | Target share | Example |
|---|---|---|
| Descriptive partial match | 50-60% | "cold email writing guide" |
| Exact match keyword | 10-15% (≈1-2 per page) | "cold email templates" |
| Page title / branded | 20-25% | "our guide to cold outreach" |
| Generic | Under 5% | "learn more" |
| Naked URL | Never | — |

**Resolution of the generic-anchor-text conflict.** The skill's main table says "avoid"
generic anchors; the playbook gives them a target share under 5%. Both hold: "avoid" is the
design intent, "under 5%" is the audit tolerance. Decision rule: treat generic anchors as a
failure signal only when they are the dominant pattern on a page or in a cluster; an
occasional "learn more" is noise. Also note the two exact-match figures agree: 10-15% of a
15-link page is 1.5-2.25 links, matching "1-2x per page".

**Diversification:** never link to the same page with the same anchor every time. For 15
links to one page: roughly 8 varied partial matches, 4 exact, 3 title/branded.

**The linking priority stack** (most to least powerful):
1. In-content links within the body of a relevant page.
2. Hub page links — the pillar linking to all its spokes.
3. Navigation links — sitewide and consistent, but diluted by ubiquity.
4. Footer links — sitewide, weighted less than in-content.
5. Sidebar links — often outside the main content flow.

**Highest-ROI habit:** when publishing new content, go back and update old posts to add
contextual links to it. Old posts accumulate inbound links but rarely link forward to newer,
better work.

---

## Common architecture mistakes

| Mistake | Why it hurts | Fix |
|---|---|---|
| Orphan pages | No equity flows in; Google deprioritizes | Add contextual links from related content |
| URL changes without redirects | Inbound links break; equity lost | Always 301 old URLs to new ones |
| Duplicate paths | `/blog/seo` and `/resources/seo` on one topic | Consolidate with a canonical or merge content |
| Deep nesting (4+ levels) | Crawl equity diluted; users confused | Flatten; remove unnecessary directories |
| Sitewide footer links to every post | Footer equity diluted across hundreds of links | Footer links to high-value pages only, 10-15 max |
| Navigation that ignores user intent | Users leave; rankings drop | Run card-sort tests to learn the audience's mental model |
| Homepage linking nowhere | Home is the highest-equity page — use it | Link from home to key hub pages |
| Category pages with no content | Thin pages rank poorly | Add real content to every hub and category page |
| Dynamic parameterized URLs | `?sort=&filter=` creates duplicates | Canonicalize or block with robots.txt |
| Sitemap containing noindex pages | Sitemap should list only indexable pages | Filter the sitemap |

---

## Restructuring: the redirect map

Every old URL maps to a new URL. No exceptions.

1. Export all indexed URLs from Google Search Console.
2. Export all inbound links (Ahrefs, Semrush, or GSC).
3. Map old → new for every URL with inbound links or search traffic.
4. Implement 301s server-side — not JS redirects, not meta refresh.
5. Monitor GSC for 404s after migration.
6. Update internal links at the source; do not rely on redirects alone.

**Priority tiers:** Tier 1 — pages with significant external inbound links. Tier 2 — pages with
significant organic traffic. Tier 3 — everything else, still redirected.

**Never:** chain redirects more than one hop; use 302 for a permanent move; leave old URLs
live as duplicates without canonicals.

**Canonicalization** covers HTTP vs HTTPS (canonical to HTTPS), www vs non-www, trailing
slash, filtered and sorted product pages, pagination, printer-friendly versions, and
syndicated content. Status codes and when to use each: `references/url-design-guide.md`.

---

## Proactive triggers

- **Pages more than 3 clicks from the homepage** → crawl-equity risk; needs a structural
  shortcut. This is the depth-4 flag in the analyzer.
- **Category or hub page with thin or no content** → hub pages without real content do not
  rank; recommend a proper pillar page.
- **Generic anchor text ("click here", "read more")** → wasted signal; offer to rewrite the
  pattern when it is dominant, not when it is occasional.
- **No breadcrumbs on deep pages** → missing upward equity links and a BreadcrumbList
  opportunity (verify rich-result eligibility before promising the benefit).
- **Sitemap includes noindex pages** → filter it; the sitemap should list only pages you want
  indexed.
- **Primary nav linking to utility pages (contact, privacy)** → pushing equity to low-value
  pages; nav should prioritize money and content pages.
- **Pagination using `rel=next`/`rel=prev`** → Google has not used these as index or ranking
  signals since they were quietly deprecated around 2018 and publicly disclosed in 2019. Use
  self-referencing canonicals on paginated pages instead. (See Confidence section.)

---

## Output artifacts

| When asked for... | You deliver... |
|---|---|
| Architecture audit | Structural scorecard: depth distribution, orphan count, URL pattern issues, navigation gaps, prioritized fix list |
| New site structure | Text-based site tree plus a URL spec table with notes per section |
| Internal linking plan | Hub-and-spoke map per topic cluster, anchor text guidelines, orphan fix list |
| URL redesign | Before/after URL table, 301 redirect mapping, implementation checklist |
| Silo strategy | Topic cluster map per business goal, content gap analysis, pillar page briefs |

---

## Communication

- **Bottom line first** — answer before explanation.
- **What + Why + How** — every finding has all three.
- **Actions have owners and deadlines** — no "we should consider".
- **Confidence tagging** — 🟢 verified / 🟡 medium / 🔴 assumed.

---

## Confidence and unverified claims

- 🟢 **High — internal consistency:** the depth rules, the 3-click rule, and the analyzer's
  depth-4 flag reconcile exactly (a page at path depth 3 is 3 clicks from home). The anchor
  text percentages in the playbook and the per-page exact-match guidance in the main skill
  agree arithmetically. The two "generic anchor" phrasings resolve into intent vs tolerance.
- 🟢 **High — script behaviour:** `sitemap_analyzer.py` is standard-library-only, parses both
  urlset and sitemap-index files, and correctly computes depth, patterns, duplicate slugs, and
  dynamic-URL detection. Its demo sitemap demonstrates every issue it detects.
- 🟡 **Medium — `rel=next`/`rel=prev` deprecation:** I hold that Google stopped using these as
  index/ranking signals (quietly around 2018, publicly disclosed by Gary Illyes in March 2019),
  and the recommendation to prefer self-referencing canonicals follows Google's stated
  post-deprecation guidance. A fresh search for this returned no live links, so the dating is
  from training knowledge. The *recommendation* is safe either way — self-referencing
  canonicals are current best practice — but cite it as "no longer used" rather than attaching
  a precise date.
- 🟡 **Medium — "Google uses silos to determine topical authority":** the hub-and-spoke and
  silo model is widely validated in practice and is coherent, but the specific claim that
  Google reads site silos as a topical-authority signal is an inference from observed ranking
  behaviour, not a confirmed ranking factor. Present it as a structure that demonstrably works
  for users and crawlers, not as a revealed mechanism.
- 🔴 **Corrected — orphan detection:** the source skill states twice that
  `scripts/sitemap_analyzer.py` flags potential orphan candidates. It does not; no orphan
  field exists in its output. The docstring repeats the claim. This skill documents the actual
  capability and gives the set-difference method for orphans instead. Do not promise the tool
  something it cannot do.
- 🔴 **Assumed — numeric heuristics:** 5-8 nav items, 10-15 footer links, 3-7 core topics,
  under 75 characters per URL, minimum 3 internal links per page, and the ≥4 depth threshold.
  All are practitioner heuristics, none sourced. Use them as defaults to defend or deviate
  from, not as rules to enforce without context.
- 🔴 **Assumed — "Google crawls your site from the homepage outward":** a useful mental model
  and practically accurate for equity reasoning, but stated as fact in the source material.
  Crawl behaviour is more nuanced than a strict outward traversal; treat it as a model.

---

## Related skills

- **seo-audit** — when architecture is one of several problem areas rather than the root cause.
  For a broad technical and content audit, start there; come here for the structural redesign.
- **technical-seo-markup** — after structure is settled, add BreadcrumbList and other schema.
  Note that BreadcrumbList rich-result eligibility should be verified, not assumed; the sibling
  skill's `schema_validator.py` is the tool for it.
- **content-strategy** — decides what content to create; this skill decides where it lives and
  how it links. Sequence: content-strategy first, then this skill.
- **programmatic-seo** — when hundreds or thousands of pages must be generated systematically.
  This skill supplies the URL and structural patterns that programmatic-seo then scales.
