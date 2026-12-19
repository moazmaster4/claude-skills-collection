---
name: animated-ui-components
description: "Drop-in animated React UI components from Magic UI and React Bits — pick the right component, install it cleanly, and keep it fast and accessible. Use when a landing page, marketing site, dashboard, or app needs pre-built animated components (shimmer buttons, border beams, grid patterns, marquees, blur/CountUp text, magnet, dock, stepper, particles/aurora backgrounds) instead of hand-writing animation. Triggers on: Magic UI, React Bits, magicui.design, reactbits.dev, animated component library, shadcn animated components, shimmer button, border beam, marquee, BlurText, CountUp, Magnet Dock, animated grid pattern, particle background, or choosing between animated component libraries."
license: MIT
metadata:
  version: 1.0.0
  category: engineering
  domain: creative / web
  consolidated_from:
    - animated-component-libraries
  sibling_skills:
    - web-animation-lib
    - interactive-animation
  updated: 2026-09-20
---

# Animated UI Components

One skill for **component-level** animated UI: pre-built, copy-paste React
components from **Magic UI** and **React Bits**, plus the install, performance,
and accessibility discipline to use them in production.

**Principle: reach for a component before reaching for a timeline.** If a
pre-built component solves the job, install it and theme it — do not hand-roll
Framer Motion or GSAP for it. Conversely, if the need is a bespoke choreographed
sequence, this is the wrong skill and `web-animation-lib` is the right one.

---

## When to use

- A landing page, marketing site, portfolio, or SaaS dashboard needs animated
  polish: shimmer CTA buttons, animated borders, grid/dot background patterns,
  infinite marquees, animated stat counters, magnetic cursors/cards.
- You want the effect **today**, with copy-paste code, rather than designing and
  tuning an animation by hand.
- The project is React (Next.js / Vite / Remix) with Tailwind CSS. Magic UI
  additionally assumes a shadcn/ui-style setup (`cn()` utility, `components/ui/`
  convention).
- You need to decide *which* animated component, or *which library*, fits a
  given visual goal and performance budget.

**When NOT to use this skill:**

- You need a **custom choreographed animation**, scroll-scrubbed timeline, or
  physics with real velocity → use **`web-animation-lib`** (it owns GSAP,
  Anime.js, Motion/Framer Motion as *authoring* tools, Locomotive Scroll, AOS,
  React Spring, Lottie).
- The animation came from a **designer's After Effects timeline** (.json /
  .lottie) → **`web-animation-lib`** Mode 6 (Lottie); do not re-implement it.
- You need **stateful interactive art / controllable rigged characters** →
  **`interactive-animation`** (Rive).
- You need a **real 3D scene** (not a decorative particle layer) → a
  Three.js / React Three Fiber skill, not React Bits `Particles`.
- A plain CSS `@keyframes` loop or `transition` already covers it (spinner,
  pulse, hover color change). Pre-built components are not a shortcut for
  two-state transitions.

---

## Step 0 — Which library? (decision table)

| Need | Pick | Why |
|------|------|-----|
| You already use shadcn/ui, or want CLI install + `cn()` theming | **Magic UI** | Installs via `npx shadcn@latest add <url>`; follows shadcn conventions; TypeScript-first |
| Structural/layout decoration: grid & stripe patterns, marquees, bento grids, border beams, spinning text | **Magic UI** | These are its strongest, most stable categories |
| Text micro-interactions (word/char reveal, count-up, circular/spinning text) | **React Bits** | Purpose-built and self-contained |
| Pointer-driven interaction (magnetic pull, macOS dock, steppers, cursor trails) | **React Bits** | Interaction is the library's center of gravity |
| Hero background effects (Particles, Plasma, Aurora, blobs) | **React Bits** | Includes CSS *and* WebGL options; check deps per component |
| Minimal dependencies, no shadcn setup, Vite + plain Tailwind | **React Bits** | Copy-paste, per-component deps only |
| Both at once | **Mode 3 (Combined)** | Common in practice — see the split rule below |

**Split rule for Mode 3:** Magic UI owns *structure and surface* (patterns,
marquees, beams, grids, shimmer buttons); React Bits owns *motion and
interaction* (text reveals, counters, magnet, dock, background particles).
Crossing them the other way (React Bits for layout, Magic UI for pointer
physics) is not wrong, just not where either library is strongest.

---

## Modes

### Mode 1 — Magic UI (shadcn ecosystem)

Stack: **Tailwind CSS** + **`motion`** (imported as `motion/react`) +
**shadcn/ui conventions**. Components land in `components/ui/` and use `cn()`.

Install (recommended):

```bash
npx shadcn@latest add https://magicui.design/r/animated-beam
```

Manual install fallback:

```bash
# 1. Copy the component into components/ui/
# 2. Install the runtime dependency
npm install motion clsx tailwind-merge
# 3. Add any required CSS keyframes to globals.css (see "CSS step" below)
# 4. Ensure cn() exists in lib/utils.ts
```

Canonical component shape:

```typescript
import { cn } from "@/lib/utils"
import { motion } from "motion/react"

interface ComponentProps extends React.ComponentPropsWithoutRef<"div"> {
  customProp?: string
  className?: string
}

export function MagicComponent({ className, customProp, ...props }: ComponentProps) {
  return (
    <motion.div className={cn("base-styles", className)} {...props}>
      {/* content */}
    </motion.div>
  )
}
```

Required utility (`lib/utils.ts`) — nothing Magic UI installs works without it:

```typescript
import clsx, { ClassValue } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}
```

Typical composition — pattern background + shimmer CTA + border-beam card:

```typescript
import { GridPattern } from "@/components/ui/grid-pattern"
import { ShimmerButton } from "@/components/ui/shimmer-button"
import { BorderBeam } from "@/components/ui/border-beam"
import { Card } from "@/components/ui/card"

export default function CTASection() {
  return (
    <div className="relative flex gap-4 items-center">
      <ShimmerButton
        shimmerColor="#ffffff"
        shimmerSize="0.05em"
        shimmerDuration="3s"
        borderRadius="100px"
        background="rgba(0, 0, 0, 1)"
        className="px-8 py-3"
      >
        Get Started
      </ShimmerButton>

      <Card className="relative w-[350px] overflow-hidden">
        <div className="p-6">
          <h3 className="text-2xl font-bold">Premium Plan</h3>
          <p className="text-gray-600">Unlock all features</p>
        </div>
        <BorderBeam duration={8} size={100} />
      </Card>
    </div>
  )
}
```

The **CSS step** (only needed for components that ship keyframes — marquee,
shimmer-button, border-beam, animated-grid-pattern, ripple). Tailwind v4,
CSS-first:

```css
/* app/globals.css */
@theme inline {
  --animate-ripple: ripple var(--duration, 2s) ease calc(var(--i, 0) * 0.2s) infinite;
  --animate-shimmer-slide: shimmer-slide var(--speed) ease-in-out infinite alternate;
  --animate-marquee: marquee var(--duration) linear infinite;
  --animate-marquee-vertical: marquee-vertical var(--duration) linear infinite;
}

@keyframes ripple {
  0%, 100% { transform: translate(-50%, -50%) scale(1); }
  50% { transform: translate(-50%, -50%) scale(0.9); }
}
@keyframes shimmer-slide {
  to { transform: translate(calc(100cqw - 100%), 0); }
}
@keyframes marquee {
  from { transform: translateX(0); }
  to { transform: translateX(calc(-100% - var(--gap))); }
}
@keyframes marquee-vertical {
  from { transform: translateY(0); }
  to { transform: translate(calc(-100% - var(--gap))); }
}
```

Catalog coverage: `grid-pattern`, `animated-grid-pattern`, `interactive-grid`,
`striped-pattern`, `shimmer-button`, `border-beam`, `spinning-text`, `marquee`,
`bento-grid`, `globe` — full prop tables in
`references/magic_ui_components.md`. Which components require CSS is recorded
per component in `scripts/component_importer.py`.

### Mode 2 — React Bits (copy-paste, minimal deps)

Stack: copy the component source from reactbits.dev into your project; install
only that component's dependencies.

```bash
# Animation components
npm install framer-motion
# WebGL components (Particles, Plasma)
npm install ogl
```

Install path and import convention differ from Magic UI — relative, and one
component per file:

```jsx
import BlurText from './components/BlurText'

<BlurText
  text="Transform your ideas into reality"
  delay={100}
  animateBy="words"      // "words" | "characters"  -- no other values
  direction="top"        // "top" | "bottom" | "left" | "right"
  className="text-5xl font-bold"
/>
```

Categories and the go-to component per job:

- **Text**: `BlurText` (word/char reveal), `CircularText`, `CountUp`, `SpinningText`
- **Interactive**: `Magnet`, `Dock` (macOS-style magnification), `Stepper`, `MagicButton`
- **Layout**: `AnimatedList`, `Bento Grid`
- **Backgrounds**: `Particles` (WebGL/`ogl`), `Plasma` (WebGL/`ogl`), `Aurora` (CSS, no `ogl`), `BlobCursor`

CountUp for stats:

```jsx
<CountUp
  end={99.9}
  duration={2.5}
  decimals={1}
  suffix="%"
  className="text-6xl font-bold text-green-600"
/>
```

Dock with physics:

```jsx
<Dock
  items={dockItems}
  spring={{ mass: 0.15, stiffness: 200, damping: 15 }}
  magnification={80}
  distance={250}
  panelHeight={70}
  baseItemSize={55}
/>
```

Catalog with props for `blur-text`, `count-up`, `magnet`, `particles`,
`marquee`, `shimmer-button`, `grid-pattern`, `animated-grid-pattern` is in
`references/react_bits_components.md` and generatable via
`scripts/props_generator.py`.

### Mode 3 — Combined (both libraries in one project)

Use Magic UI for structure/surface and React Bits for motion/interaction:

```jsx
// Magic UI: patterns and structural components
import { GridPattern } from "@/components/ui/grid-pattern"
import { BorderBeam } from "@/components/ui/border-beam"
import { Marquee } from "@/components/ui/marquee"
// React Bits: interactive elements and effects
import BlurText from './components/BlurText'
import CountUp from './components/CountUp'
import Particles from './components/Particles'

export default function LandingPage() {
  return (
    <main>
      <section className="relative h-screen">
        <Particles particleCount={150} />
        <GridPattern squares={[[4, 4], [8, 2], [12, 6]]} className="opacity-30" />
        <BlurText text="Next-Generation Platform" className="text-7xl font-bold" />
      </section>
      <section><CountUp end={10000} suffix="+" /></section>
      <section><Marquee>{/* testimonial cards */}</Marquee></section>
    </main>
  )
}
```

---

## Conflict resolutions (decision rules)

These are the ambiguities inside the source material, settled once here so you
do not have to re-litigate them.

**R1 — `motion` vs `framer-motion` package (real, bites everyone).**
Magic UI components import from `"motion/react"` (package `motion`); React Bits
components import from `"framer-motion"` (package `framer-motion`).
*Rule:* **match whatever the file you copied actually imports — the copied file
is the source of truth, not this skill.** In a Mode 3 project you will have both
packages installed; that is acceptable and expected, but never `import` from a
package you have not installed, and do not "normalize" one library's imports to
the other's — you will break the component. Note `motion` is the successor
package, so for a *new* project prefer Magic UI's `"motion/react"` convention.

**R2 — `animateBy="none"` is invalid.** The source's accessibility tip passes
`animateBy="none"` for reduced motion, but the prop only accepts `"characters"`
or `"words"`.
*Rule:* to honor `prefers-reduced-motion`, either (a) set `delay={0}` and keep a
valid `animateBy`, or (b) **conditionally render plain text instead of the
animated component.** Prefer (b) — it is the only fully correct option:

```jsx
import { useReducedMotion } from "framer-motion"   // or "motion/react"

export function Heading() {
  const reduce = useReducedMotion()
  return reduce
    ? <h1 className="text-5xl font-bold">Transform your ideas into reality</h1>
    : <BlurText text="Transform your ideas into reality" animateBy="words" className="text-5xl font-bold" />
}
```

**R3 — never read `window` / `navigator` during render.** The source examples
call `window.innerWidth`, `window.matchMedia(...)`, and
`navigator.hardwareConcurrency` directly in the component body. That breaks SSR
(Next.js) with "window is not defined" and gives a hydration mismatch.
*Rule:* all device/preference detection happens in `useEffect` + `useState`
(Rule R2's `useReducedMotion()` also handles this correctly):

```jsx
const [isMobile, setIsMobile] = useState(false)
useEffect(() => setIsMobile(window.innerWidth < 768), [])
```

**R4 — is Aurora a WebGL component?** The source is internally split:
`react_bits_components.md` groups Aurora with "WebGL Components (Particles,
Plasma, Aurora)", while `scripts/component_importer.py` lists Aurora with **no
dependencies** and the SKILL body names only Particles and Plasma as WebGL.
*Rule:* **trust the dependency table — treat Aurora as CSS-based (no `ogl`).**
The decisive test is one line: `grep -E "^import" components/Aurora.jsx`. If
your copied file imports `ogl` or three, install what it imports; the version
you copy is authoritative over any catalog.

**R5 — Tailwind v3 or v4?** The source mixes `tailwind.config.js` `content`
paths (v3 style) with `@theme inline` CSS (v4 style).
*Rule:* **v4 (CSS-first)** → keyframes and `--animate-*` tokens live in
`globals.css` as shown above; a JS config is optional. **v3** → put keyframes in
`tailwind.config.js` under `theme.extend.keyframes` / `theme.extend.animation`,
and make sure `content` globs include `./components/**/*.{js,jsx,ts,tsx}` —
omitting it is the single most common "my classes don't apply" failure.

**R6 — TypeScript prop base type.** *Use `React.ComponentPropsWithoutRef<"div">`
when following Magic UI conventions; use `React.HTMLAttributes<HTMLDivElement>`
when writing a React Bits-style standalone component.* Both are in the source
and they are not in conflict — they match two different integration styles.
Extend, never redeclare, `className`.

**R7 — z-index layering for background components.** Patterns and effects paint
*behind* content: background gets `absolute inset-0 -z-10` (or the component's
own positioning plus a `[mask-image:...]`), content gets `relative z-10`. If
content is unclickable, this is the cause.

---

## Step-by-step procedure

1. **Classify the goal.** Is it surface/structure (→ Magic UI) or
   motion/interaction (→ React Bits)? If unsure, check the decision table.
2. **Check the boundary.** If the answer is "I need to *write* a custom
   animation," stop — that is `web-animation-lib`, not this skill.
3. **Pick the component.** Read `references/magic_ui_components.md` or
   `references/react_bits_components.md` for the prop table, or run
   `scripts/props_generator.py --list`.
4. **Install it.**
   - Magic UI: `npx shadcn@latest add https://magicui.design/r/<name>`
     (verify the URL resolves — registry slugs change; fall back to manual copy).
   - React Bits: copy the component source from reactbits.dev into
     `components/`, then `npm install` exactly the deps the file imports.
5. **Install prerequisites if missing:** `cn()` in `lib/utils.ts`
   (`clsx` + `tailwind-merge`), and the keyframe CSS for any Magic UI component
   flagged `css_required` in `scripts/component_importer.py`.
6. **Generate the props block** (optional but fast):
   `scripts/props_generator.py --component shimmer-button --format tsx --props '{"shimmerDuration":"2s"}'`
7. **Apply the accessibility rules.** Honor `prefers-reduced-motion` (R2),
   never touch `window`/`navigator` in render (R3).
8. **Apply the performance budget** (below) — especially for WebGL components.
9. **Verify:** run the dev server, confirm the animation plays, confirm content
   above a background component is still clickable (R7), and tab through the
   page to confirm keyboard focus is not hidden behind an effect.

---

## Performance budget

- **Lower the count before lowering the quality.** `numSquares` on mobile,
  `particleCount` on low-core devices, `repeat` on Marquee (2 instead of the
  default 4), `items.slice(0, 10)` — these are the levers that matter:
  ```typescript
  const isMobile = window.innerWidth < 768   // in useEffect, per Rule R3
  <AnimatedGridPattern numSquares={isMobile ? 20 : 50} duration={isMobile ? 6 : 4} />
  ```
- **Prefer CSS masks over clipping** for large patterns:
  `className="[mask-image:radial-gradient(400px_circle_at_center,white,transparent)]"`.
- **Progressive enhancement for WebGL:** gate `Particles`/`Plasma` on device
  capability and render a lighter CSS alternative (e.g. `GridPattern`) when the
  gate fails.
- **Lazy-load heavy components** with `React.lazy` / dynamic `import()`.
- **Defer non-critical animation init** with `requestIdleCallback` (feature-detect
  it; Safari lacked it for a long time).
- **Do not stack many heavy effects in one viewport.** Two WebGL heroes plus a
  marquee plus an animated grid on one page is a jank guarantee — pick one hero
  effect.

---

## Output format

When producing code for a request, deliver in this order:

1. **Install commands** — one block, runnable, with the exact package names
   (`motion` for Magic UI, `framer-motion` / `ogl` for React Bits).
2. **Prerequisites** — `lib/utils.ts` `cn()` and any keyframe CSS, only if not
   already present in the project.
3. **The component usage** — full, copy-paste-ready JSX/TSX with realistic props.
4. **One-line rationale** — why this component over the alternative, and which
   Mode (1 / 2 / 3) it belongs to.
5. **Accessibility + performance notes** — only the rules that apply to the
   components used (R2/R3 if animated text, R7 if a background, the performance
   budget if WebGL).

---

## Bundled assets

| Path | Contents |
|------|----------|
| `references/magic_ui_components.md` | Magic UI catalog: props, usage, required keyframes, combinations, Tailwind config, browser compat |
| `references/react_bits_components.md` | React Bits catalog: text, interactive, layout, background components + performance |
| `references/customization_guide.md` | Prop-driven customization for both libraries, theming with CSS variables, responsive props, a11y, composition |
| `scripts/component_importer.py` | Per-component install commands, dependency list, `css_required` flags. `--library magicui\|reactbits --component <name>` or interactive |
| `scripts/props_generator.py` | Generates a ready-to-paste props block per component. `--component <name> --format tsx\|jsx --props '<json>'` or `--list` |
| `assets/README.md` | Starter templates (Next.js + shadcn, Vite), landing-page and dashboard examples, accessibility-first and performance-optimized setups |

The two scripts cover a **subset** of the catalogs (8 components in
`props_generator.py`, 15 in `component_importer.py`). For anything outside that
subset, read the reference markdown for props — do not guess prop names.

---

## Confidence & unverified claims

- **High.** Component shapes, prop tables, install flows, the keyframe CSS, the
  `cn()` requirement, z-index layering, and the pitfall list all come verbatim
  or near-verbatim from the source skill's own validated material.
- **Medium.**
  - **R1 package split** (`motion`/`motion/react` for Magic UI vs
    `framer-motion` for React Bits). This is how the source's own code samples
    are written, so the rule is internally consistent, but I could not
    independently verify current package naming against the live registries —
    hence the "the copied file is the source of truth" rule, which is correct
    regardless of how the packages evolve.
  - **R4 (Aurora's renderer)** is resolved by deferring to the dependency
    table plus a one-line grep, not by asserting a renderer.
  - **R5 Tailwind version framing** is inferred from the mix of `@theme inline`
    and `tailwind.config.js` in the source; the per-version rule is standard
    practice, the source's own version was not stated.
  - The **`scripts/*.py` catalogs being partial** — the counts above were read
    from the files, not from library docs.
- **Low / unverified — treat as marketing numbers, not facts.**
  - "Magic UI = 150+ components" and "React Bits = 90+ components." These are
    the libraries' own headline claims, not audited counts; both catalogs grow
    and rename entries. Do not quote them in deliverables; point at the
    bundled references instead.
  - **Registry URLs** (`https://magicui.design/r/<slug>`) — verify each slug
    resolves before telling a user to run it; slugs have changed historically.
  - **Bundle sizes** are deliberately not stated here; the source did not
    measure them and neither did I.
- **Not a factual claim but a scope note:** this skill deliberately does **not**
  teach Framer Motion / Motion authoring — that is `web-animation-lib` Mode 4.
  Keeping that boundary is what prevents the two skills from contradicting each
  other.

## Related skills

- **`web-animation-lib`** — owns the animation *libraries* (GSAP, Anime.js,
  Motion/Framer Motion as authoring tools, React Spring, AOS, Locomotive,
  Lottie, lightweight pseudo-3D). This skill is the *consumer* of those
  primitives via pre-built components.
- **`interactive-animation`** — Rive: stateful, designer-controlled interactive
  animation. Not interchangeable with React Bits components.
- **`page-transitions`** — route/layout transitions specifically; this skill's
  `AnimatePresence`-based routing example belongs there conceptually.
- **Three.js / React Three Fiber skills** — real 3D scenes, as opposed to
  React Bits' decorative particle layers.
