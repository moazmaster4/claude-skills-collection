---
name: webxr-immersive-engine
description: "Build browser-based 3D, VR, and AR experiences with A-Frame and WebXR. Use when creating WebXR applications, VR experiences, AR experiences with hit testing, 360-degree image/video galleries, immersive web content, A-Frame scenes, entity-component 3D code, VR controller interactions, or declarative HTML-based 3D scenes. Triggers on: A-Frame, WebXR, VR development, AR development, entity-component-system, declarative 3D, glTF model loading, AR hit testing."
version: 1.0.0
category: engineering
source_skills:
  - aframe-webxr
---

# WebXR Immersive Engine (A-Frame)

Declarative, HTML-first framework for browser-based 3D, VR, and AR. A-Frame sits
on Three.js: you write entities and components as HTML attributes, and drop into
raw Three.js only when the declarative layer cannot express what you need.

**Single-member family.** This is the consolidated form of the `aframe-webxr`
skill: same content, repaired frontmatter (version + metadata, sharper triggers),
with unverifiable claims now flagged explicitly rather than asserted.

---

## When to use

- Build VR/AR experiences with minimal JavaScript.
- Create cross-platform WebXR applications (desktop, mobile, headset) from one
  codebase.
- Prototype 3D scenes quickly with HTML primitives.
- Implement VR controller / laser / hand interactions.
- Add 3D content to an existing web page declaratively.
- Build 360° image or video viewers.
- Develop AR experiences that place objects in the real world via hit testing.
- Load and animate glTF models.
- Diagnose an A-Frame scene that is broken, invisible, or running at low FPS.

**When NOT to use:** you need engine-level control over the render loop, custom
shaders, or scene graph that A-Frame does not expose — go to the `threejs-webgl`
or `babylonjs-engine` skills instead. If you are animating DOM (not 3D objects),
that is `gsap-scrolltrigger`, not this skill.

---

## Modes / frameworks

### Mode 1 — Declarative scene building (default)
HTML primitives and components only. This is the A-Frame idiomatic path and the
starting point for every scene in this skill.

Entity-component-system: **entities** are containers (like `<div>`), **components**
add behaviour or appearance, **systems** provide global functionality.

```html
<!-- Primitive (shorthand) -->
<a-box color="red" position="0 1.5 -3" rotation="0 45 0" width="2"></a-box>

<!-- Equivalent entity-component form -->
<a-entity geometry="primitive: box; width: 2"
          material="color: red"
          position="0 1.5 -3" rotation="0 45 0"></a-entity>
```

Minimal scene (`<a-scene>` auto-injects a default camera at `0 1.6 0`, look
controls, and WASD controls):

```html
<script src="https://aframe.io/releases/1.7.1/aframe.min.js"></script>
<a-scene>
  <a-box position="-1 0.5 -3" color="#4CC3D9"></a-box>
  <a-sphere position="0 1.25 -5" radius="1.25" color="#EF2D5E"></a-sphere>
  <a-cylinder position="1 0.75 -3" radius="0.5" height="1.5" color="#FFC65D"></a-cylinder>
  <a-plane position="0 0 -4" rotation="-90 0 0" width="4" height="4" color="#7BC8A4"></a-plane>
  <a-sky color="#ECECEC"></a-sky>
</a-scene>
```

Camera rigs — put movement on the rig, head tracking on the camera:

```html
<a-entity id="rig" position="0 0 0">
  <a-camera position="0 1.6 0"></a-camera>
  <a-entity hand-controls="hand: left" laser-controls="hand: left"></a-entity>
  <a-entity hand-controls="hand: right" laser-controls="hand: right"></a-entity>
</a-entity>
```

Custom components:

```javascript
AFRAME.registerComponent('spin', {
  schema: { speed: { default: 1 } },
  tick: function (time, timeDelta) {
    this.el.object3D.rotation.y += this.data.speed * timeDelta / 1000;
  }
});
```

Animation uses the `animation__<name>` multiple-animation namespace so several
animations can coexist on one entity: `animation__position="property: position; to: 0 2 -5; dir: alternate; loop: true"`.

### Mode 2 — Scaffolded generation
Two Python generators (copied into `scripts/`) produce working starting points so
you never hand-write boilerplate:

- `scripts/scene_generator.py` — scene types: `basic`, `vr`, `ar`, `360`,
  `physics`, `environment`, `networked`. Interactive mode if run with no args.
- `scripts/component_builder.py` — component templates: `basic`, `interactive`,
  `animation`, `physics`, `controller`, `networked`, `loader`.

```bash
python3 scripts/scene_generator.py --type vr --name my-scene --output ./out
python3 scripts/component_builder.py --type interactive --name grabbable --output grabbable.js
```

### Mode 3 — Escape hatch to Three.js / GSAP / React
- **Three.js:** reach `this.el.getObject3D('mesh')` or `this.el.sceneEl.object3D`
  and manipulate directly (see the InstancedMesh example under *Performance*).
- **GSAP:** animate `el.object3D.position` / `.scale` through a proxy, not the
  A-Frame attribute, or A-Frame's own transform updates will fight GSAP.
- **React:** A-Frame works inside React as plain HTML elements (React 16+ custom
  elements). Do not re-declare `<a-scene>` on re-render; keep scene state outside
  React's render cycle.

---

## Core patterns

Seven working patterns, each with full HTML/JS in
`references/components_library.md` and `references/api_reference.md`:

1. **VR controller interactions** — hand-controls + laser-controls, grab and
   drop, controller button events.
2. **360° image gallery** — sky sphere + raycaster thumbnails + navigation.
3. **AR hit testing** — `ar-hit-test` to find a real-world surface, then place
   an object at the intersection.
4. **Mouse / gaze interactions** — cursor with `raycaster="objects: .interactive"`,
   fuse-based gaze selection for headsets without controllers.
5. **Dynamic scene generation** — create entities at runtime inside a
   `sceneEl.addEventListener('loaded', ...)` guard.
6. **Environment and skybox** — `<a-sky>` for 360° textures, environment
   presets for lighting ground.
7. **glTF model loading** — `<a-asset-item>` + `gltf-model`, with a loading
   state and an error fallback.

---

## Performance practices

1. **Preload with `<a-assets>`** — `<img>`, `<video preload="auto">`,
   `<a-asset-item>`; block scene start until loaded.
2. **Pool entities** — pre-create N entities, toggle `visible`, never
   create/destroy per frame (bullet-pool pattern in the source skill).
3. **Optimize geometry** — low segment counts for distant objects
   (`segments-width: 8; segments-height: 6`), high only where the camera is close.
4. **Limit draw calls** — `THREE.InstancedMesh` for repeated geometry (forest of
   trees, particles, debris).
5. **Throttle `tick()`** — gate expensive per-frame work on a time interval, not
   every frame.
6. **Monitor** — `<a-scene stats>` shows FPS and draw metrics in a corner panel.

Mobile VR additionally: cap `renderer="maxCanvasWidth: 1920; maxCanvasHeight: 1920"`,
keep lights to one ambient + one directional, and set `renderer="antialias: false"`
only if the frame budget demands it.

---

## Common pitfalls and fixes

| Pitfall | Real cause | Fix |
|---|---|---|
| Entity not appearing | Behind camera, scale 0, opacity 0, or outside frustum | Create entities inside a `loaded` listener; verify `getAttribute('position')` and `parentNode` |
| Events not firing | No cursor or raycaster configured | `<a-cursor raycaster="objects: .interactive">` and add `class="interactive"` |
| Performance degradation | Too many draw calls, heavy geometry, per-frame `tick()` work | Pool, simplify, instance, throttle |
| Z-fighting | Two surfaces at identical depth | Offset by a small epsilon, or set `object3D.renderOrder` |
| Mobile VR low FPS | Default renderer settings and heavy lights | Cap canvas size, low-poly, fewer lights |
| Asset loading / CORS | Cross-origin assets without consent | `crossorigin="anonymous"` on the asset element; handle `error` and `timeout` on `<a-assets>` |

---

## Assets included

- `assets/starter_aframe/` — complete working starter scene (`index.html`,
  `style.css`, `main.js`, README) with sky, ground, shadows, animated box,
  bouncing sphere, clickable cylinder, cursor raycaster, and a WASD/mouse info
  panel. Copy this directory to start a project immediately.
- `assets/examples/README.md` — index of what the examples demonstrate.
- `references/api_reference.md` — component and attribute reference.
- `references/components_library.md` — the seven core patterns, in full.
- `references/webxr_guide.md` — WebXR session/device API background.

---

## Step-by-step procedure

1. **Confirm the target platform.** Desktop-only, mobile, VR headset, or AR?
   This decides whether you need controllers, hit testing, or mobile caps.
2. **Scaffold.** Run `scripts/scene_generator.py` with the matching scene type,
   or copy `assets/starter_aframe/`. Do not hand-write `<a-scene>` boilerplate.
3. **Set up the camera rig.** Camera at eye level (`0 1.6 0`); movement on a
   parent rig entity; controllers as siblings of the camera.
4. **Declare content with primitives**, then convert to entity-component form
   only when you need a component a primitive cannot express.
5. **Preload every asset** in `<a-assets>` and handle `error`/`timeout`.
6. **Add interaction** — class-based raycaster targets, `animation__*` for
   feedback, sound on events.
7. **Write custom components** for behaviour; keep `tick()` work throttled and
   allocate nothing per frame.
8. **Run `<a-scene stats>`** and check FPS on the weakest target device. Apply
   the performance practices in order (pooling → geometry → instancing →
   throttling).
9. **Test in a real headset / on a real phone**, not just the desktop browser
   view. Enter VR/AR mode explicitly to exercise the WebXR session path.

---

## Output format

Deliver working files, not a report: an `index.html` that loads A-Frame from a
pinned CDN URL, plus any custom component `.js` files and a `README` describing
controls. When the user asks a question rather than a build, answer with the
smallest runnable snippet that reproduces the fix, then one line on why it works.

---

## Confidence & unverified claims

- **The A-Frame version `1.7.1` pinned in every code sample is not verified as
  current or as the best available release.** It is carried exactly as the source
  skill pinned it. Before shipping, check what the current release actually is:
  `https://aframe.io/releases/`, `https://github.com/aframevr/aframe/releases`, or
  `npm view aframe version`. Pin deliberately — a moving CDN URL is a supply-chain
  and reproducibility risk, so a pinned URL is the right call, but the *number*
  must be re-confirmed by whoever runs this skill.
- **The entity-component, camera-rig, pooling, instancing, throttling, and
  hit-testing guidance is standard A-Frame practice and high confidence.** The
  specific attribute names (`segments-width`, `ar-hit-test`, `animation__name`,
  `renderer="maxCanvasWidth: ..."`) were carried from the source skill's examples
  and were not re-executed here; if an attribute errors in your A-Frame version,
  check `references/api_reference.md` against the docs for your pinned version.
- **"Mobile VR performance" guidance is a reasonable default, not a measured
  result.** The 1920px canvas cap and light-count advice have no benchmark behind
  them in the source material; profile the actual device.
- **Script generators were not executed in this consolidation.** Run
  `scripts/scene_generator.py --help` and `scripts/component_builder.py --help`
  once in the target environment to confirm the argparse surface and that the
  generated HTML references a version you have verified.
- **Related-skill pointers** (`threejs-webgl`, `babylonjs-engine`,
  `gsap-scrolltrigger`, `react-three-fiber`) are as listed by the source skill
  and are not guaranteed to exist in any given installation.
