---
name: 3d-scene-design
description: Compose, light, stage, and make interactive 3D scenes in Spline, then embed them in a React/Next.js app. Use this skill when designing 3D scenes in a visual (no-code) editor, setting up Spline cameras (orbital/perspective/orthographic), lighting a 3D scene (key/fill/rim, shadows), staging and framing a 3D subject, building Spline state-based animations and events, using Spline components and variables, exporting a .splinecode scene, embedding Spline in React or Next.js, driving Spline animations from code (emitEvent, findObjectByName), building a 3D product configurator or hero section, or optimizing a Spline scene for mobile. Triggers on Spline, spline.design, splinecode, react-spline, no-code 3D, visual 3D editor, 3D scene composition, 3D staging, 3D lighting setup, scene camera framing, designer-friendly 3D.
version: 2.0.0
metadata:
  merged_from:
    - spline-interactive
  source_skill_count: 1
  domain: creative / 3d
  alias: spline-interactive
  tool_target: "Spline editor (app.spline.design) + @splinetool/react-spline (2.x and 4.x APIs — see 'Event prop naming')"
  bundled_resources:
    - scripts/project_generator.py    # Vite/Next.js + React + Spline starter project
    - scripts/component_builder.py    # 6 ready-made Spline wrapper components
    - references/api_reference.md     # full react-spline + Application/SPEObject API
    - assets/README.md                # templates, integration examples, troubleshooting
  handoffs:
    three-js-scene-code: 3d-web-development
    babylon-js-scene-code: webgl-3d-engine
    multi-library-3d-app: 3d-web-architecture
    pbr-texture-authoring: 3d-texturing
    blender-asset-pipeline: blender-web-export
    rive-2d-state-machines: interactive-animation
---

# 3D Scene Design — Spline Composition, Lighting, and Interactive Embedding

This skill owns **the scene itself**: what goes in it, where the camera is, how it is lit, how it
is staged, and how a finished Spline scene is embedded and driven from a web app. It is the
no-code/visual-editor path to browser 3D.

Two halves, one skill:

1. **Authoring (in the Spline editor)** — composition, camera, lighting, materials, components,
   state-based animation, events, variables.
2. **Embedding (in React/Next.js)** — loading the published `.splinecode` scene, finding objects,
   listening for events, and triggering editor-authored animation from code.

The member this was consolidated from (`spline-interactive`) documented half 2 well and half 1 not
at all. Half 1 is the core of this skill: **a badly composed, badly lit scene cannot be fixed by
embedding code.**

## When to use this skill

- A 3D scene must be authored visually (no Three.js/Babylon scene-graph code) and shipped to a browser.
- You are composing/staging/lighting a scene: hero subject, product showcase, configurator, 3D UI prototype, marketing visual.
- You need Spline state-based animation or event-driven interaction authored in the editor.
- You are embedding a published Spline scene in React or Next.js and driving it from code.
- You need to ship the same scene to desktop and mobile with a performance budget.

**When NOT to use this skill:**

- The scene must be built in code as a scene graph (meshes, materials, lights, raycasting, custom
  GLSL) → `3d-web-development` (Three.js) or, for a batteries-included engine, `webgl-3d-engine`
  (Babylon.js).
- The animation is 2D vector and state-driven → `interactive-animation` (Rive).
- You are authoring PBR texture sets (substance, normal/AO/roughness/metallic channel packing,
  export presets) → `3d-texturing`. This skill only decides *which* compressed texture a Spline
  scene consumes.
- The 3D content is modeled in Blender and must become web-optimized glTF/GLB →
  `blender-web-export`.
- Two or more 3D/animation libraries must coexist in one app → `3d-web-architecture` owns the
  seams (see rule R2).

## Sibling boundaries — explicit decision rules

These rules resolve every overlap with a sibling. Apply them in order.

**R1 — Spline vs a code-first engine.** If the deliverable is *a scene authored in a visual editor
and exported as `.splinecode`*, use this skill. If the deliverable is *a code-authored scene
graph*, use `3d-web-development` (Three.js) or `webgl-3d-engine` (Babylon.js). Signal: the person
building it is a designer, or the requirement says "no code" / "edit it visually later" → Spline.
Signal: custom shaders, InstancedMesh, raycasting, post-processing, or >100k dynamic objects → code-first.

**R2 — Spline alone vs Spline in a multi-library app.** Spline as the *only* 3D runtime, wrapped
in React → this skill (props, events, `findObjectByName`, `emitEvent`). Spline running *alongside*
Three.js / R3F / a second animation library, or needing render-loop coordination, or 3D-scene ↔
HTML-overlay state sync across libraries → `3d-web-architecture` owns the integration seams; this
skill still owns the Spline scene content and its own runtime API.

**R3 — Spline vs Rive.** 3D scene → this skill. 2D vector animation with state machines, inputs, or
two-way data binding → `interactive-animation`. Do not use Spline for flat vector animation; do not
use Rive for 3D.

**R4 — Texture work, by depth.** Choosing/compressing textures *inside a Spline scene* (use JPG,
downscale to 512px on mobile, avoid unused channels) → this skill. *Authoring or exporting* PBR
texture sets → `3d-texturing`.

**R5 — Modeling provenance.** Spline primitives, extrusion, and booleans are in scope here. Content
authored in Blender (`.blend` → glTF/GLB, Draco, LODs, decimation, baked textures) →
`blender-web-export`. Spline's own GLB export may hand a Spline-built asset *to* Three.js; once it
leaves Spline, the target skill (`3d-web-development`) owns it.

**R6 — Animating the container vs the scene.** Animating the Spline wrapper `<div>` with Motion or
GSAP for simple reveal/entrance → this skill. Animation that must stay in lockstep with the WebGL
render loop or with another library's timeline → `3d-web-architecture`.

**R7 — Route/page transitions.** Transitions between routes or scroll-driven page choreography →
`page-transitions` / `web-animation-lib`; this skill provides only the embedded scene they wrap.

## Modes

Pick a mode from the task. Modes are sequential the first time through; afterwards you can jump to
a mode to iterate.

### Mode 1 — COMPOSE (block out the scene)

Purpose: readable, well-framed scene before any color or motion.

- **One focal point.** The scene must have exactly one thing the eye lands on first. Give the hero
  subject the strongest value contrast, the most saturation, and (later) the only significant
  motion. Everything else is supporting: desaturated, slower, smaller.
- **Units are editor units, not meters.** Spline world units are arbitrary editor units — default
  primitives are on the order of 100 units, and runtime examples in this skill move objects by
  tens-to-hundreds (see `references/api_reference.md`). Do not assume a real-world meter scale;
  if the asset leaves Spline as GLB, confirm and correct scale at the destination (rule R5).
- **Anchor the subject at the origin**, on a ground plane, with contact shadow. A floating subject
  with no ground reference reads as broken regardless of lighting.
- **Rule of thirds and leading lines.** Place the subject on a third-line intersection; aim edges,
  diagonals, and light direction toward it.
- **Camera before lights.** Set the camera and framing first (Mode 2), then light for that frame.
  Lighting a camera you later move is wasted work.
- **Name objects semantically, now.** `Product`, `Button-A`, `KeyLight`, `Camera-Main`. Object
  names are the runtime lookup key (`findObjectByName`) — **naming is an API contract**, and
  renaming a live object breaks the embedding. Never ship `Cube.001`.
- **Component-ize repetition.** Any object used 2+ times becomes a Spline Component: one source of
  truth, per-instance overrides. This is the scene-level analogue of a React component.

### Mode 2 — CAMERA (framing and control)

Choose by how the user should feel:

| Camera | Use when | Notes |
|---|---|---|
| **Orbital** | Showcase, configurator, product viewer — the user should look around | Default-ish choice; user input drives the orbit. Best default for interactive embeds. |
| **Perspective** | Fixed cinematic framing, hero sections, directed shots | You control the frame; the user does not orbit. Use when the composition must be exact. |
| **Orthographic** | Flat/UI look, isometric-feeling graphics, precise 2D-ish read | No perspective falloff; parallel lines stay parallel. |

Framing rules:

- Subject occupies roughly **50–70% of frame height** — large enough to read, small enough to
  breathe. A subject that fills the frame leaves no room for the motion it will later do.
- Set the **look-at on the subject's center of mass**, not its origin point, so orbit and framing
  rotate around what the user actually looks at.
- Leave **headroom and margin** in the direction the subject animates; a hover state that exits the
  frame is a composition bug.
- For embeds, prefer authoring camera behaviour in the scene over driving the camera from React —
  `setZoom` exists (see `references/api_reference.md`) but per-frame camera control from React is
  fighting the editor and is the wrong default.

### Mode 3 — LIGHT (exposure and mood)

- **Three-point lighting as the default**: a **key** light (strongest, ~45° off the camera axis,
  slightly above), a **fill** light (roughly opposite the key, 30–50% intensity, kills harsh
  shadows), and a **rim** light (behind/above the subject, separates it from the background).
- **2–3 lights maximum** for web. Every extra light costs fill rate, especially with shadows.
- **Shadows on the key light only.** Shadow-casting on multiple lights multiplies cost and creates
  muddied double shadows.
- **Background/environment sets the base exposure.** A dark scene with one bright subject is the
  cheapest way to get a dramatic, legible look; a bright environment makes the subject harder to
  separate and the scene more expensive.
- **Light for the focal point.** The brightest, highest-contrast area of the frame must be the
  subject (reinforcing Mode 1's single focal point). If the background out-shines the subject,
  reduce the environment, not the subject.
- Spline's light types cover directional / point / spot; ambient or environment fill provides the
  base term. Verify the exact light and material types available in *your* editor version before
  designing a rig against them (see "Confidence & unverified claims").

### Mode 4 — INTERACT (states, events, variables)

Spline's animation is **state transitions**, not a free timeline. Structure it that way:

- **Default State** = resting appearance. Every extra state is a named target appearance.
- **One event → one state transition.** Keep the mapping 1:1 and name both sides (object name +
  event) so the runtime contract is obvious.
- **Author interaction in the editor; trigger it from code.** The durable pattern is: build the
  state machine in Spline, then fire it from React with `emitEvent('mouseHover', 'Card')`.
  Hardcoding motion in React (per-frame `position.x +=`) bypasses the editor and loses the visual
  authoring — use it only for continuous configurator-style control (rotation/scale/color), where
  the editor genuinely cannot express the input.
- **Variables for live data.** Scene variables (number / string / boolean / color) are the Spline
  analogue of props — bind them in the editor, set them from code. Prefer a variable over an
  emitted event when the scene must *reflect* a value rather than *transition* to a state.
- **Guard object lookups.** `findObjectByName` returns `undefined` for a mistyped or renamed name;
  guard before property access (see Pitfall P2).

### Mode 5 — EMBED (React / Next.js)

Generate, don't hand-write. Use the bundled scripts first, then edit:

```bash
# Full starter project (Vite or Next.js + React + Spline wired up)
./scripts/project_generator.py --name my-scene-app            # add --nextjs for App Router

# A ready-made wrapper component (basic | interactive | animated | controlled | responsive | lazy)
./scripts/component_builder.py --name ProductViewer --type interactive --output src/components/ProductViewer.jsx
```

Canonical embedding shape (full API in `references/api_reference.md`):

```jsx
import { useRef, useState } from 'react';
import Spline from '@splinetool/react-spline';            // Next.js: '@splinetool/react-spline/next'

export default function ProductViewer({ sceneUrl }) {
  const splineApp = useRef();
  const [loaded, setLoaded] = useState(false);

  function onLoad(app) {
    splineApp.current = app;                              // Application instance
    setLoaded(true);
  }

  function onSplineMouseDown(e) {                          // 4.x: onMouseDown
    if (e.target.name === 'Button') {
      splineApp.current.emitEvent('mouseHover', 'Card');   // fire editor-authored animation
    }
  }

  return (
    <Spline
      scene={sceneUrl}                                     // full https://prod.spline.design/<ID>/scene.splinecode URL
      onLoad={onLoad}
      onSplineMouseDown={onSplineMouseDown}
      style={{ width: '100%', height: '600px' }}
    />
  );
}
```

Non-negotiables for embedding:

- **The scene URL must be the full published URL**, copied from Spline's Export → Code Export →
  React dialog. A relative or partial path renders nothing (Pitfall P1).
- **Store the Application and objects in refs, never module or function scope** — otherwise they
  are lost on re-render (P2).
- **Never call `emitEvent` before `onLoad`** — gate behind a `loaded` flag (P5).
- **Next.js: import from `@splinetool/react-spline/next`**, or dynamically import with
  `next/dynamic` and `ssr: false`, or you get hydration mismatches (P6).

### Mode 6 — OPTIMIZE & EXPORT

Performance budget (web/mobile). Treat these as defaults to confirm against your target device:

| Budget item | Desktop | Mobile |
|---|---|---|
| Triangles in scene | as needed, justify each | **< 50k** |
| Texture resolution | 1024–2048 | **≤ 512** |
| Real-time lights | 2–3 | 1, or bake the look |
| Shadows / reflections | on | **off** |
| Materials | as needed | simplest available |

Techniques, in order of payoff:

1. `renderOnDemand` (on by default) — renders only when the scene changes; do not disable it
   without a reason.
2. **Reduce geometry in the editor** — fewer polygons; decimate or simplify imported meshes.
3. **Compress textures** — JPG over PNG where there is no alpha; downscale to the budget above.
4. **Lazy-load heavy scenes** — `React.lazy(() => import('@splinetool/react-spline'))` inside
   `<Suspense>`, so the scene never blocks first paint.
5. **Preload the critical scene** — `<link rel="prefetch" href="<scene>.splinecode">` on the
   previous page or above the fold.
6. **Two scenes, not one stretched scene** — author a separate lower-detail mobile scene and select
   on `window.innerWidth < 768`. A single scene degraded for mobile degrades desktop too.
7. **Adapt within one scene** (cheaper alternative) — keep one scene, adjust on load:
   `splineApp.setZoom(0.7)` and camera pull-back. Only use this when a second scene is not worth
   maintaining; it does not reduce geometry cost.

Export targets (confirm which your Spline version exposes): React component, vanilla JS (Web Code
API), public shareable URL / embedded viewer, self-hosted download, GLTF/GLB (feeds Three.js and
Babylon.js — rules R1/R5), USDZ (AR), STL, video/GIF. Not every target exists in every version;
verify in the Export dialog before promising a deliverable.

## Step-by-step procedure

1. **Define the deliverable.** Purpose, single focal point, interaction model (orbit vs fixed
   camera; click/hover/scroll), target devices, and the performance budget from Mode 6.
2. **Block out.** Primitives and shapes only. Subject at origin on a ground plane. Rough camera and
   framing (Mode 2). No materials yet.
3. **Name everything semantically** and convert repeated objects to Components. This is the point
   where the runtime contract gets written.
4. **Light.** Three-point rig, ≤3 lights, shadow on the key light only, environment set for base
   exposure (Mode 3). Verify the focal point is the brightest area.
5. **Materials and color.** Apply color, roughness/metalness, and opacity. For real PBR texture
   authoring, hand off to `3d-texturing` (rule R4).
6. **Add states and events.** Default State plus the minimum set of target states; wire one event to
   one state transition each. Add variables if the scene reflects live data.
7. **Publish and export.** Export → Code Export → React → copy the full `.splinecode` URL.
8. **Scaffold the embed.** Run `scripts/project_generator.py` and/or `scripts/component_builder.py`;
   paste the scene URL into the generated files.
9. **Wire runtime interaction.** `onLoad` → store `app` in a ref → `findObjectByName` →
   `emitEvent`/`emitEventReverse`, all guarded by a loaded flag. Test each event by name.
10. **Optimize for mobile.** Apply the Mode 6 budget; author or select the mobile scene.
11. **Verify against the checklist** (below) on the slowest target device, not your dev machine.

## Output format

When producing deliverables, emit these artifacts:

1. **Scene spec** (short markdown) — focal point, camera choice + framing, lighting rig (key/fill/rim
   with intents), state→event mapping table, object-name contract (the exact names the runtime will
   look up), and the performance budget chosen.
2. **Working embed** — the generated project/component files, with `YOUR-SCENE-ID` replaced by the
   real published scene URL.
3. **Completed verification checklist** — scene loads on desktop and mobile; every event fires
   (check console for each `e.target.name`); no object lookups return `undefined`; frame rate
   acceptable on the low-end target; `renderOnDemand` left enabled; no hydration errors (Next.js).

## Pitfalls and fixes

- **P1 — Scene renders nothing.** Cause: partial/relative scene URL, or the scene is unpublished.
  Fix: use the full `https://prod.spline.design/<ID>/scene.splinecode` URL from the Export dialog;
  confirm the scene is published; check the Network tab and console for CORS.
- **P2 — Object references lost after re-render.** Cause: storing an object in a plain variable or
  calling `findObjectByName` outside `onLoad`. Fix: `useRef` for both the Application and the object,
  and only look up inside `onLoad`.
- **P3 — `material.color.set()` does nothing.** Cause: the object has multiple materials, or its
  material is texture-driven rather than color-driven. Fix: select the specific material slot; if
  the look is texture-based, that texture work belongs in `3d-texturing` (rule R4).
- **P4 — Events not firing.** Cause: wrong prop name (see "Event prop naming" below), or the object
  has no event configured in the editor, or the object name does not match exactly (case-sensitive).
  Fix: use the Spline-prefixed props on 2.x, add the event in the editor's Events panel, and give the
  event an action (a state transition).
- **P5 — `emitEvent` throws or silently does nothing.** Cause: called before `onLoad`, or the object
  name is wrong. Fix: gate on a `loaded` flag and confirm the object name; in the editor, verify the
  event exists and has an action.
- **P6 — Next.js hydration mismatch.** Cause: importing `@splinetool/react-spline` (client-only) in
  an SSR'd component. Fix: `import Spline from '@splinetool/react-spline/next'`, or
  `dynamic(() => import('@splinetool/react-spline'), { ssr: false })`.
- **P7 — Slow on mobile.** Cause: desktop scene shipped to phones. Fix: apply the Mode 6 budget and
  ship a separate lower-detail scene; leave `renderOnDemand` on.

## Event prop naming (version conflict — read before writing any handler)

The member's bundled reference documents the **`onSpline*` prefixed props**
(`onSplineMouseDown`, `onSplineMouseHover`, `onSplineKeyDown`, …). Newer major releases of
`@splinetool/react-spline` use the **unprefixed** names (`onMouseDown`, `onMouseHover`,
`onKeyDown`), and the event object's shape differs between the two.

**Decision rule:** before writing a handler, read the installed version in `package.json`.
- 2.x line → use the `onSpline*` names documented in `references/api_reference.md`.
- 4.x line → use the unprefixed names, and read `e.target` / `e.detail` accordingly.
- Mixing them fails silently (P4), which is why this is a rule rather than a note. Whichever you
  use, be consistent across the whole file.

## Confidence & unverified claims

**High confidence** (stable, cross-version, verified against the bundled reference):

- The embedding model: `onLoad(app)` → Application → `findObjectByName` / `findObjectById` →
  `SPEObject` with mutable `position` / `rotation` (radians) / `scale` / `visible` and
  `material.color.set(hex)`; `emitEvent` / `emitEventReverse(eventName, nameOrUuid)`; `setZoom`.
- The `.splinecode` URL format and the requirement that the scene be published.
- Next.js requires the `/next` import or `next/dynamic` with `ssr: false`.
- `renderOnDemand` defaults to true; lazy-loading and prefetching work as described.
- The performance heuristics (≤50k mobile triangles, ≤512px mobile textures, 2–3 lights, shadows
  off on mobile) are rules of thumb, not measured thresholds — they are the right starting budget,
  not a guarantee of 60fps. Profile on the real device.

**Medium confidence** (real features, but version/shape-dependent — verify before depending on them):

- **Event prop naming across versions** (the `onSpline*` vs unprefixed split). The bundled
  reference documents only the 2.x names; the 4.x names come from a search result that returned no
  citable links. Check your installed version.
- **Scene variables** (`setVariable` / `getVariable`) and `addEventListener`/`removeEventListener`
  for editor-bound custom event names: present in 4.x-era runtimes, absent from the bundled
  reference. Verify against your version before binding a scene to live data.
- **Spline Components** (source-of-truth + per-instance overrides) are a real, durable feature;
  the exact override surface varies by version.
- **Light and material types.** Directional / point / spot lights and the standard material
  properties are stable; whether a given editor version also offers ambient/environment lights,
  and the exact material model, is version-dependent. Check the editor before designing a rig that
  needs a specific light type.
- **Camera types.** Orbital / perspective / orthographic are the documented set; treat any
  isometric or additional camera type as unverified until you see it in the editor.

**Low confidence** (stated by the member, not verified here — confirm in the editor before
promising a deliverable):

- **Editor-side features listed by the member**: built-in physics, particle systems, AI-powered
  generation (text-to-3D, textures, style transfer), LOD generation, and decimation inside Spline.
  These may exist in current versions, but none was verified for this consolidation. Do not build a
  plan that depends on them without checking.
- **Export targets beyond React / vanilla JS / public URL**: GLTF/GLB, USDZ, STL, video/GIF.
  Confirm each in the Export dialog.
- **Real-time collaboration and team libraries** — a real Spline feature, but irrelevant to scene
  output; not verified here.
- **Spline's current version as of 2026-09.** A web search for the current `@splinetool/react-spline`
  release returned no usable results, so no version number is asserted anywhere in this skill.
  Check `https://www.npmjs.com/package/@splinetool/react-spline` and
  `https://docs.spline.design` before pinning a version.

The version-independent core of this skill — composition, staging, camera framing, and lighting
(Modes 1–3) — does not depend on any of the low-confidence claims and remains valid across Spline
versions.

## Bundled resources

- `references/api_reference.md` — full `@splinetool/react-spline` props, the Application API,
  `SPEObject` and `SplineEvent` interfaces, TypeScript types, hex color and radians cheat-sheets,
  and troubleshooting. This is the API source of truth for Mode 5.
- `assets/README.md` — generated project structure, the six component types, GSAP ScrollTrigger /
  Motion / configurator / multi-scene integration examples, how to obtain a scene URL, and
  performance/troubleshooting notes.
- `scripts/project_generator.py` — scaffolds a Vite or Next.js project with Spline wired up
  (`--name <project>`, `--nextjs`).
- `scripts/component_builder.py` — emits six wrapper variants: `basic`, `interactive`, `animated`,
  `controlled` (methods via `forwardRef` + `useImperativeHandle`), `responsive` (mobile/desktop
  scene switch), `lazy` (`React.lazy` + `Suspense`).

Both scripts are Python 3, need no dependencies, and are executable — run them from this skill
directory.
