---
name: webgl-3d-engine
description: Build real-time 3D in the browser with Babylon.js. Use when creating WebGL/WebGPU 3D scenes, browser games, interactive 3D viewers, product configurators, immersive WebXR (VR/AR) apps, 3D data visualizations, or anything involving Babylon.js, Engine/Scene setup, ArcRotate/Free/Universal cameras, PBR materials, Havok physics, shadow maps, glTF/GLB loading, particle systems, post-processing, or 3D performance tuning. Also use when choosing between Babylon.js and Three.js for a 3D project.
version: 2.0.0
source_members:
  - babylonjs-engine
domain: engineering
bundled_assets:
  - scripts/scene_generator.py
  - scripts/mesh_builder.py
  - references/api_reference.md
  - references/example_patterns.md
  - assets/starter_babylon/  # Vite + Babylon.js starter, runnable
engine_version_note: Code targets Babylon.js 7.x (the member's pinned version, @babylonjs/core ^7.31.1). Babylon 8 has since shipped — see "Confidence & unverified claims".
---

# Babylon.js Web 3D Engine

## When to use

- A real-time 3D scene must run in a browser: viewer, configurator, game, simulation, visualization.
- You need WebGL/WebGPU rendering with a full-featured engine: cameras, lighting, shadows, physics, particles, GUI, post-processing, WebXR.
- You want one engine that ships game-engine features (scene graph, collision, audio hooks, inspector) rather than assembling them from primitives.
- You are loading glTF/GLB assets (see the `blender-web-export` skill for producing them).

**When NOT to use:** a pure 2D/canvas animation or a React-only UI (use `motion-framer`); a declarative React scene graph (use `react-three-fiber` with Three.js); an isometric/2D game with no real 3D camera.

**Choosing Babylon.js vs Three.js** (decision rule):
- Babylon.js when you want batteries-included: physics integration, GUI, scene optimizer, WebXR helper, and a visual inspector out of the box, plus a first-class TypeScript API.
- Three.js when you want the smallest core and the largest ecosystem of examples, or when the project is a thin React layer via react-three-fiber.

## Modes / frameworks

Each mode is a distinct, validated way to use the same engine. Pick one per project; do not mix global-`BABYLON` and ES6-import styles in one bundle.

**Mode A — Global/CDN script (prototyping, Playground-style).** Fastest to a running scene; pulls the whole `babylonjs` UMD bundle; no tree-shaking. Use for demos and throwaway prototypes.

**Mode B — ES6 / TypeScript modules (production).** Import only what you use from `@babylonjs/core` (and `@babylonjs/gui`, `@babylonjs/loaders`, `@babylonjs/havok` as needed). This is the mode the bundled generators emit. Use for everything shipped to users.

**Mode C — React host component.** A single `useEffect` owns the canvas, engine, and scene; clean up on unmount. Babylon does the rendering; React only provides the mount point. (Do not put Babylon objects in React state — they are mutable and engine-owned.)

**Mode D — Vite starter (bundled).** `assets/starter_babylon/` is a complete runnable project: ArcRotate camera, hemispheric + directional lights, shadow generator, Havok physics, PBR and standard materials, click-picking, spacebar to spawn spheres, an FPS overlay, and a Shift+Ctrl+Alt+I inspector hotkey. Copy it and edit.

## Conflict resolutions (decision rules)

These are the points where the source material contradicted itself or the wider world. The rule below is the one to follow.

**Rule 1 — PBR base color: `albedoColor`, never `baseColor`.**
The source skill's scripts, starter template, examples, and API reference all set `pbrMaterial.baseColor`. That property **does not exist** on `PBRMaterial` — assigning it silently creates a plain JS property Babylon never reads, so the material renders with the default white albedo. The real property is `albedoColor` (glTF `baseColorFactor` maps onto it at load time; `albedoTexture` likewise). All bundled code in this skill has been corrected to `albedoColor`. If you see `baseColor` in old snippets, treat it as a bug.

**Rule 2 — `setHardwareScalingLevel` direction.**
`engine.setHardwareScalingLevel(n)` renders at `1/n` resolution. `0.5` = **double** resolution (sharper, heavier); `2` = **half** resolution (faster, blurrier). The original skill's standalone comment inverted this. When FPS drops, *increase* the scaling level; when headroom returns, decrease it.

**Rule 3 — Don't thrash adaptive quality.**
Reading `engine.getFps()` every frame and flipping hardware scaling every frame makes the quality oscillate. Sample FPS on an interval and apply hysteresis (e.g. only downgrade below 30 FPS sustained, only upgrade above 55 FPS sustained, with a cooldown).

**Rule 4 — Physics: `PhysicsAggregate` (v2/Havok), not `PhysicsImpostor` (v1).**
The v1 `PhysicsImpostor` API is the legacy path and has been removed in Babylon 8. Always enable physics with `scene.enablePhysics(gravity, havokPlugin)` and create `PhysicsAggregate` bodies. Do not mix impostors and aggregates.

**Rule 5 — GUI imports must match the bundle style.**
In ES6 mode import from `@babylonjs/gui` (`import { AdvancedDynamicTexture } from '@babylonjs/gui'`) and call `AdvancedDynamicTexture.CreateFullscreenUI(...)` — **not** `BABYLON.GUI.AdvancedDynamicTexture`, which only exists when the full UMD bundle is loaded. The original skill mixed both in the same snippet.

**Rule 6 — Math module paths.**
Import vectors from `@babylonjs/core/Maths/math.vector` and colors from `@babylonjs/core/Maths/math.color`. `math.js` is not a reliable entry point (the original starter used it).

**Rule 7 — Compute shaders are WGSL, not GLSL.**
Babylon's `ComputeShader` runs on WebGPU and takes **WGSL** source. The original skill's `#version 450` GLSL example will not build. Also: compute shaders require WebGPU — guard with an `engine.isWebGPU` check and provide a WebGL fallback path.

## Step-by-step procedure

1. **Choose a mode** (A–D above). For anything real, Mode B or D.
2. **Scaffold**: copy `assets/starter_babylon/`, or run `scripts/scene_generator.py` for a typed skeleton:
   ```bash
   python3 scripts/scene_generator.py --type physics --camera arc-rotate --typescript --output scene.ts
   # scene types: basic | physics | pbr | model-viewer | vr | particles | gui | post-processing
   # cameras: free | arc-rotate | universal | follow
   ```
3. **Install only the packages your scene type needs**: `@babylonjs/core` always; `@babylonjs/loaders` for glTF; `@babylonjs/havok` for physics; `@babylonjs/gui` for UI. The generator prints the right extras per type.
4. **Create engine + scene + camera + light** (below). Always `camera.attachControl(canvas, true)` or the camera will not respond.
5. **Add content**: meshes (or a loaded glTF), materials, shadows, physics aggregates.
6. **Start the loop** and handle resize — both are required:
   ```javascript
   engine.runRenderLoop(() => scene.render());
   window.addEventListener('resize', () => engine.resize());
   ```
7. **On teardown in frameworks**: `scene.dispose()` then `engine.dispose()`, and remove the resize listener. Order matters — disposing the engine first can leave the scene in a half state.
8. **Measure before optimizing**: `scene.debugLayer.show()` (or the starter's Shift+Ctrl+Alt+I hotkey) plus `SceneInstrumentation` give draw-call and frame-time truth. Apply the optimization ladder below only to what the profile flags.

## Core reference

### Engine and scene

```javascript
import { Engine } from '@babylonjs/core/Engines/engine.js';
import { Scene } from '@babylonjs/core/scene.js';

const canvas = document.getElementById('renderCanvas');
const engine = new Engine(canvas, true, { preserveDrawingBuffer: true, stencil: true });
const scene = new Scene(engine);

engine.runRenderLoop(() => scene.render());
window.addEventListener('resize', () => engine.resize());
```

For very large mesh counts, pass scene options `useGeometryUniqueIdsMap`, `useMaterialMeshMap`, `useClonedMeshMap` (all `true`) to speed up lookups.

Quick environment: `scene.createDefaultCameraOrLight(true, true, true)` plus `scene.createDefaultEnvironment({ createGround: true, createSkybox: true })`.

### Cameras

```javascript
// Orbit / product viewer — the default choice
const camera = new ArcRotateCamera('camera', -Math.PI / 2, Math.PI / 2.5, 15, Vector3.Zero(), scene);
camera.attachControl(canvas, true);
camera.lowerRadiusLimit = 5;   camera.upperRadiusLimit = 50;
camera.lowerBetaLimit = 0.1;   camera.upperBetaLimit = Math.PI / 2;

// FPS-style walkthrough
const fps = new FreeCamera('camera', new Vector3(0, 5, -10), scene);
fps.setTarget(Vector3.Zero()); fps.attachControl(canvas, true);
fps.speed = 0.5; fps.angularSensibility = 2000;
fps.keysUp = [87]; fps.keysDown = [83]; fps.keysLeft = [65]; fps.keysRight = [68];

// Walker with collisions and gravity
const uni = new UniversalCamera('camera', new Vector3(0, 5, -10), scene);
uni.attachControl(canvas, true);
uni.checkCollisions = true; uni.applyGravity = true; uni.ellipsoid = new Vector3(1, 1, 1);
```
`FreeCamera` = keyboard/mouse look, `UniversalCamera` = FreeCamera plus touch/gamepad/collision support, `FollowCamera` = chase a target (`radius`, `heightOffset`, `rotationOffset`, `cameraAcceleration`, `maxCameraSpeed`).

### Lights

- `HemisphericLight(dir, scene)` — cheap ambient/fill; set `intensity`, `diffuse`, `groundColor`.
- `DirectionalLight(dir, scene)` — sun; set `position` far away; the one that casts shadows.
- `PointLight(pos, scene)` — omni; `range`/`radius` control falloff.
- `SpotLight(pos, dir, angle, exponent, scene)` — cone.
- Cull per-light cost: `light.includedOnlyMeshes = [...]` / `light.excludedMeshes = [...]`.

### Meshes

All built-ins live on `MeshBuilder` (`CreateBox`, `CreateSphere`, `CreateCylinder`, `CreatePlane`, `CreateGround`, `CreateGroundFromHeightMap`, `CreateTorus`, `CreateTorusKnot`). Run `scripts/mesh_builder.py` to emit any shape with validated parameters:
```bash
python3 scripts/mesh_builder.py --shape sphere --name mySphere --params '{"diameter":2,"segments":32}'
```
Transforms: `mesh.position`/`rotation`/`scaling` are `Vector3`s (rotation in radians); `mesh.lookAt(target)`; `child.parent = parent`.

### Materials

```javascript
// PBR (glTF-compatible) — preferred for anything lit
const pbr = new PBRMaterial('pbr', scene);
pbr.albedoColor = new Color3(1, 1, 1);   // NOT baseColor — see Rule 1
pbr.metallic = 1.0;  pbr.roughness = 0.5;
pbr.albedoTexture = new Texture('albedo.png', scene);
pbr.bumpTexture = new Texture('normal.png', scene);
pbr.environmentTexture = CubeTexture.CreateFromPrefilteredData('environment.env', scene);

// Standard (cheap, non-PBR) — fine for stylized/flat work
const std = new StandardMaterial('std', scene);
std.diffuseColor = new Color3(1, 0, 1); std.specularPower = 64; std.alpha = 0.8;
```
Specular-glossiness PBR uses `reflectivityColor` + `microSurface` instead of metallic/roughness. `MultiMaterial` + hand-built `SubMesh` array gives per-part materials on one mesh.

### Model loading (glTF/GLB)

```javascript
import { SceneLoader } from '@babylonjs/core/Loading/sceneLoader.js';
import '@babylonjs/loaders/glTF';   // required side-effect import, once

const result = await SceneLoader.ImportMeshAsync(null, '/models/', 'village.glb', scene);
result.meshes; result.skeletons; result.animationGroups;  // glTF populates all three
```
Batch loading with progress: `AssetsManager` (`addMeshTask`, `addTextureTask`, `onFinish`). Babylon's glTF loader decodes Draco-compressed files natively — unlike Three.js, no separate decoder setup is needed.

### Physics (Havok)

```javascript
import HavokPhysics from '@babylonjs/havok';
import { HavokPlugin } from '@babylonjs/core/Physics/v2/Plugins/havokPlugin.js';
import { PhysicsAggregate, PhysicsShapeType } from '@babylonjs/core/Physics/v2/...';  // see api_reference.md

const havok = await HavokPhysics();
scene.enablePhysics(new Vector3(0, -9.8, 0), new HavokPlugin(true, havok));

new PhysicsAggregate(sphere, PhysicsShapeType.SPHERE, { mass: 1, restitution: 0.75 }, scene);
new PhysicsAggregate(ground, PhysicsShapeType.BOX,   { mass: 0 }, scene);  // mass 0 = static
```
Shapes: `SPHERE | BOX | CAPSULE | CYLINDER | CONVEX_HULL | MESH | HEIGHTFIELD`. Drive bodies via `aggregate.body.applyForce / applyImpulse / setLinearVelocity / setAngularVelocity`.

### Animations

- One-off tween: `Animation.CreateAndStartAnimation(name, target, property, fps, totalFrames, from, to, loopMode)`.
- Keyframed: build an `Animation`, `setKeys([...])`, push into `mesh.animations`, `scene.beginAnimation(mesh, 0, 60, true)`.
- Multiple targets: `AnimationGroup` with `addTargetedAnimation`, then `play/pause/stop`, `speedRatio`, `onAnimationEndObservable`.
- From glTF: `result.animationGroups[i].play()`; blend with `setWeightForAllAnimatables(w)`.

### Post-processing, particles, GUI, WebXR

```javascript
const pipeline = new DefaultRenderingPipeline('pipeline', true, scene, [camera]);
pipeline.samples = 4; pipeline.fxaaEnabled = true;
pipeline.bloomEnabled = true; pipeline.bloomThreshold = 0.8; pipeline.bloomWeight = 0.5;
// depthOfFieldEnabled, and GlowLayer / HighlightLayer for selective accents

const ps = new ParticleSystem('particles', 2000, scene);
ps.particleTexture = new Texture('flare.png', scene);
ps.emitter = new Vector3(0, 5, 0); ps.emitRate = 1500;
ps.color1 = new Color4(0.7, 0.8, 1, 1); ps.minSize = 0.1; ps.maxSize = 0.5; ps.start();
```
GUI: `AdvancedDynamicTexture.CreateFullscreenUI('ui')` for screen-space, `.CreateForMesh(plane)` for world-space; add `Button`/`TextBlock` controls. WebXR: `const xr = await scene.createDefaultXRExperienceAsync({ floorMeshes: [ground] })`, then read controller input via `xr.input.onControllerAddedObservable`.

### Optimization ladder (in order of payoff)

1. **Instances / thin instances** for repeated meshes — 1000 copies of one mesh should be 1 draw call, not 1000 (`mesh.createInstance`, or `thinInstanceSetBuffer('matrix', ...)` for thousands).
2. **Merge** static meshes sharing a material: `Mesh.MergeMeshes(...)`.
3. **Freeze** what doesn't move: `mesh.freezeWorldMatrix()`, `material.freeze()`, `scene.freezeActiveMeshes()`.
4. **LOD**: `mesh.simplify([{quality, distance}, ...], parallel, SimplificationType.QUADRATIC)`, or generate LODs at authoring time with the `blender-web-export` skill.
5. **SceneOptimizer** for automatic graceful degradation (`HardwareScalingOptimization`, `ShadowsOptimization`, `TextureOptimization`, ...), or hand-rolled adaptive scaling per Rule 2/3.
6. **Textures**: cap resolution, use mipmaps + anisotropic filtering, prefer KTX2/compressed formats when the target supports them.
7. **Culling**: octree via `scene.createOrUpdateSelectionOctree()`; `scene.skipPointerMovePicking = true` when you don't need hover picking.

### Pitfalls (each cost a real bug report)

| Pitfall | Fix |
|---|---|
| Memory growth across scenes | `mesh.dispose()` (not `scene.removeMesh`); `scene.dispose()` / `engine.dispose()` on teardown |
| N thousand meshes = N thousand draw calls | instances or merge |
| Heavy synchronous work stalls the render loop | chunk it with `await` yields, or a Web Worker |
| Camera ignores input | `attachControl` was never called |
| `scene.getMeshByName` returns null right after load | the load was async — `await` the loader first |
| Physics silently does nothing | `scene.enablePhysics(...)` must run before aggregates are created |
| PBR material renders white | you set `baseColor`; use `albedoColor` (Rule 1) |

## Output format

When producing code for the user, deliver: a runnable entry file + the HTML canvas host + the exact `npm install` line for the packages that scene type needs. When producing a diagnosis, return measured numbers (FPS, draw calls, frame time from `SceneInstrumentation`) rather than guesses. Prefer emitting a full project from `assets/starter_babylon/` or `scripts/scene_generator.py` and then editing it, over typing a scene from scratch.

## Bundled files

- `scripts/scene_generator.py` — 8 scene types × 4 cameras, JS or TS output. Fixed: `albedoColor` (was the no-op `baseColor`), missing `Color3/Color4` imports (templates no longer reference an unimported `BABYLON.` namespace).
- `scripts/mesh_builder.py` — every `MeshBuilder` shape with per-parameter metadata; great for emitting validated mesh code.
- `references/api_reference.md` — full class-level API reference. Corrected the PBR material property list (removed the fabricated `baseColor`/`albedoColor` "same as" duplication).
- `references/example_patterns.md` — production patterns: model viewer with progress, glass/advanced materials, physics sims, particles, post-processing, GUI, WebXR, camera and animation recipes.
- `assets/starter_babylon/` — runnable Vite project. Fixed: `albedoColor`, and the maths imports now use `math.vector.js` / `math.color.js`.

## Confidence & unverified claims

- **Medium** — `PBRMaterial.baseColor` does not exist and `albedoColor` is the correct property. Verified against the engine's glTF mapping semantics and cross-checked with the official docs' PBR page (`https://doc.babylonjs.com/features/featuresDeepDive/materials/using/pbr_materials`) and TypeDoc (`https://doc.babylonjs.com/typedoc/classes/babylon.PBRMaterial`); the search surfaced no page naming a `baseColor` property. Not verified by compiling against the package in this environment.
- **Medium** — the engine version. All snippets target 7.x (`@babylonjs/core ^7.31.1`, as pinned in the starter). Babylon 8 has since released and removes the v1 `PhysicsImpostor` API entirely and changes some engine/camera signatures (e.g. `attachControl` no longer takes the canvas). Before shipping on 8.x, re-verify physics and camera-attach snippets against current docs.
- **Medium** — compute-shader source is WGSL (Rule 7) and WebGPU-only. Not compiled here; guard with `engine.isWebGPU`.
- **Low** — the specific performance numbers (draw-call counts, FPS thresholds, "60–90% Draco reduction") are rules of thumb inherited from the source skill, not measurements made in this environment. Treat the optimization ladder as an ordered hypothesis list to confirm with the profiler, not as guaranteed gains.
- **High** — everything in the core reference: engine/scene/camera/light/mesh/material/loader/animation APIs are stable across 6.x–7.x and are used verbatim by the bundled starter, which is the operational ground truth for this skill.
