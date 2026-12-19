---
name: page-transitions
description: Add fluid, SPA-like page transitions to multi-page websites with Barba.js. Use when animating route changes, making a multi-page site feel like a single-page app, wiring Barba.js lifecycle hooks, building transition rules by namespace or route, integrating GSAP timelines with page swaps, fixing broken page transitions (flicker, layout shift, stale title/meta, scripts not re-initializing), or deciding between Barba.js and framework routing for transitions.
version: 2.0.0
source_members:
  - barba-js
domain: engineering
works_with:
  - gsap-scrolltrigger
  - locomotive-scroll
  - motion-framer  # React alternative
bundled_assets:
  - scripts/transition_generator.py
  - scripts/project_setup.py
  - references/api_reference.md
  - references/hooks_guide.md
  - references/gsap_integration.md
  - references/transition_patterns.md
library_version_note: Targets Barba.js v2 (the member pins @barba/core ^2.9.7). See "Confidence & unverified claims" for the v3 caveat.
---

# Page Transitions with Barba.js

## When to use

- A traditional multi-page site (separate HTML files, server-rendered or static) should feel like an SPA: no hard reloads between pages.
- You need to animate the swap between the old and new page (fade, slide, curtain, staggered content, overlay wipe).
- You have per-page scripts, sliders, lightboxes, analytics, or third-party widgets that must re-initialize after a soft navigation.
- You are debugging an existing Barba.js integration: flicker on enter, layout shift in sync mode, stale `<title>`/meta, scripts dead after the first navigation.

**When NOT to use:** the site is already a real SPA (Next.js, React Router, SvelteKit) — use its own router transitions; the project needs SEO-critical content that must render without JS (Barba requires JS to navigate); the audience is on the open web with a hard requirement that every page load be a full document fetch.

**Choosing Barba.js vs framework transitions** (decision rule): Barba.js is for *multi-page architectures that stay multi-page* — it keeps server-rendered HTML and per-page URLs as the source of truth while hijacking the swap. If you already have a client-side router, adding Barba on top double-manages navigation; use the framework's own transition hooks (or `motion-framer` for React) instead.

## Modes / frameworks

**Mode 1 — Async (sequential) transition.** The default and safest. `leave` fully animates the current page out and *completes* before the container is swapped, then `enter` animates the new page in. Only one container is ever visible. Use when: pages differ a lot in height, you want a clean hand-off, or you are just starting.

**Mode 2 — Sync (crossfade/overlap) transition.** `sync: true` runs `leave` and `enter` concurrently, so both containers are in the DOM at once — crossfades, slides that overlap, directional wipes. Mandatory CSS applies (Rule 1 below). Use when: you specifically want overlapping motion.

**Mode 3 — Rule-based transitions.** A `transitions` array where each entry matches `from` / `to` (namespace or route) plus a nameless fallback last. Use when: different page pairs deserve different motion (e.g. product→product slides, everything else fades).

**Mode 4 — Overlay/curtain transitions.** Animate a fixed full-viewport overlay across the swap instead of the containers themselves. The most robust for layout shift, because the containers never need to coexist visibly. Use when: pages have very different heights, or for a branded reveal.

**Tooling:** `scripts/transition_generator.py` emits any of eight transition types (fade, crossfade, slide, slide-vertical, scale, stagger, curtain, custom) with correct sync/async wiring and the required CSS; `scripts/project_setup.py` scaffolds a complete runnable Vite project (multi-page inputs, GSAP, loader, curtain, responsive styles) in one command.

## Conflict resolutions (decision rules)

**Rule 1 — Every sync transition needs the absolute-positioning CSS. No exceptions.**
The source skill's sync examples (crossfade, slide) show `sync: true` with no positioning, while its own pitfall list warns that sync transitions cause layout shift. The pitfall is right: in sync mode Barba inserts the *next* container into the DOM alongside the current one, and in normal flow two block containers stack vertically — the page visibly jumps. Fix it once, globally:
```css
[data-barba="wrapper"]  { position: relative; }
[data-barba="container"]{ position: absolute; top: 0; left: 0; width: 100%; }
```
Without this, every sync transition is broken; with it, sync is safe. The bundled generator now emits this block for crossfade too (it already did for slide). **Use sync when** you accept the absolute layout (fixed-height or overflow-hidden wrapper); **use async when** you cannot guarantee wrapper height, since async only ever shows one container.

**Rule 2 — Set initial states in `beforeEnter`, not in `enter`.**
The skill shows both a CSS approach (`[data-barba="container"]{opacity:0}` toggled with a class) and a JS approach (`gsap.set(next.container, {opacity:0})` inside `enter`). Setting it in `enter` is racy: there is a frame between container insertion and the first GSAP tick in which the new page flashes at full opacity. Set initial states in `beforeEnter` (guaranteed before the container is visible) or in CSS. Prefer `gsap.fromTo` over `gsap.from` for enter animations — `gsap.from` assumes the element's current state is the *end* state, which is false if a previous transition left it mid-animation.

**Rule 3 — Clean up in `beforeLeave`, not `afterLeave`.**
By `afterLeave` the container is already gone from the DOM, so listeners you remove there reference detached nodes, and timers/intervals have already leaked across the transition. Destroy sliders, lightboxes, observers, and listeners in `beforeLeave` (or in the view's `beforeLeave`), and mirror every `afterEnter` setup with a `beforeLeave` teardown.

**Rule 4 — Namespace rules for static pages, `@barba/router` for dynamic segments.**
Namespace matching (`from: { namespace: 'product' }`) is built into `@barba/core` and needs no plugin — use it when pages map cleanly to a type. Use `@barba/router` when you need path patterns (`/products/:id`, `/blog/:category/:slug`) or when a route name must differ from the DOM namespace. Do not install the router for a handful of static pages; namespaces are less moving parts.

**Rule 5 — Always return a promise from `leave`/`enter`.**
A hook that fires `gsap.to(...)` without returning it resolves immediately, so Barba swaps instantly mid-animation. Return the tween, return a timeline, or use `async`/`await`. This is the single most common Barba bug.

**Rule 6 — Update `<head>` on navigation, or SEO and link previews break.**
Barba swaps only the container; the title and meta tags stay stale. Use `@barba/head` (plugin handles it) or copy the title/meta from `next.html` in a global `after` hook. Social scrapers and browser tabs read the live document head.

**Rule 7 — Let Barba handle internal links; exclude the rest.**
Barba prevents default on internal links automatically. Use `prevent: ({href}) => ...` to return `true` for external links, files, and `target="_blank"` links, which must hard-navigate.

## Step-by-step procedure

1. **Scaffold**: `python3 scripts/project_setup.py --name my-site --transition fade` (then `cd my-site && npm install && npm run dev`). Types: fade, slide, scale, stagger, curtain. Or generate just the transition code: `python3 scripts/transition_generator.py --type curtain --sync --duration 0.6`.
2. **Mark up the DOM** — wrapper, container, namespace on every page; persistent chrome (header/nav/footer) lives *outside* the container:
   ```html
   <body data-barba="wrapper">
     <header><nav><a href="/">Home</a><a href="/about.html">About</a></nav></header>
     <main data-barba="container" data-barba-namespace="home"><!-- page content --></main>
     <footer>...</footer>
     <script type="module" src="/src/main.js"></script>
   </body>
   ```
3. **Pick a mode** (1–4) and add the sync CSS if you chose Mode 2 (Rule 1).
4. **Write the transition** — return promises (Rule 5), set initial states in `beforeEnter` (Rule 2).
5. **Add views** for per-page behavior: `afterEnter` initializes page scripts; `beforeLeave` tears them down (Rule 3).
6. **Add global hooks**: scroll reset in `beforeEnter`, analytics + third-party re-init (`twttr.widgets.load()`, `FB.XFBML.parse()`, `Prism.highlightAll()`) in `after`, head update (Rule 6).
7. **Optimize**: register `@barba/prefetch` (fetches on hover, `prefetch: { timeout: 3000 }`); give the container `min-height` so short pages do not jump; animate GPU-friendly properties (`opacity`, `x`, `y`, `scale`, `rotation`) instead of `width`/`height`/`top`.
8. **Test the failure paths**: navigate 5× in a row, use the back button, click an external link, navigate during a transition (Barba queues it), and throttle the network to check the loader state.

## Core reference

### Lifecycle

```
First load:        beforeOnce → once → afterOnce
Every navigation:  before → beforeLeave → leave → afterLeave →
                   beforeEnter → enter → afterEnter → after
Sync mode:         leave and enter run concurrently after the next page loads
```
Hook types: **global** (`barba.hooks.after(fn)`), **transition** (inside a transition object), **view** (inside a `views` entry, namespace-scoped). The hook context carries `{ current, next, trigger }`; `current.container` / `next.container` are the DOM roots, `next.html` is the fetched page's Document.

### Minimal async fade

```javascript
import barba from '@barba/core';
import gsap from 'gsap';

barba.init({
  transitions: [{
    name: 'fade',
    async leave({ current }) {
      await gsap.to(current.container, { opacity: 0, duration: 0.5, ease: 'power2.inOut' });
    },
    beforeEnter({ next }) { gsap.set(next.container, { opacity: 0 }); },   // Rule 2
    async enter({ next }) {
      await gsap.to(next.container, { opacity: 1, duration: 0.5, ease: 'power2.inOut' });
    }
  }]
});
```

### Rule-based transitions (Mode 3)

```javascript
barba.init({
  transitions: [
    { name: 'product-to-product', from: { namespace: 'product' }, to: { namespace: 'product' },
      sync: true, /* + CSS from Rule 1 */
      leave({ current }) { return gsap.to(current.container, { x: '-100%', duration: 0.6 }); },
      enter({ next })  { gsap.set(next.container, { x: '100%' });
                         return gsap.to(next.container, { x: '0%', duration: 0.6 }); } },
    { name: 'default',  /* fallback — always last */
      leave({ current }) { return gsap.to(current.container, { opacity: 0, duration: 0.3 }); },
      enter({ next })    { return gsap.fromTo(next.container, { opacity: 0 }, { opacity: 1, duration: 0.3 }); } }
  ]
});
```

### Views, plugins, and global hooks

```javascript
barba.use(barbaPrefetch);                       // hover prefetch
barba.use(barbaRouter);  barbaRouter.init({ routes: [{ path: '/products/:id', name: 'product' }] });
barba.use(barbaHead);                           // auto title/meta sync (Rule 6)

barba.hooks.beforeEnter(() => window.scrollTo(0, 0));
barba.hooks.after(({ next }) => {
  document.title = next.html.querySelector('title').textContent;
  if (typeof gtag !== 'undefined') gtag('config', 'GA_MEASUREMENT_ID', { page_path: location.pathname });
});
```

## Output format

Deliver the three pieces a Barba integration needs, explicitly: (1) the HTML shell per page with `data-barba` attributes; (2) the CSS — container `min-height`, and the absolute-positioning block if any transition is sync; (3) the `main.js` with transition(s), views, and global hooks. When emitting a transition, prefer the bundled generator so the sync/CSS pairing stays correct. When diagnosing a break, name the specific hook or missing CSS rule rather than guessing.

## Pitfalls (mapped to rules)

| Symptom | Cause | Fix |
|---|---|---|
| Transition completes instantly, animation skipped | hook didn't return a promise | Rule 5 |
| New page flashes fully visible, then animates | initial state set too late | Rule 2 |
| Page jumps/shifts during a crossfade or slide | sync mode without absolute positioning | Rule 1 |
| Old page's CSS or open menu leaks onto the new page | no reset hook | reset scroll/body classes in `beforeEnter` |
| Tab title and meta never update | head not synced | Rule 6 |
| Sliders/lightboxes die after first navigation | no teardown/re-init | views `afterEnter` init + `beforeLeave` teardown (Rule 3) |
| External links trigger a broken soft nav | not excluded | `prevent()` returns true (Rule 7) |

## Bundled files

- `scripts/transition_generator.py` — 8 transition types, interactive or CLI (`--type`, `--sync`, `--duration`, `--ease`, `--name`, `--output`). Patched: the crossfade template now ships the mandatory sync CSS (Rule 1), matching what slide/slide-vertical already emitted.
- `scripts/project_setup.py` — scaffolds a full Vite multi-page project with GSAP, loader, curtain, responsive styles, and example pages; `--minimal` and `--no-install` supported.
- `references/api_reference.md` — `barba.init`/`go`/`hooks`/`history`/`url`/`use`, transitions, views, per-hook reference, the `{current,next,trigger,event}` data object, and the router/prefetch/css/head plugins.
- `references/hooks_guide.md` — all 11 hooks with execution order, sync-mode ordering, async patterns, and a hook availability matrix.
- `references/gsap_integration.md` — timeline patterns, stagger, conditional and direction-based animations, plus performance tips (kill running animations, batch DOM queries, `force3D` on mobile).
- `references/transition_patterns.md` — ready-to-paste transitions incl. curtain, wipe, direction-aware slide, and production examples (e-commerce, portfolio, blog, dashboard).

Note on the source skill's asset list: it advertised `assets/starter_barba/` and `assets/examples/` directories that did not exist on disk. The starter is *generated* by `project_setup.py`, so those fixed paths were misleading; this skill points at the generator instead and ships no phantom assets.

## Confidence & unverified claims

- **High** — hook order, the 11-hook set, wrapper/container/namespace semantics, sync-vs-async semantics, and the plugin names (`@barba/core`, `@barba/router`, `@barba/prefetch`, `@barba/head`) are stable, documented v2 API and are internally consistent across the skill's own reference files.
- **High** — Rule 1 (sync needs absolute positioning). The source skill asserts it in its pitfall section, the generator emits the CSS for slide transitions, and the mechanism is straightforward: two block containers in normal flow stack. The only counter-case is Mode 4 (overlay), which sidesteps the issue by not showing both containers.
- **Medium** — Rule 2/Rule 3 ordering claims (`beforeEnter` for initial states, `beforeLeave` for teardown). These are the skill's own stated best practices and are coherent with the hook order; not verified against the Barba source in this environment, but the failure modes they describe are real and the ordering is strictly safer.
- **Medium** — the "7kb minified and compressed" size figure is the vendor's own tagline from barba.js.org, not a measurement made here; treat as approximate.
- **Medium (version)** — pinned `@barba/core ^2.9.7` / `gsap ^3.12.5` / `vite ^5`. Barba v3 was in development; if v3 has shipped by the time you read this, hook names and plugin APIs may have changed. Re-verify against barba.js.org before upgrading.
- **Low** — specific performance guidance (prefetch timeout of 3000 ms, durations of 0.5 s) are inherited defaults, not tuned measurements. Adjust to the project's perceived latency.
