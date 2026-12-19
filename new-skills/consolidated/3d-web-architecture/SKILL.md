---
name: 3d-web-architecture
description: Architecture skill for combining multiple 3D and animation libraries in one web app — Three.js, React Three Fiber, GSAP/ScrollTrigger, Motion (Framer Motion), and React Spring. Use when integrating two or more of these, or when deciding which combination to use. Triggers on tasks involving multi-library 3D architectures, scroll-driven 3D experiences, physics-based 3D interaction, 3D scene + HTML overlay state synchronization, render-loop coordination between Three.js and an animation library, or migrating an app between animation approaches. Formerly named web3d-integration-patterns — this is that skill, consolidated and corrected.
version: 2.0.0
metadata:
  merged_from:
    - web3d-integration-patterns
  source_skill_count: 1
  domain: engineering
  alias: web3d-integration-patterns
  threejs_target_version: "r186 (Sept 2025) — see sibling skill 3d-web-development"
  foundation_skills:
    - threejs-webgl (merged into 3d-web-development)
    - gsap-scrolltrigger
    - react-three-fiber
    - motion-framer
    - react-spring-physics
---

# 3D Web Architecture — Multi-Library Integration

## Overview

This is a **meta-skill**: it does not teach Three.js, GSAP, R3F, Motion, or React Spring. It
teaches how to **combine** them without them fighting each other. Almost every hard bug in a
multi-library 3D app — jitter, stuck objects, leaked tweens, desynced UI, frame drops — comes
from an integration seam, not from any single library.

Scope: architecture shapes, who owns which property, state crossing the 3D/DOM boundary,
render-loop coordination, and performance across libraries. For a single library's API, use the
foundation skills listed under "Handoffs" — do not duplicate their content here.

## When to use this skill

- Building an app that integrates **two or more** of: Three.js / R3F, GSAP or ScrollTrigger,
  Motion / Framer Motion, React Spring.
- Deciding **which combination** to use for a new 3D experience (decision matrix below).
- Scroll-driven 3D where the camera or scene reacts to page scroll.
- Physics-based or gesture-driven 3D interaction.
- Synchronizing React/UI state with an imperative Three.js scene.
- Coordinating a render loop between Three.js and an animation library.
- Migrating an existing app between animation approaches (e.g. GSAP → Spring, or vanilla
  Three.js → R3F).

## When NOT to use — handoffs

| Task | Use instead |
|---|---|
| Single-library Three.js API questions (materials, shadows, loaders, post-processing) | `3d-web-development` (merged from threejs-webgl) |
| ScrollTrigger syntax, timeline easing, HTML-only scroll animation | `gsap-scrolltrigger` |
| R3F hooks, components, Drei helpers | `react-three-fiber` |
| Motion gestures, layout animations, UI micro-interactions | `motion-framer` |
| Spring config tuning, `@react-spring/web` usage | `react-spring-physics` |
| Browser games / full engine, built-in editor | `babylonjs-engine` or `playcanvas-engine` |
| VR/AR, WebXR, 360° viewers | `aframe-webxr` |
| Decorative pseudo-3D (Zdog, Vanta, tilt cards) | `lightweight-3d-effects` |
| Model authoring/export from Blender | `blender-web-pipeline` |

The sibling skill `3d-web-development` points multi-library work **here**; that handoff resolves
to this skill (the `alias` in frontmatter preserves the old name `web3d-integration-patterns`).

## Modes — the four architecture shapes

The source skill presented four patterns for the same job (structure a multi-library 3D app).
They are **genuinely different methods, not duplicates** — all four are kept as named modes.

### Mode A — Layered Separation (vanilla Three.js + GSAP + React UI)

Imperative Three.js owns the scene and render loop; GSAP owns animation and scroll; React owns
HTML overlays and UI state only. Layers communicate through a small explicit interface.

Use when: marketing/experience sites, scroll-driven 3D stories, particle systems, anything where
you need bare-metal control of the render loop, instancing, or memory.

```
├── 3D Layer (Three.js)      — scene, camera, controls, render loop
├── Animation Layer (GSAP)   — ScrollTrigger on 3D properties, timelines, UI transitions
└── UI Layer (React + Motion)— HTML overlays, state, user input
```

Key file — `three/scene.js`. Returns a **proper disposal handle** (the original version returned a
plain object and then called `.dispose()` on it, which throws — see Conflict 2):

```javascript
import * as THREE from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'

export function initThreeScene(canvas) {
  const scene = new THREE.Scene()
  const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000)
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true })

  renderer.setSize(window.innerWidth, window.innerHeight)
  // DPR must be capped — see Conflict 1. Uncapped DPR on a 3x phone costs 9x fragment shading.
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
  renderer.outputColorSpace = THREE.SRGBColorSpace   // default since r152; explicit for clarity

  const controls = new OrbitControls(camera, canvas)
  controls.enableDamping = true

  const geometry = new THREE.BoxGeometry(2, 2, 2)
  const material = new THREE.MeshStandardMaterial({ color: 0x00ff00 })
  const cube = new THREE.Mesh(geometry, material)
  scene.add(cube)

  // Post-r155 physical light units — see Conflict 3. Do not copy pre-r155 dim values.
  scene.add(new THREE.AmbientLight(0xffffff, 1.0))
  const keyLight = new THREE.DirectionalLight(0xffffff, 2.5)
  keyLight.position.set(5, 10, 7.5)
  scene.add(keyLight)

  camera.position.set(0, 2, 5)

  let rafId
  const clock = new THREE.Clock()
  function animate() {
    rafId = requestAnimationFrame(animate)
    const delta = clock.getDelta()
    controls.update(delta)
    renderer.render(scene, camera)
  }
  animate()

  // Named handler so it can actually be removed — the original leaked this listener.
  const onResize = () => {
    camera.aspect = window.innerWidth / window.innerHeight
    camera.updateProjectionMatrix()
    renderer.setSize(window.innerWidth, window.innerHeight)
  }
  window.addEventListener('resize', onResize)

  // Dispose handle: caller does `const api = initThreeScene(canvas); … api.dispose()`
  function dispose() {
    cancelAnimationFrame(rafId)
    window.removeEventListener('resize', onResize)
    controls.dispose()
    geometry.dispose()
    material.dispose()
    renderer.dispose()
  }

  return { scene, camera, renderer, cube, dispose }
}
```

Key file — `animations/scroll.js`. GSAP drives 3D properties directly through the returned refs:

```javascript
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'

gsap.registerPlugin(ScrollTrigger)

export function initScrollAnimations(sceneRefs) {
  const { camera, cube } = sceneRefs

  const tweens = []

  tweens.push(gsap.to(camera.position, {
    x: 5, y: 3, z: 10,
    scrollTrigger: {
      trigger: '.content',
      start: 'top top',
      end: 'bottom center',
      scrub: 1,
      onUpdate: () => camera.lookAt(cube.position)
    }
  }))

  tweens.push(gsap.to(cube.rotation, {
    y: Math.PI * 2, x: Math.PI,
    scrollTrigger: { trigger: '.content', start: 'top bottom', end: 'bottom top', scrub: true }
  }))

  // MeshStandardMaterial must have transparent: true before opacity can animate.
  cube.material.transparent = true
  tweens.push(gsap.to(cube.material, {
    opacity: 0.3,
    scrollTrigger: { trigger: '.content', start: 'top center', end: 'center center', scrub: 1 }
  }))

  return tweens
}
```

Wiring in React — note the cleanup now matches what the modules actually return:

```javascript
useEffect(() => {
  const api = initThreeScene(canvasRef.current)
  const tweens = initScrollAnimations(api)
  return () => {
    tweens.forEach(t => t.kill())             // kill tweens/ScrollTriggers first…
    api.dispose()                             // …then free the scene
  }
}, [])
```

### Mode B — Unified React Component (R3F + Motion)

R3F renders the scene declaratively; animation is state-driven via Motion (`framer-motion` for
DOM, `framer-motion-3d` for meshes). One tree, one state store, no manual sync.

Use when: React-first apps, interactive product viewers, configurators, anything where 3D state
and UI state must stay unified and reversible.

```jsx
import { Canvas } from '@react-three/fiber'
import { Suspense } from 'react'
import { motion } from 'framer-motion'

function App() {
  return (
    <div className="app">
      <Canvas camera={{ position: [0, 2, 5], fov: 75 }} dpr={[1, 2]} shadows>
        <Suspense fallback={<Loader />}>
          <Scene />
        </Suspense>
      </Canvas>
      <motion.div className="ui-overlay" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
        <h1>React-First 3D Experience</h1>
      </motion.div>
    </div>
  )
}

function AnimatedCube() {
  const [hovered, setHovered] = useState(false)
  const [active, setActive] = useState(false)

  return (
    <motion.mesh
      scale={active ? 1.5 : 1}
      onClick={() => setActive(a => !a)}
      onPointerOver={() => setHovered(true)}
      onPointerOut={() => setHovered(false)}
      animate={{ rotateY: hovered ? Math.PI * 2 : 0 }}
      transition={{ type: 'spring', stiffness: 200, damping: 20 }}
    >
      <boxGeometry args={[2, 2, 2]} />
      <meshStandardMaterial color={hovered ? 'hotpink' : 'orange'} />
    </motion.mesh>
  )
}
```

Trade-off: you give up direct control of the render loop, and careless state changes re-render
the whole scene. Keep 3D objects subscribed narrowly (see State strategy).

### Mode C — Hybrid (R3F + GSAP timelines)

R3F owns structure; GSAP owns sequences that React state cannot express — precise timing, offsets,
yoyo/repeat, scrubbing. GSAP mutates refs imperatively inside a React component.

Use when: cinematic sequences, intro animations, timeline-driven scenes that must play, pause,
reverse, and scrub as one unit.

```jsx
import { useRef, useEffect } from 'react'
import gsap from 'gsap'

export function AnimatedScene() {
  const groupRef = useRef()

  useEffect(() => {
    const tl = gsap.timeline({ repeat: -1, yoyo: true })

    tl.to(groupRef.current.position, { y: 2, duration: 1, ease: 'power2.inOut' })
      .to(groupRef.current.rotation, { y: Math.PI * 2, duration: 2, ease: 'none' }, 0) // parallel, offset 0

    return () => tl.kill()
  }, [])

  return (
    <group ref={groupRef}>
      <mesh>
        <boxGeometry />
        <meshStandardMaterial color="cyan" />
      </mesh>
    </group>
  )
}
```

### Mode D — Physics-Based (R3F + React Spring)

Spring physics drive 3D transforms for gesture/momentum interactions that should feel natural
rather than scripted.

Use when: drag with momentum, elastic UI, physics-feel camera or object response.

```jsx
import { useSpring, animated } from '@react-spring/three'

// animated.mesh — the idiomatic host-element form for @react-spring/three.
const AnimatedMesh = animated.mesh

export function PhysicsCube() {
  const [springs, api] = useSpring(() => ({
    scale: 1,
    position: [0, 0, 0],
    config: { tension: 300, friction: 10 }     // was config.wobbly; tune per feel
  }), [])

  const handleClick = () => {
    api.start({ scale: 1.5, position: [0, 2, 0] })
    setTimeout(() => api.start({ scale: 1, position: [0, 0, 0] }), 1000)
  }

  return (
    <AnimatedMesh scale={springs.scale} position={springs.position} onClick={handleClick}>
      <boxGeometry />
      <meshStandardMaterial color="orange" />
    </AnimatedMesh>
  )
}
```

## Conflict resolutions and decision rules

These are the load-bearing corrections found while auditing the source skill. Each is a real bug
or a genuine fork in the road, not style preference.

### 1. Device pixel ratio: always cap it
Inherited intact from the source pattern and consistent with sibling skill `3d-web-development`.

```javascript
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));      // desktop
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5));    // mobile / low-end
```

Uncapped DPR on a 3x retina phone costs ~9x the fragment shading of a 1x screen for no
perceptible gain. This is the single most common mobile performance failure in 3D web apps.
R3F equivalent: `dpr={[1, 2]}`.

### 2. Disposal: the source example called a method that does not exist

The original Mode A code did:

```javascript
useEffect(() => {
  sceneRef.current = initThreeScene(canvasRef.current)
  return () => {
    sceneRef.current.dispose()   // ❌ TypeError: initThreeScene returned {scene, camera, renderer, cube}
  }
}, [])
```

The returned plain object has no `dispose`, so cleanup **threw** on unmount and nothing was freed —
while the skill's own "Common pitfalls" section warned about exactly this class of leak. Worse,
the `resize` listener was added anonymously and could never be removed.

**Resolution (high confidence):** a 3D module that owns a render loop must return a real disposal
handle that cancels the RAF, removes every listener it registered, disposes controls/geometries/
materials, and calls `renderer.dispose()`. The corrected `initThreeScene` above does this, and the
React cleanup now kills GSAP tweens *before* disposing the scene (killing after dispose can touch
freed GPU resources).

General rule: **every `addEventListener`, `requestAnimationFrame`, GSAP tween/timeline, and
ScrollTrigger created in a `useEffect` must be torn down in that effect's return.** No exceptions,
and remember React 18 StrictMode mounts effects twice in dev — the cleanup is what makes that
safe, so it must be correct rather than absent.

### 3. Light intensities: recalibrate for r155+, do not copy the old numbers

The source example used `AmbientLight(…, 0.5)` + `DirectionalLight(…, 1)`. Since r155 three.js
uses physical lighting units (`useLegacyLights` removed), and that combination renders noticeably
dim. Sibling skill `3d-web-development` flags this explicitly; the corrected values above
(`AmbientLight 1.0`, `DirectionalLight 2.5`) are consistent with it.

**Rule:** ambient/hemisphere/directional practical range is ~1–3 (sun-like directional ≈ 2–3).
Point/spot intensity is in candela — set `.power` in lumens (100W bulb ≈ 1700 lm) and remember
`.power` recalculates `.intensity`, so they are not independent knobs.

### 4. One animation library per property

```javascript
// ❌ GSAP and React Spring both animate position — they fight, the object jitters or snaps
gsap.to(meshRef.current.position, { x: 5 })
api.start({ position: [10, 0, 0] })

// ✅ Partition ownership by property
gsap.to(meshRef.current.position, { x: 5 })   // GSAP owns position
api.start({ scale: 1.5 })                     // Spring owns scale
```

**Mechanism, not style:** two tweens on one property overwrite each other's target every frame;
the loser's interpolation never converges. If a handoff between libraries is genuinely needed,
chain it explicitly (GSAP `onComplete` → `api.start(...)`), never overlap them.

### 5. Scroll-driven 3D: GSAP ScrollTrigger vs drei ScrollControls

Both are legitimate and kept — they solve different ownership models.

- **Use GSAP ScrollTrigger when the HTML page scrolls** and the 3D reacts to it: you need `pin`,
  `scrub`, markers, or 3D animation tied to specific DOM elements. The browser owns scroll.
- **Use drei `ScrollControls` when the canvas owns scroll**: virtual scrolling *inside* the 3D
  scene (`pages={3}`), with HTML overlaid via `<Scroll html>` and `useScroll().offset` read per
  frame in `useFrame`.

Mixing both produces two scroll authorities fighting — pick one per route.

### 6. Imperative (Mode A) vs declarative (Mode B)

Not a rivalry — a project-shape decision.

- **Mode A** when the 3D layer is a self-contained experience (scroll stories, particle systems,
  heavy instancing) and React is a thin UI host. Imperative control of the render loop is the
  point.
- **Mode B** when the 3D is a component of a larger React app (viewers, configurators, editors)
  and state must flow both ways. Unified state and reuse win over raw loop control.
- **Never half-and-half.** The most expensive bugs come from an R3F scene with an imperative
  Three.js bootstrapped alongside it — two scene graphs, two render loops, one canvas.

### 7. State synchronization direction

```javascript
// ❌ Mutate Three.js directly; React state goes stale — UI and scene disagree
mesh.position.x = 5

// ✅ For values the UI must reflect, lift to state/store; for per-frame values, use refs
const updatePosition = (x) => {
  mesh.position.x = x
  setPosition(x)
}
```

**Rule:** anything the UI renders or a second animation reads must live in state (or a store);
anything updated every frame stays on a ref and never touches React state (a `useFrame` writing
`setState` 60x/sec will re-render your whole tree).

## State strategy

**Zustand for cross-layer state** (3D scene + UI overlays reading the same values):

```javascript
// store/scene.js
import { create } from 'zustand'          // ⚠️ named import — see note below

export const useSceneStore = create((set, get) => ({
  camera: { position: [0, 2, 5], target: [0, 0, 0] },
  objects: {},
  selectedId: null,
  isAnimating: false,

  updateCamera: (updates) => set((state) => ({ camera: { ...state.camera, ...updates } })),
  addObject:    (id, object) => set((state) => ({ objects: { ...state.objects, [id]: object } })),
  selectObject: (id) => set({ selectedId: id }),
  setAnimating: (isAnimating) => set({ isAnimating })
}))
```

> **Version note (high confidence).** The original skill wrote `import create from 'zustand'`
> (default export). **Zustand v5 removed the default export**; that import fails to resolve on v5.
> The **named** import `import { create } from 'zustand'` is valid on both v4 and v5 — use it
> unconditionally. (This also matches the convention used by sibling skills, which carry the same
> correction.)

**Narrow subscriptions** — select the slice you need, never the whole store, or every state change
re-renders every scene object:

```jsx
const selectedId = useSceneStore((state) => state.selectedId)   // ✅
const wholeStore = useSceneStore((state) => state)               // ❌ re-renders on everything
```

## Performance

**1. Cap the DPR** — Conflict 1. Applies in every mode.

**2. On-demand rendering** when the scene is mostly static (product viewers, configurators):

```jsx
<Canvas frameloop="demand" dpr={[1, 2]}>
```

Then call `invalidate()` (from `useThree(state => state.invalidate)`) when something changes, or
let R3F invalidate automatically on resize/pointer events. Do not combine `frameloop="demand"`
with a continuous animation — it defeats the purpose.

**3. One render loop, not many.** In Mode A, Three.js owns the RAF. GSAP updates itself when its
tick runs; do not spin a second RAF to drive GSAP. If you gate rendering behind a dirty flag, set
the flag from the libraries' own update events rather than polling:

```javascript
let needsRender = true

ScrollTrigger.addEventListener('update', () => { needsRender = true })   // GSAP tells us it changed
```

**4. Instance and pool.** Particle/herd geometry → `InstancedMesh`, not N meshes. Per-object
updates write instance matrices, not scene-graph mutations. This is why high-particle-count work
belongs in Mode A.

## Decision matrix — which combination

| Use case | Recommended stack | Rationale |
|---|---|---|
| Marketing page, scroll-driven 3D story | Three.js + GSAP + React UI (Mode A) | GSAP owns scroll orchestration; loop is yours |
| React app with interactive 3D viewer | R3F + Motion (Mode B) | Declarative, state-driven, component-reusable |
| Cinematic timeline sequences | R3F + GSAP (Mode C) | Timeline control inside a React tree |
| Drag/momentum physics interactions | R3F + React Spring (Mode D) | Springs feel natural for gestures |
| High-count particle systems | Three.js + GSAP (Mode A) | Imperative control, instancing, minimal overhead |
| Rapid prototyping | R3F + Drei + Motion (Mode B) | High-level abstractions, fastest iteration |
| Game-like real physics | R3F + a physics engine + Spring for UI feedback | See note below |

**Physics-engine note (medium confidence).** The original skill recommended Cannon
(`@react-three/cannon`). `@react-three/rapier` is the more actively developed and
performance-oriented choice for new projects (Rust/WASM core), and is what most new R3F physics
work targets. Keep Cannon only for existing projects already built on it — do not churn a working
integration. Either way, use the physics engine for rigid-body simulation and React Spring for
*UI feedback* springs; they are not substitutes for each other.

## Step-by-step procedure

1. **Classify the experience.** Scroll-driven / interactive-product / cinematic-sequence /
   physics-gesture / particle-heavy. This drives the mode, not the other way around.
2. **Pick the mode** from the decision matrix. If you cannot pick one, you have two experiences —
   split the route.
3. **Pick the render path.** WebGL (`WebGLRenderer`) unless you specifically need WebGPU compute
   or TSL node graphs; WebGPU is async (`await renderer.init()`) and driven by
   `setAnimationLoop`, not bare `requestAnimationFrame`. See `3d-web-development`.
4. **Draw the layer boundaries** before writing code: who owns the scene, who owns animation, who
   owns UI. Write the file tree to match (Mode A: `three/`, `animations/`, React UI separately).
5. **Assign animation ownership per property.** GSAP or Spring or Motion — one owner per property,
   no overlaps (Conflict 4). Write it down in an ownership table.
6. **Choose the state strategy.** Zustand for cross-layer reads; refs for per-frame writes; never
   `setState` inside `useFrame`. Subscribe narrowly.
7. **Wire the render loop.** One RAF owner; `frameloop="demand"` only if the scene is genuinely
   static; cap DPR.
8. **Write cleanup at the same time as the effect.** Every listener, RAF, tween, timeline, and
   ScrollTrigger torn down in the same `useEffect`'s return. Test under React StrictMode.
9. **Apply the performance budget** (DPR cap, instancing, on-demand rendering, geometry/texture
   disposal) and the lighting recalibration (Conflict 3).
10. **Verify** against the output format below.

## Output format

When this skill is used to design or review an integration, produce:

1. **Chosen mode** (A/B/C/D) with the one-sentence reason it won.
2. **Stack with pinned versions** — three.js, R3F, GSAP, Motion/Spring, and physics engine if any.
   Unpinned 3D deps are the top cause of surprise breakage on upgrade.
3. **Layer diagram** — the three (or two) layers and the explicit interface between them.
4. **Animation ownership table** — property → owning library. This is the artifact that prevents
   Conflict 4 in practice.
5. **State contract** — what lives in the store vs. refs, and which components subscribe to which
   slice.
6. **Performance budget** — DPR cap, frameloop policy, instance counts, disposal plan.
7. **Cleanup checklist** — every resource created, with where it is freed.

## Common pitfalls

**Animation conflicts** — two libraries, one property. Resolve by partitioning ownership
(Conflict 4).

**State desync** — mutating Three.js without updating React state. Lift shared values to a store;
keep per-frame values on refs (Conflict 7).

**Leaked animations** — tweens/timelines without a `kill()` in the effect return:

```javascript
useEffect(() => {
  const tween = gsap.to(meshRef.current.rotation, { y: Math.PI * 2, repeat: -1 })
  return () => tween.kill()
}, [])
```

An orphaned `repeat: -1` tween survives unmount and keeps animating freed GPU objects — visible as
phantom motion or a frozen-looking object in the next route.

**Missing `transparent: true`** — animating `material.opacity` on a `MeshStandardMaterial` has no
effect until `transparent` is set. Set it once at setup, not per tween.

**React 18 StrictMode double-mount** — effects run twice in dev; correct cleanup is what makes
that harmless, and is also what surfaces buggy cleanup early. Keep StrictMode on in dev.

## Bundled resources

The original skill advertised `references/architecture_patterns.md`,
`references/performance_optimization.md`, `references/state_management.md`,
`scripts/integration_helper.py`, `scripts/pattern_generator.py`, `assets/starter_unified/`, and
`assets/examples/`. **None of these existed on disk** — the member directory contained only
`SKILL.md`. They are dropped rather than fabricated (the same phantom-resource problem was found
and handled identically in sibling skill `3d-web-development`). All substantive content from the
described files — architecture patterns, performance, state management — is inlined above. For
scaffolding generators, use the scripts actually bundled with the foundation skills.

## Confidence & unverified claims

**High confidence**
- Disposal-handle pattern and the `.dispose()` TypeError (Conflict 2) — mechanical: the returned
  object provably had no such method, and the resize listener provably could not be removed.
- Zustand v5 removed the default export; `import { create } from 'zustand'` is correct on v4 and
  v5. The live web search returned no citable links, so this rests on the published v5 migration
  guide (`pmndrs/zustand` → `docs/guides/migrating-to-v5.md`) rather than a fetched page; the
  named-import fix is safe regardless because it is valid on both majors.
- DPR capping, one-library-per-property, `frameloop="demand"`, and instancing — standard,
  consistent with sibling skills.
- Light-intensity recalibration for r155+ — consistent with the merged `3d-web-development`
  conflict resolution.

**Medium confidence**
- `@react-three/rapier` over `@react-three/cannon` for new projects — directionally well-supported
  but not verified against current release activity here; keep Cannon on existing projects.
- `framer-motion-3d` remains the correct package name for 3D `motion.mesh` — kept as-is because it
  matches the convention in all sibling skills, but the package's maintenance status under Motion's
  current releases was **not verified**. If `motion.mesh` fails to resolve, check the Motion docs
  for a renamed R3F entry point before assuming a code bug.

**Low confidence / unverified**
- The exact ScrollTrigger-on-Three.js behavior (markers, pin) in any specific GSAP minor version —
  treat the snippets as patterns, not as version-pinned API guarantees; verify against the
  `gsap-scrolltrigger` skill for syntax.
- No claim is made about WebGPU compatibility of any animation-library integration in this skill;
  WebGPU paths are out of scope here and covered by `3d-web-development`.

**Not changed, deliberately:** `framer-motion-3d`, `@react-spring/three`, and the `drei`
`ScrollControls` API were kept in the forms the sibling skills use, so that this skill does not
contradict them. Diverging from siblings here would create exactly the kind of seam this skill
exists to eliminate.
