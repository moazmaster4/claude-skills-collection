---
name: web-graphics-engine
description: Browser graphics engine selection and implementation for interactive 2D/3D experiences. Three engines, one decision — PixiJS for high-performance 2D (sprites, particles, filters, canvas UI), PlayCanvas for editor-first 3D games and ECS architecture, and React Three Fiber for declarative 3D inside React applications. Use when building 2D games, 3D browser applications, particle systems, sprite sheets, interactive canvases, HUD overlays, product configurators, or choosing between WebGL/WebGPU engines. Triggers on PixiJS, PlayCanvas, React Three Fiber, R3F, Three.js, 2D rendering, 3D graphics, WebGL, WebGPU, sprite, particle system, particle container, entity component system, game engine, canvas graphics, instancing, scene graph, shader, texture.
version: 2.0.0
category: design
domain: web-graphics
source-members:
  - pixijs-2d
  - playcanvas-engine
  - react-three-fiber
license: MIT
---

# Web Graphics Engine

Three complementary browser graphics engines, kept as distinct modes because
they solve genuinely different problems with different architectures. Choose the
engine from the decision matrix below, then jump to that mode's section.

## When to Use

- Building 2D games, particle systems, sprite-sheet animation, or interactive
  canvas graphics
- Building 3D browser games or performance-critical real-time 3D
- Building declarative 3D scenes inside a React application
- Adding a HUD or 2D overlay on top of a 3D scene
- Choosing between WebGL/WebGPU engines for a new project

## Engine Selection — Decision Matrix

```
Is the work 2D (sprites, particles, vector graphics, canvas UI)?
│
├─ YES → PixiJS mode
│        Needs thousands+ of sprites, WebGL acceleration, filters/shaders
│
└─ NO (3D) ── Is it inside a React app, and do you want components/state/hooks?
             │
             ├─ YES → React Three Fiber mode
             │
             └─ NO → Is it a game, or do you want a visual editor + ECS + physics?
                      │
                      ├─ YES → PlayCanvas mode
                      └─ NO → React Three Fiber mode (most flexible 3D default)
```

| Need | Choose | Because |
|------|--------|---------|
| 2D particles, sprites, canvas UI | **PixiJS** | Purpose-built 2D renderer; `ParticleContainer` for huge sprite counts |
| 3D in React, product configurators, 3D portfolios/data-viz | **R3F** | Declarative components, hooks, Suspense, ecosystem (Drei) |
| Browser games, editor-first workflow, ECS, built-in physics | **PlayCanvas** | Entity-component system, visual editor, Ammo.js physics |
| Lowest-level control, no framework | R3F's underlying **Three.js** (or PlayCanvas engine-only) | R3F is a renderer *for* Three.js — escape hatches exist |

**Cross-cutting rules:**

- **Do not use PixiJS for 3D** — use R3F/Three.js or PlayCanvas.
- **Do not use an engine for simple animations** — a motion library (Motion /
  GSAP) is cheaper for DOM and component transitions.
- **2D UI on a 3D scene:** PixiJS overlays on Three.js/PlayCanvas are a
  legitimate pattern — see the corrected [overlay pattern](#2d-ui-overlay-on-a-3d-scene)
  below, which fixes a double-render bug carried by the source skill.

---

## Mode 1: PixiJS (2D)

Fast, lightweight 2D rendering via WebGL/WebGPU. Best at high sprite counts,
particle systems, filters, and interactive canvas graphics.

**Where it lives:** `modes/pixijs/` — `references/api_reference.md`,
`references/filters_effects.md`, `references/performance_guide.md`,
`scripts/particle_builder.py`, `scripts/sprite_generator.py`, and a Vite starter
in `assets/starter_pixijs/`.

### Application and renderer

```javascript
import { Application } from 'pixi.js';

const app = new Application();

await app.init({
  width: 800,
  height: 600,
  backgroundColor: 0x1099bb,
  antialias: true,
  resolution: window.devicePixelRatio || 1
});

document.body.appendChild(app.canvas);
```

Key properties: `app.stage` (root container), `app.renderer` (WebGL/WebGPU
instance), `app.ticker` (update loop), `app.screen` (canvas dimensions).

**Critical:** an `Application` owns its render loop through `app.ticker`. Do not
*also* call `app.renderer.render()` in your own `requestAnimationFrame` — that
double-renders. Put update logic in `app.ticker.add(...)` and let the ticker
render. See the overlay correction below.

### Sprites and textures

```javascript
import { Assets, Sprite } from 'pixi.js';

const texture = await Assets.load('path/to/image.png');
const sprite = new Sprite(texture);
sprite.anchor.set(0.5);
sprite.position.set(400, 300);
sprite.scale.set(2);
sprite.rotation = Math.PI / 4;
sprite.alpha = 0.8;
sprite.tint = 0xff0000;
app.stage.addChild(sprite);
```

**`Sprite.from` vs `Assets.load`:** `Sprite.from('image.png')` is fine *only*
when the texture is already loaded/cached. Otherwise it triggers an async load
you are not awaiting. Rule: `await Assets.load(...)` first, then construct from
the resolved texture.

### Graphics (vector drawing)

```javascript
import { Graphics } from 'pixi.js';

const g = new Graphics();
g.rect(50, 50, 100, 100).fill('blue');
g.circle(200, 100, 50).fill('red').stroke({ width: 2, color: 'white' });
g.moveTo(300, 100).lineTo(350, 150).lineTo(250, 150).closePath()
  .fill({ color: 0x00ff00, alpha: 0.5 });
app.stage.addChild(g);
```

`Graphics` also accepts an SVG string via `.svg(...)`. Calling `clear()` removes
geometry but does not redraw — re-issue the drawing commands.

### ParticleContainer (large sprite counts)

```javascript
import { ParticleContainer, Particle, Texture } from 'pixi.js';

const container = new ParticleContainer({
  dynamicProperties: { position: true, scale: false, rotation: false, color: false }
});

for (let i = 0; i < 10000; i++) {
  container.addParticle(new Particle({
    texture: Texture.from('particle.png'),
    x: Math.random() * 800,
    y: Math.random() * 600
  }));
}
app.stage.addChild(container);
```

Declare a property `true` in `dynamicProperties` **only** if you update it every
frame — a property left `false` is baked into a buffer and silently ignores
runtime changes. If a property is static but you must change it once, call
`container.update()`.

### Filters

```javascript
import { BlurFilter, DisplacementFilter, ColorMatrixFilter } from 'pixi.js';

sprite.filters = [new BlurFilter({ strength: 8, quality: 4 })];
sprite.filterArea = new Rectangle(0, 0, 200, 100);  // avoid runtime measurement
```

Built-ins: `BlurFilter`, `ColorMatrixFilter`, `DisplacementFilter`,
`AlphaFilter`, `NoiseFilter`, `FXAAFilter`. Filters are expensive — limit to 1–2
per object, always set `filterArea`, and null out filters when unused.

### Text

```javascript
import { Text, BitmapText, TextStyle } from 'pixi.js';

const text = new Text({ text: 'Hello', style: new TextStyle({
  fontFamily: 'Arial', fontSize: 36, fill: '#ffffff',
  stroke: { color: '#000000', width: 4 }
})});

// Use BitmapText for frequently changing text (scores, counters) —
// standard Text regenerates its texture on every update.
```

### Performance checklist

1. `ParticleContainer` for 1000+ sprites (far faster than `Container`)
2. Set `filterArea`; release filters when not needed
3. Destroy textures (`texture.destroy()`) and batch destruction to avoid frame
   drops
4. `cullable = true` for off-screen objects
5. `cacheAsBitmap = true` for complex static graphics
6. On mobile: `antialias: false`, lower `resolution`, `autoDensity: true`
7. `BitmapText` for dynamic text
8. Object pooling — reuse sprites instead of create/destroy

`scripts/particle_builder.py` generates particle-system scaffolding
(`--type fountain --count 5000 --output ./`); `scripts/sprite_generator.py`
generates sprite boilerplate.

### React integration (imperative)

```jsx
function PixiCanvas() {
  const containerRef = useRef(null);
  const appRef = useRef(null);

  useEffect(() => {
    const init = async () => {
      const app = new Application();
      await app.init({ width: 800, height: 600, backgroundColor: 0x1099bb });
      containerRef.current.appendChild(app.canvas);
      appRef.current = app;
      // ... build the scene
    };
    init();

    return () => appRef.current?.destroy(true, { children: true });
  }, []);

  return <div ref={containerRef} />;
}
```

### 2D UI overlay on a 3D scene (corrected)

The source skill's overlay example manually called
`pixiApp.renderer.render(stage)` inside a `requestAnimationFrame` loop *while
the PixiJS Application ticker was also running*. That double-renders the 2D
layer. Use one of these instead:

**Option A — let each engine own its loop (recommended):**

```javascript
import * as THREE from 'three';
import { Application, Text } from 'pixi.js';

const threeRenderer = new THREE.WebGLRenderer({ canvas: threeCanvas, alpha: true });
const pixiApp = new Application();
await pixiApp.init({ width: innerWidth, height: innerHeight, backgroundAlpha: 0 });
pixiApp.canvas.style.position = 'absolute';
pixiApp.canvas.style.pointerEvents = 'none';   // click-through to the 3D canvas
document.body.appendChild(pixiApp.canvas);

const score = new Text({ text: 'Score: 0', style: { fontSize: 24, fill: 'white' } });
pixiApp.stage.addChild(score);

// PixiJS renders itself via its ticker. Only drive Three.js yourself.
function animate() {
  requestAnimationFrame(animate);
  threeRenderer.render(scene, camera);
}
animate();
```

**Option B — one loop, PixiJS ticker stopped:** call `pixiApp.ticker.stop()`
and then render both layers inside your own `requestAnimationFrame`. Use this
only when you need a single clock for frame-locked 3D + 2D.

---

## Mode 2: React Three Fiber (declarative 3D in React)

A React renderer for Three.js: build 3D scenes with JSX components that map to
Three.js objects, with full access to hooks, state, and the React ecosystem.

**Where it lives:** `modes/react-three-fiber/` — `references/api_reference.md`,
`scripts/component_generator.py`, `scripts/scene_setup.py`, and a Vite starter
in `assets/starter_r3f/`.

### Canvas and declarative objects

```jsx
import { Canvas } from '@react-three/fiber'

function App() {
  return (
    <Canvas camera={{ position: [0, 0, 5], fov: 75 }} dpr={[1, 2]} shadows>
      <ambientLight intensity={0.5} />
      <mesh position={[0, 0, 0]} rotation={[0, Math.PI / 4, 0]}>
        <boxGeometry args={[1, 1, 1]} />
        <meshStandardMaterial color="hotpink" />
      </mesh>
    </Canvas>
  )
}
```

Prop mapping: `position`/`rotation`/`scale` → the matching `.set(x,y,z)`,
`args` → constructor arguments, `attach` → parent property. Shorthand:
`position-x={1}` sets a single axis.

### Core hooks

- **`useFrame((state, delta) => {})`** — runs every frame. **Never call
  `setState` inside it** — mutate refs instead; `setState` re-renders React
  every frame.
- **`useThree(selector)`** — scene state (`camera`, `scene`, `gl`, `size`,
  `viewport`, `clock`, `pointer`, `invalidate`). Use a selector
  (`useThree(s => s.size)`) to subscribe narrowly — the whole state object
  re-renders on any change. Must be used inside a `<Canvas>` child.
- **`useLoader(Loader, url, extension?)`** — asset loading with caching and
  Suspense integration; `useLoader.preload` warms the cache.

### Loading models

```jsx
import { Suspense } from 'react'
import { useLoader } from '@react-three/fiber'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader'
import { DRACOLoader } from 'three/examples/jsm/loaders/DRACOLoader'

function Model({ url }) {
  const gltf = useLoader(GLTFLoader, url, (loader) => {
    const draco = new DRACOLoader()
    draco.setDecoderPath('/draco/')
    loader.setDRACOLoader(draco)
  })
  return <primitive object={gltf.scene} scale={0.5} />
}

// Always wrap async assets in Suspense
<Canvas>
  <Suspense fallback={<LoadingPlaceholder />}>
    <Model url="/model.glb" />
  </Suspense>
</Canvas>
```

Drei's `useGLTF` is the convenience wrapper: `const { scene, materials, nodes }
= useGLTF('/model.glb')` plus `useGLTF.preload`.

### Drei helpers

`OrbitControls` (camera control) · `Environment` (HDRI lighting) ·
`ContactShadows` · `Text` / `Text3D` · `Center` / `Bounds` (auto-fit) · `Html`
(DOM overlay anchored in 3D) · `ScrollControls` + `Scroll` + `useScroll`
(scroll-driven scenes) · `Detailed` (LOD) · `AdaptiveDpr` /
`PerformanceMonitor` (adaptive performance).

### Instancing (many identical objects)

```jsx
function Particles({ count = 10000 }) {
  const meshRef = useRef()
  const dummy = useMemo(() => new THREE.Object3D(), [])

  useEffect(() => {
    for (let i = 0; i < count; i++) {
      dummy.position.set(Math.random() * 10 - 5, Math.random() * 10 - 5, Math.random() * 10 - 5)
      dummy.updateMatrix()
      meshRef.current.setMatrixAt(i, dummy.matrix)
    }
    meshRef.current.instanceMatrix.needsUpdate = true
  }, [count])

  return (
    <instancedMesh ref={meshRef} args={[null, null, count]}>
      <sphereGeometry args={[0.1, 8, 8]} />
      <meshBasicMaterial color="white" />
    </instancedMesh>
  )
}
```

### Performance and pitfalls

- **On-demand rendering:** `<Canvas frameloop="demand">` renders only on
  invalidation — ideal for configurators and mostly-static scenes.
- **Frustum culling** is automatic; set `frustumCulled={false}` only for
  always-visible objects.
- ❌ Creating objects in render (`new THREE.Vector3` as a prop) → use arrays or
  `useMemo`.
- ❌ Conditional mounting of heavy scenes → toggle `visible` instead, so
  components stay mounted.
- ❌ `useThree()` outside `<Canvas>` → crashes; hooks belong in Canvas children.
- ✅ R3F disposes objects it created declaratively; manually dispose objects you
  create imperatively in a `useEffect` cleanup.
- Compose scenes into small components (`Lights`, `Model`, `Ground`, `Effects`),
  always `Suspense` heavy assets, and use selective `useThree` subscriptions to
  avoid re-render storms.

`scripts/component_generator.py` scaffolds component boilerplate
(`--type model --name Scene --props "modelPath,scale" --typescript`);
`scripts/scene_setup.py` initializes common scene patterns.

---

## Mode 3: PlayCanvas (editor-first 3D games)

A WebGL/WebGPU game engine with an entity-component architecture, a visual
editor, and physics via Ammo.js. Best for games and performance-critical 3D
where an editor-first workflow helps.

**Where it lives:** `modes/playcanvas/` — `references/api_reference.md`,
`references/editor_workflow.md`, `references/optimization_guide.md`,
`scripts/project_generator.py`, `scripts/component_builder.py`, and an engine
starter in `assets/starter_playcanvas/`.

### Application

```javascript
import * as pc from 'playcanvas';

const canvas = document.createElement('canvas');
document.body.appendChild(canvas);

const app = new pc.Application(canvas, {
  keyboard: new pc.Keyboard(window),
  mouse: new pc.Mouse(canvas),
  touch: new pc.TouchDevice(canvas),
  gamepads: new pc.GamePads()
});

app.setCanvasFillMode(pc.FILLMODE_FILL_WINDOW);
app.setCanvasResolution(pc.RESOLUTION_AUTO);
window.addEventListener('resize', () => app.resizeCanvas());

// ... build entities ...

app.start();   // Critical — nothing renders until the app starts
```

### Entity-component system

```javascript
const entity = new pc.Entity('myEntity');
app.root.addChild(entity);

entity.addComponent('model', { type: 'box', castShadows: true });
entity.addComponent('camera', { fov: 45, projection: pc.PROJECTION_PERSPECTIVE });
entity.addComponent('light', { type: pc.LIGHTTYPE_DIRECTIONAL, castShadows: true });

entity.setPosition(0, 1, 0);
entity.setEulerAngles(0, 45, 0);
entity.setLocalScale(2, 2, 2);
```

Components: `model` (box/sphere/cylinder/cone/capsule/plane/asset), `camera`,
`light` (directional/point/spot), `rigidbody` + `collision` (physics),
`animation`, `script`.

### Update loop

```javascript
app.on('update', (dt) => { entity.rotate(0, 10 * dt, 0); });
app.on('prerender', () => {});
app.on('postrender', () => {});
```

### Scripts (reusable behaviour, editor-exposed attributes)

```javascript
const RotateScript = pc.createScript('rotate');

RotateScript.attributes.add('speed', { type: 'number', default: 10, title: 'Rotation Speed' });
RotateScript.attributes.add('axis', { type: 'vec3', default: [0, 1, 0] });

RotateScript.prototype.initialize = function () { /* once, after resources load */ };
RotateScript.prototype.update = function (dt) {
  this.entity.rotate(
    this.axis.x * this.speed * dt,
    this.axis.y * this.speed * dt,
    this.axis.z * this.speed * dt
  );
};
RotateScript.prototype.swap = function (old) { /* hot reload */ };
RotateScript.prototype.destroy = function () { /* cleanup */ };

// Attach
entity.addComponent('script');
entity.script.create('rotate', { attributes: { speed: 20 } });
```

### Physics (Ammo.js)

Physics components require Ammo.js to be loaded *before* the components are
created. The engine ships a physics-enabled build; if you load Ammo separately,
assign it to `window.Ammo` first:

```javascript
// Prefer the engine's own physics build. Fallback for engine-only setups:
const script = document.createElement('script');
script.src = 'https://cdn.jsdelivr.net/npm/ammojs@0.0.10/ammo.js';
document.body.appendChild(script);

script.onload = () => Ammo().then((AmmoLib) => {
  window.Ammo = AmmoLib;
  // Now rigidbody/collision components can be created
  app.start();
});
```

```javascript
cube.addComponent('rigidbody', { type: pc.BODYTYPE_DYNAMIC, mass: 1, restitution: 0.5 });
cube.addComponent('collision', { type: 'box', halfExtents: new pc.Vec3(0.5, 0.5, 0.5) });
cube.rigidbody.applyForce(10, 0, 0);
```

Raycast picking: `camera.screenToWorld(x, y, nearClip)` and `(x, y, farClip)`
give a segment; `app.systems.rigidbody.raycastFirst(from, to)` returns the hit.

### Loading assets

```javascript
const asset = new pc.Asset('model', 'container', { url: '/models/character.glb' });
app.assets.add(asset);
asset.ready((a) => app.root.addChild(a.resource.instantiateRenderEntity()));
asset.on('error', (err) => console.error('Load failed:', err));
app.assets.load(asset);
// Cleanup when done: app.assets.remove(asset); asset.unload();
```

### Animation and tweens

```javascript
entity.addComponent('animation', { assets: [asset], loop: true });
entity.animation.play('Walk', 0.2);   // 0.2s blend
entity.animation.play('Run', 0.5);

entity.tween(entity.getLocalPosition()).to({ x: 5, y: 2, z: 0 }, 2.0, pc.SineInOut).start();
app.tween(material.emissive).to(new pc.Color(1, 0, 0), 1.0, pc.SineInOut).yoyo(true).loop(true).start();
```

### Performance

- **Object pooling** — reuse entities (`entity.enabled = false`) instead of
  create/destroy
- **LOD** — switch `model.asset` by camera distance, or disable distant entities
- **Batching** — `entity.model.batchGroupId = 1; app.batcher.generate([...])`
  for static meshes
- **Texture compression** — `PIXELFORMAT_DXT5` and mipmaps for GPU-compressed
  textures

### Pitfalls

- Forgetting `app.start()` — the scene is built but nothing renders.
- Destroying entities during the `update` iteration — collect them and destroy
  in `postUpdate`.
- Confusing local and world transforms on parented entities (`setPosition` is
  world, `setLocalPosition` is local).
- Fixed-size canvas without a resize handler — use `FILLMODE_FILL_WINDOW` +
  `RESOLUTION_AUTO` and listen for `resize`.

### Editor export

Exported Editor projects load a `config.json` and a scene hierarchy:

```javascript
fetch('/config.json').then(r => r.json()).then(config => {
  app.scenes.loadSceneHierarchy(config.scene_url, (err, parent) => {
    if (err) { console.error('Scene load failed:', err); return; }
    app.start();
    const player = app.root.findByName('Player');
    player.script.myScript.doSomething();
  });
});
```

`references/editor_workflow.md` covers Editor-vs-engine-only trade-offs,
project structure, and the asset pipeline.

---

## Shared Patterns Across Engines

These appear in all three modes with engine-specific implementations — kept
deliberately, because they are the same technique adapted to three runtimes:

| Technique | PixiJS | PlayCanvas | R3F |
|-----------|--------|------------|-----|
| Many objects | `ParticleContainer` + `Particle` | `instancedMesh` equivalent via batching | `<instancedMesh>` |
| Object pooling | `SpritePool` (visiblity toggle) | `EntityPool` (`enabled = false`) | `visible` prop toggle |
| Per-frame updates | `app.ticker.add` | `app.on('update')` | `useFrame` |
| Asset loading | `await Assets.load` | `Asset` + `ready`/`load` | `useLoader` / `useGLTF` |
| Culling | `cullable = true` | frustum culling | `frustumCulled` |
| Memory cleanup | `destroy({ children, texture })` | `asset.unload()` | R3F auto-disposes declarative objects |

---

## Conflict Resolutions

1. **PixiJS double-render in the 2D-on-3D overlay pattern.** The source skill
   created a PixiJS `Application` (which auto-renders through its ticker) and
   *also* called `pixiApp.renderer.render(pixiApp.stage)` inside a
   `requestAnimationFrame` loop. **Resolution (high confidence on the
   diagnosis, medium on the fix):** an `Application` that has started its ticker
   renders every frame on its own, so the manual call double-renders the 2D
   layer. The merged skill presents two correct options — let each engine own
   its loop (recommended), or stop the PixiJS ticker and drive both layers from
   one `requestAnimationFrame`. The original example is not reproduced.
2. **PixiJS `Sprite.from` shown as both "quick creation" and an anti-pattern.**
   The skill showed `Sprite.from('image.png')` as a convenience *and* warned it
   "may load asynchronously." **Resolution (high confidence):** both are
   conditionally true — `Sprite.from` is correct when the texture is already
   loaded/cached, unsafe otherwise. The decision rule is now stated: await
   `Assets.load` first unless the texture is known-resolved.
3. **`dynamicProperties` misuse.** The pitfall "changing `scale` when
   `dynamicProperties.scale = false` has no effect" was listed as a pitfall
   without the underlying rule. **Resolution (high confidence):** the rule is
   now stated in the ParticleContainer section — a property set to `false` is
   baked into the buffer; declare `true` only for properties updated every
   frame, and call `container.update()` for a one-off change to a static
   property.
4. **PlayCanvas physics loading.** The source loaded Ammo.js from a third-party
   CDN with a pinned version. **Resolution (medium confidence):** kept as a
   fallback for engine-only setups but the engine's own physics-enabled build
   is stated as preferred, and the load-order constraint (Ammo must resolve
   before physics components are created) is made explicit, since that is the
   actual failure mode the pitfall described.
5. **R3F dangling references.** The source listed `references/hooks_guide.md`
   and `references/drei_helpers.md`, which do not exist. **Resolution (high
   confidence):** those references are removed; the existing
   `references/api_reference.md` is the reference for both core and Drei APIs.
   The `assets/component_showcase/` and `assets/examples/` directories
   referenced by a sibling design skill were likewise absent and are not
   referenced.
6. **Engine-choice framing.** PixiJS's own "don't use for 3D (use
   Three.js/R3F)" and PlayCanvas's "alternative to Three.js" are superficially
   in tension. **Resolution (high confidence):** not a conflict — they address
   different situations. The decision matrix resolves it: R3F (Three.js) for
   React-integrated declarative 3D; PlayCanvas for editor-first games and ECS;
   PixiJS never for 3D.

---

## Confidence & Unverified Claims

**High confidence.** The API shapes in all three modes reflect the engines'
current major-version conventions (PixiJS v8 async `app.init()` with
chainable `Graphics` methods; R3F's `useFrame`/`useThree`/`useLoader` and
JSX-to-Three.js prop mapping; PlayCanvas's ECS, `pc.createScript`, and
`app.scenes.loadSceneHierarchy`). The pitfalls are real failure modes for these
APIs. The starter templates and scripts were copied from the source skills and
are internally consistent.

**Medium confidence.**

- **The PixiJS double-render diagnosis** is well-founded (an `Application` with
  its ticker running renders on its own), but the *recommended fix* reflects
  PixiJS v8 semantics as documented in the source skill's own API reference
  rather than a version verified against the current release. If you target a
  specific PixiJS minor version, confirm ticker auto-render behaviour for that
  build.
- **PlayCanvas Ammo.js loading** — the engine's bundled physics is the
  preferred path; the CDN fallback is retained from the source but the pinned
  package/version was not verified against the current engine release.
- **R3F ecosystem specifics** (exact Drei component names/props, `framer-motion-3d`
  integration) move quickly — verify against current Drei and R3F docs before
  relying on a specific prop.
- **`PIXELFORMAT_DXT5`** availability depends on the target device's GPU and
  browser; DXT is a desktop-Windows texture format — WebGPU/other platforms
  need different compressed formats.

**Low confidence / unverifiable — treat as marketing claims, not specs.**

- **"Render 100,000+ sprites at 60 FPS"** and **"ParticleContainer is 10x
  faster"**: these are vendor-style claims carried from the source skill. Real
  throughput depends entirely on hardware, texture size, blend mode, and how
  many properties are dynamic. Benchmark on your target devices; do not
  promise these numbers.
- **Engine "lightweight"/"fast" comparisons** are directional, not measured
  here.
