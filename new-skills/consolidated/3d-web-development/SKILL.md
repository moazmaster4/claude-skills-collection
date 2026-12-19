---
name: 3d-web-development
description: Build interactive 3D web experiences with Three.js (WebGL and WebGPU). Use this skill when creating Three.js scenes, cameras, meshes, materials, lights, shadows, textures, animations, glTF model loading, post-processing, custom GLSL shaders, or product configurators and 3D visualizations in the browser. Triggers on tasks mentioning Three.js, WebGL, WebGPU, 3D rendering, scene graph, raycasting, InstancedMesh, PBR materials, shadow maps, or 3D performance optimization. This is the imperative/vanilla Three.js skill; for React use react-three-fiber, for other engines see handoffs below.
version: 2.0.0
metadata:
  merged_from:
    - threejs-webgl
  source_skill_count: 1
  threejs_target_version: "r186 (Sept 2025) — latest verified release"
  domain: engineering
  bundled_resources:
    - scripts/setup_scene.py
    - references/api_reference.md
    - references/materials_guide.md
    - references/optimization_checklist.md
    - assets/starter_scene/
---

# Three.js WebGL / WebGPU 3D Web Development

Comprehensive skill for real-time 3D in the browser with Three.js. Written against
**three.js r186** (September 2025). Three.js ships breaking changes every release; before
upgrading an existing project, read the migration guide for the versions you cross.

## When to use this skill

- Building interactive 3D web experiences, product configurators, or 3D data visualizers
- Implementing WebGL or WebGPU rendering with Three.js
- Loading and displaying glTF/GLB models, animations, and textures
- Lighting, shadow mapping, PBR materials, post-processing, custom GLSL
- Optimizing or debugging an existing Three.js scene (frame rate, memory, z-fighting, color)

## When NOT to use — handoffs

| Task | Use instead |
|---|---|
| 3D inside a React app | `react-three-fiber` (declarative Three.js) |
| Browser games, physics, built-in editor | `babylonjs-engine` or `playcanvas-engine` |
| VR/AR, WebXR, 360° viewers, HTML-first 3D | `aframe-webxr` |
| Authoring/exporting models from Blender | `blender-web-pipeline` |
| Multi-library 3D + animation architecture (R3F + GSAP + Spring) | `web3d-integration-patterns` |
| Scroll-driven or UI animation glue | `gsap-scrolltrigger`, `motion-framer` |
| Decorative pseudo-3D (Zdog, Vanta, tilt cards) | `lightweight-3d-effects` |
| PBR texture authoring (Substance) | `substance-3d-texturing` |

## Renderer paths — pick one

**Path A — WebGL (default).** `WebGLRenderer`. Universal support, synchronous first render,
`EffectComposer` post-processing, the largest body of examples. Choose this unless you have a
specific WebGPU reason.

**Path B — WebGPU (modern).** `WebGPURenderer` from `three/webgpu`. Node materials, compute
shaders, automatic WebGL2 fallback via `webgl-fallback`. Requirements that trip people up:
- It is **async**: you must `await renderer.init()` before the first render.
- Use `renderer.setAnimationLoop(animate)` — do not drive it with a bare `requestAnimationFrame`.
- Still under heavy active development in r186 (40+ WebGPU PRs in that release alone); pin an
  exact release and test against its migration guide before production.

**Decision rule:** WebGPU only when you need compute/TSL node graphs or are building for a
controlled modern-browser target. WebGL for anything that must work everywhere on a deadline.

## Conflict resolutions and decision rules

The following are contradictions or version-drift issues found while auditing the source
material. They are the load-bearing parts of this skill.

### 1. Device pixel ratio: always cap it
The original quick-start code called `renderer.setPixelRatio(window.devicePixelRatio)`
(uncapped), while the bundled `setup_scene.py` generator correctly emitted
`Math.min(window.devicePixelRatio, 2)`. **The capped form wins.**

```javascript
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));      // desktop
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5));    // mobile / low-end
```

Uncapped DPR on a 3x retina phone costs 9x the fragment shading of a 1x screen for no
perceptible gain. This is the single most common mobile performance failure in Three.js apps.

### 2. Shadow map type: use PCFShadowMap (not PCFSoftShadowMap) on r186+
In r186 `PCFSoftShadowMap` is **deprecated**; the renderer warns
`"PCFSoftShadowMap has been removed. Using PCFShadowMap instead."` `PCFShadowMap` now performs
soft percentage-closer filtering and honors `light.shadow.radius`.

```javascript
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;   // soft PCF, radius-aware — r186 default-safe

// Use VSMShadowMap only when you specifically want blurred VSM shadows:
// renderer.shadowMap.type = THREE.VSMShadowMap;
```

Rules:
- `shadow.radius` — applies to `PCFShadowMap` (softness) and `VSMShadowMap` (blur radius).
- `shadow.blurSamples` — **VSM only**. Setting it with PCF types does nothing.
- `VSMShadowMap` is **not supported on PointLights** (r186 warns and falls back); use PCF or
  `BasicShadowMap` for point-light shadows.
- Projects pinned to r150–r185: `PCFSoftShadowMap` remains valid there; do not churn existing
  code during a routine upgrade — the deprecation is a warning, not a removal.

### 3. Light intensities changed in r155 — recalibrate, do not copy old numbers
Since r155 three.js uses physical lighting units by default (`useLegacyLights` was removed).
Pre-r155 intensity values render noticeably dimmer now.

- Directional / ambient / hemisphere: unitless-ish, practical range **1–3**; sun-like
  directional ≈ 2–3. Do not use the pre-r155 convention of `AmbientLight(…, 0.4)` +
  `DirectionalLight(…, 1)` and expect a bright scene.
- Point / spot: `intensity` is in **candela**; set `.power` in **lumens** for real-world values
  (a 100W incandescent bulb ≈ 1700 lm). Setting `.power` recalculates `.intensity` — do not
  treat them as independent knobs.
- A `HemisphereLight` intensity of `0.02` is effectively black on modern three.js; use ~1–3.

### 4. Tone mapping and color space defaults
Since r152 the WebGL path defaults to `ACESFilmicToneMapping` and `SRGBColorSpace` output.
You rarely need to change these. The original WebGPU snippet set `LinearToneMapping` — keep
that only if you are deliberately matching a linear (non-filmic) look, e.g. UI overlays or
data viz where you want unaltered values.

```javascript
renderer.outputColorSpace = THREE.SRGBColorSpace;      // default; set explicitly for clarity
texture.colorSpace = THREE.SRGBColorSpace;             // for COLOR textures only — NOT data/normal/roughness
```

Setting `colorSpace = SRGBColorSpace` on normal/roughness/metalness/data textures is a real
bug that makes surfaces look wrong — those must stay linear.

### 5. Environment lighting (the gap in the original skill)
The original skill advertised bundled HDRI assets that did not exist and gave no env-map code.
The correct pattern:

```javascript
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';

const pmrem = new THREE.PMREMGenerator(renderer);
new RGBELoader().load('studio.hdr', (env) => {
  scene.environment = pmrem.fromEquirectangular(env).texture;  // PBR image-based lighting
  // scene.background = envTexture;  // optional, only if you want it visible behind the scene
});
```

`scene.environment` drives MeshStandardMaterial/MeshPhysicalMaterial reflections and ambient
term without extra lights.

### 6. Texture compression — prefer KTX2 over JPEG/PNG for shipped assets
DRACO (used in the original skill) compresses **geometry**; it does nothing for textures. For
textures, ship **KTX2/Basis** (`KTX2Loader` + `BasisTextureLoader`), which gives GPU-native
block compression and transcoding to whatever the target device supports. Use DRACO +
KTX2 together for compressed glTF.

## Step-by-step procedure

1. **Scope the task.** Confirm it is really vanilla Three.js (handoffs above). Ask: target
   browsers, mobile vs desktop, whether assets exist or must be authored.
2. **Choose the renderer path** (WebGL default, WebGPU only with reason) and pin a version.
3. **Scaffold** — either run `scripts/setup_scene.py` for a configured boilerplate, or start
   from `assets/starter_scene/` (a complete, runnable Vite-style HTML+JS project).
4. **Stand up the core six:** Scene, Camera, Renderer, then geometry/material/mesh. Set DPR
   capped, color space, tone mapping, shadow type up front — fixing these later means
   re-tuning every material and light.
5. **Lighting.** Add ambient/hemisphere base + a key directional (intensity 2–3), then an
   environment map for PBR. Configure shadow camera bounds to tightly fit the scene —
   oversized shadow frusta waste resolution and soften shadows.
6. **Load assets** with `GLTFLoader` (+ `DRACOLoader`, optionally `MeshoptDecoder` for
   meshoptimizer-compressed glTF). Traverse to set `castShadow`/`receiveShadow`, wire
   `AnimationMixer` clips.
7. **Interaction** via `Raycaster` with normalized device coordinates.
8. **Animate** with `THREE.Clock` deltas (never per-frame constants), `controls.update()` when
   damping is on, `mixer.update(dt)` for clips.
9. **Optimize** against `references/optimization_checklist.md` — geometry reuse,
   `InstancedMesh` above ~50 identical objects, LOD, capped DPR, texture budgets.
10. **Measure before tuning.** Use `renderer.info` (draw calls, triangles, textures) and a
    stats overlay. Never optimize a frame rate you have not measured.
11. **Dispose on teardown.** geometries, materials (arrays too), textures, render targets,
    `renderer.dispose()`, and remove the canvas — otherwise SPAs leak GPU memory on route change.

## Output format

- Deliver runnable, minimal code: one self-contained scene file, no scaffolding left abstract.
- Every snippet carries its import line (`three`, `three/addons/...`, or `three/webgpu`).
- Copy the `assets/starter_scene/` project when the user needs a working starting point rather
  than a fragment.
- State the three.js version you wrote against in a comment when the code depends on
  version-sensitive behavior (shadow types, light units, WebGPU).

## Bundled resources

Only files that actually exist are listed. (The original skill advertised
`texture_optimizer.py`, `gltf_validator.py`, `assets/shaders/`, `assets/hdri/`, and
`assets/draco/` — none of these were present; those promises are dropped rather than repeated.)

- `scripts/setup_scene.py` — CLI generator for boilerplate scene code (FOV, colors, shadows,
  camera, antialias configurable). Run `python3 scripts/setup_scene.py --help`.
- `references/api_reference.md` — core class quick reference (Scene, cameras, lights, …).
- `references/materials_guide.md` — material decision tree and comparison table.
- `references/optimization_checklist.md` — ranked performance checklist.
- `assets/starter_scene/` — complete runnable demo project (index.html, main.js, README).
  Updated for r186: `PCFShadowMap` and r155 physical light intensities.

## Quick reference: scene skeleton (r186, WebGL path)

```javascript
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x333333);

const camera = new THREE.PerspectiveCamera(60, innerWidth / innerHeight, 0.1, 1000);
camera.position.set(0, 2, 5);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));   // capped — see rule 1
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;            // r186 — see rule 2
renderer.outputColorSpace = THREE.SRGBColorSpace;        // default since r152
document.body.appendChild(renderer.domElement);

const ambient = new THREE.AmbientLight(0xffffff, 1.5);   // r155 physical units — rule 3
scene.add(ambient);

const keyLight = new THREE.DirectionalLight(0xffffff, 2.5);
keyLight.position.set(5, 10, 7.5);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 0.5;
keyLight.shadow.camera.far = 50;
keyLight.shadow.camera.left = -10;  keyLight.shadow.camera.right = 10;
keyLight.shadow.camera.top = 10;    keyLight.shadow.camera.bottom = -10;
scene.add(keyLight);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.05;

const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {          // setAnimationLoop works for both paths
  const dt = clock.getDelta();
  controls.update();
  renderer.render(scene, camera);
});

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
```

## Common pitfalls

1. **Forgetting the resize handler** — update `camera.aspect` + `updateProjectionMatrix()` and
   `renderer.setSize()`.
2. **Allocating in the render loop** — new geometry/vector/color objects every frame cause GC
   churn and leaks; create once outside the loop.
3. **Uncapped DPR** — see rule 1.
4. **Shadow chain incomplete** — `renderer.shadowMap.enabled`, `light.castShadow`, and
   `mesh.castShadow`/`receiveShadow` all must be set.
5. **Z-fighting** — push the near plane out, pull the far plane in, avoid coplanar surfaces, or
   use `material.polygonOffset = true` with a small `polygonOffsetFactor`.
6. **SRGB on data textures** — normal/roughness/metalness/AO textures must stay linear (rule 4).
7. **No disposal** — geometries, materials (including material arrays), textures, render
   targets, and finally `renderer.dispose()`.

## Advanced topics

- **Custom GLSL** — `ShaderMaterial` with `uniforms`/`vertexShader`/`fragmentShader`; for the
  WebGPU path prefer TSL node materials over raw WGSL.
- **Render targets** — render-to-texture via `WebGLRenderTarget`; note render targets are
  linear, so sampling them into sRGB outputs needs care.
- **GPU computation** — `GPUComputationRenderer` (WebGL) for particle/cloth simulation; on the
  WebGPU path use compute nodes instead.
- **Post-processing** — `EffectComposer` + `RenderPass` + passes such as `UnrealBloomPass`.
  EffectComposer supports both WebGL and WebGPU renderers in recent releases; if you hit a
  pass that is WebGL-only, confirm the addon supports your renderer before wiring it in.

## Confidence & unverified claims

- **High confidence:** DPR capping (rule 1), shadow-map deprecation and VSM/PointLight
  restriction (rule 2 — verified directly against r186 `constants.js` and
  `WebGLShadowMap.js` source), r155 physical lighting unit change (rule 3), r152 tone-mapping
  and color-space defaults (rule 4), the async `WebGPURenderer.init()` requirement (verified
  against r186 `WebGPUBackend.js`), all disposal and pitfall guidance.
- **Medium confidence:** the claim that `EffectComposer` fully supports WebGPU renderers —
  three.js has unified this, but individual passes vary by release; verify per pass.
- **Low confidence / unverified:** specific KTX2 workflow details and file sizes — validate
  against your own assets and target devices rather than assuming compression ratios.
  The KTX2/Basis *recommendation* itself is well established; the tooling specifics drift.
- **Version caveat:** everything in rules 2–4 is release-sensitive. `three.js` moves fast
  (r186 deprecated `PCFSoftShadowMap` and several `Matrix3` methods in one release). Re-check
  the migration guide for the version you are actually on before treating any number here as
  authoritative.
