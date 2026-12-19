---
name: landing-page-builder
description: "Generate high-converting landing pages as complete Next.js/React (TSX) components with Tailwind CSS, or static HTML. Creates hero sections, feature grids, pricing tables, FAQ accordions, testimonial blocks, and CTA sections using proven copy frameworks (PAS, AIDA, BAB, 4Ps). Outputs SEO meta tags, structured data (JSON-LD), and performance-optimized code targeting Core Web Vitals. Use when the user asks to create a landing page, marketing page, homepage, single-page site, lead capture page, campaign page, promo page, or conversion-optimized web page — or wants to A/B test landing page variants or replace a static page with one designed to convert."
license: MIT
metadata:
  version: 2.0.0
  author: consolidated from landing-page-generator (Alireza Rezvani)
  category: marketing
  merged_from:
    - landing-page-generator
  updated: 2026-09-17
---

# Landing Page Builder

Generate high-converting landing pages from a product description. Output complete Next.js/React components (or static HTML) with multiple section variants, proven copy frameworks, SEO optimization, and performance-first patterns. Not lorem ipsum — actual copy that converts.

**Pass targets (Google Core Web Vitals "good"):** LCP < 2.5s · CLS < 0.1 · INP < 200ms
**Stretch targets (this skill's internal bar):** LCP < 1s · CLS < 0.1 · INP < 100ms · TTFB < 200ms · JS bundle < 100KB

**Output:** TSX or HTML components + Tailwind styles + SEO meta + copy variants

---

## When to use

- Creating any conversion-focused single page: landing page, marketing page, homepage, lead capture page, campaign or promo page.
- Replacing a static page with one designed to convert.
- Producing A/B test variants of an existing page.

**Not for:** multi-page application scaffolding, blog systems, or e-commerce storefronts — this skill builds single, self-contained conversion pages.

## Core capabilities

- 5 hero variants (centered, split, video-bg, gradient, minimal)
- Feature sections (grid, alternating, cards with icons)
- Pricing tables (2–4 tiers with feature lists and billing toggle)
- FAQ accordion with FAQPage schema markup
- Testimonials (grid, carousel, single-quote)
- CTA sections (banner, full-page, inline)
- Footer (simple, mega, minimal)
- 4 design styles with full Tailwind class sets
- 4 copy frameworks (PAS, AIDA, BAB, 4Ps) plus headline formulas

---

## Generation workflow

Follow in order for every request:

1. **Gather inputs** — collect using the trigger format below. Ask only for missing fields.
2. **Analyze brand voice** (recommended) — if the user has existing brand content, run it through `scripts/brand_voice_analyzer.py` to get a voice profile (formality, tone, perspective). Use it to pick design style and copy framework:
   - formal + professional → **enterprise** style, **AIDA**
   - casual + friendly → **bold-startup**, **BAB**
   - professional + authoritative → **dark-saas**, **PAS**
   - casual + conversational → **clean-minimal**, **BAB**
3. **Select design style** — map the user's choice (or the voice profile) to one of the four Tailwind class sets below.
4. **Apply the copy framework** — write all headline and body copy in the chosen framework *before* generating components. Match formality and tone throughout.
5. **Generate sections in order** — Hero → Features → Pricing → FAQ → Testimonials → CTA → Footer. Skip sections not relevant to the product.
6. **Validate against the SEO checklist** — every item, fix gaps inline. See [references/seo-checklist.md](references/seo-checklist.md).
7. **Output final components** — complete, copy-paste-ready, with all Tailwind classes, SEO meta, and structured data.

### Trigger format

```
Product: [name]
Tagline: [one sentence value prop]
Target audience: [who they are]
Key pain point: [what problem you solve]
Key benefit: [primary outcome]
Pricing tiers: [free/pro/enterprise or describe]
Design style: dark-saas | clean-minimal | bold-startup | enterprise
Copy framework: PAS | AIDA | BAB | 4Ps
```

---

## Design styles

| Style | Background | Accent | Cards | CTA button |
|---|---|---|---|---|
| **Dark SaaS** | `bg-gray-950 text-white` | `violet-500/400` | `bg-gray-900 border border-gray-800` | `bg-violet-600 hover:bg-violet-500` |
| **Clean Minimal** | `bg-white text-gray-900` | `blue-600` | `bg-gray-50 border border-gray-200 rounded-2xl` | `bg-blue-600 hover:bg-blue-700` |
| **Bold Startup** | `bg-white text-gray-900` | `orange-500` | `shadow-xl rounded-3xl` | `bg-orange-500 hover:bg-orange-600 text-white` |
| **Enterprise** | `bg-slate-50 text-slate-900` | `slate-700` | `bg-white border border-slate-200 shadow-sm` | `bg-slate-900 hover:bg-slate-800 text-white` |

> **Bold Startup** headings: add `font-black tracking-tight` to all `<h1>`/`<h2>` elements.

---

## Copy frameworks

Full worked SaaS examples for each: [references/copy-frameworks.md](references/copy-frameworks.md). Condensed structure:

**PAS (Problem → Agitate → Solution)** — best for pain-point-driven products.
- H1: the painful, specific scenario (not the category) · Sub: the quantified cost of not fixing it · CTA: the user action + one proof point.
- Lead with the user action, not the technology: "Snap a photo" not "AI-powered OCR."

**AIDA (Attention → Interest → Desire → Action)** — best for product landing pages.
- H1: a specific quantified pain, under 10 words · Interest: data or a relatable scenario · Desire: stacked measurable outcomes, not features · Action: one clear CTA with reduced friction ("No credit card required").

**BAB (Before → After → Bridge)** — best for aspirational and lifestyle products.
- Before: a specific lived moment, second person, present tense · After: the transformed version of that exact moment, with a measurable outcome · Bridge: name the product, explain the mechanism in one sentence, one proof point, low-friction CTA.

**4Ps (Promise → Picture → Proof → Push)** — strong for B2B with measurable outcomes.
- Promise: specific, believable, tied to a measurable outcome · Picture: the reader in the successful scenario · Proof: testimonials with specific results, case studies, third-party validation · Push: a real reason to act now — limited-time offer, bonus, or risk reversal.

**Headline formulas** (all frameworks):
- Benefit-driven: "Get [outcome] without [common objection]" · "[Specific result] in [timeframe]"
- Problem-driven: "Stop [painful activity]. Start [better alternative]."
- Social proof-driven: "[Number] teams trust [product] to [outcome]"
- Question-driven: "Still [painful status quo]?"

**CTA rules:** first-person beats second-person ("Start My Free Trial" > "Start Your Free Trial"); specific beats generic ("Get My Report" > "Submit"); primary CTA above the fold, repeated after each major section, sticky on mobile; high contrast; 44×44px minimum; microcopy below to reduce anxiety.

**Above the fold must accomplish in 5 seconds:** what you do · who it is for · the primary benefit · a visible next step · one trust signal.

---

## Representative component: hero (centered gradient — dark SaaS)

Use as the structural template for all hero variants. Swap layout classes, gradient direction, and image placement for split, video-bg, and minimal variants.

```tsx
export function HeroCentered() {
  return (
    <section className="relative flex min-h-screen flex-col items-center justify-center overflow-hidden bg-gray-950 px-4 text-center">
      <div className="absolute inset-0 bg-gradient-to-b from-violet-900/20 to-transparent" />
      <div className="pointer-events-none absolute -top-40 left-1/2 h-[600px] w-[600px] -translate-x-1/2 rounded-full bg-violet-600/20 blur-3xl" />
      <div className="relative z-10 max-w-4xl">
        <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-violet-500/30 bg-violet-500/10 px-4 py-1.5 text-sm text-violet-300">
          <span className="h-1.5 w-1.5 rounded-full bg-violet-400" />
          Now in public beta
        </div>
        <h1 className="mb-6 text-5xl font-bold tracking-tight text-white md:text-7xl">
          Ship faster.<br />
          <span className="bg-gradient-to-r from-violet-400 to-pink-400 bg-clip-text text-transparent">
            Break less.
          </span>
        </h1>
        <p className="mx-auto mb-10 max-w-2xl text-xl text-gray-400">
          The deployment platform that catches errors before your users do.
          Zero config. Instant rollbacks. Real-time monitoring.
        </p>
        <div className="flex flex-col items-center gap-4 sm:flex-row sm:justify-center">
          <Button size="lg" className="bg-violet-600 text-white hover:bg-violet-500 px-8">
            Start free trial
          </Button>
          <Button size="lg" variant="outline" className="border-gray-700 text-gray-300">
            See how it works →
          </Button>
        </div>
        <p className="mt-4 text-sm text-gray-500">No credit card required · 14-day free trial</p>
      </div>
    </section>
  )
}
```

## Other section patterns

**Feature section (alternating)** — map over a `features` array with `{ title, description, image, badge }`. Toggle direction with `i % 2 === 1 ? "lg:flex-row-reverse" : ""`. Use `<Image>` with explicit `width`/`height` and `rounded-2xl shadow-xl`. Wrap in `<section className="py-24">` with a `max-w-6xl` container.

**Pricing table** — map over `plans` with `{ name, price, description, features[], cta, highlighted }`. Highlighted plan: `border-2 border-violet-500 bg-violet-950/50 ring-4 ring-violet-500/20`; others: `border border-gray-800 bg-gray-900`. Render `null` price as "Custom". `<Check>` icon per feature row. Layout: `grid gap-8 lg:grid-cols-3`.

**FAQ with schema** — inject `FAQPage` JSON-LD via `<script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(schema) }} />` inside the section. Map `{ q, a }` into a collapsible accordion. Container: `max-w-3xl`.

**Testimonials / CTA / footer** — testimonials as a grid (`grid-cols-1 md:grid-cols-3`) or a single-quote hero block with avatar, name, role, quote. CTA banner: full-width, headline + subhead + two buttons (primary + ghost), trust signals immediately below (money-back guarantee, logo strip). Footer: logo + nav columns + social + legal, `border-t border-gray-800`.

---

## SEO checklist

Validate every item before final output. Full version with mobile, image, canonical, and technical-SEO detail: [references/seo-checklist.md](references/seo-checklist.md).

- [ ] `<title>`: primary keyword + brand, under 60 characters
- [ ] Meta description: benefit + CTA, 150–160 characters
- [ ] OG image: 1200×630px with product name and tagline; Twitter Card tags too
- [ ] H1: one per page, includes primary keyword
- [ ] Structured data: `FAQPage`, `Product`/`Offer`, or `Organization` schema — validated
- [ ] Canonical URL set (self-referencing, UTM parameters excluded)
- [ ] Image alt text on every `<Image>`; WebP with fallback; `srcset` for responsive
- [ ] `robots.txt` and `sitemap.xml` configured; page not blocked
- [ ] Core Web Vitals pass (see targets above)
- [ ] Viewport meta tag present
- [ ] Internal linking to pricing and docs, descriptive anchor text

> **Validation step:** verify every item before outputting final code. Fix gaps inline — do not skip items.

---

## Performance targets — and which number to believe

The source material contained two different sets of thresholds. Both are kept, labeled, because they answer different questions.

| Metric | Pass (Google "good") | Stretch (this skill) | Technique |
|---|---|---|---|
| LCP | **< 2.5s** | < 1s | Preload hero image, `priority` on Next/Image, CDN, minimize render-blocking CSS/JS |
| CLS | **< 0.1** | < 0.1 | Explicit width/height on all images and videos, reserve space for dynamic content, `font-display: swap` |
| INP | **< 200ms** | < 100ms | Defer non-critical JS, break up long tasks (>50ms), minimize third-party script |
| TTFB | — | < 200ms | ISR or static generation |
| Bundle | — | < 100KB JS | Audit with `@next/bundle-analyzer` |
| Mobile page load | **< 3s** (PageSpeed Insights) | — | Lazy-load below-fold images, minimize JS execution |

**Resolution of the conflict:** the pass line is Google's published Core Web Vitals grading, which is what search ranking and field data actually use. The stretch line is this skill's internal bar — worth chasing on a landing page where the hero is the whole pitch, but **a page at LCP 2.1s has not failed**. Report against the pass line; treat the stretch line as ambition.

**FID is retired.** First Input Delay was replaced by Interaction to Next Paint (INP) as a Core Vital in March 2024. Any reference to FID targets in older material means INP now. Never emit an FID metric in output — it is no longer measured.

---

## Conversion patterns

Design patterns, social-proof placement, trust signals, ethical urgency, mobile-first rules, and a full A/B-test priority matrix: [references/conversion-patterns.md](references/conversion-patterns.md). Page templates (SaaS demo, lead magnet, product launch) and hero patterns: [references/landing-page-patterns.md](references/landing-page-patterns.md).

Highest-leverage tests, in order: **headline → CTA text and color → hero image/video → social proof placement → form fields (fewer) → pricing presentation → page length.** Test one variable at a time, minimum 2 weeks or 1,000 visitors per variant, 95% significance.

**Ethical urgency only:** limited-time pricing with a real deadline, early-adopter benefits, cohort-based enrollment with actual capacity limits. **Never** fake countdown timers that reset, false scarcity, or pressure tactics that erode trust.

---

## Scaffolder script

Generate complete pages from a config instead of hand-writing markup:

```bash
python3 landing_page_scaffolder.py config.json --format html --output page.html
python3 landing_page_scaffolder.py config.json --format tsx  --output LandingPage.tsx
python3 landing_page_scaffolder.py config.json --format json
```

**Brand voice analysis** (run this before generation, per workflow step 2):

```bash
python3 scripts/brand_voice_analyzer.py            # see usage; feeds it your existing copy
```

It handles the four design styles, hero/feature/pricing/FAQ/testimonial/CTA/footer sections, responsive layout, and SEO meta. Use it for the boilerplate; then apply the copy framework and the checklist by hand.

---

## Common pitfalls

- **Hero image not preloaded** — add `priority` to the first `<Image>`.
- **Missing mobile breakpoints** — design mobile-first with `sm:` prefixes.
- **CTA copy too vague** — "Get started" beats "Learn more"; "Start free trial" beats "Sign up".
- **Pricing page missing trust signals** — money-back guarantee and testimonials near the CTA.
- **No above-the-fold CTA on mobile** — the button must be visible without scrolling at 375px.
- **Every additional form field reduces conversion ~10%** — start with email only and profile progressively.
- **Trusting the LCP stretch target as pass/fail** — see the performance table above.

## Related skills

- **Brand Voice Analyzer** (`scripts/brand_voice_analyzer.py`, included in this skill) — run before generation to establish the voice profile. Present here so this skill is self-contained; the same tool also ships with `longform-content-production`.
- **UI Design System** (`product-team/ui-design-system/`) — generate design tokens from brand color before building.
- **Competitive Teardown** (`product-team/competitive-teardown/`) — competitive positioning informs messaging and differentiation.
- **form-cro** — when the page's lead form needs field-level optimization beyond "fewer fields."

---

## Confidence & unverified claims

**Medium confidence:**
- **The four copy frameworks and headline formulas** are established direct-response practice with worked examples in the references. Effectiveness is well-documented in aggregate; per-page lift is not.
- **The A/B test priority matrix** (headline and CTA first) reflects standard CRO practice and the logic of low-effort/high-impact ordering. The "expected impact" column is a practitioner ranking, not measured effect sizes.
- **"Every additional field reduces conversion ~10%"** — a widely repeated heuristic with no single attributable source in this material. Directionally sound; the exact figure varies by form and audience. *(This same figure appears in the form-cro skill family with a slightly different framing — treat it as a shared heuristic, not a measurement.)*
- **"Research consistently shows defaulting to annual pricing increases annual plan take rate"** appears in sibling pricing material. It is conventional and plausible; the primary source is not cited there or here.
- **The 44×44px touch target** is a genuine platform convention and safe to specify. *(high as a spec)*
- **Voice-profile → design-style mapping** (formal → enterprise/AIDA, etc.) is a reasonable default, not a validated correlation. Offer it as a starting recommendation and let the user override.

**Low confidence — do not present as fact:**
- **Google's Core Web Vitals thresholds** (LCP < 2.5s, INP < 200ms, CLS < 0.1) were accurate as published and are cited correctly here, but Google revises these over time — re-verify against current documentation before asserting them, especially INP, which itself replaced FID in March 2024. Any FID figure in inherited material is stale.
- **"5 hero variants" and the section inventory** describe this skill's own component library, not an exhaustive taxonomy of what landing pages can be.
- The specific example companies, metrics, and numbers inside the reference files (e.g. "847 teams," "31% more story points," "94% response rate") are **illustrative copy inside worked examples, not real data**. Never reuse them as proof points in generated pages.

**High confidence — rules, not claims:**
- The workflow (gather → voice → style → framework → sections → SEO validation → output) is internally consistent and each step's output feeds the next.
- The SEO checklist items are individually verifiable on the generated output — this is a correctness gate, not a belief.
- The ethical-urgency rule (no fake countdowns, no false scarcity) is a constraint, not an effectiveness claim.
