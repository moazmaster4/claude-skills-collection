---
name: 3d-texturing
description: Author and export PBR textures for real-time engines and the web. Use this skill when creating PBR materials, painting textures in Adobe Substance 3D Painter, exporting texture sets for Three.js, Babylon.js, React Three Fiber, Unity, Unreal, or glTF/GLB, channel-packing occlusion/roughness/metallic maps, batch-exporting texture sets with the Substance Python API, compressing or resizing textures for web delivery, or diagnosing texture problems (washed-out albedo, inverted normals, swapped metallic/roughness channels, UV seam artifacts, oversized textures). Triggers on PBR texturing, metallic/roughness workflow, albedo, normal map, ambient occlusion, roughness, metallic, ORM packing, Substance 3D Painter, Substance Painter Python API, texture export presets, texture compression, texture LODs, UV seams, texture memory budget.
version: 2.0.0
metadata:
  merged_from:
    - substance-3d-texturing
  source_skill_count: 1
  domain: creative / 3d
  alias: substance-3d-texturing
  tool_target: "Adobe Substance 3D Painter 9.x/10.x — Python API and export-preset schema"
  bundled_assets:
    - scripts/batch_export.py          # run inside Substance: export all texture sets
    - scripts/generate_export_preset.py # emit custom preset JSON (gltf/threejs/babylonjs/orm/mobile)
    - scripts/web_optimizer.py          # post-export resize/JPEG/LOD (standalone, needs Pillow)
    - references/pbr_channel_guide.md   # per-channel specs, value ranges, validation
    - references/export_presets.md      # full preset catalog and packing strategies
    - references/python_api_reference.md # Substance Python API + export config schema
    - assets/export_templates/*.json    # ready-to-load preset JSON (5 targets)
  handoffs:
    three-js: 3d-web-development
    react-three-fiber: web-graphics-engine
    babylon-js: webgl-3d-engine
    blender-to-gltf: blender-web-export
    multi-library-3d-app: 3d-web-architecture
---

# 3D Texturing — PBR Material Authoring and Texture Export

Master PBR (physically based rendering) texture authoring and the export pipeline that turns a
painted Substance 3D Painter project into optimized textures for real-time engines and the web.

This skill owns **texture authoring and export**. It does not own scene assembly or rendering —
for those, use the handoffs above.

## When to use

- Authoring PBR materials: base color, normal, metallic, roughness, AO, height, emissive, opacity.
- Exporting texture sets from Substance 3D Painter for Three.js, Babylon.js, React Three Fiber,
  Unity (HDRP/URP), Unreal Engine, or glTF/GLB.
- Channel packing (ORM, metallicRoughness, RG normals) to cut texture count and memory.
- Automating export: batch-exporting many texture sets, per-asset resolution overrides, UDIM
  workflows, auto-export-on-save plugins.
- Optimizing textures for delivery: resolution budgets, JPEG vs PNG per channel, LOD sets.
- Diagnosing texture faults: washed-out albedo, inverted normals, swapped metallic/roughness,
  black lines at UV seams, AO not appearing in-engine, textures too large to ship.

## When NOT to use — handoffs

| Task | Use instead |
|---|---|
| Building the Three.js scene that consumes these textures | `3d-web-development` |
| Babylon.js scene/engine/PBR material deep configuration | `webgl-3d-engine` |
| Declarative 3D in React (R3F), or choosing among graphics engines | `web-graphics-engine` |
| Authoring/exporting the mesh from Blender, Draco-compressing a GLB | `blender-web-export` |
| Coordinating Three.js with GSAP/Motion/React Spring in one app | `3d-web-architecture` |
| Procedural/generative art via p5.js | `generative-art` |
| Static poster/print art objects | `visual-art-creation` |

Boundary rule: this skill produces **texture files and the export configuration that makes them**.
The moment the question becomes "how does the scene render / how do I load the model", hand off.

## Core concepts

### PBR channels (metallic/roughness workflow)

Substance 3D Painter authors in the **metallic/roughness** workflow. glTF, Three.js, and Babylon.js
all consume it directly.

| Channel | Type | Color space | Typical values |
|---|---|---|---|
| `baseColor` (albedo) | RGB | **sRGB** | dielectrics sRGB 50-240; metals use real reflectance (iron `196,198,200`, gold `255,195,86`, copper `250,155,110`, aluminum `245,246,246`, silver `252,250,245`) |
| `normal` | RGB, tangent space | **linear** | flat = `#8080FF`; never JPEG |
| `metallic` | grayscale | **linear** | binary: `0` dielectric, `255` metal |
| `roughness` | grayscale | **linear** | chrome 0-20, polished metal 20-50, glossy plastic 30-70, painted 50-100, raw wood 150-200, concrete/fabric 200-255 |
| `ambientOcclusion` | grayscale | **linear** | bake from high-poly; keep subtle |
| `height` | grayscale | **linear** | usually converted to normal before export |
| `emissive` | RGB | sRGB (LDR) / linear (HDR) | boost with `emissiveIntensity` in-engine |
| `opacity` | grayscale | **linear** | binary cutout (`alphaTest`) or blended |

Full per-channel specs, authoring guidelines, and validation histograms:
`references/pbr_channel_guide.md`.

**The two rules that cause most visual bugs:**
1. **Color space**: only `baseColor` and 8-bit `emissive` are sRGB. Every data map (normal,
   metallic, roughness, AO, height, opacity) is linear. Set the sRGB flag on the color map in the
   engine; leave data maps linear.
2. **Metallic is binary**: values should cluster at 0 and 255. Painted metal = metallic 0 (paint is
   a dielectric); rust = metallic 0; only exposed metal = 255.

### Resolution and sizeLog2

| sizeLog2 | Resolution | Use |
|---|---|---|
| 9 | 512×512 | background props, mobile |
| 10 | 1024×1024 | **default for web** |
| 11 | 2048×2048 | hero assets, close-ups |
| 12 | 4096×4096 | showcase only — do not ship to web by default |

Web rule: **start at 1024, scale up only when the extra detail is actually visible** at the
distance the asset will be viewed.

### Built-in vs custom presets

Built-in presets (referenced by `ResourceID(context="starter_assets", name=...)`):
`PBR Metallic Roughness` (the universal web/glTF default), `Unity HDRP (Lit)`, `Unity URP (Lit)`,
`Unreal Engine 4/5 (Packed)`, `Arnold (AiStandard)`, `V-Ray`.

Custom presets are JSON you pass via `exportPresets` — needed for channel packing, JPEG color,
per-map resolution, and engine-specific naming. Five ready-to-load templates live in
`assets/export_templates/`, and `scripts/generate_export_preset.py` emits the same five.

## Modes / frameworks

Five distinct, validated ways to do the job. Pick one per task.

### Mode A — Manual export (one-off)

Use while iterating on look, or for a single asset.

1. **File → Export Textures**
2. Preset: **PBR Metallic Roughness**
3. Output dir; format **PNG (8 bits/channel)**; padding **Infinite**; resolution 1024.
4. Export.

Output: `Asset_baseColor.png`, `Asset_normal.png`, `Asset_metallicRoughness.png`
(G = roughness, B = metallic), optional `Asset_emissive.png`.

### Mode B — Python batch export (reproducible, CI-friendly)

Run inside Substance (File → Python → Execute Script) or as a plugin. Exports every texture set.

```python
import substance_painter.export, substance_painter.resource, substance_painter.textureset, substance_painter.project

if not substance_painter.project.is_open():
    raise SystemExit("No project is open")

preset = substance_painter.resource.ResourceID(
    context="starter_assets", name="PBR Metallic Roughness")

size_log2 = {512: 9, 1024: 10, 2048: 11, 4096: 12}  # pick one

config = {
    "exportShaderParams": False,
    "exportPath": "C:/export/web_textures",   # absolute path
    "defaultExportPreset": preset.url(),
    "exportList": [{"rootPath": ts.name()}
                   for ts in substance_painter.textureset.all_texture_sets()],
    "exportParameters": [{
        "parameters": {
            "fileFormat": "png",
            "bitDepth": "8",
            "dithering": True,
            "paddingAlgorithm": "infinite",
            "sizeLog2": size_log2[1024],      # 1024×1024
        }
    }],
}

result = substance_painter.export.export_project_textures(config)
if result.status != substance_painter.export.ExportStatus.Success:
    raise SystemExit(f"Export failed: {result.message}")
print(f"Exported {sum(len(f) for f in result.textures.values())} files")
```

Use `substance_painter.export.list_project_textures(config)` to **preview** the file list without
writing anything — do this first when the config is new or untested.

Bundled: `scripts/batch_export.py` (adds `export_all_web()`, `export_mobile_optimized()`,
`print_texture_sets()`). Schema reference: `references/python_api_reference.md`.

### Mode C — Custom channel-packed preset

Use when texture count, file size, or engine-specific naming matters. Two packing families:

**glTF / Khronos standard** (`assets/export_templates/gltf_standard.json`) — maximum compatibility,
4 maps: baseColor, normal, metallicRoughness (G = roughness, B = metallic), emissive.

**Web ORM** (`assets/export_templates/web_orm_packed.json`) — 3 maps instead of 6:
`baseColor`, `normal`, `ORM` (R = AO, G = roughness, B = metallic). Best production web format.

Engine-specific templates: `threejs_optimized.json` (JPEG color + separate channels),
`babylonjs_pbr.json` (albedo naming + packed metallicRoughness),
`mobile_webgl.json` (512, JPEG color, packed data).

Load a template rather than hand-writing:

```python
import json, substance_painter.export

with open("assets/export_templates/web_orm_packed.json") as f:
    preset = json.load(f)

config = {
    "exportPath": "C:/export",
    "exportPresets": preset["exportPresets"],
    "exportList": [{"rootPath": "MyAsset", "exportPreset": "Web_ORM"}],
    "exportParameters": [{"parameters": {"paddingAlgorithm": "infinite"}}],
}
result = substance_painter.export.export_project_textures(config)
```

Or generate one: `python scripts/generate_export_preset.py --preset orm -o my_preset.json`
(presets: `gltf`, `threejs`, `babylonjs`, `orm`, `mobile`).

**Per-asset resolution override** — hero at 2K, background at 512, one export call:

```python
"exportList": [{"rootPath": "HeroCharacter"}, {"rootPath": "BackgroundProp"}],
"exportParameters": [
    {"filter": {"dataPaths": ["HeroCharacter"]},     "parameters": {"sizeLog2": 11}},
    {"filter": {"dataPaths": ["BackgroundProp"]},    "parameters": {"sizeLog2": 9}},
],
```

Filters can also key on `"outputMaps"` (e.g. `["$textureSet_baseColor"]`) and `"uvTiles"`
(e.g. `[[0,0],[1,0]]`) for UDIM workflows.

### Mode D — Post-export optimization

Run **outside** Substance, on the exported directory. Use when the source of truth is Substance but
the target is a size budget, or when you need LOD sets.

```bash
python scripts/web_optimizer.py C:/exports/MyAsset --resolution 1024 --jpeg-quality 80
python scripts/web_optimizer.py C:/exports/MyAsset --lod 3   # LOD0 2048 / LOD1 1024 / LOD2 512
```

Behaviour: baseColor-like files (`_baseColor`, `_color`, `_diffuse`) become JPEG; normal,
metallic/roughness, emissive, and everything else stay PNG (lossless). Needs Pillow
(`pip install Pillow`); without it the script prints manual ImageMagick/pngquant/cwebp commands.

External compression, in order of preference for web: **KTX2 + Basis Universal** (GPU-compressed,
needs `KTX2Loader` in Three.js / KTX2 support in Babylon), then **WebP** for color maps, then
`pngquant` for PNG data maps. `gltf-pipeline -i model.gltf -o model.glb -d` for Draco mesh
compression (that step belongs to `blender-web-export`).

### Mode E — Event-driven auto-export plugin

Use when textures must always be in sync with the `.spp` file — e.g. a live web pipeline where the
export directory is served directly.

```python
import substance_painter.event, substance_painter.export, substance_painter.project, substance_painter.resource, substance_painter.textureset

def auto_export(e):
    if not substance_painter.project.is_open():
        return
    preset = substance_painter.resource.ResourceID(context="starter_assets",
                                                   name="PBR Metallic Roughness")
    config = {
        "exportPath": substance_painter.project.file_path().replace(".spp", "_textures"),
        "defaultExportPreset": preset.url(),
        "exportList": [{"rootPath": ts.name()}
                       for ts in substance_painter.textureset.all_texture_sets()],
        "exportParameters": [{"parameters": {"fileFormat": "png", "bitDepth": "8",
                                             "sizeLog2": 10, "paddingAlgorithm": "infinite"}}],
    }
    substance_painter.export.export_project_textures(config)

substance_painter.event.DISPATCHER.connect(substance_painter.event.ProjectSaved, auto_export)
```

Plugin hygiene: keep every Qt widget/action in a module-level list and unregister them in
`close_plugin()` via `substance_painter.ui.delete_ui_element()`. The `substance_painter` module
exists **only** inside a running Substance 3D Painter — running these scripts from a normal shell
fails with `No module named 'substance_painter'`.

## Conflict resolutions — explicit decision rules

The source material contained several internal tensions. Each is resolved below; follow the rule.

**R1 — "PNG-8" means 8 bits *per channel*, never palette PNG.**
`references/pbr_channel_guide.md` lists data-map formats as "PNG-8". Taken literally, palette PNG-8
(256 colors) destroys normal maps with visible banding. **Rule:** data maps are PNG at 8 bits/channel
(24-bit RGB). Only true grayscale+alpha single-channel exports may be 8-bit total. When a tool offers
"PNG-8" as a palette mode, do not use it for normal/metallic/roughness/AO.

**R2 — RG (two-channel) normal maps need a custom shader.**
The mobile preset exports only R and G for normals with the note "reconstruct Z in shader." That
reconstruction is real but **not** built into Three.js `MeshStandardMaterial` or Babylon
`PBRMaterial` — assigning an RG texture as `normalMap` produces broken lighting.
**Rule:** use `mobile_webgl.json` only when you control the shader (custom GLSL, or
`onBeforeCompile` reconstructing `z = sqrt(1 - x² - y²)`). Otherwise use `threejs_optimized.json` or
`gltf_standard.json` with full RGB normals at reduced resolution.

**R3 — Mobile naming differs between the two mobile paths; never mix them.**
`scripts/batch_export.py::export_mobile_optimized()` filters on the *built-in* preset's map names
(`$textureSet_baseColor`, `$textureSet_normal`, `$textureSet_metallicRoughness`), while the custom
`Mobile_WebGL` preset emits `$textureSet_color`, `$textureSet_normal`, `$textureSet_packed`.
**Rule:** filters match the *preset actually in use*. With a custom preset, filter on that preset's
`fileName` patterns, or set per-map `parameters` inside the preset JSON instead of filtering.

**R4 — GPU memory budget and download budget are different numbers; state which you mean.**
The source gives "1024² = 4MB × 4 maps = 16MB per asset" (GPU memory, uncompressed RGBA8) and
elsewhere "aim for <5MB total per asset" (download size, compressed). Both are reasonable for their
own purpose; conflating them produces impossible requirements.
**Rule:** track both, separately.

| Budget | Desktop WebGL | Mobile WebGL |
|---|---|---|
| Total GPU texture memory (all assets) | ~100-150 MB | ~30-50 MB |
| Per-asset download (compressed, target) | <5 MB | <1-2 MB |

**R5 — Three.js `aoMap` needs a second UV channel.**
Mode A's material snippet assigns `aoMap`, but Three.js samples AO from `uv2`, which most imported
geometry does not have.
**Rule:** either set `geometry.attributes.uv2 = geometry.attributes.uv` (and every material on that
geometry must then use the same convention), or bake AO into baseColor in Substance and skip the AO
map. In Babylon, `pbr.useAmbientOcclusionFromMetallicTextureRed = true` reads AO from the packed
metallic texture's red channel and needs no extra UVs.

**R6 — Single-texture ORM works in Three.js because channel slots are hardcoded — verify, don't assume.**
Assigning one ORM texture to `aoMap`, `roughnessMap`, and `metalnessMap` simultaneously works in
Three.js because the standard shader reads `.r` / `.g` / `.b` respectively. It is not a generic
"engines auto-route channels" property. **Rule:** it is safe for `MeshStandardMaterial` /
`MeshPhysicalMaterial`; in any custom or non-standard material, verify the channel slots before
relying on it. In Babylon, set the explicit flags instead (`useRoughnessFromMetallicTextureGreen`,
`useMetallnessFromMetallicTextureBlue`).

**R7 — Normal-map Y direction: project setting and export preset both matter.**
Substance's project-level *Normal Map Format* setting defaults to **OpenGL (Y+)**, which matches the
glTF 2.0 spec, Three.js, Babylon.js, and the `PBR Metallic Roughness` preset — no flip needed.
Built-in **Unity HDRP/URP and Unreal presets flip green to DirectX (Y-)**.
**Rule:** verify the project setting (Texture Set Settings → Normal map format = `OpenGL`) before
exporting for any web or glTF target; if a project is set to DirectX, either switch it and rebake,
flip G in the export preset's channel mapping, or invert at load. Symptoms of a flipped G: convex
areas read as concave, and lighting looks wrong under moving lights.
Conversion either direction: `G_new = 255 - G_old`.

**R8 — Metallic should be binary, with two named exceptions.**
Guideline: only 0 and 255, histogram shows two spikes. **Exceptions (keep the transition zone):**
corroded/oxidized metal where rust is a dielectric blended against clean metal, and painted metal
where the paint mask has soft edges. These are physically real blends, not authoring errors.

**R9 — Python comments are `#`, not `//`.**
Some snippets in the source used `//` inside Python dicts. All code in this skill and in the bundled
scripts uses `#`. If you copy a snippet from `references/export_presets.md`, strip or convert any
`//` comment before running.

**R10 — Basis Universal is not a drop-in `.basis` file for the web.**
The source lists "Basis Universal (`.basis`) — 90% smaller." The web-relevant form is **KTX2 with
BasisU supercompression**, loaded via `KTX2Loader` (Three.js) or KTX2 support (Babylon), and it must
be transcoded at load. Compression ratio varies by content; treat "90%" as an upper bound, not a
promise. **Rule:** budget for a transcoding step and a loader setup, not just a file extension.

**R11 — Always set padding to `infinite`.**
Every other padding mode (`passthrough`, `color`, `transparent`, `diffusion`) can leave black or
colored seams at UV borders once mipmaps sample across the boundary. `infinite` is the only
universally safe default for real-time use.

## Step-by-step procedure

1. **Identify the target.** Which engine/consumer (Three.js, R3F, Babylon, Unity, Unreal, glTF)?
   Desktop or mobile? This fixes the preset (decision tree below) and the resolution.
2. **Verify project settings.** Normal map format = `OpenGL` (R7) for any web/glTF target. Confirm
   texture sets exist: `print_texture_sets()` or `all_texture_sets()`.
3. **Author and validate channels.** Run the validation checklist below. Check the histogram:
   metallic bimodal at 0/255, roughness shows variation, no baked lighting in baseColor.
4. **Choose the mode.** A for one asset while iterating; B for repeatable batch; C when packing or
   engine-specific naming is required; D when hitting a size budget or building LODs; E for a live
   pipeline that must stay in sync with the `.spp`.
5. **Preview before exporting.** `list_project_textures(config)` — confirm file names, counts, and
   paths match expectations. Cheap insurance against a wrong filter.
6. **Export.** Check `result.status`; on failure read `result.message` (usually a bad `exportPath`,
   an empty `exportList`, or a preset name that does not exist — names are case-sensitive).
7. **Optimize (if Mode D).** Resize, JPEG the color maps, build LOD sets. Re-measure against both
   budgets in R4.
8. **Wire into the engine.** Set color space on the color map only; set AO's `uv2` if used (R5);
   confirm channel order (G = roughness, B = metallic for glTF-style packing).
9. **Verify visually.** Under a rotating HDRI: albedo not washed out, normals convex where they
   should be, metals reflective, no seam artifacts, no shimmering at distance (mipmaps on).

### Preset decision tree

```
Target engine?
│
├─ glTF/GLB, or unknown/maximum compatibility
│    → built-in "PBR Metallic Roughness", or gltf_standard.json
│
├─ Three.js / R3F
│    ├─ want smallest download, control the shader?  → web_orm_packed.json
│    ├─ want per-channel editability?                 → threejs_optimized.json
│    └─ otherwise                                     → gltf_standard.json
│
├─ Babylon.js
│    → babylonjs_pbr.json  (or built-in "PBR Metallic Roughness")
│
├─ Unity / Unreal
│    → built-in engine presets (DirectX normals — see R7)
│
└─ Mobile / low-end web
     ├─ you control the GLSL?  → mobile_webgl.json (RG normals, packed, 512)
     └─ you don't?             → gltf_standard.json at sizeLog2 9
```

## Output format

What this skill produces:

- **Texture files** — PNG (data maps) and JPEG or WebP/KTX2 (color maps), named per the preset's
  `fileName` pattern. Variables available: `$textureSet`, `$project`, `$mesh`, `$udim`.
- **Export config** — a Python dict or JSON preset, version-controlled, so export is reproducible
  rather than a remembered set of dialog choices.
- **Optional** — LOD directory tree (`LOD0/2048`, `LOD1/1024`, `LOD2/512`) from `web_optimizer.py`,
  and a size report (original → optimized, per file and total).

## Validation checklist

Run before every export.

**baseColor:** no baked lighting/shadows · values in 30-240 (dielectrics) · metals use real
reflectance values · sRGB flag set in engine.

**normal:** OpenGL Y+ project setting · PNG only, never JPEG · flat surface reads `#8080FF` · blue
channel dominant · no pure black/white pixels.

**metallic:** binary 0/255 · matches material type (0 for wood, plastic, fabric, skin, ceramic,
stone, rust, paint; 255 for iron, steel, aluminum, gold, silver, copper, brass, chrome) ·
exceptions per R8 only.

**roughness:** has variation, not a flat field · within the realistic range for the material ·
specular highlights break up under a rotating HDRI.

**all maps:** correct color space (sRGB for color, linear for data) · resolution matches the asset's
role, not uniformly maxed · lossless format for data maps · padding `infinite` · total within both
budgets from R4.

## Common pitfalls and fixes

| Symptom | Cause | Fix |
|---|---|---|
| Albedo washed out | baseColor treated as linear | set `colorSpace = SRGBColorSpace` (Three.js) |
| Convex areas look concave | DirectX vs OpenGL normal | R7 — set OpenGL, or flip G |
| Rough looks metallic / vice versa | swapped G/B channels | confirm G = roughness, B = metallic (glTF packing) |
| Black/colored lines at UV seams | padding mode | `paddingAlgorithm: "infinite"` (R11) |
| AO exported but invisible in Three.js | missing `uv2` | R5 — copy `uv` to `uv2`, or bake AO into baseColor |
| Long loads, memory spikes on web | 4K textures | default to 1024², 2048² only for hero assets; build LODs |
| `No module named 'substance_painter'` | script run outside Substance | run via File → Python → Execute Script |
| Export fails: preset not found | wrong/cased name | names are case-sensitive; preview with `list_project_textures` |

## Bundled resources

| Path | Contents |
|---|---|
| `scripts/batch_export.py` | `export_all_web()`, `export_mobile_optimized()`, `print_texture_sets()` — run inside Substance |
| `scripts/generate_export_preset.py` | emit preset JSON: `--preset {gltf,threejs,babylonjs,orm,mobile}` `[-o file]`, or interactive |
| `scripts/web_optimizer.py` | standalone resize / JPEG conversion / LOD generation; prints manual fallbacks without Pillow |
| `references/pbr_channel_guide.md` | per-channel specs, value ranges, color spaces, material recipes, validation |
| `references/export_presets.md` | full preset catalog, packing strategies, preset-selection tables, troubleshooting |
| `references/python_api_reference.md` | Substance Python API: export, project, textureset, resource, ui, event + config schema |
| `assets/export_templates/*.json` | `gltf_standard`, `threejs_optimized`, `babylonjs_pbr`, `web_orm_packed`, `mobile_webgl` |

## Confidence & unverified claims

**High confidence.** PBR channel semantics (sRGB vs linear, metallic binary, roughness ranges);
glTF 2.0 metallicRoughness packing (G = roughness, B = metallic) and its OpenGL Y+ normal
requirement; Substance export-config schema (`exportPath` / `exportList` / `exportParameters` /
`exportPresets`, `sizeLog2` mapping, `paddingAlgorithm: "infinite"`); the Three.js and Babylon
material snippets for standard packed textures; the pitfall table. These are spec- and
API-level facts, stable across versions.

**Medium confidence.**
- *Substance's default Normal Map Format is OpenGL (Y+).* This is the single load-bearing factual
  claim in the skill (it inverts the advice if wrong). It is consistent with the glTF-oriented
  presets and with general practice, but the search performed for this consolidation returned no
  citable source — **verify in your Substance version** via Texture Set Settings before relying on
  it. The operational rule in R7 is written so that verification is a required step either way, so a
  wrong default degrades to "check the setting," not "ship broken normals."
- *Three.js reads `.r`/`.g`/`.b` for ao/roughness/metalness when one ORM texture is bound to all
  three slots.* Correct for `MeshStandardMaterial`, but asserted from shader-slot knowledge rather
  than a cited changelog; re-verify if you use a non-standard material (R6).
- *Basis Universal / KTX2 ratio and loader requirements.* Real technique, ratio is content-dependent
  and the "90% smaller" figure is treated as an upper bound (R10).
- *Texture memory budgets* (~100-150 MB desktop, ~30-50 MB mobile). Reasonable engineering rules of
  thumb, not measured limits on any specific device — treat as starting budgets and measure.

**Low confidence / not claimed.**
- Exact Substance preset names beyond `PBR Metallic Roughness` and the Unity/Unreal/Arnold/V-Ray
  entries listed may differ between Substance versions; resource names are case-sensitive and the
  API raises if a name is wrong. Preview with `list_project_textures` before a big batch.
- No claim is made about Substance 3D *Designer* or *Sampler* — this skill covers Painter only.
- Performance figures (file sizes, compression ratios) vary with content; the numbers here are
  planning estimates, never guarantees.

## Related skills

- `3d-web-development` — Three.js scenes that consume these textures
- `webgl-3d-engine` — Babylon.js PBR material configuration
- `web-graphics-engine` — React Three Fiber mode, and engine selection
- `blender-web-export` — mesh → glTF/GLB, Draco compression, texture baking from Blender
- `3d-web-architecture` — combining Three.js with animation libraries in one app
