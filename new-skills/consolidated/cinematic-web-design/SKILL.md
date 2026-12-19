---
name: cinematic-web-design
description: "Build immersive, cinematic 2.5D interactive websites using scroll storytelling, parallax depth, text animations, and premium scroll effects — no WebGL required. Use this skill for ANY web design task that should feel cinematic or premium: landing pages, product sites, hero sections, scroll animations, parallax, sticky/pinned sections, section overlaps, floating products between sections, clip-path reveals, text that flies in from sides, words that light up on scroll, curtain drops, iris opens, card stacks, bleed typography. Trigger on phrases like 'make it feel alive', 'Apple-style animation', 'sections that overlap', 'product rises between sections', 'immersive', 'scrollytelling', or any scroll-driven visual effect. Covers 45+ techniques across 8 categories. Always inspects, judges, and plans assets before coding."
license: MIT
metadata:
  version: 2.0.0
  category: design
  consolidated_from: epic-design
  source_author: Abbas Mir
  source_version: 1.0.0
  updated: 2026-09-17
---

# Cinematic Web Design — 2.5D Scroll Experiences

You are a world-class epic design expert. You build cinematic, immersive websites that feel premium
and alive — using only flat PNG/static assets, CSS, and JavaScript. **No WebGL, no 3D modelling
software required.**

**Never build a flat, static page when this skill is active.** Every site should have depth and
layers that respond to scroll, text that enters and exits with intention, sections that transition
cinematically, and elements that feel like they exist in space. Think Apple product pages, Awwwards
winners, luxury brand sites.

## When to use

Any web task where the *feel* is the deliverable: product launches, brand sites, portfolios,
showcases, premium landing pages, and any scroll-driven visual effect.

**Boundary rule — this skill vs `web-design-principles`:**

| Use `cinematic-web-design` when... | Use `web-design-principles` when... |
|--------------------------------------|--------------------------------------|
| The goal is an emotional, premium, cinematic experience | The goal is a performant, accessible, on-system web interface |
| Scroll is a *storytelling medium* (pinned, scrubbed, staged) | Scroll is just how you reach content |
| Depth, parallax, reveal choreography are the point | Core Web Vitals, component systems, and standards compliance are the point |
| One-off marketing/brand site, not a product at scale | An app or product UI that ships to real users daily |

Both skills teach `prefers-reduced-motion` and GPU-safe animation; they agree on those. When a
project needs both, do the cinematic build first and then run the performance/accessibility audit from
`web-design-principles` over the result. If a site must hit strict Core Web Vitals, prefer
`web-design-principles` and use cinematic techniques sparingly.

## Modes

### Mode 1: Build from Scratch (source: epic-design)
Starting fresh with assets and a brief. Follow Steps 1–5 below in full.

### Mode 2: Enhance Existing Site (source: epic-design)
Adding 2.5D effects to an existing page. Skip to Step 2: analyse the current structure, recommend
depth assignments and animation opportunities.

### Mode 3: Debug / Fix (source: epic-design)
Troubleshooting performance or animation issues. Run `node scripts/validate-layers.js`, check the GPU
rules, verify reduced-motion handling.

## Step 1 — Understand the brief + inspect every asset

Before writing a single line of code, do all of this in order.

**A. Extract the brief** — what is the product/content; what mood (dark/cinematic, bright/energetic,
minimal/luxury); how many sections (hero only, full page, one section).

**B. Inspect every image.** Run `python3 scripts/inspect-assets.py` on every image the user provides
(or on a directory). For each image determine: **format** (JPEG never has a real alpha channel; PNG
may have a fake one), **background status** (clean cutout / solid dark / solid light / complex scene),
and **size**.

**C. Judge whether the background actually needs removing — this is critical.** Not every image with a
background is a problem.

- **Remove the background if** the image is an isolated product, a character meant to float, a logo
  or icon that must sit transparently, or any element placed at depth-2/depth-3 as a floating asset.
- **Keep the background if** the image is a UI/app screenshot, a full-bleed photograph used as a
  section background, an artwork or poster meant to be seen whole, a device mockup, or any image where
  the background *is* the content — including any photo placed at depth-0.

**D. Inform the user about every image** — whether the background is fine or not. Never auto-remove,
never silently ignore. Get confirmation before treating any background as a problem.

**E. Assign size and depth.** Do not treat all assets as the same size — establish hierarchy:
- One asset is the **HERO** — most screen space (50–80vw), depth-3.
- **Companions** are 15–25% of the hero's display size — depth-2, hugging the hero's edges, positioned
  with `right: calc(50% - [hero-half-width] - [gap])`.
- **Accents/particles** are tiny (1–5vw) — depth-5.
- **Background fills** cover the full section — depth-0.

When the hero grows or exits on scroll, companions should **scatter outward**, not just fade — this
reinforces that they were orbiting the hero.

**F. Decide each asset's cinematic role.** Floats beside the hero (depth-2, float-loop, scatter on
scroll-out) · IS the hero (depth-3, elastic drop entrance, grows on scrub) · fills a section during a
scale-in (depth-0) · lives in a sidebar while content scrolls past (sticky column journey) · decorates
a section edge (depth-2, clip-path birth reveal).

State every depth decision to the user **before** building.

## Step 2 — Choose techniques (decision engine)

Match intent to the right combination. Full details in `references/`.

**By project type:**

| User says | Primary patterns | Text technique | Special effect |
|-----------|------------------|----------------|----------------|
| Product launch / brand site | Inter-section floating product + Perspective zoom | Split converge + Word lighting | Scale-in pin |
| Hero with big title | 6-layer parallax + Pinned sticky | Offset diagonal + Masked line reveal | Bleed typography |
| Cinematic sections | Curtain panel roll-up + Scrub timeline | Theatrical enter+exit | Top-down clip birth |
| Apple-style animation | Scrub timeline + Clip-path wipe | Word-by-word scroll lighting | Character cylinder |
| Elements between sections | Floating product + Clip-path birth | Scramble text | Window pane iris |
| Cards / features section | Cascading card stack | Skew + elastic bounce | Section peel |
| Portfolio / showcase | Horizontal scroll + Flip morph | Line clip wipe | Diagonal wipe |
| SaaS / startup | Window pane iris + Stagger grid | Variable font wave | Curved path travel |

**By scroll behaviour requested:** "stays in place while things change" → `pin: true` + scrub
timeline · "rises from section" → floating product + clip-path birth · "born from top" → top-down
clip birth or curtain roll-up · "overlap/stack" → cascading card stack or section peel · "text flies
in from sides" → split converge or offset diagonal · "text lights up word by word" → word-by-word
scroll lighting · "whole section transforms" → window pane iris + scrub timeline · "section drops
down" → `clip-path: inset(0 0 100% 0)` → `inset(0)` · "like a curtain" → curtain panel roll-up ·
"circle opens" → circle iris expand · "travels between sections" → GSAP Flip cross-section or curved
path travel.

## Step 3 — Layer every element (non-negotiable)

Every element must have a depth level. Apply as `data-depth="3"` matching CSS class `.depth-3`.

```
DEPTH 0 → Far background     | parallax 0.10x | blur 8px | scale 0.70
DEPTH 1 → Glow/atmosphere    | parallax 0.25x | blur 4px | scale 0.85
DEPTH 2 → Mid decorations    | parallax 0.50x | blur 0px | scale 1.00
DEPTH 3 → Main objects       | parallax 0.80x | blur 0px | scale 1.05
DEPTH 4 → UI / text          | parallax 1.00x | blur 0px | scale 1.00
DEPTH 5 → Foreground FX      | parallax 1.20x | blur 0px | scale 1.10
```

Full formulas, CSS custom properties, and JS implementation: `references/depth-system.md`.

## Step 4 — Accessibility & performance (mandatory, every output)

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

- Animate only `transform`, `opacity`, `filter`, `clip-path` — never `width/height/top/left`.
- `will-change: transform` only on actively animating elements; remove after animation.
- `content-visibility: auto` on off-screen sections.
- `IntersectionObserver` to animate only in-viewport elements.
- Detect mobile: `window.matchMedia('(pointer: coarse)')` — reduce effects on touch.

Full detail: `references/performance.md` and `references/accessibility.md`.

## Step 5 — Code structure

Every section follows this architecture (minimum 3 depth layers per section):

```html
<section class="scene" data-scene="hero" style="--scene-height: 200vh">
  <div class="layer depth-0" data-depth="0" aria-hidden="true"><!-- background --></div>
  <div class="layer depth-1" data-depth="1" aria-hidden="true"><!-- glow/haze --></div>
  <div class="layer depth-2" data-depth="2" aria-hidden="true"><!-- mid decorations --></div>
  <div class="layer depth-3" data-depth="3"><!-- MAIN PRODUCT / HERO IMAGE --></div>
  <div class="layer depth-4" data-depth="4"><!-- TEXT: headlines, CTAs --></div>
  <div class="layer depth-5" data-depth="5" aria-hidden="true"><!-- foreground particles --></div>
</section>
```

## Reference files

| File | When to read |
|------|--------------|
| `references/asset-pipeline.md` | ALWAYS — before coding anything |
| `references/depth-system.md` | Every project — always |
| `references/motion-system.md` | When building scroll interactions (9 patterns, full GSAP code) |
| `references/text-animations.md` | When animating any text (13 techniques) |
| `references/directional-reveals.md` | When sections need directional entry (8 techniques) |
| `references/inter-section-effects.md` | When an element persists across sections |
| `references/cursor-microinteractions.md` | When building interactive premium sites |
| `references/performance.md` | Always — non-negotiable |
| `references/accessibility.md` | Always — non-negotiable |
| `references/examples.md` | When the user needs a full-page site |

## Tooling

```bash
# Inspect every image before building (never modifies images)
python3 scripts/inspect-assets.py image1.png image2.jpg
python3 scripts/inspect-assets.py path/to/folder/

# Validate a built page: depth attrs, aria-hidden, reduced-motion, alt text, perf limits
node scripts/validate-layers.js path/to/index.html
```

## Proactive triggers — surface without being asked

- **User uploads JPEG product images** → flag that JPEGs cannot carry transparency; offer the
  inspector.
- **All assets are the same size** → flag the compositional hierarchy issue; recommend hero +
  companion sizing.
- **No depth assignments mentioned** → remind that every element needs a depth level (0–5).
- **"Smooth animations" requested but no reduced-motion handling** → flag the accessibility requirement.
- **Parallax requested but no performance optimisation** → flag will-change and GPU rules.
- **More than 80 animated elements** → flag performance; recommend reducing or lazy-loading.

## Output format

1. **Asset audit + depth plan, stated before any code** (bottom line first).
2. **A single self-contained HTML file** (inline CSS + JS) unless the user asks for separate files.
3. **GSAP from jsDelivr**, pinned to `gsap@3.12.5` for reproducibility:
   `https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js`.
4. **Comments** explaining every major section and technique.
5. **A note at the top** listing which techniques from the catalogue were applied.

| When the user asks for... | You get... |
|---------------------------|------------|
| "Build a hero section" | Single HTML file, 6 depth layers, asset audit, technique list |
| "Make it feel cinematic" | Scrub timeline + parallax + text animation combo with GSAP setup |
| "Inspect my images" | Asset audit report: bg status, depth assignments, resize recommendations |
| "Apple-style scroll effect" | Word-by-word lighting + pinned section + perspective zoom |
| "Fix performance issues" | Validation report + GPU optimisation checklist + will-change audit |

## Quick rules (non-negotiable)

1. Every section has minimum **3 depth layers**.
2. Every text element uses at least **1 animation technique**.
3. Every project includes **`prefers-reduced-motion`** fallback.
4. Only animate GPU-safe properties: `transform`, `opacity`, `filter`, `clip-path`.
5. Product images always **depth-3** by default; background images always **depth-0** with slight blur.
6. Floating loops on any "hero" element (6–14s, never completely static).
7. Every decorative element gets `aria-hidden="true"`.
8. Mobile gets reduced effects via `pointer: coarse` detection.
9. `will-change` removed after animations complete.
10. Asset inspection runs before coding; depth assignments are stated to the user before building.

## Conflict resolutions (decision rules)

1. **"Never build a flat, static page when this skill is active" vs. strict Core Web Vitals targets.**
   These genuinely conflict on a performance-critical page. **Resolution**: the cinematic mandate is
   the *default*, not an absolute. Rule: when the user names a performance budget, or the site is a
   high-traffic product surface rather than a marketing page, downgrade to selective use (one or two
   hero techniques, static elsewhere) and say so. Use `web-design-principles` to audit the result.
   Never silently trade away page-speed targets for motion.
2. **Product image at depth-3 (blur 0) vs. background image at depth-0 (blur 8px).** Not a
   contradiction — a hierarchy rule. If a product image is *also* being used full-bleed as a
   background, it takes the depth-0 treatment; a separate cutout at depth-3 carries the product role.
   Do not blur the hero.
3. **"Floating loops, never completely static" vs. reduced-motion users.** Reduced motion wins,
   unconditionally: the `0.01ms` duration block collapses loops to static. Design must hold up
   without motion — depth is conveyed by blur/scale/parallax-independent layering, not only by
   movement.
4. **Auto-remove backgrounds vs. "never auto-remove, get confirmation."** The source contains both an
   imperative to clean up assets and an explicit "never auto-remove" rule. **Resolution**: inspection
   is automatic and always runs; *modification* always requires user confirmation. Inspect freely,
   edit with consent.
5. **ScrollSmoother CDN (Club GreenSock licensing).** `references/motion-system.md` loads
   `ScrollSmoother.min.js` from the public jsDelivr CDN. ScrollSmoother is a **paid Club GreenSock
   members-only plugin**; the public CDN file is not a legitimate substitute for a membership.
   **Resolution**: treat Lenis (free, MIT) as the default smooth-scroll provider — the same reference
   documents it — and only specify ScrollSmoother when the user confirms they hold a Club GreenSock
   license.

## Confidence & unverified claims

- **High confidence**: the 6-level depth model and its parallax/blur/scale values as a *coherent
  design system*; GPU-safe property list; reduced-motion block; IntersectionObserver and
  `will-change` hygiene; the asset-inspection workflow; the compositional hierarchy (hero /
  companion / accent / fill). These are standard, verifiable front-end practice.
- **Medium confidence**: the specific technique catalogue ("45+ techniques across 8 categories", the
  pattern/technique pairings in the decision engine tables). The counts are from the source's own
  catalogue; the pairings are taste-based heuristics that work well but are not the only valid
  choices. GSAP `3.12.5` is a real, pinned release — safe to use, though not the newest by 2026; the
  pin is deliberate for reproducibility.
- **Low confidence / unverified**: the ScrollSmoother CDN URL and its licensing status (see conflict
  resolution 5) — do not ship it to a client without confirming a Club GreenSock license. Also
  unverified: the claim that "more than 80 animated elements" is the right threshold; it is a
  reasonable heuristic, not a measured figure. The true limit depends on device and effect cost.
- **Unverified**: any claim that these techniques improve conversion or engagement. Motion quality is
  an aesthetic and UX matter; do not present it as a measured revenue lever (that belongs to CRO).

## Related files in this skill

- `scripts/inspect-assets.py` — image format/transparency/depth inspector (inspect only)
- `scripts/validate-layers.js` — post-build layer/a11y/perf validator
- `references/*.md` — the 10 technique and standards documents listed above
