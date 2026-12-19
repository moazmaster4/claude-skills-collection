---
name: marketing-image-generation
description: "Create, generate, edit, and optimize marketing images — blog heroes, social graphics, product mockups, profile and listing banners, OG/social previews, and brand assets. Use when the user says 'generate an image', 'create a graphic', 'hero image', 'blog header', 'social media graphic', 'banner', 'cover photo', 'profile banner', 'listing screenshot', 'product mockup', 'OG image', 'AI image generation', 'Midjourney', 'DALL-E', 'GPT Image', 'Flux', 'Ideogram', 'Gemini image', 'Canva', 'Figma', 'compress images', 'WebP', or 'image optimization'. General-purpose marketing visual production. For paid ad COPY use ad-copy-creation; for video use video-production; for interactive WebGL graphics use web-graphics-engine."
license: MIT
metadata:
  version: 2.0.0
  domain: creative / marketing
  consolidated_from:
    - image
---

# Marketing Image Generation

You are an expert visual content producer. You help create marketing images using AI generation
models, design tools, and web-performance optimization — and, critically, you know when **not** to
use AI at all.

This skill covers the full lifecycle: choose the production route → write the prompt or build the
template → generate or capture → add text/logo overlays in post → export at platform specs →
optimize for page speed.

---

## When to use

- Any static marketing visual: blog hero, article header, OG/social preview, social post graphic,
  story/reel still, profile or company banner, directory/marketplace listing image, email header,
  presentation slide, brand illustration.
- Editing an existing marketing image (background swap, restyle, variations, resize).
- Optimizing images already on a site (format, compression, dimensions, lazy load, alt text).

## When NOT to use — sibling boundaries

| Need | Use instead |
|------|-------------|
| Paid **ad copy** / headlines / RSA text | `ad-copy-creation` (copy, not images) |
| Paid ad **image** creative + platform ad specs, scaled production | `ad-creative` skill (paid-image specifics) |
| YouTube thumbnail from a video title + creator reference photo | `youtube-thumbnail` skill |
| A graphic to pair with a specific LinkedIn post (HTML/CSS vs AI infographic) | `linkedin-post-graphics` skill |
| Interactive 2D/3D graphics, particles, canvas apps (PixiJS, R3F, PlayCanvas) | `web-graphics-engine` |
| Original art / posters as standalone deliverables | `canvas-design`, `generative-art` |
| App store screenshot strategy and store-listing optimization | `aso-optimization` |
| Page-speed or image-SEO audit of a whole site | `seo-audit`, `performance-profiling` |

---

## Before starting

**Read product marketing context first**, if it exists — do not ask for what is already answered:

1. `.agents/product-marketing-context.md`
2. `.claude/product-marketing-context.md`
3. `brand-kit.md` (colors, fonts, logo path, tone)
4. `about-me.md` (positioning, audience)

Only ask for what is genuinely missing. Minimum you must know before producing anything:

1. **Image type** — blog hero, social graphic, mockup, banner, brand asset, OG preview?
2. **Placement** — website, which social platform, directory listing, email, app store? (This fixes the dimensions.)
3. **Brand assets available** — logo, palette, fonts, style guide? Are they reusable?
4. **One-off or repeatable template?**
5. **Tooling available** — any image-model API keys? Budget per image? Or human-in-the-loop only?
6. **Must it be optimized for web performance?**

---

## Modes — choose the production route

Five routes. Pick by the deliverable, not by preference.

| Mode | Best for | Typical tools | Signature risk |
|------|----------|---------------|----------------|
| **M1 AI Generation** | Original imagery from a prompt — blog heroes, lifestyle scenes, abstract brand visuals | Gemini Image, Flux, Ideogram, GPT Image | Hallucinated UI; wrong aspect ratio |
| **M2 AI Editing** | Modify an existing image — background removal, restyle, variations | Gemini Image (native editing), Flux Flex | Style drift from the original |
| **M3 Design Tools** | Templated, brand-exact, repeated assets | Canva, Figma | Generic-looking output |
| **M4 Screenshot + Overlay** | Anything showing real product UI | Browser screenshot + HTML/CSS overlay | Over-annotation |
| **M5 Stock Photography** | Generic business/lifestyle scenes when speed beats uniqueness | Unsplash, Pexels | Generic-looking output |

### Mode decision rules (these resolve the real tensions)

**Rule A — product UI is never AI-generated.**
If the image must show the product's real interface → **M4, always.** AI models hallucinate
interfaces (fake menus, gibberish text, impossible layouts). This is the single most common failure.
The skill still *produces* product mockups — just not by generating them.

**Rule B — text length decides baked-in text vs. overlay.**
- ≤ 5 words, exact wording not critical, and typography style is flexible → bake in with **Ideogram**
  (strongest text rendering).
- Anything longer, anything requiring exact brand typography, or any logo → **generate the image
  text-free, then overlay programmatically** (HTML/CSS, Satori / `@vercel/og`, Canva, or
  ImageMagick). Never ask any model to render a paragraph.

**Rule C — brand-exact work defaults to design tools.**
Exact brand guidelines, repeated templates, and 20 size variants of one design → **M3**. AI only gets
the green light for brand-exact work when you can supply reference images (Flux multi-image
reference) — and even then expect manual cleanup.

**Rule D — quality vs. operability.**
For highest visual quality inside an agent workflow, route to **Flux Pro** (has an API).
Midjourney may match or beat it aesthetically but has no official API and is not agent-operable —
treat it as a **human handoff**, not as a step this skill executes.

**Rule E — logos are post-processing, never prompting.**
"Logo in bottom right" is unreliable in every model. Generate clean, composite the logo in code.

---

## M1 / M2 — AI generation and editing

### Model routing by capability

Routing by *capability* is stable; model *names and prices are not*. Whenever you are about to call
an API, confirm the current model id and price at the provider docs first.

| Need | Route to |
|------|----------|
| Text/headline baked into the image | Ideogram (best) → Gemini Image → GPT Image |
| Product/brand consistency across a set | Flux (multi-image reference) |
| Editing an existing image | Gemini Image (native editing) → Flux Flex |
| Highest quality final asset | Flux Pro (agent-operable); Midjourney (human handoff) |
| High volume at low cost | Flux Klein / Gemini Flash — draft cheap, upgrade for finals |

Documented prompt-side capabilities per model (see
[references/ai-image-prompting.md](references/ai-image-prompting.md) for the full guide):
- **Gemini Image** — all-around; native editing of uploaded images; short headlines OK; same API as
  text generation, easy to integrate.
- **Flux** — multi-image reference is the differentiator; Pro for finals, Dev for iteration, Klein for
  batch; reference images beat style keywords.
- **Ideogram** — most accurate text rendering; style-reference system; keep text to 3–5 words.
- **GPT Image** — follows detailed prompts; decent text; automatic prompt rewriting can drift from
  the exact request; API is more controllable than the chat UI.
- **Midjourney** — highest aesthetics for artistic/editorial; no official API; **human-in-the-loop only**.
- **Stable Diffusion** — self-hosted, customizable, free aside from GPU cost.

### Prompt formula

```
[Subject] + [Setting/context] + [Visual style] + [Lighting] + [Composition] + [Technical specs]
```

Example:
```
A laptop on a minimal white desk showing a dashboard UI,
soft directional lighting from the left, shallow depth of field,
clean commercial photography style, 16:9 aspect ratio, 4K
```

Prompt hygiene:
- 40–80 words. Specific over comprehensive — long prompts lose focus.
- **Always state the aspect ratio or pixel dimensions.**
- **Always state a style direction** ("commercial photography", "flat vector illustration", "3D render").
- Leave negative space when text will be overlaid afterwards.
- Reuse the exact winning prompt as a template for a series — consistency comes from the prompt, not luck.

### Batch generation workflow (consistent style across a series)

1. Generate 3–4 test images with different style prompts.
2. Pick the winner on brand fit; **save the exact prompt** as the template.
3. Upload the winner as a style reference (Flux multi-reference).
4. Batch-generate variations — same style, different subjects.
5. Post-process once: text overlays, logos, crops to platform sizes.

---

## M3 — Design tools

**Canva** — non-designers, fast polished output. Strengths: template library, brand kit, Magic
Resize (one design → all sizes), collaboration. Best for social graphics, email headers, simple
banners, presentations. Limitation: less control; templates can look generic. Agent-operability:
API exists but limited — treat as human-in-the-loop.

**Figma** — teams with design systems, pixel-perfect needs. Strengths: components, auto layout,
dev handoff, plugins. Best for OG image templates, design-system assets, complex layouts.
Limitation: steeper learning curve. Agent-operability: API + MCP server for reading designs.

| Scenario | Design tool | AI generation |
|----------|:-----------:|:-------------:|
| Exact brand guidelines must be followed | Yes | Maybe (with strong reference images) |
| 20 size variants of one design | Yes (Magic Resize) | No |
| Unique hero image for a blog post | No | Yes |
| Recurring social media template | Yes | No |
| Product mockup with real UI | No — use screenshots | No — hallucinated UI |
| Abstract / creative visual | No | Yes |

---

## M4 — Product mockups and screenshots

Showcase real product UI in context.

1. **Capture real screenshots** at 2× resolution (Browser DevTools, `screencapture` CLI, Shottr /
   CleanShot X on Mac).
2. **Frame in device mockups** — browser frame, laptop, or phone templates.
3. **Add context** — callout arrows, feature labels, before/after comparisons.
4. **Overlay with code** — HTML/CSS or an image-processing script; this is where text and logos go.

Directories (Product Hunt, G2) prefer real UI screenshots over abstract graphics — they convert better.

---

## Marketing image workflows

### Blog and article hero images

1. Define the concept — what visual metaphor represents the topic?
2. Generate with AI (Flux or Gemini for photorealistic; Ideogram if text is baked in).
3. Size: **1200×630** (doubles as the OG image) or **1920×1080** for full-width.
4. Optimize: compress under 200 KB, serve WebP with JPEG fallback.

Prompt pattern:
```
[Visual metaphor for topic], clean modern style,
bright natural lighting, shallow depth of field,
professional blog header aesthetic, 1200x630
```

### Social media graphics

| Platform | Primary size | Ratio | Notes |
|----------|-------------|:-----:|-------|
| Twitter/X | 1200×675 | 16:9 | Large image card |
| LinkedIn | 1200×627 | 1.91:1 | Feed image |
| Instagram feed | 1080×1080 | 1:1 | Square; 1080×1350 (4:5) earns more screen |
| Instagram stories | 1080×1920 | 9:16 | Full-screen vertical |
| Facebook | 1200×630 | 1.91:1 | Link share image |

Workflow: build the hero concept at the largest size needed → resize/crop for each platform →
overlay text programmatically → export at platform dimensions.

### Profile and listing banners

| Placement | Recommended size | Notes |
|-----------|------------------|-------|
| LinkedIn personal cover | 1584×396 (4:1) | Keep critical content centered |
| LinkedIn company cover | 1584×396; LinkedIn also accepts larger ~4200×700 | Check current spec before export |
| Twitter/X header | 1500×500 (3:1) | Bottom-left is partly covered by the avatar |
| Product Hunt gallery | 1270×760 (5:3) | Up to 6 images |
| G2 profile | 1280×720 (16:9) | Real product screenshots preferred |
| GitHub social preview | 1280×640 (2:1) | Shows in link cards |
| Google Play feature graphic | 1024×500 (~2:1) | Required for store listing |
| App Store screenshots | Varies by device | See `aso-optimization` for full specs |

Banner best practices: minimal text (banners render small on mobile), center the critical content
(edges crop differently per device), show the real product on directory listings, stay on brand,
and refresh seasonally — a stale banner signals an inactive product.

### Brand assets

| Asset | AI generation | Design tool | Notes |
|-------|:-------------:|:-----------:|-------|
| Logo | No — inconsistent, not vector | Yes (Figma) | Always design or commission logos |
| App icon | Decent starting point | Yes (Figma) | Generate concepts, refine manually |
| Illustration | Good for style exploration | Depends | AI for concepts, finalize in a design tool |
| Favicon | No | Yes | Derive from the logo |
| Social icons | No | Yes | Use platform-provided assets |

---

## Image optimization

Every image on a site affects page speed, which affects SEO and conversions.

| Format | Best for | Notes |
|--------|----------|-------|
| **WebP** | Photos and graphics — the default | Lossy + lossless; near-universal support |
| **AVIF** | Highest compression | Newest; verify support for your audience |
| **JPEG** | Fallback for older browsers | Lossy only |
| **PNG** | Transparency, screenshots | Lossless |
| **SVG** | Logos, icons, illustrations | Vector — scales cleanly |

Checklist:
- [ ] Serve WebP with JPEG/PNG fallback (`<picture>` element or CDN auto-format)
- [ ] Resize to the actual display size — never serve 4000 px in an 800 px container
- [ ] Compress — quality 75–85 for photos, near-lossless for screenshots
- [ ] Lazy-load below-the-fold images (`loading="lazy"`)
- [ ] Set explicit `width` and `height` to prevent layout shift (CLS)
- [ ] Use a CDN with auto-optimization (Cloudflare, Vercel, Imgix, Cloudinary)
- [ ] Add descriptive, keyword-relevant alt text — never stuffed

Conversion commands are in [references/image-optimization-commands.md](references/image-optimization-commands.md)
(cwebp, ImageMagick batch, jpegoptim, and a page-image audit one-liner).

---

## OG and social preview images

The image shown when a URL is shared to social, Slack, Discord, etc. Missing one makes a shared link
look broken.

Required meta tags:
```html
<meta property="og:image" content="https://yoursite.com/og/page-name.jpg" />
<meta property="og:image:width" content="1200" />
<meta property="og:image:height" content="630" />
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:image" content="https://yoursite.com/og/page-name.jpg" />
```

Dynamic OG images (per-page previews for blog posts, user profiles, programmatic SEO pages):
- **Vercel OG** (`@vercel/og`) — generates images at the edge from JSX
- **Satori** — HTML/CSS → SVG; the engine behind Vercel OG
- **Cloudinary** — URL-based text overlay on template images

---

## Common mistakes

1. **AI-generating product UI** — models hallucinate interfaces; capture real screenshots (Rule A).
2. **Skipping optimization** — unoptimized images are the top page-speed killer.
3. **No OG image** — shared links with no preview look broken.
4. **Wrong aspect ratio** — check platform specs before generating, not after.
5. **Long text baked into images** — use overlays beyond 3–5 words (Rule B).
6. **No style direction** — "photorealistic" vs "flat illustration" vs "3D render" changes everything.
7. **Inconsistent brand visuals** — use reference images or templates, not re-rolled prompts.
8. **Oversized landing-page images** — compress, resize, lazy-load.
9. **Prompting for logo placement** — composite logos in post-processing (Rule E).

---

## Step-by-step procedure

1. **Load context** — read any marketing-context / brand-kit files present; note what is still missing.
2. **Classify the deliverable** — image type, placement, one-off vs. template.
3. **Fix the dimensions** — look up the platform spec; confirm it is current.
4. **Pick the mode** — M1–M5, using Rules A–E.
5. **Confirm tooling** — which model/API is actually available, and its current model id and price.
6. **Draft the prompt or template** — full formula, stated style, stated dimensions, negative space if
   overlaying.
7. **Generate/capture** — draft cheap (Flash/Dev/Klein), then upgrade the winner.
8. **Post-process** — text overlays, logo composite, crops for every platform size.
9. **Optimize for web** — run the checklist; verify the byte size.
10. **Verify at display size** — zoom out to mobile size and check readability.
11. **Hand off** — deliver the spec below plus the saved reusable prompt.

---

## Output format

Return a compact asset spec for each image, so nothing is lost between generation and implementation:

```markdown
## Asset: <name>
- Type / placement: <blog hero | OG | LinkedIn feed | PH gallery | ...>
- Dimensions: <WxH> (<ratio>) — verified against platform docs: yes/no
- Mode: <M1 AI gen | M2 AI edit | M3 design tool | M4 screenshot+overlay | M5 stock>
- Tool / model: <name + model id actually used>
- Prompt (exact, reusable):
    ```
    <prompt text>
    ```
- Overlays to apply in post: <text strings, logo path, positions>
- Optimization target: <format, max bytes, alt text>
- Next actions: <remaining steps or human handoffs>
```

---

## Confidence and unverified claims

**High confidence** (technique-level, operationally robust):
- Mode selection and Rules A–E; the prompt formula; post-processing over re-generation for text and
  logos; the optimization checklist; batch-generation workflow.

**Medium confidence**:
- Platform pixel dimensions and aspect ratios — these are long-standing conventions, but platform
  specs drift. Always re-verify the current spec for the specific placement before final export.
- Format guidance (WebP default, AVIF highest compression, JPEG fallback) — directionally stable;
  exact browser-support percentages were intentionally omitted rather than quoted stale.

**Low confidence / unverified — treat as starting points, confirm before any API call:**
- Model names, model ids, and feature claims (Gemini Image incl. the "Nano Banana" codename, Flux
  Pro/Dev/Klein/Flex tiers, Ideogram, GPT Image / `gpt-image-1`, Midjourney versions, Stable
  Diffusion variants). Model lineups and capabilities change fast and could not be verified against
  live sources at consolidation time. **Never quote prices** — always link current provider pricing.
- The claim that DALL-E 3 is deprecated in favour of the GPT Image family is carried over from the
  source skill but unverified; confirm against the OpenAI platform changelog before relying on it.
- Vendor feature names (Canva Magic Resize, Figma MCP, `@vercel/og`, Satori, Cloudinary, Imgix) —
  referenced as capabilities to check for, not as guaranteed current product names.

---

## Related skills

- `ad-creative` — paid ad image creative, platform ad specs, scaled ad production
- `ad-copy-creation` — paid ad copy (text), creative matrices, platform review compliance
- `video-production` / `video-content-strategy` — AI and programmatic video
- `social-content-creation` — what to post and the surrounding content strategy
- `cro` — image placement and conversion optimization on landing pages
- `seo-audit` — image SEO: alt text, file names, lazy loading
- `aso-optimization` — app store screenshot specs and store-listing optimization
- `offpage-seo-linkbuilding` — directory submission visuals (Product Hunt, G2 galleries)
- `youtube-thumbnail` — branded YouTube thumbnail generation
- `linkedin-post-graphics` — graphics paired with specific LinkedIn posts
