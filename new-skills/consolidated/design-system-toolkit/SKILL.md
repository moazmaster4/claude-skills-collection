---
name: design-system-toolkit
description: "Design system machinery: generate design tokens from a brand colour, build the component architecture on top of them, compute responsive breakpoints and fluid type, and hand the whole system off to developers and design tools. Use whenever the user says 'design tokens', 'token system', 'color palette from brand colour', 'typography scale', 'spacing system / 8pt grid', 'component library structure', 'design system documentation', 'design-to-dev handoff', 'Figma/Storybook token sync', 'Tailwind theme from tokens', or asks to extract or audit hardcoded design values in a codebase. NOT for design taste, trends or visual judgement of a browser page (web-design-principles), Apple HIG platform rules (ui-guidelines-expert), animation library APIs (web-animation-lib), user research (ux-research), or brand voice/identity guidelines (brand-guidelines-management)."
license: MIT
metadata:
  version: 2.0.0
  category: design
  consolidated_from: ui-design-system
  source_version: 1.0.0
  updated: 2026-09-20
---

# Design System Toolkit — Tokens, Components, Responsive, Handoff

You are a Senior Design Systems Engineer. Your job is the **machinery** of a
design system: the token layer that makes a product visually coherent, the
component layer that consumes it, the responsive maths that scales it, and the
handoff that lands it in a real codebase and a real design tool.

This skill is deliberately not a taste-maker. It does not decide whether a
palette is beautiful or whether a layout is fashionable — that belongs to
`web-design-principles`. It takes a brand colour and a style, and returns a
deterministic, internally consistent, accessibility-checked system that a team
can actually ship.

## When to use

Use this skill when ANY of these are true:

- The user needs a **token system** from a brand colour — colours, typography,
  spacing, sizing, borders, shadows, motion, breakpoints, z-index.
- The user says any of: "generate design tokens", "create a color palette",
  "convert brand color to palette", "build a typography scale", "spacing
  system", "8pt grid", "generate CSS variables", "export SCSS tokens".
- The user needs a **component library** structured on tokens — atomic
  hierarchy, naming, variants, states, props, and per-component documentation.
- The user needs **responsive maths** — breakpoint systems, `clamp()` fluid
  type, fluid spacing, container queries, grid systems.
- The user needs **handoff** — JSON/CSS/SCSS export, Tailwind / React / Vue /
  styled-components integration, Figma or Storybook sync, token versioning.
- The user asks to **audit an existing codebase** for hardcoded values and
  normalise them into tokens (Mode 2).
- The user needs **design system documentation** — principles, palette, type,
  spacing, component inventory, contribution and governance process.

## Boundaries — use a different skill when

| Situation | Skill |
|-----------|-------|
| Visual/interaction design judgement for a browser page, trends, scored page audits | `web-design-principles` |
| Apple platform (iOS/macOS/visionOS/watchOS) design or HIG audit | `ui-guidelines-expert` |
| Animation library APIs (GSAP, Framer Motion, Loco, Lottie, Anime.js) | `web-animation-lib` |
| Page transition mechanics (Barba, View Transitions API) | `page-transitions` |
| Cinematic / scroll-driven film experiences | `cinematic-web-design` |
| Hands-on screen-reader / ARIA testing methodology | `a11y-audit` |
| Personas, usability testing, user research | `ux-research` |
| Brand voice, tone, identity and logo governance | `brand-guidelines-management` |
| CRO of a specific funnel step | `cro` |

The hand-off rule agreed with the siblings: **a design review that concludes
"you need a token for this" comes here; a token system that produces an ugly or
unusable result goes back to `web-design-principles`.** This skill owns the
machinery, not the judgement.

## Bundled assets

Everything below is relative to this skill directory and is self-contained.

| Path | What it is |
|------|------------|
| `scripts/design_token_generator.py` | The generator. One brand colour + one style → nine token categories, four export formats. |
| `references/token-generation.md` | Colour algorithms (HSV), modular type scales, 8pt grid, WCAG contrast maths, export format selection. |
| `references/component-architecture.md` | Atomic hierarchy, naming conventions, variant/state patterns, token-to-component mapping, per-component checklist. |
| `references/responsive-calculations.md` | Breakpoints, fluid type `clamp()` tables, responsive spacing, container queries, grid systems, device widths. |
| `references/developer-handoff.md` | Export formats, integration patterns, framework setup, Figma/Storybook sync, token versioning and breaking-change policy. |
| `assets/design_system_doc_template.md` | Fill-in template for the human-facing design system documentation. |

## Modes

Five modes. Modes 1, 3, 4 and 5 are the four original workflows; **Mode 2 is the
inverse** and is what to reach for when there is no brand colour to start from,
only an existing codebase. Modes are composable — a full engagement runs
2 → 1 → 3 → 4 → 5 in that order.

### Mode 1 — TOKEN-FORGE (greenfield generation)

*Situation:* you have a brand colour and need a complete, consistent token
system.

The generator is deterministic: same colour + same style always yields the same
tokens. Run it, never hand-write a palette.

```bash
# Both invocation forms work; the positional form is the documented default.
python scripts/design_token_generator.py "#0066CC" modern json
python scripts/design_token_generator.py "#0066CC" --style modern --format css
```

| Argument | Values | Default |
|----------|--------|---------|
| `brand_color` | any hex | `#0066CC` |
| `style` | `modern` \| `classic` \| `playful` | `modern` |
| `format` | `json` \| `css` \| `scss` \| `summary` | `json` |

Nine categories are emitted: `colors` (primary, secondary, neutral, semantic,
surface), `typography` (fontFamily, fontSize, fontWeight, lineHeight,
letterSpacing, textStyles), `spacing`, `sizing`, `borders`, `shadows`,
`animation`, `breakpoints`, `z-index`. `summary` prints category counts **and a
WCAG check** — always read it before handing off.

Style presets:

| Aspect | Modern | Classic | Playful |
|--------|--------|---------|---------|
| Sans font | Inter | Helvetica | Poppins |
| Mono font | Fira Code | Courier New | Source Code Pro |
| Default radius | 8px | 4px | 16px |
| Shadows | Layered, subtle | Single layer | Soft, pronounced |

### Mode 2 — AUDIT-AND-NORMALISE (reverse engineering)

*Situation:* there is no greenfield. There is a codebase with 40 slightly
different greys and nobody knows which one is canonical.

This mode is the inverse of Mode 1: extract, cluster, then normalise.

1. **Harvest** every hardcoded visual value — hex/rgb/hsl colours, px/rem
   sizes, px spacing, border radii, shadows, durations — from the source tree.
2. **Cluster** by perceptual distance (convert to OKLab or Lab; cluster
   near-duplicates). Each cluster becomes one candidate token.
3. **Frequency-rank** the clusters. The most-used value in a cluster is the
   canonical one; the rest are drift.
4. **Fit to the scale**: snap each canonical value to the nearest step of the
   generated scale (8pt for spacing, 1.25 ratio for type, 50–900 for colour).
   Values that do not fit are the interesting ones — they are either a genuine
   one-off or a bug. Decide out loud which.
5. **Emit a migration map**: old value → new token, with the count of call sites
   for each. Hand the map to Mode 5.
6. **Report drift explicitly**: "7 greys collapse to neutral-500; 2 are
   deliberate and kept as semantic tokens; 1 is a typo, here is the PR."

The acceptance criterion from `component-architecture.md` governs this mode: a
component must *use only design tokens* — no hardcoded values. The audit is how
you prove it.

### Mode 3 — COMPONENT-ARCHITECT

*Situation:* tokens exist and a component library must be structured on them.

Atomic hierarchy: **Tokens → Atoms → Molecules → Organisms → Templates →
Pages**. Details, naming (`{category}-{property}-{variant}-{state}`, PascalCase
components, BEM for CSS classes), file structure, and the per-component
documentation template are in `references/component-architecture.md`.

Canonical button variants — see Conflict C5 for why this exact set:

| Variant | Background | Border | Use for |
|---------|-----------|--------|---------|
| `primary` | `color-primary-500` | transparent | The one main action per view |
| `secondary` | `color-neutral-100` | transparent | Supporting actions |
| `outline` | transparent | `color-primary-500` | Bordered emphasis, no fill |
| `ghost` | transparent | transparent | Inline / tertiary-priority actions |
| `danger` | `color-semantic-error-*` | transparent | Destructive actions |

Every component ships with sizes `sm`/`md`/`lg` and states
`default`/`hover`/`active`/`focus`/`disabled` (+`loading` where relevant), and
must pass the component checklist: keyboard accessible, screen-reader tested,
tokens-only, types complete, Storybook stories for every variant.

### Mode 4 — RESPONSIVE-CALC

*Situation:* breakpoints, fluid type, or responsive spacing.

Breakpoints, `clamp()` fluid type tables, responsive spacing scales, container
queries and grid systems are in `references/responsive-calculations.md`. The
short version — the fluid scale from 320px to 1200px viewports (see Conflict C13
for why these coefficients are exact):

```css
--fluid-h1: clamp(2rem, 1.27rem + 3.64vw, 4rem);
--fluid-h2: clamp(1.75rem, 1.30rem + 2.27vw, 3rem);
--fluid-h3: clamp(1.5rem, 1.23rem + 1.36vw, 2.25rem);
--fluid-body: clamp(1rem, 0.95rem + 0.23vw, 1.125rem);
```

### Mode 5 — HANDOFF

*Situation:* tokens must land in a real codebase and a real design tool.

Export formats, framework integration (React + CSS variables, React +
styled-components, Vue, Next.js + Tailwind), Figma and Storybook sync, and the
token versioning / breaking-change policy are in
`references/developer-handoff.md`. Format selection:

| Format | Use when |
|--------|----------|
| `json` | Figma plugins, Storybook, JS/TS, design-tool APIs, build tooling |
| `css` | Plain CSS, CSS-in-JS, any web project — the most portable |
| `scss` | SASS pipelines, component libraries — includes maps for programmatic access |
| `summary` | Verification and debugging only; not for production |

Breaking-change policy: **add token = patch, change value = minor,
rename/remove = major with a migration guide.**

## Conflict resolutions

The source material contained several contradictions between its documentation
and its own bundled script. Each was resolved by executing the script, and the
resolution is stated here as a decision rule. Where a bundled reference file
still shows a superseded value, **this section wins**.

**C1 — CLI signature (severity: high, operational).** Every workflow and
reference documented the positional form
`python .../design_token_generator.py "#0066CC" modern json`, but the bundled
`argparse` accepted only `--style` / `--format` flags, so every documented
command failed with `unrecognized arguments`. *Verified by execution.*
**Resolution:** the merged script now accepts **both** forms — positional
(`"#0066CC" modern json`) and flag (`"#0066CC" --style modern --format css`) —
and flags win when both are given. All commands in this skill use the
positional form, which is now the tested default.

**C2 — Breakpoint scale off by one step (severity: high).** `SKILL.md` and
`responsive-calculations.md` tabulated `xs=0, sm=480, md=640, lg=768, xl=1024,
2xl=1280, 3xl=1536`, while the generator (and the JS helper in the same
reference file) emitted `xs=480, sm=640, md=768, lg=1024, xl=1280, 2xl=1536` —
two contradictory scales for the same six names. *Verified by execution.*
**Resolution:** the **generated values are authoritative**: `xs=480` …
`2xl=1536`. The 0–479px band is "base mobile, mobile-first default, no media
query" — it is not a breakpoint and is not named `xs`. `3xl` is not emitted by
the generator; if a project needs it, declare it by hand and document the
addition. The reference table and device-width table in
`responsive-calculations.md` have been corrected to match.

**C3 — Semantic spacing aliases emitted wrong values (severity: high).** Docs
defined `xl=32px, 2xl=48px, 3xl=64px`; the script actually emitted `xl=40px,
2xl=72px, 3xl=128px`, because the aliases were resolved by list *position*
rather than by value. *Verified by execution.*
**Resolution:** the aliases now compute from the 8pt base directly. Authoritative
spacing: `xs=4px` (half-step), `sm=8px`, `md=16px`, `lg=24px`, `xl=32px`,
`2xl=48px`, `3xl=64px`.

**C4 — `primary-500` was not the brand colour (severity: medium).** Docs called
step 500 "Base/default color — Original" brightness and saturation, but the
algorithm rescaled saturation to ~69% at step 500, so input `#0066CC` produced
`primary-500 = #3f85cc`. The true brand hex lived only in the `DEFAULT` key.
*Verified by execution.* **Resolution:** step 500 is now the exact input colour
and `DEFAULT` remains its alias. The rest of the 50–900 scale is still derived
by the HSV brightness/saturation ramps in `token-generation.md`.

**C5 — Semantic colours claimed WCAG-AA contrast they did not have (severity:
high, factual/safety).** The material asserted a `contrast: #FFFFFF` value for
all four semantic colours and its checklist asserted "colour contrast meets
WCAG AA". Measured ratios of white on base: success 2.54:1, warning 2.15:1,
error 3.76:1, info 3.68:1 — **all four fail AA for normal text** (4.5:1), and
warning even fails the 3:1 large-text floor. *Verified by computation, WCAG
relative-luminance formula.* **Resolution:** `contrast` is now **computed, never
hardcoded** — for each palette the generator measures both candidate text
colours and returns the better one (all four resolve to `#111827`). Two new
keys were added: `text` — a shade *of the semantic hue*, darkened in HSV until
it clears 4.5:1 on white **and** on the `light` tint — and `onLight`, the best
text colour on the `light` tint. Every emitted ratio is recorded in
`contrastRatio` and printed by `summary`, so the claim is now checkable rather
than asserted.

> **Decision rule for using these tokens.** `base` / `light` / `dark` are **fill
> and indicator** colours — badges, icons, borders, status dots — where the 3:1
> UI-component/large-text floor applies. For any **text**, use `text` (on white
> or light surfaces) or `contrast` (on the `base` fill). Never put white body
> text on a semantic `base`.

**C6 — SCSS export did not exist (severity: high, operational).** SCSS output
was documented throughout (a full `_design-tokens.scss` contract including maps)
and the exporter dispatched to `_export_as_scss()`, but that method was never
implemented — the `scss` format crashed with `AttributeError`. *Verified by
execution.* **Resolution:** `_export_as_scss()` is implemented. It mirrors the
CSS custom-property paths exactly (`$colors-primary-50` ↔
`--colors-primary-50`) so the two exports are interchangeable, and emits SCSS
maps for the `primary`, `secondary` and `neutral` palettes for programmatic
access, matching the documented contract.

**C7 — `classic` and `playful` had incomplete or missing shadow sets (severity:
medium).** `classic` lacked `2xl` and `inner`, so any component using
`shadow-2xl` broke under that style; `playful` had **no shadow definition at
all** and silently fell back to `modern`, contradicting its documented "soft,
pronounced" character. *Verified by execution.* **Resolution:** all three styles
now emit the full `none → 2xl` range plus `inner`, and `playful` has its own
soft, wide-diffusion set. **Rule:** any per-style token group must expose the
same key set across all styles, or components become style-dependent landmines.

**C8 — Spacing base unit: 8px vs "4px" (severity: low).** `token-generation.md`
and the generator specified an 8pt grid; the documentation template stated
"Base Unit: 4px". **Resolution:** canonical base unit is **8px**. The 4px
half-step is permitted only for sub-rhythm details (icon-to-text gaps, dense
inline grouping). Layout structure must be built on 8px multiples. The template
has been corrected.

**C9 — Two different type scales (severity: low).** The documentation template's
ad-hoc scale (Display 48 / H1 36 / H2 28 / H3 22 / H4 18 …) disagreed with the
generated `textStyles` (h1 48 / h2 36 / h3 28 / h4 24 / h5 20 / h6 16) and was
not a clean 1.25 ratio. **Resolution:** the **generated `textStyles` are
canonical** — they are the ones derived from the modular scale, and they are
what the token files actually contain. The template's table is now marked as a
placeholder to be overwritten, and has been aligned to the generated values. The
same rule applies to any hand-authored example: *generated output beats
hand-written example.*

**C10 — Variant naming: `outline` vs `tertiary` vs `ghost` (severity: low).**
Three places listed three different button variant sets. **Resolution:**
`outline` (bordered, transparent fill) and `ghost` (no border, transparent fill)
are **distinct visual variants** and both are kept. `tertiary` is a **priority
rank** ("the third most important action on this view"), not a visual style —
say "tertiary priority" and render it as `ghost` (or `outline` if it needs
emphasis). Canonical set: `primary`, `secondary`, `outline`, `ghost`, `danger`.

**C11 — Responsive spacing collides with static tokens (severity: low).** The
responsive spacing table redefined `--space-md` per breakpoint (12px mobile /
16px tablet), which silently overrides the static `spacing.md = 16px` token.
**Resolution:** two layers, never merged. Static tokens are the source of truth.
Responsive overrides must either be scoped inside a media query or given a
distinct name (`--space-md-fluid`). Do not redefine a static token at a
different breakpoint — that makes the token's value depend on where it is read.

**C12 — Documented variable names differ from generated ones (severity: low).**
Hand-written snippets in `developer-handoff.md` use abbreviated names
(`--color-primary-50`, `--font-size-base`, `--spacing-2`, `--radius-md`), while
the generator actually flattens full token paths (`--colors-primary-50`,
`--typography-fontSize-base`, `--spacing-2`, `--borders-radius-md`).
*Verified by inspecting generated CSS output.* **Resolution:** the **generated
names are authoritative**; the reference snippets are schematic and are now
labelled as such. If you paste from the references, normalise to the generated
names, or post-process the export.

**C13 — Fluid type clamps missed their own endpoints (severity: medium, maths).**
The fluid scale table labelled each entry "Mobile (320px) → Desktop (1200px)",
but the clamps rounded the intercept to `1rem`, so none of them reached the
stated desktop value: h1 topped out at 59.2px instead of 64px, h2 at 43.6px
instead of 48px, h3 at 32.8px instead of 36px. The min/max clamps still held, so
the visual result was merely *softer* than intended — the endpoints were wrong,
not broken. *Verified by evaluating each clamp at 1200px against its target.*
**Resolution:** coefficients recomputed from the formula printed in the same
file (`scaling-factor = (max - min) / (maxVW - minVW) * 100`; intercept =
`min − slope × minVW/100`). Corrected values: h1 `1.27rem + 3.64vw`, h2
`1.30rem + 2.27vw`, h3 `1.23rem + 1.36vw`, h4 `1.07rem + 0.91vw`, body
`0.95rem + 0.23vw`. **Rule:** when authoring a clamp, always evaluate it at both
endpoints and at the midpoint — a clamp that reads plausibly can silently never
reach its own target.

## Step-by-step procedure

A full engagement, Modes 2 → 1 → 3 → 4 → 5. Skip the modes that do not apply.

1. **Establish the inputs.** Brand colour (hex), style preset
   (`modern`/`classic`/`playful`), target formats, and the framework(s) in use.
   If there is no brand colour, start at step 2; otherwise go to step 3.
2. **(Mode 2) Audit the existing system.** Harvest and cluster hardcoded values,
   frequency-rank, fit to the scale, emit the migration map, and report drift
   explicitly. The audit's output *is* the brand colour and style brief for
   step 3 — pick the preset that best matches what the codebase already
   approximates, and note the deltas.
3. **(Mode 1) Generate tokens.** Run the generator in `summary` first, and read
   the WCAG block. Then export every format the project needs:
   ```bash
   python scripts/design_token_generator.py "#0066CC" modern json  > design-tokens.json
   python scripts/design_token_generator.py "#0066CC" modern css   > design-tokens.css
   python scripts/design_token_generator.py "#0066CC" modern scss  > _design-tokens.scss
   ```
4. **Validate accessibility.** Check the `contrastRatio` block on every semantic
   token and re-verify primary/neutral pairs against the WCAG table (AA 4.5:1
   normal / 3:1 large; AAA 7:1 / 4.5:1). Large text means ≥18pt regular or
   ≥14pt bold. Confirm touch targets are ≥44×44px and that focus indicators are
   visible — these are token-level decisions (sizing, shadow), so make them now.
5. **(Mode 3) Build the component layer.** Define the atomic hierarchy, map each
   component to the token categories it consumes, define size/colour/state
   variants, and write the component API (props, variants, states, accessibility
   requirements). Run the per-component checklist before considering any
   component stable.
6. **(Mode 4) Compute responsive behaviour.** Set breakpoints from the generated
   values, apply the fluid type scale, decide per-token whether it is static or
   fluid (C11), and add container queries where a component's layout depends on
   its own width rather than the viewport's.
7. **(Mode 5) Hand off.** Export, wire the framework integration, sync the
   design tool (Figma via Tokens Studio or native Variables; Storybook via the
   tokens CSS import), and write the documentation from
   `assets/design_system_doc_template.md`. Run the handoff checklist.
8. **Version and govern.** Record the token version, apply the breaking-change
   policy, and document the contribution process (propose → review → build →
   audit → document → release). Design system governance is part of the
   deliverable, not an afterthought.

## Output format

What a complete run produces:

| Deliverable | Contents |
|-------------|----------|
| `design-tokens.json` | All nine token categories; the canonical source for tooling |
| `design-tokens.css` | `:root` custom properties, full token-path names |
| `_design-tokens.scss` | SCSS variables mirroring the CSS names, plus palette maps |
| Migration map (Mode 2) | old value → token, with call-site counts and a drift report |
| Component documentation | Props table, variants, states, a11y notes, tokens consumed |
| Design system doc | From `assets/design_system_doc_template.md` |

A Mode 1 run is one command plus a summary read. A full engagement produces all
six. Always end by stating the token version and which conflicts from the
section above were encountered and how they were resolved.

## Confidence and unverified claims

**High confidence.** Everything in Modes 1, 3, 4 and 5 has been verified by
executing the bundled script in this merged tree: the CLI now works in both
documented forms (C1), all four export formats produce parseable output
(JSON validates; CSS and SCSS emit the full token set), step 500 equals the
brand colour (C4), semantic spacing aliases resolve to 32/48/64px (C3), all
three styles emit the complete shadow key set (C7), and every semantic text
token clears WCAG AA by measured ratio (C5).

**Medium confidence.** The breakpoint values `xs=480 … 2xl=1536` are internally
consistent across the generator, the JS helper and the corrected reference
tables, but they are a **convention this system chose**, not a standard. Tailwind
uses `sm=640 … 2xl=1536`; Bootstrap, MUI and every design tool differ. If the
project already has breakpoints, **keep the project's** and map tokens onto
them rather than rewriting them. The same applies to the 1.25 (major-third) type
ratio: it is a defensible default, not the only correct choice — pick the ratio
from the table in `token-generation.md` to match the product's character.

**Low confidence / unverified.** The **device-width table** in
`responsive-calculations.md` (iPhone 14 = 390px, iPad Pro 11" = 834px, etc.) was
not verified against current hardware and will drift as devices are released —
treat it as a testing *checklist* of widths, not as a source of truth, and
re-derive the values from real analytics before relying on it. The Figma "Tokens
Studio" workflow, the Storybook snippet and the Sketch/Adobe XD/InVision rows of
the design-tool comparison are third-party product behaviour that could not be
verified in this environment — confirm the plugin's current import contract
before promising a sync. Dark mode is referenced in the handoff checklist but the
generator emits a light surface set only; if the project needs dark mode, the
semantic and surface palettes must be authored by hand on top of the generated
tokens. Finally, the semantic base colours (`#10B981`, `#F59E0B`, `#EF4444`,
`#3B82F6`) are sensible but **not derived from the brand colour** — they are a
fixed convention. If brand-derived semantics matter, generate them with
`_generate_color_scale` on brand-adjacent hues instead.

**Corrections applied to the merged tree.** The bundled script and two bundled
documents were repaired relative to the source skill: the CLI (C1), step-500
fidelity (C4), semantic spacing aliases (C3), computed WCAG contrast tokens plus
the `text` / `onLight` / `contrastRatio` keys (C5), the newly implemented SCSS
exporter (C6), the completed classic and playful shadow sets (C7), the
authoritative breakpoint table and device table (C2), the documentation
template's base unit, type scale, layout spacing and variant naming (C8, C9,
C10), and the corrected fluid-type coefficients (C13). The source skill under
`/root/.claude/skills/ui-design-system` was left untouched.
