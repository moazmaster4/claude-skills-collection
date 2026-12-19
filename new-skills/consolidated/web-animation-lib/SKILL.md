---
name: web-animation-lib
description: "Web animation across 8 libraries and 4 complexity tiers — pick the right tool and write it correctly the first time. Covers AOS scroll reveals, Locomotive Scroll smooth scrolling/parallax, GSAP + ScrollTrigger timelines & pinning, Motion/Framer Motion React animations, React Spring physics, Lottie/dotLottie designer animations, Anime.js v4 SVG & sequences, and lightweight 3D (Zdog, Vanta.js, Vanilla-Tilt). Use for ANY task that moves DOM elements: scroll animations, parallax, micro-interactions, hover/tap/drag gestures, page transitions, layout animations, exit animations, spring physics, animated icons/loading spinners, SVG morphing or line drawing, staggered reveals, pinned/scrolled sections, hero backgrounds, card tilt effects, or choosing between animation libraries. Includes a decision matrix so you never pick the wrong library."
license: MIT
metadata:
  version: 1.0.0
  category: engineering
  consolidated_from:
    - lightweight-3d-effects
    - locomotive-scroll
    - lottie-animations
    - motion-framer
    - react-spring-physics
    - scroll-reveal-libraries
    - gsap-scrolltrigger
    - animejs
  updated: 2026-09-17
---

# Web Animation Libraries

One skill for every mainstream web-animation library. The hard part with animation
is rarely the syntax — it is picking the right library for the job and not
shooting yourself in the foot with performance, cleanup, or accessibility. This
skill gives you a **decision matrix first**, then the per-library detail.

**Principle: match the tool to the tier.** A marketing page that needs
fade-in-on-scroll does not need GSAP. A scroll-driven storytelling experience
will fight AOS every step of the way. Reaching for the most powerful tool by
default is the single most common animation mistake.

---

## When to use

Any task where DOM elements, SVG, canvas, or React components need to move:

- Scroll-triggered reveals, parallax, pinning, scrubbing, horizontal scroll
- Micro-interactions: hover, tap, press, drag, focus
- Page/route transitions, enter/exit animations, layout reflow animations
- Physics-based or spring motion, momentum/inertia, gesture-driven movement
- Designer-authored animation (After Effects → Lottie), animated icons, loaders
- SVG line-drawing, path morphing, staggered grid reveals
- Decorative depth: pseudo-3D illustrations, animated WebGL backgrounds, tilt cards
- Sequenced/choreographed multi-step animation timelines

**When NOT to use this skill (use CSS instead):**

- A simple infinite loop (spinner, pulsing dot, slow rotation) — a 6-line
  `@keyframes` rule beats every library here (see Rule R5).
- A two-state transition already expressible as `transition: ...` in CSS.
- Animating layout properties (`width`, `height`, `top`, `left`) as a design
  choice rather than a measured necessity — see Rule R4.

---

## Step 0 — The decision matrix (start here)

Pick the row that matches the job. If two rows match, take the simpler one.

| # | Job | Stack / constraint | Mode (library) | Bundle cost |
|---|-----|--------------------|----------------|-------------|
| 1 | "Make things fade/slide in on scroll" on a marketing/content page | Any; no framework preference; want it in minutes | **Mode 1 — AOS** | ~13KB, CSS-driven |
| 2 | Whole-page smooth/"Apple-style" scrolling, parallax depth, sticky sections | Immersive landing/storytelling site | **Mode 2 — Locomotive Scroll** | ~30KB + scroll-hijack cost |
| 3 | Precise scroll-synced animation, pinning, scrubbing, timelines, SVG/canvas/WebGL choreography | Need real control; professional-grade | **Mode 3 — GSAP + ScrollTrigger** | ~27KB+ |
| 4 | React component animation: gestures, layout/shared-layout, exit, state-driven motion | React/Next/Vite + React 18+ | **Mode 4 — Motion (Framer Motion)** | ~30KB, tree-shakeable |
| 5 | Natural, interruptible, physics-accurate motion; momentum/gesture with velocity | React; feel must be organic | **Mode 5 — React Spring (+Popmotion)** | ~20KB |
| 6 | Designer-built animation from After Effects; pixel-perfect icons, loaders, onboarding | You have the .json/.lottie asset | **Mode 6 — Lottie / dotLottie** | ~50-250KB, renderer-dependent |
| 7 | SVG morphing/line-drawing, stagger grids, lightweight sequences, no React | Framework-agnostic; bundle size matters | **Mode 7 — Anime.js v4** | ~9KB gzipped |
| 8 | Decorative pseudo-3D icons, animated hero backgrounds, mouse/gyro card tilt | Landing-page polish; no full 3D engine needed | **Mode 8 — Zdog / Vanta.js / Vanilla-Tilt** | 8.5-120KB |

**Quick rules of thumb:**

- **Not in React?** The field narrows to AOS (simplest), Anime.js (sequences/SVG),
  GSAP (anything complex), Lottie (designer assets).
- **In React?** Default to Mode 4 (Motion) for UI/gestures/layout, Mode 5
  (React Spring) when the motion must feel physical and carry velocity.
- **Scroll is the whole experience?** GSAP ScrollTrigger (Mode 3), plus
  Locomotive (Mode 2) only if you also want hijacked smooth scrolling.
- **The animation came from a designer's timeline?** It is a Lottie (Mode 6) —
  do not re-implement it in code.
- **Need real 3D scenes (not decorative)?** This skill is the wrong tool — use a
  Three.js / React Three Fiber skill instead. Mode 8 is deliberately *not* that.

---

## Modes

### Mode 1 — Scroll Reveal with AOS
*(source: `scroll-reveal-libraries`)*

CSS-driven, data-attribute API, framework-agnostic. The right answer for the
80% of "animate on scroll" requests.

```html
<link rel="stylesheet" href="https://unpkg.com/aos@next/dist/aos.css" />
<script src="https://unpkg.com/aos@next/dist/aos.js"></script>
<script>
  AOS.init({
    duration: 800,
    offset: 120,
    once: true,           // animate only once (better performance)
    disable: 'mobile'     // or: () => window.innerWidth < 768
  });
</script>

<div data-aos="fade-up" data-aos-delay="200">Content</div>
```

Built-in families: `fade-*`, `slide-*`, `zoom-*`, `flip-*` (full catalog in
`references/scroll-reveal-libraries_animation_catalog.md`).

**Gotchas:** call `AOS.refresh()` (or `refreshHard()`) after any DOM insertion
or route change, or new elements never animate. Per-element duration/delay
attributes cap at 3000ms — for longer, register custom CSS:
`body[data-aos-duration='4000'] [data-aos] { transition-duration: 4000ms; }`.

### Mode 2 — Smooth Scrolling & Parallax with Locomotive Scroll
*(source: `locomotive-scroll`)*

Hardware-accelerated smooth scroll, element-level parallax speed, viewport
detection, sticky, and horizontal scroll layouts.

```javascript
import LocomotiveScroll from 'locomotive-scroll';
import 'locomotive-scroll/dist/locomotive-scroll.css';

const scroll = new LocomotiveScroll({
  el: document.querySelector('[data-scroll-container]'),
  smooth: true,
  lerp: 0.1,                        // lower = smoother
  smartphone: { smooth: false },    // disable on mobile (performance + a11y)
  tablet: { smooth: true, breakpoint: 1024 }
});
```

```html
<div data-scroll-container>
  <div data-scroll-section>
    <div data-scroll data-scroll-speed="2">Parallax: moves 2x scroll</div>
    <div data-scroll data-scroll-speed="-1">Reverse parallax</div>
    <div data-scroll data-scroll-sticky>Sticks within its section</div>
    <div data-scroll data-scroll-call="playVideo" data-scroll-id="hero">Event</div>
  </div>
</div>
```

**Pairing with GSAP:** Locomotive hijacks native scroll, so ScrollTrigger needs
a `scrollerProxy`. The full, tested integration is in
`references/locomotive-scroll_gsap_integration.md` and generator script
`scripts/locomotive_gsap_integration.py` — do not write it from memory.

**Gotchas:** `position: fixed` breaks inside the scroll container (use
`data-scroll-sticky`, or place fixed nav *outside* the container). Call
`scroll.update()` after dynamic content. Always `scroll.destroy()` on unmount.

### Mode 3 — Timeline Choreography with GSAP + ScrollTrigger
*(source: `gsap-scrolltrigger`)*

The industry-standard engine. Use when you need pinning, scrubbing, snapping,
batch reveals, matchMedia-conditional animation, or sequencing across many
elements, SVG, canvas, or Three.js.

```javascript
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
gsap.registerPlugin(ScrollTrigger);          // forgetting this is the #1 bug

// Scrubbed, scroll-linked animation
gsap.to('.box', {
  x: 500,
  scrollTrigger: {
    trigger: '.box',
    start: 'top center',                     // "trigger-position viewport-position"
    end: 'bottom center',
    scrub: 1,                                // true = instant; number = catch-up seconds
    toggleActions: 'play none none reverse'  // onEnter onLeave onEnterBack onLeaveBack
  }
});

// Pin a section while scrolling
ScrollTrigger.create({ trigger: '.panel', start: 'top top', end: '+=500', pin: true });

// Loop over multiple elements — NOT one shared selector (see pitfall below)
gsap.utils.toArray('.section').forEach(section => {
  gsap.to(section, { y: -100, scrollTrigger: { trigger: section, scrub: true } });
});
```

**Gotchas:** put `scrollTrigger` on the *parent timeline*, not on individual
tweens inside it. Two tweens on the same element conflict — use `fromTo` or
`immediateRender: false`. Kill triggers on unmount (`ScrollTrigger.getAll()
.forEach(t => t.kill())`, or `useGSAP` with `scope` for automatic cleanup).
Use `invalidateOnRefresh: true` when values depend on viewport size.

### Mode 4 — React UI Motion with Motion (Framer Motion)
*(source: `motion-framer`)*

Declarative React animation: `motion` components, variants, gestures
(`whileHover`/`whileTap`/`whileDrag`/`whileInView`), `AnimatePresence` exit
animations, layout and shared-layout (`layoutId`) animations.

```jsx
import { motion, AnimatePresence } from "framer-motion";

const variants = {
  hidden: { opacity: 0, y: 20 },
  visible: { opacity: 1, y: 0, transition: { staggerChildren: 0.1 } }
};

<motion.ul variants={variants} initial="hidden" whileInView="visible" viewport={{ once: true }}>
  <motion.li variants={itemVariants} />
</motion.ul>

// Exit animations REQUIRE AnimatePresence + unique key
<AnimatePresence>
  {isOpen && <motion.div key="modal" initial={{opacity:0}} animate={{opacity:1}} exit={{opacity:0}} />}
</AnimatePresence>

// Shared element transition
<motion.img layoutId="product-image" onClick={() => setExpanded(true)} />
```

**Gotchas:** exit animation silently does nothing without `AnimatePresence`
wrapping a *direct* child with a unique `key`. A `transition` on the component
does not apply to `whileHover` — put the transition *inside* the gesture prop.
Use `layout="position"` to avoid the cost of full layout animation; use
`layoutId` sparingly (global element tracking). Respect reduced motion with
`useReducedMotion()`.

### Mode 5 — Physics-Based Motion with React Spring (+ Popmotion)
*(source: `react-spring-physics`)*

Springs, not durations. Interruptible, velocity-preserving, organic. The right
choice for gesture-driven and momentum motion.

```jsx
import { useSpring, animated, config } from '@react-spring/web'

// Imperative control: use the FUNCTION form with a deps array
const [springs, api] = useSpring(() => ({ from: { x: 0 } }), [])

const handleClick = () => api.start({
  to: { x: 100 },
  config: config.wobbly,                  // real presets: default/gentle/wobbly/stiff/slow/molasses
  velocity: springs.x.getVelocity()       // preserve momentum on interruption
})

return <animated.button onClick={handleClick} style={springs}>Click</animated.button>
```

Also: `useTrail` (staggered trail), `useTransition` (list enter/exit),
`useSprings` (batched), `useScroll` (scroll-linked springs), `useInView`.
Popmotion adds low-level `spring`/`inertia`/`decay` for non-React or
grid-snapping inertia (see `references/react-spring-physics_popmotion_api.md`).

**Gotchas:** object-config `useSpring({from})` gives no `api` — do not mix the
two forms. Animate individual numeric values, never a composed
`transform: "translateX(..) rotate(..)"` string. Raise `config.precision`
(default 0.0001) to cut re-renders. `Globals.assign({ skipAnimation: true })`
for reduced-motion/testing.

### Mode 6 — Designer Animations with Lottie / dotLottie
*(source: `lottie-animations`)*

Renders After Effects exports (Bodymovin JSON, or compressed `.lottie`) as
scalable vector animation. Use when the asset exists — do not hand-rebuild
designer motion.

```jsx
import { DotLottieReact } from '@lottiefiles/dotlottie-react';

<DotLottieReact src="/animations/loader.lottie" loop autoplay style={{ height: 120 }} />
```

Library choice: `@lottiefiles/dotlottie-web` / `-react` (modern, compressed,
recommended for production), `lottie-web` (original, SVG/canvas/html
renderers), `lottie-react` (JSON + built-in `interactivity` for scroll/cursor
modes). Renderers: **SVG** = best quality/slower, **canvas** = faster for
complex animation, **html** = simple only.

**Gotchas:** `.destroy()` on unmount and `removeEventListener` every handler.
Prefer `.lottie` over `.json` (up to ~90% smaller). Not all After Effects
features export — no 3D layers, limited blend modes/expressions/mattes, no
layer effects like drop shadow (bake them into shapes). Lazy-load with
IntersectionObserver for below-the-fold animation. `DotLottieWorker` for heavy
animation off the main thread.

### Mode 7 — SVG & Lightweight Sequences with Anime.js v4
*(source: `animejs` — **corrected to the v4 API**)*

Small (~9KB), framework-agnostic, best-in-class for SVG path morphing,
line-drawing, and staggered grid reveals.

> **⚠ API correction.** The source skill taught the v3 API (`import anime from
> 'animejs'`, `anime({targets})`, `anime.stagger`, `easing: 'easeInOutQuad'`).
> **v4 removed that API.** v4 uses named exports, the target as the first
> argument, and dropped easing name prefixes. All snippets below are v4.

```javascript
import { animate, stagger, createTimeline, setDashoffset } from 'animejs';

// Basic — target is the FIRST argument, no `targets` property
animate('.element', { x: 250, rotate: '1turn', opacity: [0, 1], duration: 800, ease: 'inOutQuad' });

// Stagger from center of a grid
animate('.grid-item', {
  scale: [0, 1],
  delay: stagger(50, { grid: [14, 5], from: 'center', axis: 'x' }),
  ease: 'outElastic(1, .8)'
});

// SVG line drawing
animate('path', { strokeDashoffset: [setDashoffset, 0], duration: 2000, ease: 'inOutQuad' });

// Timeline — defaults object, .add(target, props, position)
const tl = createTimeline({ defaults: { duration: 750, ease: 'outExpo' } });
tl.add('.title',   { y: [-50, 0], opacity: [0, 1] })
  .add('.button',  { scale: [0, 1] }, '-=300');   // relative offset, not bare '300'
```

v4 changes to remember: `anime()` → `animate()`; `targets` property gone;
`anime.timeline()` → `createTimeline({defaults})`; `anime.stagger` → imported
`stagger`; `easing:` → `ease:` and `'easeInOutQuad'` → `'inOutQuad'`;
`direction: 'alternate'` → `alternate: true`; `anime.setDashoffset` → imported
`setDashoffset`.

**Gotchas:** individual transform props (`x`, `rotate`, `scale`) — never the
`transform` string. Non-transform values need units (`width: '200px'`, not
`200`). `.add(props, '500')` is *absolute* time; `'-=500'` is relative. Infinite
JS loops drain battery — use CSS `@keyframes` instead (Rule R5).

### Mode 8 — Decorative 3D & Depth: Zdog, Vanta.js, Vanilla-Tilt
*(source: `lightweight-3d-effects`)*

For polish, not scenes. **Zdog** — pseudo-3D vector illustrations (canvas/SVG,
~28KB, drag-rotate built in). **Vanta.js** — animated WebGL backgrounds on
Three.js/p5 (Waves, Net, Clouds, Birds, Fog, Globe…). **Vanilla-Tilt.js** —
mouse/gyroscope tilt with optional glare (~8.5KB, no dependencies).

```javascript
// Vanta — colors are hex NUMBERS, never strings
VANTA.WAVES({ el: "#hero", color: 0x23153c, shininess: 30, waveHeight: 15, waveSpeed: 0.75 });

// Vanilla-Tilt — declarative
<div class="card" data-tilt data-tilt-glare data-tilt-max-glare="0.5" data-tilt-scale="1.1">
  <div class="layer" style="transform: translateZ(40px)">Content</div>
</div>

// Zdog — remember updateRenderGraph() in the rAF loop
function animate() { illo.rotate.y += 0.03; illo.updateRenderGraph(); requestAnimationFrame(animate); }
```

**Gotchas:** max 1–2 Vanta instances per page, and fall back to a static
gradient on mobile — a single WebGL background is the most common cause of a
janky landing page. `destroy()` Vanta and tilt instances on unmount in SPAs.
Zdog blank canvas = forgot `updateRenderGraph()`, zero-size canvas, or shapes
outside the view. Zdog shape budget ≈ under 100 for 60fps.

---

## Conflict resolutions — explicit decision rules

These are the places where members disagreed or where a naive reading would
bite. Follow the rule.

**R1 — Scroll-animation complexity ladder.** AOS → (React: Motion
`whileInView` / React Spring `useInView`) → GSAP ScrollTrigger → + Locomotive
for hijacked smooth scroll. *Use AOS when* simple fade/slide/zoom, minutes of
work, minimal JS. *Use GSAP ScrollTrigger when* timelines, pinning, scrubbing,
snap, precise scroll-sync, or SVG/canvas/WebGL animation. Never install GSAP
for a page of fade-ins; never fight AOS into a scrollytelling build.

**R2 — Do not port spring preset numbers between libraries.** Motion and React
Spring both expose preset *names* (gentle / wobbly / stiff / slow) with
**different values and different physics models** (Motion: `stiffness`/
`damping`; React Spring: `tension`/`friction`). "Wobbly" does not mean the same
motion in both. Tune within one library; do not copy numbers across.
(Confidence: high — the two models are documented separately.)

**R3 — Motion has no built-in named spring presets; React Spring does.** The
`motion-framer` member listed a "Spring presets" table (Gentle `stiffness:100,
damping:20`, Wobbly `200,10`, …). Those are **not** shipped Motion presets and
do not correspond to React Spring's real values either — the list is
unreliable and is dropped here. In Motion, configure springs numerically
(`stiffness`/`damping`/`mass`) or with v11+ `visualDuration` + `bounce`. In
React Spring, the real presets are `config.{default, gentle, wobbly, stiff,
slow, molasses}`. (Confidence: high — verified against both libraries'
documentation; see "Confidence" section.)

**R4 — Animate transforms and opacity only, everywhere.** All members agree:
animate `x/y`, `translateX/Y`, `scale`, `rotate`, `opacity` (GPU-composited).
Never animate layout properties (`left/top/width/height`) or the composed
`transform` string. Library-specific forms: Motion/React Spring use individual
props; Anime.js v4 and GSAP use `x`/`y`/`rotate`/`scale`; Vanta colors are hex
*numbers* (`0x23153c`), never strings.

**R5 — Infinite loops belong in CSS.** Anime.js's guidance (and the sane
default for every mode): a perpetual simple loop (rotation, pulse, shimmer) is
cheaper and more battery-friendly as `@keyframes`. Reserve JS rAF loops
(Zdog, Vanta) and `loop: true` Lottie/JS animations for motion that genuinely
needs them, and pause them when off-screen via `IntersectionObserver`.

**R6 — React state-driven vs timeline-driven.** *Use Motion or React Spring
when* the animation is a function of component state or gestures (hover, tap,
drag, layout, exit). *Use GSAP or Anime.js when* the animation is a
choreographed sequence independent of React state. Mixing both is fine and
common (Motion for gestures, GSAP for the hero timeline) — just do not drive
the same element's same property from two libraries.

**R7 — Exit animations: stay inside one library.** Motion's `AnimatePresence`
and React Spring's `useTransition` solve the same problem differently. Pick the
one matching the library already in the component. Motion requires
`AnimatePresence` as a *direct* parent plus a unique `key`; React Spring needs
`keys: item => item.id` on `useTransition`.

**R8 — Reduced motion is mandatory, not optional.** Every mode has a hook — use
it from the start, not as an audit afterward:
- AOS: `disable: () => window.matchMedia('(prefers-reduced-motion: reduce)').matches`
- Locomotive: `smooth: !prefersReducedMotion`; also offer a disable control
  because scroll-hijacking is itself an accessibility cost
- GSAP: `ScrollTrigger.matchMedia` for per-breakpoint animation, and a
  `prefers-reduced-motion` guard that skips non-essential motion
- Motion: `useReducedMotion()` (or `transition: { duration: 0 }`)
- React Spring: `Globals.assign({ skipAnimation: true })`
- Lottie/Vanta/Zdog: gate on `prefers-reduced-motion` and skip the effect

**R9 — Cleanup on unmount, always.** Every animation instance holds resources:
`destroy()` (Vanta, Vanilla-Tilt, Locomotive, Lottie/dotLottie), `pause()`
(Anime.js), `kill()`/`useGSAP({scope})` (GSAP), `removeEventListener` (Lottie
events). In React this belongs in the `useEffect` return. Un-destroyed
instances are the #1 SPA memory leak in animation code.

**R10 — Decorative 3D tiering.** Zdog / Vanta / Vanilla-Tilt (Mode 8) are for
*decorative* depth on otherwise flat pages. When 3D must respond to scroll or
state, escalate: GSAP animating Three.js objects (Mode 3), or
`@react-spring/three` / Motion values inside React Three Fiber's `useFrame`
(Mode 5/4). This skill stops at real scene authoring — hand that to a
Three.js/R3F skill.

---

## Step-by-step procedure

**1. Classify the job.** One sentence: what moves, what triggers it (scroll /
gesture / state / time), and what the deliverable is (marketing polish vs.
product UI vs. immersive experience).

**2. Pick the mode from the matrix.** Take the simplest sufficient row. Note
the bundle cost — if the project has no animation dependency yet and the need
is fade-in-on-scroll, the answer is AOS or CSS, not GSAP.

**3. Set the constraints up front.** Decide reduced-motion behavior (R8),
mobile/performance tier (disable or degrade), and off-screen pausing (R5)
*before* writing animation code.

**4. Scaffold.** Use the bundled generators to avoid boilerplate drift — e.g.
`python3 scripts/gsap_generate_animation.py`, `scripts/aos_generator.py`,
`scripts/motion_generate_component.py --type hover --name Button`,
`scripts/react_spring_generator.py --type scroll`, `scripts/animejs_generator.py
--type stagger`. Start from a starter template in `assets/` when one fits.

**5. Implement following the mode's canonical pattern and its gotchas.** Keep
animation to transforms/opacity (R4), add cleanup immediately (R9).

**6. Verify against this checklist:**
- [ ] Animates only transform/opacity (no layout properties, no `transform` string)
- [ ] `prefers-reduced-motion` handled and verified by toggling the OS setting
- [ ] Mobile: animation disabled or gracefully degraded; no scroll jank
- [ ] No unbounded growth: loops paused off-screen, instances destroyed on unmount
- [ ] Scroll positions recalculated after dynamic content (`scroll.update()`,
      `AOS.refresh()`, `ScrollTrigger.refresh()`)
- [ ] No two animations driving the same element's same property
- [ ] In React: exit animations wrapped in `AnimatePresence` with unique keys

---

## Output format

When this skill is active, deliver:

1. **The choice, stated explicitly** — which mode/library and one line on why
   the matrix row applies (and why a simpler row did not).
2. **Runnable code** for the chosen library — complete snippets (imports,
   registration calls like `gsap.registerPlugin`, cleanup), not fragments.
3. **The decision rules you applied** — call out any R-rule that shaped the
   implementation, especially reduced-motion and cleanup.
4. **A verification note** — the checklist items most likely to bite for this
   specific implementation.
5. **Bundled-resource pointers** when relevant — the script, reference file, or
   starter template the user should run next.

---

## Confidence & unverified claims

**High confidence (validated across members and/or docs):**
- The decision matrix tiers and each library's role — every member's own
  "when to use / when NOT to use" sections agree on this ordering.
- Anime.js v4 API (`animate`/`stagger`/`createTimeline`, `targets` dropped,
  `ease` naming, `alternate: true`) — verified against the official
  v3→v4 migration guide; the source skill's v3 snippets are broken on current
  installs and have been corrected here.
- React Spring `config` preset names and values (`default {tension:170,
  friction:26}`, gentle, wobbly, stiff, slow, molasses) — consistent with the
  library's documented API.
- Universal rules R4–R10 (transforms-only, CSS for infinite loops, cleanup,
  reduced motion) — all members state these independently.
- Locomotive↔ScrollTrigger `scrollerProxy` pattern — both members carry the
  identical integration; treated as validated and not reinvented.

**Medium confidence:**
- Bundle sizes (~13KB AOS, ~27KB GSAP, ~9KB Anime.js gzipped, ~28KB Zdog, ~8.5KB
  Vanilla-Tilt, ~120KB Vanta+Three) — vendor figures, approximate, and they
  shift with versions; verify against your bundler output rather than quoting.
- Lottie renderer performance guidance (SVG = quality, canvas = speed) — sound
  rule of thumb, but real cost depends on the specific composition's layer count.
- dotLottie "up to 90% smaller than JSON" — vendor claim, treat as best case.

**Low confidence / unverified:**
- The Motion "spring presets" table from the `motion-framer` member — no such
  named presets ship with Motion, and the listed values match no documented
  preset set. **Dropped** rather than propagated (R3).
- Exact CDN/lighthouse performance claims ("60fps on most devices" for Vanta)
  — marketing language, not a measurable guarantee; do not promise it.
- The member-stated LottieFiles catalog size ("100,000+ free animations") —
  plausible but unverified; do not treat as a spec.

---

## Bundled resources

**`scripts/`** — generators (run with `python3 scripts/<name>`; most support
`--list` and interactive mode):
- GSAP: `gsap_generate_animation.py`, `gsap_timeline_builder.py`
- Locomotive: `locomotive_config_generator.py`, `locomotive_gsap_integration.py`
- Motion: `motion_generate_component.py`, `motion_variant_builder.py`
- React Spring: `react_spring_generator.py`, `spring_physics_calculator.py`
- AOS: `aos_generator.py`, `aos_config_builder.py`
- Lottie: `generate_lottie_component.py`, `optimize_lottie.py`
- Anime.js v4: `animejs_generator.py` (corrected to v4 — the source's
  `animation_generator.py` emitted v3 code and was not copied as-is)
- Zdog/Vanta: `generate_zdog.py`, `setup_vanta.py`

**`references/`** — per-library API references and deep dives, prefixed by
source member (e.g. `gsap-scrolltrigger_easing_guide.md`,
`animejs_stagger_guide.md`, `lottie-animations_after_effects_export.md`,
`lightweight-3d-effects_vantajs_effects.md`). Note: `animejs_api_reference.md`
and the anime.js reference files still document the **v3** API — use them for
concepts and parameter semantics, but write code in v4 per Mode 7.

**`assets/`** — starter templates and example sets: `starter_gsap_scroll/`,
`starter_locomotive/`, `starter_lottie/`, `starter_motion/`,
`starter_lightweight_3d/`, plus example collections (`gsap_examples/`,
`motion_examples/`, `lightweight_3d_examples/`) and the `gsap_easings/`
easing visualizer.
