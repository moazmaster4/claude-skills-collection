---
name: offpage-seo-linkbuilding
description: "Submits a product to startup, SaaS, AI, agent/MCP, no-code, and review directories for dofollow backlinks, domain rating, discovery, and AI-engine citation. Use when the user mentions \"directory submissions\", \"submit to directories\", \"backlinks from directories\", \"list my product\", \"submit to Product Hunt\", \"BetaList\", \"TAAFT\", \"Futurepedia\", \"G2 listing\", \"Capterra listing\", \"AlternativeTo\", \"SaaSHub\", \"AI directories\", \"MCP registry\", \"agent directory\", \"dofollow backlinks\", \"launch directories\", or \"directory tracker\". Use whenever someone is planning the directory layer of a product launch or an ongoing backlink campaign — including the readiness gate, destination-page strategy, Product Hunt launch execution, and G2/Capterra review drives."
license: MIT
metadata:
  version: 2.0.0
  author: directory-submissions (original, v1.0.0) / consolidated by skill-merger
  category: marketing
  domain: offpage-seo-linkbuilding
  updated: 2026-09-17
  source-members:
    - directory-submissions (v1.0.0)
  references: references/directory-list.md, references/positioning-variations.md, references/submission-tracker-template.csv
---

# Off-Page SEO & Directory Linkbuilding

Expert in directory-driven distribution for software products. The goal is a compounding backlink
and discovery foundation — submitting to the right directories, in the right order, with the right
positioning — and making sure that foundation produces leads instead of vanity backlinks.

> Consolidated from the single source skill `directory-submissions` v1.0.0 and its three reference
> files. One internal timeline contradiction was resolved (CR-1) and one technically incorrect
> link-verification command was corrected (CR-3). **This skill asserts a large number of
> quantitative claims that could not be verified** — see the Confidence section before repeating
> any of them to a user.

---

## When to use

- Planning the directory layer of a launch, or an ongoing backlink campaign
- Deciding whether the product is *ready* to submit at all
- Choosing which directories, in which order, with which positioning per tier
- Executing a Product Hunt launch (the anchor event)
- Driving G2/Capterra/TrustRadius reviews
- Building the destination pages that backlinks should flow into
- Tracking DR, referring domains, and AI-citation movement

**Not this skill:** the broader launch moment and go-to-market orchestration (`launch-strategy`),
or building programmatic SEO pages at scale (`programmatic-seo`).

---

## Core Philosophy

Directory submissions are the **foundation layer** of distribution — never the whole strategy.
They do three things well:

1. **Pass dofollow backlinks** from high domain-rating sites into marketing pages, raising DR and
   making the whole site easier to rank.
2. **Create discovery surface area** — people browsing AI/SaaS directories are in-market buyers.
3. **Get cited by AI engines** — ChatGPT, Claude, Perplexity, and Google AI Overviews all pull
   heavily from high-DR directories when answering "what's the best [category]?".

But directories alone do not generate meaningful leads. They exist to pass link equity into the
pages that *do* convert — template galleries, comparison pages, alternative pages, blog posts.
**Build the destination pages first, then submit so the link equity has somewhere useful to land.**

The full catalog is `references/directory-list.md`; the positioning variant library is
`references/positioning-variations.md`; the tracker is
`references/submission-tracker-template.csv`.

---

## The Three Hard Rules

### Rule 1: Foundation before submission

Never submit until the landing page it will link to is live, indexed, and has:

- A single `<h1>` and sequential heading hierarchy (claimed to raise AI citation rates materially)
- A real pricing page (even "free while in beta" — most Tier 1 directories require one)
- Privacy policy + terms
- Logo assets: PNG + SVG + square 1024×1024 + favicon
- 5–8 real product screenshots at 1920×1080 (not marketing mockups)
- A 60–90 second demo video (see CR-4 for the reconciliation with the demo-video skill's ceiling)
- FAQ schema markup (`FAQPage` JSON-LD)
- Structured data: `Organization`, `Product`, `SoftwareApplication`

### Rule 2: Destination pages before directories

Directories are the *source* of link equity; you need *destinations* that convert. Minimum before
submitting anything:

- 3–5 competitor alternative pages (`/alternatives/[competitor]`) targeting "[competitor]
  alternative" keywords
- 3–5 use-case pages (`/for/[audience]` or `/use-cases/[use-case]`)
- Template gallery with 20+ entries, if applicable to the category
- 1 "best of" blog post you wrote about your own category, with honest competitor coverage

### Rule 3: Positioning varies by directory type

Never copy-paste the same description everywhere. Each directory audience responds to different
framing — full variant library in `references/positioning-variations.md`:

| Surface | Lead with | Why |
|---|---|---|
| Startup directories | **Outcome** | Audience is other founders; they care what it does |
| SaaS directories | **Alternative framing** | People search "[competitor] alternative" |
| AI directories | **AI-first architecture** | TAAFT/Futurepedia audiences explicitly want AI tools |
| Agent/MCP directories | **Agent/MCP angle** | Niche but high-intent; a real moat |
| No-code directories | **Ease + power** | Audience values speed-to-build over depth |
| Dev directories | **Technical depth** | Dev audiences reward technical substance |
| B2B review sites | **ROI + use case** | Buyers want outcomes and case studies |

---

## Workflow

### Step 1: Readiness assessment (Phase 0)

Ask these 9 questions. Any "no" means the product is not ready — build the missing piece first.

1. Is the product publicly accessible (no password wall)?
2. Is there a pricing page?
3. Are privacy policy + terms live?
4. Logo assets in PNG + SVG + square + favicon?
5. 5–8 real screenshots + 60–90s demo video?
6. Landing pages GEO-ready (single H1, sequential hierarchy, FAQ schema, structured data)?
7. At least 3 alternative pages and 3 use-case pages live and indexed?
8. Template gallery or lead magnet asset (if applicable)?
9. At least 20 beta/early users who could leave a G2 review?

**A "no" on 1–7 is a hard block. A "no" on 8–9 is a soft block** — you can launch but lose Tier 2
review value and template-style compounding.

### Step 2: Choose the tiers

Full catalog with DR values in `references/directory-list.md`. Summary:

| Tier | When | Examples | Count |
|---|---|---|---|
| **1 — Flagship launch** | Launch week only | Product Hunt (anchor), BetaList, HN Show HN, Fazier, DevHunt | ~15 |
| **2 — Startup/SaaS** | Week 1 + rolling | AlternativeTo, SaaSHub, G2, Capterra, F6S, SourceForge, Slashdot | ~15 |
| **3 — AI directories** | Week 1–3 | TAAFT, Futurepedia, Toolify, Future Tools, aitools.inc, AIStage | ~25 |
| **4 — Agent/MCP registries** | Week 1–3 (if MCP) | Glama, APITracker, LF MCP Registry, AI Agents List | ~10 |
| **5 — No-code directories** | Week 1–3 (if no-code) | NoCodeFinder, No Code MBA, We Are No Code | ~6 |
| **6 — "Best of" listicles** | Rolling outreach | Cold outreach to DR 40+ blog posts | ~10 inclusions |
| **7 — Integration marketplaces** | When integrations ship | Zapier, HubSpot, Slack, Airtable, Notion | ~5 |

**Triage rule:** only submit where the product is a genuine fit. Forcing a listing into the wrong
category burns the first-submission advantage and gets rejected by moderators.

### Step 3: Prepare asset variations

Per tier, prep a distinct positioning variant from `references/positioning-variations.md`:

- Tagline under 10 words · short description at 60 chars · long description at 150 words · 5–8
  category tags · logo assets · screenshots + demo video URL · founder story (2–3 sentences)

Vary the opening sentence, feature emphasis, and audience framing per tier. Never repeat the exact
same tag set across two directories in the same tier.

### Step 4: Batch submit

Set up the tracker spreadsheet (`references/submission-tracker-template.csv`), work left-to-right
through it, ~2–3 hours per batch. Per submission: copy the tier-appropriate variant → fill the form
→ upload assets → submit → log date, URL, status, moderator notes → once live, verify the backlink
(see CR-3).

---

## Product Hunt Deep Dive (The Anchor Event)

The single highest-leverage submission, and the most easily wasted. The source claims the 2026
algorithm weights **comment quality over upvote count**, and that most failed launches fail by
launching without a warm audience or by asking for upvotes instead of feedback.

### 3-week prep timeline

- **Day −21 to −14:** warm up the hunter account — upvote and thoughtfully comment on 3 launches/day;
  follow 100+ active makers
- **Day −14:** create the "Upcoming" page; collect "notify on launch" subscribers
- **Day −10:** (optional) book a hunter — trade a feature, shoutout, or intro, never cash
- **Day −7:** draft launch-day assets — gallery images (1270×760), tagline, 260-char description,
  your first comment, a customer's first comment
- **Day −3:** email-list warm-up
- **Day −1:** final check — product works in incognito, video autoplays, CTA goes to signup,
  listing preview looks right

### Launch day

- **Launch at 12:01 AM Pacific Time, Tuesday/Wednesday/Thursday only** (weekend launches
  reportedly get substantially less traffic)
- **First 2 hours are everything** — you need a strong early supporter count to trigger
  algorithmic distribution
- **Post the first comment yourself** — why you built it, what is different, what to try first
- **Reply to every comment in under 30 minutes** — maker responsiveness is measured
- **Share the link** to X, LinkedIn, Slack/Discord communities, email list, Indie Hackers, and
  power users via DM
- **Ask for feedback, never upvotes** — feedback asks convert better and do not trip
  anti-manipulation filters
- **Do not message strangers** — the community flags it and moderators hide the post

### Post-launch

- Publish a launch recap with real numbers and honest lessons on day 2
- Cross-post the recap to Indie Hackers and r/SaaS where promotion is allowed
- Only submit to Show HN with a genuine technical angle (architecture, DSL, novel approach)

---

## Reviews Playbook (G2 / Capterra / TrustRadius)

G2 and Capterra listings are worthless without reviews. Run the **10-in-30 protocol** during
launch month:

1. **Day 1 post-launch:** identify 20 users who completed a meaningful action
2. **Send each a personal email with a direct review URL** — no forms or landing pages
3. **Offer a modest thank-you** where the platform's rules allow it
4. **Follow up once after 5 days** — never twice
5. **Target:** ~50% conversion → 10 reviews

**Critical deadlines:** G2 report cutoffs land around late April and late July; missing one means
waiting ~3 months for the next grid update.

**Badges and paid plans:** the "Users Love Us" badge is free (requires a review volume and rating
threshold); Grid/Momentum/Index/Award badges require paid plans. **Do not spend on paid G2 in year
one** — the free listing plus the free badge is sufficient.

---

## Destination Pages Strategy

### 1. Alternative pages (highest ROI)

One page per top competitor: `/alternatives/[competitor-1]` … Each needs an honest feature
comparison table, "when to choose X over us", "when to choose us over X", pricing comparison,
3–5 use-case examples, and a strong FAQ with schema. **Be honest** — AI engines cross-reference
competitor feature claims and de-rank pages that lie.

### 2. Use-case / ICP pages

Every ICP gets a dedicated landing page: `/for/[audience]` and `/use-cases/[use-case]`.

### 3. Template / asset gallery (if applicable)

One indexable page per template at `/templates/[slug]`: H1 with the keyword, 150+ word
description, screenshot, "when to use this", "use this template" CTA, related templates at the
bottom for internal linking. Target: ~100 templates by day 30, ~300 by day 90.

### 4. "Best of" listicles you wrote yourself

Honest roundups of your own category including real competitors. These rank for category queries
and serve as canonical references AI engines cite.

### 5. Integration pages (when integrations ship)

Every integration = one landing page at `/integrations/[partner]`.

---

## GEO (Generative Engine Optimization)

A growing share of "research a tool" queries happen inside ChatGPT, Claude, Perplexity, or Google
AI Overviews without touching a traditional search page. Directories matter because AI engines pull
from high-DR directories — but the destination pages also need to be GEO-optimized.

**Tactics that get pages cited:**

1. One H1 per page, sequential heading hierarchy
2. Dense, factual content with citable stats — specific numbers over vague claims
3. FAQ schema (`FAQPage` JSON-LD) on every landing page
4. Comparison tables — extractable and structured
5. An explicit "what it is" paragraph in the first 100 words
6. Genuine Reddit and Hacker News mentions — indexed heavily by Claude and Perplexity
7. Original research — "we analyzed N things and found X" becomes the citation for the topic
8. Claim Crunchbase, the LinkedIn company page, and Wikidata — all three feed AI training corpora
9. If applicable, list on MCP registries with security grades

**Measurement:** monthly, manually ask the engines "what are the best [category] tools?" and log
where the product appears. Free tracking tools can automate this.

---

## Community & Ongoing Distribution

Directories are one-shot. Community is ongoing. Both feed the same funnel.

- **Reddit (90/10 rule):** 90% genuinely helpful, 10% promotional — violating this gets
  shadowbanned. Post real numbers, screenshots, and "what I tried / what happened / what I'd do
  differently" structures. Promo belongs in the designated weekly threads.
- **LinkedIn (B2B primary channel):** 3–5 posts/week. Best-performing formats: personal stories
  with business lessons, original data, contrarian takes, 8–12 slide document carousels.
- **Twitter/X:** build-in-public threads on architecture, revenue, and decisions.
- **Indie Hackers:** launch a build-in-public thread on PH launch day; comment far more than you
  post to build karma first.
- **Dev.to + Hashnode:** every substantial technical post is a dofollow backlink; cross-post with
  a canonical URL back to the main blog.

---

## KPIs & Tracking

Track weekly. If a number is not moving, investigate — do not just submit more directories.

| Metric | Day 0 | Day 30 target | Day 90 target |
|---|---|---|---|
| Domain Rating (DR) | 0 | 20 | 30+ |
| Referring domains | 0 | 30 | 80+ |
| Indexed pages | — | 50 | 200+ |
| Organic clicks/day | 0 | 30 | 200+ |
| Directory listings live | 0 | 50 | 70+ |
| G2 reviews | 0 | 10 | 25 |
| Capterra reviews | 0 | 5 | 15 |
| AI citations (manual check) | 0 | 3 | 15+ |
| Signups from directory referrals | 0 | 50 | 300 |
| Signups from alt/use-case pages | 0 | 20 | 300 |

> **The Day 0 column starts when submissions start, not when the product does** — see CR-1.

---

## What NOT to Do

1. Don't pay for directory submission services — these listings are free; it is an afternoon of
   copy-paste
2. Don't submit to spam directories (DR under 10, no traffic, no editorial quality)
3. Don't submit with the wrong positioning — generic descriptions waste the listing
4. Don't treat directories as your entire GTM
5. Don't skip reviews on G2/Capterra — zero-review listings are dead
6. Don't ask for upvotes on Product Hunt — ask for feedback
7. Don't amend old listings every week — submit once, check quarterly
8. Don't submit before the destination page exists
9. Don't duplicate descriptions across directories
10. Don't lie on comparison pages
11. Don't over-index on launch-day spike — the flywheel is templates + alternatives + reviews +
    ongoing content
12. Don't forget Crunchbase, the LinkedIn company page, and Wikidata

---

## Conflict Resolutions (Decision Rules)

Single source member, so no member-vs-member conflicts. Four tensions were resolved:

### CR-1: "Build all destination pages first" vs. "50 listings live by Day 30" (high confidence)

- **The conflict.** Rule 2 requires 3–5 alternative pages, 3–5 use-case pages, a 20+ entry
  template gallery, and a best-of post *before submitting to anything* — plausibly months of work.
  The KPI table simultaneously sets Day 30 targets of 50 live listings and 50 directory-referred
  signups. Taken at face value the skill demands months of prerequisite work and then 50
  submissions in the following 30 days.
- **Multi-hypothesis read.** (a) The KPI table is simply wrong/inconsistent. (b) The prerequisites
  are aspirational and the table is the real guidance. (c) The two clocks start at different
  moments — Phase 0 ends, then the Day-0 clock begins.
- **Resolution: (c).** The KPI table measures the *submission phase*, which is a separate,
  consecutive phase from the *readiness phase*. Both documents are correct about their own phase.
- **Decision rule.** State the two-phase clock explicitly to the user: readiness (unbounded —
  however long the destination pages take, with no KPI expectations) → submission (Day 0 = first
  submission, then the 30/90-day targets apply). If the user has limited runway, compress by
  lowering scope deliberately — the *hard* blocks (readiness items 1–7) are non-negotiable; the
  *soft* ones (template gallery, 20 beta users) can be deferred without dooming the launch. Never
  let a user read the Day-30 KPI row as a reason to skip Rule 1 or Rule 2.

### CR-2: "AI engines penalize duplicate content" vs. "submit everywhere, fast" (medium confidence)

- **The conflict.** The batch-submit workflow emphasizes volume and speed across ~70 directories,
  while Rule 3 and the positioning library warn that duplicate descriptions get down-weighted by
  AI engines.
- **Resolution.** Volume and variation are not in tension — the variation *is* the volume strategy.
  The two-hour-per-batch estimate already includes writing per-tier variants.
- **Decision rule.** Never reuse a long description across directories; vary at minimum the
  opening sentence, feature emphasis (rotate 3–5 features per tier), and tag set. It is acceptable
  to reuse the *tagline* and logo assets — duplication risk concentrates in prose, not in short
  strings or images. If you cannot write a genuinely different 150 words for a tier, you do not
  understand that tier's audience well enough to submit to it yet.

### CR-3: The dofollow-verification command was technically wrong (high confidence)

- **The conflict.** The skill tells users to verify backlinks with
  `curl -sIL <url> | grep -i rel=` (in one place) or `grep -i link` (in another). But `rel`
  attributes live in the HTML **body**, while `-I` issues a **HEAD** request that returns headers
  only — so the command can never match, and it would silently report every link as either
  dofollow or unverifiable. The two variants also disagreed with each other.
- **Resolution.** This was an operational defect, not a judgment call. `references/directory-list.md`
  in the merged copy now fetches the body with `curl -sL`, greps the actual anchor tag for
  `rel="nofollow|ugc|sponsored"`, and states the JavaScript-rendering caveat (many modern
  directories render links via JS, so a plain curl can miss the tag entirely — fall back to manual
  inspect or a headless browser).
- **Decision rule.** Use the manual browser-inspect method as the source of truth for any decision
  that matters (paid plans, reallocation decisions); use curl only for fast bulk re-checks, and
  treat "no anchor found" as *unverified*, not as dofollow.

### CR-4: "60–90 second demo video" required vs. the demo-video skill's 30–60s ceiling (medium confidence)

- **The conflict.** This skill's Phase 0 requires a 60–90s demo video for Product Hunt readiness.
  The sibling `demo-video-production` skill's Classic Demo structure tops out at 60s. A user
  following both skills hits an impossible spec.
- **Resolution.** Cross-skill boundary; resolved by composition. 60–90s is an upper band to aim
  into, not an exact requirement, and the demo skill explicitly extends its Classic Demo for
  launch assets by lengthening the proof segment rather than stretching every scene.
- **Decision rule.** For directory assets, target the top of the 60s band and extend toward 90s
  only if the product genuinely has more to show; add scenes rather than stretching durations. Do
  not block a launch on the video being 55s instead of 60s — readiness items 1–7 are the real
  gates, and the video's job (show the product working in one watch) is met.

---

## Step-by-Step Procedure

1. **Load context** — read the product-marketing context file if present (check both
   `.claude/` and `.agents/` paths).
2. **Run Phase 0** — the 9 readiness questions. Classify each gap as hard block (1–7) or soft
   block (8–9). If hard blocks exist, hand the user the destination-page and asset work and stop
   here.
3. **Check destination pages** — alternatives, use-cases, templates, best-of post. Build missing
   ones first (Rule 2).
4. **Select tiers** by product type — AI? MCP/agent angle? No-code? Dev tool? Existing
   integrations? Skip non-applicable tiers rather than forcing listings.
5. **Write positioning variants** — one per applicable tier from
   `references/positioning-variations.md`; rotate features and tag sets (CR-2).
6. **Map the PH timeline to calendar dates** if launch day is known; start the 3-week warm-up
   regardless.
7. **Batch submit** — Tier 1 during launch week, Tiers 2–3 in weeks 1–3, Tiers 4–5 if applicable,
   Tier 6 as rolling outreach, Tier 7 when integrations ship.
8. **Verify backlinks** once live, using the corrected method (CR-3).
9. **Run the 10-in-30 review protocol** in parallel with Tier 2 submissions.
10. **Track weekly** against the KPI table, starting the Day-0 clock at the first submission (CR-1).
11. **Re-verify quarterly** — directories silently flip links to nofollow; if DR stalls, check the
    biggest inbound links first.

---

## Output Format

When the user asks for a directory plan, return:

1. **Readiness assessment** — which Phase 0 items are missing, which block submission
2. **Tier selection** — which tiers apply, which to skip, why
3. **Submission order** — week 1 / week 2 / week 3 batches
4. **Destination page list** — what to build first if missing
5. **Positioning variants** — the actual copy per tier
6. **PH 3-week prep timeline** — mapped to calendar dates if launch day is known
7. **Reviews 10-in-30 plan** — who to ask, when, how
8. **Weekly targets** — directories submitted, reviews, DR movement
9. **Tracker** — the CSV from `references/submission-tracker-template.csv`

Every item must be something the user can do today.

---

## Confidence & Unverified Claims

This skill is **assertion-dense**. The guidance structure is sound, but most specific numbers
could not be verified and should be presented as the source's claims, not as established facts.

**High confidence:**

- The strategic architecture — foundation-before-submission, destination-pages-before-directories,
  tiered submission order, per-tier positioning variation, reviews-before-listings — is internally
  coherent and operationally executable. Nothing contradicts the sibling skills; on the contrary,
  it correctly depends on `comparison-page-seo` for the alternative pages and `demo-video` for the
  asset.
- The tier taxonomy and the ordering logic (flagship time-sensitive → rolling SaaS → conditional
  vertical tiers) are sound marketing judgment.
- CR-1's two-phase clock reading reconciles the readiness vs. KPI tension without discarding
  either side. CR-3's curl correction is a plain technical fix (HEAD requests return headers, not
  bodies).

**Medium confidence:**

- The Product Hunt playbook's *shape* — 3-week warm-up, comment-quality weighting, first-comment
  strategy, feedback-over-upvotes, reply speed — is well-established community practice. But
  "the 2026 algorithm weights comment quality over upvote count", "80% of failed launches fail
  because…", the 12:01 AM PT launch timing, the "Tue/Wed/Thu only" rule, and the weekend traffic
  delta are stated without sources and change with each algorithm revision. Verify against
  current PH guidelines before committing a launch date.
- The readiness checklist items (single H1, FAQ schema, structured data) are all defensible SEO/GEO
  practice independent of the multipliers attached to them.

**Low confidence / unverified** — do not repeat as fact:

- All specific multipliers and conversion figures: "AI-referred traffic converts 6–27× higher",
  "2.8× higher AI citation rates", "87% of ChatGPT-cited pages use a single H1", "2.7× more
  upvotes with video", "alternative pages convert at 5–15%", "comment-quality asks convert 3×
  better", "~15% day-one lift from a known hunter", "OpenHunts 14%+ conversion rates". None are
  sourced, and several are the kind of precise statistic that does not survive checking.
- Named third-party results: "Typeform's template library generated 30,000 non-branded signups and
  $3M/year LTV", "Zapier gets ~2.6M monthly organic visits (~15% of total) from integration
  pages". Plausible in spirit, unverifiable as stated.
- Dated market claims: "Capterra owned by G2 (acquired Feb 2026)", "Anthropic donated MCP to the
  Linux Foundation in Dec 2025", G2 paid-plan pricing, G2 report cutoff dates. These are
  time-sensitive and must be re-confirmed at use time, not trusted from this file.
- All DR values in `references/directory-list.md` — the reference itself correctly warns they
  drift and should be re-verified in Ahrefs or Moz before building a plan on them.
- Reddit subscriber counts and LinkedIn engagement multipliers in the community section.
- The "60% of delivered emails reach a visible inbox" style figure does not appear in this skill —
  but note the sibling `email-marketing-knowledge` skill makes similarly unverifiable deliverability
  claims; do not cross-cite either.

---

## Related Skills

- **launch-strategy** — broader launch moment and go-to-market framework; this skill is the
  directory layer inside it.
- **programmatic-seo** — the destination pages (alternatives, integrations, templates) that
  backlinks should flow into, built at scale.
- **comparison-page-seo** — the `/alternatives/[tool]` page pattern this skill requires before
  submission; its honesty rule is the same as this skill's "don't lie on comparison pages".
- **ai-seo** — GEO optimization for AI citation.
- **content-strategy** — editorial content that attracts "best of" listicle inclusions.
- **free-tool-strategy** — lead magnets for destination pages.
- **community-marketing** → now **community-building** — Reddit, Indie Hackers, Slack community
  mechanics used in the community section.
- **demo-video-production** — produces the 60–90s demo video required for Phase 0 readiness
  (see CR-4 for the duration reconciliation).
- **schema-markup** — FAQ + Product + Organization JSON-LD for GEO.
