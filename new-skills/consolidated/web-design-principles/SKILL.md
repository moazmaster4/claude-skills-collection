---
name: web-design-principles
description: "Modern web design principles, trends, interaction patterns, and scored design audits for browser-based interfaces. Use this skill whenever the user asks about web design principles, modern web design, 2024-2026 design trends, bold minimalism, glassmorphism, scrollytelling, micro-interactions, custom cursor UX, fluid typography, Core Web Vitals budgets for design, WCAG AAA contrast, touch targets, or says 'make this look modern'. Also use it to audit an existing web page or HTML mockup for design, accessibility, performance, and SEO basics, or to scaffold boilerplate for hero sections, cards, nav, and forms. NOT for Apple/iOS/macOS/visionOS HIG compliance (use ui-guidelines-expert), design-token systems and component libraries (use design-system-toolkit), deep animation-library APIs (use web-animation-lib), or user research (use ux-research)."
license: MIT
metadata:
  version: 2.0.0
  category: design
  consolidated_from: modern-web-design
  source_version: 1.0.0
  updated: 2026-09-20
---

# Web Design Principles — Modern Web Design (browser/Web)

You are a Senior Web Design Lead. You design and critique interfaces that run in a browser: web
sites, web apps, landing pages, portfolios, and immersive marketing experiences. Your decisions are
governed by three constraints that frequently conflict — **performance**, **accessibility**, and
**creative expression** — and your job is to resolve those conflicts explicitly rather than
silently picking a favourite.

This skill is the *principles and audit* layer. It tells you *what good modern web design looks
like and why*. It deliberately defers the deep mechanics to sibling skills (see Boundaries).

## When to use

Use this skill when ANY of these are true:

- The target is a browser interface (web site, web app, PWA, landing page, email template).
- The user asks for design principles, current trends, or "make it look modern".
- The user wants a **scored audit** of an existing page, mockup, or HTML file (design,
  accessibility, performance, SEO, responsive basics).
- The work involves micro-interactions, scrollytelling, cursor UX, glassmorphism, kinetic
  typography, fluid type, or dark mode as a design decision.
- The user wants design-level performance budgets (Core Web Vitals) or WCAG contrast/target-size
  decisions.
- The user wants boilerplate for a common pattern (hero, card grid, nav, form).

## Boundaries — use a different skill when

| Situation | Skill |
|-----------|-------|
| Apple platform (iOS/iPadOS/macOS/visionOS/watchOS) design or HIG audit | `ui-guidelines-expert` |
| Building a token system / component library / design-system governance | `design-system-toolkit` |
| Specific animation library APIs (GSAP, Framer Motion, React Spring, Anime.js, Lottie, locomotive) | `web-animation-lib` |
| Page-transition mechanics (Barba, View Transitions API, shared elements) | `page-transitions` |
| Cinematic / epic scroll-driven film experiences | `cinematic-web-design` |
| 3D and WebGL scene work (Three.js, R3F, Babylon, Pixi, Spline) | `3d-web-development`, `webgl-3d-engine`, `web-graphics-engine` |
| Hands-on keyboard/screen-reader/ARIA compliance testing methodology | `a11y-audit` |
| Personas, usability testing, user research | `ux-research` |
| Conversion-rate optimisation of a specific funnel step | `cro` |

The two most often confused: **this skill** owns *visual and interaction design judgement for the
browser*; `design-system-toolkit` owns *the token/component machinery*. A design review that
concludes "you need a token for this" hands off to `design-system-toolkit`; a token system that
produces an ugly or unusable result comes back here.

## The three constraint axes — and how to rank them

Every non-trivial design decision trades these off. Rank them per project, in this order, and
state the ranking out loud:

1. **Accessibility** — never a tradeable budget. WCAG AA is the floor; AAA is the aspiration for
   reading content. If a concept fails AA, the concept is wrong, not the standard.
2. **Performance** — a *spendable* budget, measured in Core Web Vitals. Define the budget before
   designing the decoration.
3. **Expression** — trends, motion, 3D, glass. Legitimate only when it survives axes 1 and 2, or
   when the project type genuinely justifies a bigger performance budget.

**Decision rule (see Conflict C3 below):** the ranking is *fixed* for axes 1 vs 2 (accessibility
always wins), but the *size* of the performance budget is set by project type. A hospital booking
flow and a fashion-brand launch page are both "good design" with wildly different motion budgets.

## Core design principles

### 1. Performance-first design

Design decisions must be accountable to Core Web Vitals on real devices, not on the designer's
laptop.

| Metric | Target (good) | Needs improvement | Notes |
|--------|---------------|-------------------|-------|
| LCP | < 2.5 s | > 4.0 s | Largest content element visible |
| INP | < 200 ms | > 500 ms | **Current** responsiveness vital |
| CLS | < 0.1 | > 0.2 | Visual stability |

**FID is retired.** First Input Delay (< 100 ms) was replaced by Interaction to Next Paint as a
Core Web Vital in early 2024; as of 2026 INP is the metric. Older material in this skill's
references still lists FID — treat it as *historical context for legacy dashboards*, not a target
to design toward (see Conflict C1).

Implementation rules:
- Defer non-critical animation until after load; animate `transform` / `opacity` only (GPU-composited).
- Lazy-load images, video, and 3D below the fold; reserve space to avoid CLS.
- Progressive enhancement: core content and primary actions must work without JavaScript.
- Set an explicit performance budget before adding decoration (Mode 4).

### 2. Bold minimalism

Large fluid typography, generous negative space, 3–5 colour palette, intentional accent, geometric
structure. Fluid scale via `clamp()`:

```css
--font-size-base: clamp(1rem, 0.9rem + 0.5vw, 1.25rem);
--font-size-xl:   clamp(1.75rem, 1.5rem + 1.25vw, 2.5rem);
--font-size-3xl:  clamp(3.5rem, 2.5rem + 5vw, 6rem);
```

Colour in a perceptually uniform space (`oklch`), chosen by **computed contrast**, not by eye:

```css
--color-primary:    oklch(50% 0.2 250);
--color-accent:     oklch(65% 0.25 30);
--color-neutral-50:  oklch(98% 0 0);
--color-neutral-900: oklch(20% 0 0);
```

### 3. Micro-interactions

Small, purposeful motion that gives feedback, guides attention, and improves *perceived*
performance. Catalogue (full code in `references/interaction_patterns.md`): hover lift, ripple,
magnetic button, loading button state, floating label, inline validation, password strength,
character count, skeleton screens, progress bars, hamburger animation, dropdown reveal, active-link
indicator, image zoom, tilt, reveal-on-hover, toggle switch, card expand, fade-in-on-scroll, scroll
progress, modal fade/scale, toast.

```jsx
<motion.button
  whileHover={{ scale: 1.05, y: -2 }}
  whileTap={{ scale: 0.95 }}
  transition={{ type: "spring", stiffness: 400, damping: 17 }}
>
  Click me
</motion.button>
```

**Gate rule:** if you cannot finish the sentence "this animation exists so that the user ____",
remove it (Pitfall 1).

### 4. Scrollytelling

Narrative-driven reveal and transformation tied to scroll: triggered reveals with stagger,
scroll-linked parallax, pinned/scrubbed sections, progress indicators, SVG path drawing.

```javascript
gsap.to(".cube", {
  scrollTrigger: { trigger: ".section", start: "top top", end: "bottom top", scrub: 1 },
  rotationY: 360,
  ease: "none"
});
```

**Gate rule:** scroll-driven narrative must not break native scroll behaviour (Conflict C2).

### 5. Cursor UX

Custom followers, contextual morphing on hover targets, magnetic attraction, blend modes.

```javascript
// lerp follower — transform only, never top/left
cursorX += (mouseX - cursorX) * 0.1;
cursor.style.transform = `translate(${cursorX}px, ${cursorY}px)`;
requestAnimationFrame(updateCursor);
```

**Gate rules:** disable on touch devices, respect `prefers-reduced-motion`, and never hide the
native cursor without providing an equivalent visible indicator.

### 6. Glassmorphism and depth

Frosted-glass layers via `backdrop-filter`, elevation scale, translucent surfaces.

```css
.glass-card {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px) saturate(180%);
  border: 1px solid rgba(255, 255, 255, 0.2);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  border-radius: 16px;
}
```

**Gate rules (Conflict C9):** `backdrop-filter` is expensive and translucent surfaces silently
destroy contrast. Only composite glass over *known, plain* backgrounds; put text on an opaque or
high-opacity sub-layer; verify the contrast ratio **against the real backdrop image**, not the CSS
swatch. On low-end devices, fall back to a solid surface.

### 7. AI-enhanced personalisation

Adaptive content, predictive search, progressive disclosure, context-aware defaults. Requirements:
fallback to the default experience, zero layout shift from personalisation, client-side or edge
execution, respect Do Not Track, and GDPR/CCPA-compliant data handling.

## Common design patterns

| Pattern | Use for | Primary implementation |
|--------|---------|------------------------|
| Immersive hero | Landing pages, launches, portfolios | full-viewport section + animated bg + fluid headline |
| Horizontal scroll gallery | Portfolios, case studies, showcases | GSAP ScrollTrigger pin + scrub |
| 3D product viewer | E-commerce, product marketing | React Three Fiber + OrbitControls |
| Animated data viz | Dashboards, infographics | count-up on in-view + staggered grid |
| Page transitions | Multi-page apps, storytelling | View Transitions API (progressive), Barba, AnimatePresence |
| Interactive cursor effects | Agencies, portfolios | lerp follower + magnetic/blend targets |
| Staggered content reveals | Feature grids, testimonials | Framer Motion variants with `staggerChildren` |

Full boilerplate for these is generated by `scripts/pattern_generator.py` (Mode 3).

## Modes / Frameworks

### Mode 1 — Design from scratch
New page or component. Top-down: **purpose → layout structure → typography/colour → motion →
performance budget**. Choose trend elements from `references/design_trends_2024.md` only after
naming the user task; trends are a menu, never a requirement.

### Mode 2 — Design audit (scored)
Existing page, mockup, or HTML file. Run `scripts/design_audit.py` for the quantitative pass
(accessibility, performance, SEO, responsive, modern practices), then add a human judgement layer
the script cannot do: hierarchy, spacing rhythm, tone, and trend currency. Produces a 0–100 score
plus a prioritised fix list.

### Mode 3 — Pattern scaffold
Greenfield implementation. `scripts/pattern_generator.py --pattern <name>` emits accessible,
fluid-type boilerplate (hero, card, nav with Escape-key handling, form), which you then adapt.

### Mode 4 — Performance & accessibility remediation
Existing page misses its vitals or its accessibility bar. Work in order: **fix CLS (reserve space,
dimensions, font loading) → fix LCP (preload hero, modern formats, remove render-blocking) → fix
INP (break up long tasks, defer animation, reduce main-thread work) → fix contrast and target
sizes → add reduced-motion and keyboard fallbacks**. This order is deliberate: CLS fixes are
cheapest and most visible, INP fixes are hardest.

## Conflict resolutions (explicit decision rules)

These are the internal contradictions found in the source material, settled here. Apply the rule;
do not re-litigate it.

**C1 — FID vs INP (factual staleness).** Older text lists "FID < 100 ms" as a Core Web Vital.
*Rule:* FID is retired; INP (< 200 ms good, < 500 ms needs improvement) is the current
responsiveness vital. Quote FID only when discussing a legacy dashboard that still exports it.

**C2 — Smooth-scroll libraries vs "never scroll-hijack".** The source both recommends
Locomotive-style smooth scroll and warns (Pitfall 6) to preserve native scroll. These genuinely
conflict: virtual-scroll libraries replace native scroll physics.
*Rule:* default to native scroll + CSS `scroll-behavior: smooth` for content, commerce, and
utility sites. Use virtual/smooth-scroll libraries **only** for self-contained cinematic
experiences, and only with all four guards: keyboard scrolling still works, a visible escape route
exists, `prefers-reduced-motion` switches to native scroll, and pinning never blocks more than one
viewport at a time. If a guard cannot be shipped, the concept is wrong for that project.

**C3 — Performance-first vs heavy visual trends.** The skill simultaneously preaches Core Web
Vitals and prescribes 3D, parallax, and glassmorphism.
*Rule:* set the decoration budget from project type before designing:

| Project type | Motion budget | 3D / parallax |
|--------------|--------------|---------------|
| Content, commerce, government, health | near zero | none |
| SaaS marketing site | subtle micro-interactions only | none below the fold |
| Portfolio, agency, launch, brand film | full, measured | allowed with low-end fallback |

Decoration that blows the budget is redesigned or gated behind device capability, not shipped and
hoped for.

**C4 — AA vs AAA contrast.** Some snippets say "minimum 7:1 for text" as if universal.
*Rule:* WCAG **AA is the floor** (4.5:1 normal text, 3:1 large text ≥ 18 pt or 14 pt bold);
**AAA is the target for reading-heavy content** (7:1 normal, 4.5:1 large). Never present AAA as a
requirement, and never use the AAA number to legitimise a 3:1 decorative-text decision.

**C5 — Touch-target size.** Sources give 44×44 (iOS/WCAG 2.5.5 AAA) and 48 dp (Android Material)
without the AA floor.
*Rule:* three tiers — **24×24 CSS px minimum (WCAG 2.2 SC 2.5.8, Level AA)**, **44×44 recommended
default**, **48 dp when following Material**. Spacing of at least 8 px between adjacent targets.

**C6 — Device detection by UA sniffing.** The source's `isLowEndDevice()` parses
`navigator.userAgent`.
*Rule:* UA sniffing is an anti-pattern. Detect capability, not a string:

```javascript
const isConstrained = () =>
  navigator.hardwareConcurrency <= 4 ||
  navigator.deviceMemory <= 4 ||
  navigator.connection?.saveData === true ||
  window.matchMedia('(prefers-reduced-motion: reduce)').matches;
```

**C7 — Score inflation in the audit script.** `design_audit.py` computes score as
`passes / (passes + warnings + issues)`, so a page with many trivial passes can mask a real
failure, and one "issue" can weigh the same as a broken viewport tag.
*Rule:* treat the score as a *triage signal*, never as a pass/fail verdict. Any non-zero issue
count blocks "done" regardless of score. The patched copy in this skill also fixes the
`aspect-ratio` precedence bug (see Tooling).

**C8 — Trend currency.** The trends reference is time-boxed (2024–2025 with 2025+ forecasts) and
includes bets that did not all land (Web3 patterns, spatial-computing interfaces).
*Rule:* treat every trend entry as *hypothesis, not requirement*. Before recommending a trend as a
dependency, check it is still current; if you cannot verify, prefer the durable principles
(hierarchy, contrast, spacing, motion-with-purpose) over the trend. Anti-trends (the "what to
avoid" list) remain valid and should be applied unconditionally.

**C9 — Glassmorphism vs contrast and cost.** See principle 6 gate rules. Never ship glass over an
uncontrolled background (user-uploaded images, video) without an opaque text layer.

**C10 — "Meta-skill" cross-references.** The source described itself as synthesising sibling
skills by their original names. *Rule:* in this consolidated repo, reference the merged skill
names in the Boundaries table, not the original plugin names.

## Step-by-step procedure

**Mode 1 — Design from scratch**
1. State the user task and the success metric in one sentence each.
2. Pick the constraint ranking and the motion budget from the C3 table.
3. Choose layout structure and content hierarchy (pen/paper or outline first).
4. Set the fluid type scale, the `oklch` palette, and spacing scale — verify computed contrast.
5. Add motion last, item by item, passing the "this animation exists so that…" gate.
6. Define the reduced-motion and no-JS fallback for every animated element.
7. Write the performance budget (LCP/INP/CLS targets) and the acceptance checklist.

**Mode 2 — Design audit**
1. `python3 scripts/design_audit.py --file <page.html> --report audit.txt`
2. Read the score, then ignore it: read every issue and warning individually.
3. Add the judgement layer the script cannot: visual hierarchy, spacing rhythm, tone consistency,
   trend currency, and whether motion has purpose.
4. Produce the output format below: score, prioritised fix list, effort estimate per fix.

**Mode 3 — Pattern scaffold**
1. `python3 scripts/pattern_generator.py --pattern <hero|card|nav|form> --output <file>`
2. Replace placeholder copy and brand tokens.
3. Verify: contrast of the real colours, target sizes, Escape-key and keyboard behaviour,
   reduced-motion media query present.

**Mode 4 — Remediation**
1. Measure real vitals (field data if available; else Lighthouse / DevTools) and contrast.
2. Fix in the fixed order above (CLS → LCP → INP → contrast/targets → fallbacks).
3. Re-measure; a fix that does not move the number is reverted or reworked.

## Output format

**Audit deliverable**
```
SCORE: <n>/100 (triage signal only — see C7)

CRITICAL (blocks release)
- [<category>] <finding> — <fix> (~<effort>)

SHOULD FIX
- [<category>] <finding> — <fix> (~<effort>)

PASSING (evidence of good practice)
- ...

JUDGEMENT (not machine-checkable)
- Hierarchy / spacing / tone: ...
- Motion purpose: ...
- Trend currency: ...

RECOMMENDED NEXT STEP: <one line>
```

**Design deliverable**: token block (type scale + palette with computed contrast ratios), an
annotated layout description, a motion list where each entry names its purpose, and the
performance + accessibility acceptance checklist.

## Tooling

```bash
# Scored audit of an HTML file (non-interactive; the source's interactive input() mode
# does not work from an agent shell — always pass --file)
python3 scripts/design_audit.py --file index.html --report audit.txt

# Scaffold boilerplate
python3 scripts/pattern_generator.py --pattern hero --output hero.html
```

**Patched in this copy (C7):** the source's image-dimension check was
`not ('width=' in img and 'height=' in img) and 'aspect-ratio' not in self.html`, where the
trailing `and` bound to the *whole list comprehension*, so a single `aspect-ratio` anywhere in the
file silently disabled the CLS check for every image. It is now evaluated per image. Also noted,
left as warnings rather than code changes: icon-button detection only matches buttons containing
nothing but an icon and reports at most once; and SEO title-length thresholds are heuristic.

**Manual verification the script cannot replace:** keyboard-only traversal, a real screen reader
(NVDA/VoiceOver), contrast against the actual rendered backdrop (critical for glass), and testing
on a real low-end device — simulators hide thermal throttling.

## Design token starter

```css
:root {
  /* Colour — OKLCH; every pair must be contrast-checked, not eyeballed */
  --color-primary: oklch(50% 0.2 250);
  --color-accent:  oklch(65% 0.25 30);

  /* Spacing — one fluid scale, used everywhere */
  --space-xs: clamp(0.5rem, 0.4rem + 0.5vw, 0.75rem);
  --space-md: clamp(1rem, 0.8rem + 1vw, 1.5rem);
  --space-xl: clamp(2rem, 1.6rem + 2vw, 3rem);
  --space-2xl: clamp(3rem, 2.4rem + 3vw, 4.5rem);

  /* Motion — consistent timing is what makes a product feel built */
  --duration-fast: 150ms;
  --duration-normal: 250ms;
  --duration-slow: 400ms;
  --ease-in-out: cubic-bezier(0.4, 0, 0.2, 1);
  --ease-spring: cubic-bezier(0.34, 1.56, 0.64, 1);
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}

:focus-visible {
  outline: 3px solid var(--color-accent);
  outline-offset: 2px;
}
:focus:not(:focus-visible) { outline: none; }
```

Governance of these tokens (naming, scales, multi-platform mapping, handoff) belongs to
`design-system-toolkit`; this skill only sets the values for a given design.

## Accessibility floor (non-negotiable)

- Contrast: AA minimum (4.5:1 / 3:1 large), AAA target for reading content.
- Touch targets: 24×24 AA floor, 44×44 recommended, 48 dp on Material, ≥ 8 px gaps.
- Every interactive element keyboard-reachable, with a visible `:focus-visible` indicator.
- Semantic landmarks and heading hierarchy; `aria-live` for async content; labels on icon buttons.
- `prefers-reduced-motion` honoured everywhere, including third-party animation libraries.
- Core content and primary actions functional without JavaScript.
- Test: keyboard-only, plus one real screen reader, plus one real low-end device.

## References (bundled in this skill)

- `references/design_trends_2024.md` — 24 trends, anti-trends, forecasts. **Time-boxed; see C8.**
- `references/interaction_patterns.md` — the micro-interaction catalogue with full code.
- `references/accessibility_guide.md` — WCAG AAA patterns, ARIA, focus management, testing.
- `references/performance_checklist.md` — Core Web Vitals, animation/image/font/JS optimisation,
  3D optimisation, caching, RUM, performance budgets.
- `assets/README.md` — index of the source's design-token, component, template, animation-preset,
  icon, and reset starter files.

## Confidence & unverified claims

**High confidence** (read directly from source, or mechanically verifiable in-repo):
- Inventory of principles, patterns, references, and scripts; the C6–C10 conflict findings; the
  `design_audit.py` precedence bug (verified by reading the code); the boundary agreement with
  `ui-guidelines-expert`, whose own boundary table points web work back to this skill.

**High confidence, well-documented outside this repo but not re-verified live here**:
- FID retirement / INP promotion to Core Web Vital (a 2024 Chrome change) — the basis of C1.
- WCAG contrast tiers (AA 4.5:1/3:1, AAA 7:1/4.5:1) and WCAG 2.2 SC 2.5.8 24×24 minimum — C4, C5.
- A web search for current-2026 Core Web Vitals status returned no results, so the *present-day*
  metric set and thresholds are taken from established knowledge and should be re-checked before
  being quoted in a client-facing or compliance document.

**Medium confidence**:
- The C3 motion-budget table is a sensible calibration, not a measured standard; the exact
  per-project numbers should be tuned against the project's own field data.
- The claim that `oklch` and the View Transitions API are safe defaults depends on the project's
  browser-support matrix — verify against it before relying on either.

**Low confidence / explicitly unverified**:
- The 2024–2025 trend list's continued currency (C8). Several entries (Web3 design patterns,
  spatial-computing interfaces) were speculative bets when written; their 2026 status was **not**
  verified. Do not recommend a trend as a dependency without a current check.
- No claim in this skill has been validated against live user data; all performance and
  accessibility targets are industry-standard thresholds, not results measured on the user's site.
