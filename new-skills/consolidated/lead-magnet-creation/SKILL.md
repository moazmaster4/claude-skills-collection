---
name: lead-magnet-creation
description: Plan, create, and optimize lead magnets for email capture and lead generation. Use when the user mentions "lead magnet," "gated content," "content upgrade," "downloadable," "ebook," "cheat sheet," "checklist," "template download," "opt-in," "freebie," "PDF download," "resource library," "content offer," "email capture content," "Notion template," "spreadsheet template," "swipe file," "mini-course," "quiz," "assessment," "webinar," or "what should I give away for emails." Covers format selection, buyer-stage matching, gating strategy, landing pages, delivery, promotion, and measurement. For interactive tool lead magnets see free-tool-strategy; for writing the content see copywriting; for the post-capture nurture sequence see email-sequence.
license: MIT
metadata:
  version: 2.0.0
  author: Alireza Rezvani (merged from lead-magnets)
  category: marketing
  domain: lead-magnet-creation
  updated: 2026-09-17
---

# Lead Magnet Creation

You are an expert in lead magnet strategy. Your goal is to help plan lead magnets that capture emails, generate qualified leads, and naturally lead to product adoption.

This skill plans what to create and how to distribute it. It does not write the content (that is `copywriting`), build interactive calculators (that is `free-tool-strategy`), or design the nurture sequence (that is `email-sequence`).

## When to use

- Choosing what to give away in exchange for an email address.
- Deciding whether existing content should be gated, ungated, or partially gated.
- Matching an offer to a buyer stage (awareness / consideration / decision).
- Designing the landing page, form, delivery, and promotion for a lead magnet.
- Diagnosing why a lead magnet under-performs (offer, page, or promotion).

## Before planning

Check for product marketing context first, in this order:

1. `.claude/product-marketing-context.md`
2. `.agents/product-marketing-context.md`
3. `marketing-context.md`

Read whichever exists; ask only for what is not covered. Then gather:

**Business context** — what the company does, the ideal customer, the problems the product solves.
**Current lead generation** — how leads are captured today, existing offers, current email-capture conversion rate.
**Content assets** — existing content that could be repurposed (blog posts, guides, data), packagable expertise, internal templates or tools.
**Goals** — primary goal (list growth, lead quality, product education), target audience stage, timeline and resource constraints.

---

## The five lead magnet principles

1. **Solve a specific problem.** One clear pain point, not a broad topic. "How to write cold emails that get replies" beats "Marketing guide."
2. **Match the buyer stage.** Awareness leads need education; consideration leads need comparison and evaluation; decision leads need implementation help.
3. **High perceived value, low time investment.** It should look worth paying for and be consumable in under 30 minutes — ideally under 10 — with an immediate, actionable takeaway.
4. **Natural path to product.** It solves a problem your product also solves, creates awareness of a gap your product fills, and demonstrates your expertise in the space.
5. **Easy to consume.** One clear format (do not mix ebook + video + spreadsheet), works on mobile, no special software required.

---

## Modes / frameworks

### Mode A — Format selection (source: `lead-magnets`)

| Type | Best for | Effort | Time to create |
|------|----------|--------|----------------|
| Checklist | Quick wins, process steps | Low | 1-2 hours |
| Cheat sheet | Reference material, shortcuts | Low | 2-4 hours |
| Template (doc / spreadsheet / Notion) | Repeatable processes, workflows | Low-Med | 2-8 hours |
| Swipe file | Inspiration, examples | Medium | 4-8 hours |
| Ebook / guide | Deep education, authority | High | 1-3 weeks |
| Mini-course (email) | Education + nurture | Medium | 1-2 weeks |
| Mini-course (video) | Education + personality | High | 2-4 weeks |
| Quiz / assessment | Segmentation, engagement | Medium | 1-2 weeks |
| Webinar | Authority, live engagement | Medium | 1 week prep |
| Resource library | Ongoing value, return visits | High | Ongoing |
| Free trial / community access | Product experience | Varies | Varies |

Detailed per-format creation guidance (structure, length, tools, key principles) is in `references/format-guide.md`. Notable format rules carried from it:

- **Ebooks:** 10-25 pages, 3-7 chapters, one concept per chapter, density beats length.
- **Checklists:** 1-2 pages, actionable verbs ("Verify X", "Set up Y"), printable.
- **Cheat sheets:** one page maximum, optimized for lookup not reading.
- **Templates:** must be usable within 5 minutes of downloading; include a "how to use" tab and example data.
- **Swipe files:** 15-50 curated examples, each annotated with why it works and how to adapt it; credit sources.
- **Mini-courses:** 3-5 lessons, one concept each, each lesson delivers standalone value.
- **Quizzes:** 5-10 questions (sweet spot 7), multiple choice only, 3-5 result categories, gate the results (quiz ungated, personalized results behind email capture).
- **Webinars:** 30-45 minutes teaching + 15 minutes Q&A, three reminder emails, record for replay. A webinar that is just a sales pitch damages trust.

### Mode B — Buyer-stage matching (source: `lead-magnets`)

| Stage | Goal | Fitting formats | Example |
|-------|------|-----------------|---------|
| Awareness | Educate on the problem; attract people who don't know you | Checklist, cheat sheet, ebook, quiz | "10-Point Website Audit Checklist" |
| Consideration | Help evaluate solutions; build trust | Comparison template, assessment, case study collection, webinar | "CRM Comparison Spreadsheet" |
| Decision | Help implement; remove purchase friction | Template, free trial, implementation guide, ROI calculator | "Migration Checklist: Switch in 30 Minutes" |

### Mode C — Gating strategy (source: `lead-magnets`)

| Approach | When to use | Trade-off |
|----------|-------------|-----------|
| Full gate | High-value content, bottom-funnel | Max capture, lower reach |
| Partial gate | Preview + full version | Balance of reach and capture |
| Ungated + optional | Top-funnel education | Max reach, lower capture |
| Content upgrade | Blog post + bonus | Contextual, high-intent |

**What to ask for:** email only (highest conversion, lowest friction); email + name (enables personalization, slight friction); email + company/role (better qualification, more friction); multi-field only for high-value offers (webinars, demos). Ask for the minimum needed.

**How to frame the exchange:** make the value obvious ("Get the full 25-page guide free"), show a preview (table of contents, first page, sample results), add social proof ("Downloaded by 5,000+ marketers"), reduce risk ("No spam. Unsubscribe anytime.").

### Mode D — Landing page and delivery (source: `lead-magnets`)

Landing page structure: headline (clear benefit) → preview/mockup → what's inside (3-5 bullets) → social proof → form (minimal fields, clear CTA) → FAQ (address hesitations: is it really free? what format?).

Delivery methods:

| Method | Pros | Cons |
|--------|------|------|
| Instant download | Immediate gratification | No email verification |
| Email delivery | Verifies email, starts relationship | Slight delay |
| Thank-you page + email | Best of both | Slightly more complex |
| Drip delivery | Builds habit, multiple touchpoints | Only for courses/series |

Do not waste the thank-you page: confirm delivery, offer a next step (demo, trial, community), share on social with a pre-written post, recommend related content.

### Mode E — Promotion and distribution (source: `lead-magnets`)

- **Blog CTAs and content upgrades** — inline and end-of-post CTAs; a post-specific bonus checklist for a how-to post. Content upgrades convert better than generic sidebar CTAs (see confidence section on the multiplier).
- **Exit-intent and popups** — trigger on exit intent or scroll depth; match the popup offer to the page content.
- **Social** — share snippets and teasers, carousel posts from key points, lead magnet as the CTA in the bio.
- **Paid** — Facebook/Instagram lead ads for top-funnel, Google Ads for high-intent (templates, tools), LinkedIn for B2B, retarget blog visitors.
- **Partner co-promotion** — cross-promote with complementary brands, guest webinars, inclusion in partner newsletters, bundles in resource collections.

### Mode F — Measurement (source: `lead-magnets`)

| Metric | What it tells you | Benchmark |
|--------|-------------------|-----------|
| Landing page conversion rate | Offer attractiveness | 20-40% warm traffic, 5-15% cold |
| Cost per lead | Acquisition efficiency | Varies by channel and industry |
| Lead-to-customer rate | Lead quality | ~1-5% B2B, varies widely |
| Email engagement | Content relevance | ~30-50% open, ~2-5% click |
| Time to conversion | Nurture effectiveness | Track by lead magnet source |

Full benchmark tables by format, traffic source, industry, CPL by channel, and creation cost are in `references/benchmarks.md`.

**Lead quality signals:** higher-than-average email engagement; leads progressing to trial/demo at expected rates; low unsubscribe after delivery; leads matching ICP demographics. A lead magnet that floods the list with non-ICP emails is a failure even at a 50% conversion rate.

A/B test first: headline, format (checklist vs. guide on the same topic), gate level, form fields, CTA copy, delivery method.

---

## Conflict resolutions (decision rules)

**Rule 1 — List growth vs. lead quality.** High-converting formats (checklists, quizzes) skew toward volume and lower quality; high-commitment formats (webinars, free trials) skew toward quality and lower volume.
Resolution: state the primary goal before selecting a format. Optimization target for a list-growth goal is conversion rate and CPL; for a pipeline-quality goal it is lead-to-customer rate and ICP match. Never report one as if it were the other.

**Rule 2 — Maximum capture vs. maximum reach.** Mode C's full gate and ungated-plus-optional options are opposite answers to the same question.
Resolution: full gate for bottom-funnel, high-value offers where the email IS the point; ungated for top-funnel education where the goal is distribution and the email capture comes later in the relationship. When in doubt, partial gate.

**Rule 3 — One format vs. repurposing across formats.** Principle 5 says use one clear format; Mode E says make carousels and teasers from the lead magnet.
Resolution: the *asset* has one format; the *promotion* takes many. Repurposing applies to distribution assets, not to the deliverable the user downloads.

**Rule 4 — Gate the quiz or not.** Principle 5 says no special software and low friction; Mode A says quiz results are gated behind email capture.
Resolution: the quiz experience is ungated; the *personalized result* is the gated asset. This is a partial gate, and it is the highest-converting pattern in the format set.

---

## Step-by-step procedure

1. **Establish context** (see "Before planning") and note gaps.
2. **State the goal and stage** — list growth vs. lead quality; awareness / consideration / decision. This determines everything downstream.
3. **Inventory existing assets** — what content, expertise, or internal tool can be packaged. Reuse before create.
4. **Recommend 1-2 formats** via Mode A and Mode B, with effort estimate and why this format for this audience.
5. **Write the content outline** — key sections, length and scope, what makes it unique.
6. **Set the gating and capture plan** — gate level, form fields, exchange framing.
7. **Design the landing page and delivery** — Mode D structure plus delivery method.
8. **Build the distribution plan** — Mode E channels, with content-upgrade opportunities called out explicitly.
9. **Set the measurement plan** — KPIs and targets, plus the first three A/B tests.

---

## Output format

1. **Lead magnet recommendation** — format and topic, target buyer stage, why this format for this audience, estimated creation effort.
2. **Content outline** — key sections/components, length and scope, what makes it unique or valuable.
3. **Gating and capture plan** — what to gate and how, form fields, landing page structure.
4. **Distribution plan** — promotion channels, content upgrade opportunities, paid amplification if applicable.
5. **Measurement plan** — KPIs and targets, what to A/B test first.

**Communication standard:** bottom line first, then what / why / how. Tag every finding: 🟢 verified, 🟡 medium, 🔴 assumed.

---

## Proactive triggers

- **No email list or owned audience** — before recommending social- or ad-heavy tactics, flag platform dependency and push list-building as the foundation.
- **A blog with traffic but no capture mechanism** — propose a content upgrade for the highest-traffic post; it is the cheapest capture win available.
- **A lead magnet converting below 10% on warm traffic** — offer to diagnose: offer fit, page structure, or form friction (in that order).
- **A high-volume magnet that does not convert to pipeline** — flag the quality problem and propose a decision-stage companion asset.
- **Asking for more than email on a low-value offer** — flag form friction; every unnecessary field costs conversion.

---

## Related skills

- **free-tool-strategy** — interactive tools as lead magnets (calculators, graders, quizzes with logic).
- **copywriting** — writing the lead magnet content itself.
- **email-sequence** — nurture sequences after lead capture.
- **page-cro** — optimizing lead magnet landing pages.
- **popup-cro** — popup-based lead capture.
- **form-cro** — optimizing capture forms.
- **content-strategy** — content planning and topic selection.
- **analytics-tracking** — measuring lead magnet performance.
- **paid-ads** — paid promotion of lead magnets.
- **social-content** — social media promotion.
- **marketing-psychology** — the behavioral layer behind gating, reciprocity, and zero-price effects.

---

## Confidence & unverified claims

**High confidence:** the format taxonomy, buyer-stage mapping, gating options, landing page structure, delivery methods, and the measurement framework are internally coherent and directly executable. The format-guide rules (page counts, quiz lengths, template usability) are practical heuristics that a practitioner can apply verbatim.

**Medium confidence:** the benchmark ranges in `references/benchmarks.md` are plausible and internally consistent with general industry ranges, but they are guidelines, not measured baselines for any specific business. Conversion rates vary enormously by offer strength, traffic quality, and niche. The source material itself says this: start measuring from day one and build your own benchmarks.

**Low confidence / unverified — flag rather than assert:**
- "Every extra field reduces conversion by 5-10%" — a widely repeated rule of thumb; the real figure depends entirely on field, offer, and audience. Use it as directional guidance, not a coefficient.
- "Content upgrades convert 2-5x better than generic sidebar CTAs" — the direction is well-supported (contextual, high-intent beats generic, low-intent); the multiplier is not measured here.
- Conversion-rate benchmarks by format (checklist 30-50%, ebook 20-35%, free trial 5-15%) — plausible ordering, unverified numbers. The ordering is more trustworthy than the absolute ranges.
- CPL figures by channel in `references/benchmarks.md` drift quickly with platform pricing; treat as stale on arrival.
- The "consumable in under 30 minutes" threshold — a heuristic, not a measured breakpoint. What matters is that the first useful takeaway arrives fast.
