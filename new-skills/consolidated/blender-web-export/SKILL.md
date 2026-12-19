---
name: blender-web-export
description: Export Blender models and animations to web-optimized glTF/GLB. Use when exporting Blender scenes for Three.js, Babylon.js, or react-three-fiber; writing bpy/Python automation for batch glTF export; compressing 3D assets with Draco; decimating or generating LODs; baking textures for the web; fixing glTF export problems (missing textures, broken animations, materials that look wrong, 20MB files); or building a repeatable asset pipeline from .blend files to a served viewer.
version: 2.0.0
source_members:
  - blender-web-pipeline
domain: engineering
feeds_into:
  - threejs-webgl
  - react-three-fiber
  - babylonjs-engine  # webgl-3d-engine
  - playcanvas-engine
bundled_assets:
  - scripts/batch_export.py
  - scripts/optimize_model.py
  - scripts/generate_lods.py
  - scripts/bake_textures.py
  - references/gltf_export_guide.md
  - references/bpy_api_reference.md
  - references/optimization_strategies.md
blender_version_note: Snippets target Blender 3.x-4.x with the built-in glTF 2.0 exporter. See "Confidence & unverified claims".
---

# Blender → Web Export Pipeline

## When to use

- 3D content is authored in Blender and must reach a browser via Three.js, Babylon.js, React Three Fiber, or PlayCanvas.
- You need to automate export: batch-converting a folder of `.blend` files, generating LODs, decimating, downscaling textures — headless, in CI.
- An exported asset is broken or bloated: missing textures, animations that don't play, materials that look different from the viewport, or multi-megabyte GLBs.
- You are establishing a repeatable pipeline (checklist + scripts + verification) rather than one-off manual exports.

**When NOT to use:** the model is already glTF/GLB and only needs rendering (go straight to the engine skill); you need photoreal offline rendering rather than real-time (stay in Cycles/EEVEE); the asset is 2D or vector.

## Modes / frameworks

**Mode 1 — Manual export (one-off).** File → Export → glTF 2.0 (.glb) with the settings below. Use for a single asset or while iterating on look.

**Mode 2 — Headless single-file script.** `blender --background model.blend --python script.py`. Use for CI and for any transformation you want repeatable (decimation, texture downscale, LODs).

**Mode 3 — Batch directory processing.** `scripts/batch_export.py` walks a directory of `.blend` files and emits one GLB each, with Draco on. Use when a whole asset library must be converted.

**Mode 4 — Optimization pass.** `scripts/optimize_model.py` (decimate), `scripts/generate_lods.py` (LOD chain at 0.75/0.5/0.25), `scripts/bake_textures.py` (material → texture). Use when assets exceed the target budget below.

The modes compose: a production pipeline is Mode 3 for conversion plus Mode 4 passes plus a verification step (open the GLB in a viewer before shipping).

## Conflict resolutions (decision rules)

**Rule 1 — Draco level is 0-10; 8 is not the maximum.**
The source skill's "export with texture compression" snippet sets `export_draco_mesh_compression_level=8` with the comment "Max compression", while its own export guide documents the range as 0-10 and its "smallest file" preset uses 10. Resolution: **6 is the balanced default** (good ratio, fast decode), **10 is maximum** (smallest file, slowest encode/decode). Never write "8 = max".

**Rule 2 — Bake into the existing material, not a fresh blank one.**
The source skill's texture-baking snippet creates a *new* material, assigns it to the object, adds an image node, then bakes — which produces an empty/black image, because Blender bakes the object's *currently assigned* material and the freshly assigned one has no incoming light contributions to capture. Correct order: create the image → add an `Image Texture` node to the **existing** material and make it the active node → bake → save → *then* optionally rewire it into a Principled BSDF. `scripts/bake_textures.py` implements this correctly and is the version to use.

**Rule 3 — `smart_project(angle_limit=...)` takes radians, not degrees.**
The API parameter is a float in radians; the well-known default is 1.15192 (= 66°). Passing `angle_limit=66` means 66 radians, which clamps to "no angle limit" and silently changes the unwrap. Pass `1.15192`, or `from math import radians; radians(66)`.

**Rule 4 — Decimate `ratio` is the fraction *kept*, not removed.**
`ratio = 0.3` keeps 30% of polygons (a 70% reduction). Inverting it is the easiest way to ship a model 3× heavier than intended.

**Rule 5 — GLB is the web default; the other two formats have specific niches.**
`GLB` (single binary) for shipping. `GLTF_SEPARATE` (JSON + .bin + textures) when you need to post-process individual textures or stream them separately. `GLTF_EMBEDDED` (base64 in JSON) is almost never right — it is larger and defeats caching; use it only for self-contained test payloads.

**Rule 6 — Engine-side Draco setup differs: Three.js needs a decoder, Babylon.js does not.**
Three.js requires `DRACOLoader` with `setDecoderPath('/draco/')` wired into `GLTFLoader`, or Draco-compressed files fail to load. Babylon.js's glTF loader handles KHR_draco_mesh_compression internally, so no extra decoder wiring appears in its snippet. If a Three.js export loads in Babylon but not Three, the missing decoder is the first suspect.

**Rule 7 — Rebuild complex materials as Principled BSDF, or they will not export.**
glTF maps to PBR. Custom shader node trees, procedural textures, and most Blender-specific closures do not survive export. Either convert to Principled BSDF (Base Color, Metallic, Roughness, Normal, Emission, Alpha) or bake the result to textures (Mode 4 / `bake_textures.py`). "It looked right in Blender" is not evidence it exported — always verify in a viewer.

## Step-by-step procedure

1. **Measure the budget first.** Rules of thumb for real-time web assets: <50k triangles per model, textures ≤2048px (1024 preferred), final GLB <5 MB (ideal <1 MB), load <2 s on an average connection. These are heuristics, not hard limits — confirm against your actual frame budget in the engine.
2. **Run the pre-export checklist** (below) in Blender.
3. **Choose the mode** (1-4). For anything shipped, prefer scripted (2/3) so the output is reproducible.
4. **Export with the recommended settings** (below) — GLB, modifiers applied, Draco level 6, JPEG at quality 85 unless you need alpha/normal losslessness.
5. **Verify in a viewer before deploying** — drag the GLB into a glTF viewer (or the target engine) and check textures, normals, and animations. This is the only reliable test; Blender's viewport is not one.
6. **If over budget**, apply the optimization ladder below in order, re-measuring each time.
7. **Wire the loader correctly in the engine** (Rule 6), including the Draco decoder for Three.js.

### Pre-export checklist

Apply all modifiers · merge vertices by distance · triangulate if the engine needs it · polygon count within budget · UVs unwrapped · complex materials baked · textures ≤2048px · Principled BSDF materials · orphan data purged · objects descriptively named · origins set · transforms applied (Ctrl+A) · animations on the timeline or as actions assigned to objects.

### Recommended export settings

```python
bpy.ops.export_scene.gltf(
    filepath='/output.glb',
    export_format='GLB',                 # Rule 5
    export_apply=True,                   # apply modifiers
    export_image_format='JPEG',          # smaller; PNG when alpha/normal precision matters
    export_jpeg_quality=85,
    export_draco_mesh_compression_enable=True,
    export_draco_mesh_compression_level=6,    # Rule 1: 0-10, 6 balanced, 10 max
    export_draco_position_quantization=14,    # 8-14 bits
    export_draco_normal_quantization=10,      # 8-10 bits
    export_draco_texcoord_quantization=12,    # 8-12 bits
    export_animations=True,
    export_skins=True,
    export_morph=True,
    export_lights=False,                 # recreate lighting in code
    export_cameras=False,
)
```
Presets: **minimal file** (level 10, animations off, JPEG q75) · **balanced** (level 6, animations on — the default above) · **maximum quality** (no Draco, PNG, morph on). Full parameter reference in `references/gltf_export_guide.md`.

### Optimization ladder (in order of payoff)

1. **Draco compression** — typically the single biggest win (roughly 60-90% geometry reduction; see confidence note).
2. **Texture resolution** — 2048→1024 or 512 is quadratic memory savings; the perception loss is usually nil at web viewing distance.
3. **JPEG instead of PNG** for diffuse/emissive; keep PNG only for alpha and normals.
4. **Decimate** to the budget (`scripts/optimize_model.py`), guided by silhouette — organic shapes tolerate aggressive decimation better than hard-surface ones.
5. **LODs** (`scripts/generate_lods.py`) when the asset is viewed at varying distance; let the engine swap by distance.
6. **Draw-call reduction** — texture atlases (`smart_project`, Rule 3 for the angle) and merging static meshes; instancing for repeats.
7. **Purge orphans** and remove unused materials/images — dead data still inflates the file.

### Engine-side loading

```javascript
// Three.js -- Rule 6: decoder is mandatory for Draco
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
const draco = new DRACOLoader(); draco.setDecoderPath('/draco/');
const loader = new GLTFLoader(); loader.setDRACOLoader(draco);
loader.load('/models/exported.glb', (gltf) => {
  scene.add(gltf.scene);
  if (gltf.animations.length) {
    const mixer = new THREE.AnimationMixer(gltf.scene);
    mixer.clipAction(gltf.animations[0]).play();
  }
});

// Babylon.js -- Draco handled internally by the glTF loader
import { SceneLoader } from '@babylonjs/core/Loading/sceneLoader.js';
import '@babylonjs/loaders/glTF';
const result = await SceneLoader.ImportMeshAsync(null, '/models/', 'exported.glb', scene);
result.animationGroups[0]?.play();
```

## Output format

Deliver: the exported `.glb`, the exact `bpy`/CLI invocation that produced it (so the result is reproducible), and a verification note stating which viewer confirmed textures/normals/animations. When diagnosing a broken export, name the specific failing artifact (missing texture, silent animation, wrong material) and the rule that addresses it rather than re-listing the whole checklist.

## Pitfalls (mapped to rules)

| Symptom | Fix |
|---|---|
| GLB is 20+ MB | optimization ladder in order; Draco first (Rule 1 levels) |
| Textures missing in browser | images saved (not packed) and exported; check format compatibility |
| Animations absent or wrong | actions assigned to objects, not just on the timeline; "Bake Actions" for complex rigs |
| Materials differ from Blender | Rule 7 — Principled BSDF or bake |
| Bakes come out black | Rule 2 — bake into the existing material's active image node |
| Export is slow | apply modifiers, reduce geometry, purge orphans, run headless (Mode 2) |
| Model lags in browser | LODs, instancing, atlases, lower poly budget |

## Bundled files

- `scripts/batch_export.py` — Mode 3: every `.blend` in a directory → one Draco GLB each. `blender --background --python batch_export.py -- /input /output`.
- `scripts/optimize_model.py` — Mode 4: decimate all meshes (default keeps 30%, per Rule 4).
- `scripts/generate_lods.py` — Mode 4: LOD0/1/2 at 0.75/0.5/0.25 ratio per mesh, decimate applied.
- `scripts/bake_textures.py` — Mode 4: correct-order baker (Rule 2) with `--type`, `--resolution`, `--object`, and `--wire-into-principled`.
- `references/gltf_export_guide.md` — every `export_scene.gltf` parameter with ranges, plus minimal/balanced/quality presets.
- `references/bpy_api_reference.md` — data access, selection, transforms, modifiers, edit-mode mesh ops, file ops.
- `references/optimization_strategies.md` — polygon/texture/file-size strategies and per-asset-class size targets.

Note on the source skill's asset list: it advertised `assets/export_template.blend` and `assets/shader_library/` that did not exist on disk. This skill ships no phantom files; the equivalent of a "template" is the recommended-settings block above plus the four scripts.

## Confidence & unverified claims

- **High** — the `export_scene.gltf` parameter names, value ranges (Draco 0-10; quantization 8-14/8-10/8-12 bits), GLB/GLTF_SEPARATE/GLTF_EMBEDDED semantics, and the `bpy` idioms (modifiers, decimate, `Image.scale`, `wm.open_mainfile`) are stable across Blender 3.x-4.x and are internally consistent with the bundled export guide.
- **High** — Rule 2 (bake order) and Rule 4 (decimate ratio semantics): these are direct consequences of how the Blender baker and the Decimate modifier are specified to behave. The original snippet's order provably yields a black bake.
- **Medium** — Rule 1 resolution (6 balanced, 10 max): consistent with the exporter's own documented range and presets; decode-time cost at level 10 is plausible but not measured here.
- **Medium** — Rule 3 (`smart_project` angle_limit in radians, default 1.15192 ≈ 66°): consistent with the API's float-radians typing; not verified against the Blender source in this environment.
- **Medium** — Rule 6 (Three.js needs a DRACOLoader, Babylon.js decodes internally). Three.js's requirement is certain. Babylon's built-in Draco handling is well established in its docs but was not compiled against here; if a Babylon GLB load fails with a Draco-related error, check for a `@babylonjs/loaders` version mismatch before anything else.
- **Medium (version)** — snippets target Blender 3.x-4.x. Newer Blender releases may rename or reorder glTF export parameters; re-verify against the current Blender Python API docs after upgrading.
- **Low** — all performance numbers (50k triangles, 2048px, 5 MB, 2 s, "60-90% Draco reduction") are inherited rules of thumb, not measurements of any specific asset. They are a reasonable starting budget to *measure against*, not guarantees. Always confirm final numbers on the target hardware and engine.
