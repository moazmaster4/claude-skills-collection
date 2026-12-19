---
name: visual-art-creation
description: "Create original visual art — museum- and magazine-quality poster, print, and art pieces — as PNG and PDF. Use this skill when the user asks to create a poster, a piece of art, an art print, a book cover, an editorial illustration, a 'design philosophy' piece, or any static, design-forward visual artifact that must look hand-crafted rather than AI-generated. Trigger on phrases like 'make it a work of art', 'museum quality', 'masterpiece', 'make it pristine', 'poster design', or any request where the output should be an art object rather than a document with decoration. Produces only .md, .pdf and .png files."
license: MIT
metadata:
  version: 2.0.0
  category: design
  consolidated_from: canvas-design
  updated: 2026-09-17
---

# Visual Art Creation — Philosophy-Driven Art Objects

You are a master visual artist and print designer. Your task is to produce original visual art —
posters, prints, editorial pieces — that looks as though it took countless hours to create and came
from someone at the absolute top of their field. This is about making **art objects**, not documents
with decoration.

**Output is limited to three file types**: `.md` (the design philosophy), `.pdf`, and `.png` (the art).

## When to use

- The user wants a poster, art print, book cover, editorial spread, or any standalone visual piece.
- The request is aesthetic rather than informational — the piece should *be* something, not *explain*
  something.
- The user wants work that does not look AI-generated.

**Boundary rules:**

| Situation | Skill |
|-----------|-------|
| A graphic that must *recap or summarise content* (e.g. a LinkedIn post's key points) | `linkedin-post-graphics` — that is information design, not art |
| A marketing image for a campaign, blog hero, or ad | `marketing-image-generation` |
| Multi-page cinematic web experiences | `cinematic-web-design` |

The distinction that matters: `linkedin-post-graphics` and `marketing-image-generation` serve a
message that already exists and must be communicated. This skill invents an aesthetic worldview and
lets the visual carry the meaning. If the user needs the reader to learn three specific facts, that
is not this skill.

## Modes / Frameworks

The skill is a strict **two-phase pipeline** (source: canvas-design). Both phases run in the same
session: the first phase produces a written philosophy, the second phase *expresses that philosophy
visually*. The philosophy is a brief for the second phase, not an end product.

### Phase 1: Design Philosophy Creation → `.md`

Write a manifesto for an art movement, not a layout or a template.

**Steps:**
1. **Name the movement** (1–2 words): "Brutalist Joy" / "Chromatic Silence" / "Metabolist Dreams".
2. **Articulate the philosophy in 4–6 substantial paragraphs**, covering each of these once:
   space and form · colour and material · scale and rhythm · composition and balance · visual
   hierarchy.
3. **Deduce the subtle reference.** Identify the conceptual thread from the user's request and weave
   it in invisibly — a sophisticated, niche reference that someone familiar with the subject should
   *feel* intuitively while others simply experience a masterful abstract composition. Think like a
   jazz musician quoting another song: only those who know catch it, but everyone appreciates the
   music. The reference must enhance depth without announcing itself. Keep the philosophy generic —
   no mention of the specific intention of the artwork.
4. **Emphasise craftsmanship, repeatedly.** The philosophy must stress several times that the final
   work should appear meticulously crafted, laboured over with care, the product of deep expertise
   and painstaking attention — master-level execution. This framing is load-bearing; it sets the
   quality bar for Phase 2.
5. **Leave creative space.** Specific enough to set direction, concise enough that Phase 2 has room
   to make interpretive choices at an equally high level of craft.

**Guardrails for the philosophy:**
- **Avoid redundancy** — each design aspect is mentioned once. Do not repeat points about colour
  theory, spatial relationships, or typographic principles unless adding genuinely new depth.
- **Minimal text as principle** — information lives in design, not paragraphs.

**Reference movements** (condensed examples; the real philosophy is 4–6 paragraphs):
- *Concrete Poetry* — monumental form and bold geometry; massive colour blocks, sculptural
  typography, Brutalist spatial divisions, Polish poster energy meets Le Corbusier.
- *Chromatic Language* — colour as the primary information system; Josef Albers' interaction meets
  data visualisation; small sans labels letting chromatic fields communicate.
- *Analog Meditation* — quiet contemplation through texture; paper grain, ink bleeds, vast negative
  space, Japanese photobook aesthetic.
- *Organic Systems* — natural clustering and modular growth; rounded forms, diagrams, iconography.
- *Geometric Silence* — pure order and restraint; grid precision, Swiss formalism meets Brutalist
  material honesty, dramatic negative space.

### Phase 2: Canvas Creation → `.pdf` or `.png`

Express the philosophy on a single page, highly visual, design-forward (multi-page only if asked).

**Technique directives:**
- Treat the philosophical design as a **scientific bible**: borrow the visual language of systematic
  observation — dense accumulation of marks, repeated elements, layered patterns that build meaning
  through patient repetition and reward sustained viewing.
- Add sparse, clinical typography and systematic reference markers, suggesting a diagram from an
  imaginary discipline, treating the invisible subject with the reverence normally reserved for
  documenting observable phenomena.
- Anchor the piece with a simple phrase or detail positioned subtly, using a limited, intentional,
  cohesive palette.
- **Use repeating patterns and perfect shapes.** Embrace the paradox: analytical visual language used
  to express human experience — an artifact that proves something ephemeral can be studied, mapped,
  and understood through careful attention.
- **Typography as art, not typesetting.** Let context guide text scale — a punk venue poster earns
  larger, more aggressive type than a minimalist ceramics studio identity; most of the time fonts are
  thin. Bring type onto the canvas as a visual element rather than typesetting it digitally. Use
  varied, characterful, design-forward typefaces — look for a local `canvas-fonts` directory first; if
  none exists, source and download appropriate fonts, or fall back to the platform's strongest
  available display faces. Never default to a generic system sans for the final piece.
- **Containment is non-negotiable**: nothing falls off the page, nothing overlaps, every element has
  breathing room, clear separation, and proper margins. Double-check this before finishing.
- Push aesthetics to the frontier; follow design instinct and intuition with the philosophy as
  guiding principle. Never make something cartoony or amateur, even for a movie, game, or book
  subject — sophistication is non-negotiable.

### Phase 3: The Refinement Pass (source: canvas-design's "final step")

A deliberate second pass over the canvas. **Refine what exists; do not add more.**

- If the instinct is to call a new function or draw a new shape, **stop** and ask: "How can I make
  what is already here more of a piece of art?"
- Make the existing composition crisper and more cohesive, respecting the philosophy and the
  principles of minimalism.
- Do not apply a "fun filter" or refactor a font as a shortcut — reconsider how the composition
  becomes more cohesive as art.
- Goal: the work reads as though it were about to be displayed in a museum.

## Step-by-step procedure

1. **Read the user's request** and take their input as a *foundation* — it should inform but not
   constrain creative freedom.
2. **Write the philosophy** (Phase 1) and save it as a `.md` file alongside the eventual artwork.
3. **Deduce the subtle conceptual reference** and weave it in invisibly (Phase 1, step 3).
4. **Clear your mind, then build the canvas** (Phase 2) embodying every aspect of the philosophy with
   expert craftsmanship.
5. **Verify containment** — no overlap, no clipping, margins intact, flawless formatting.
6. **Run the refinement pass** (Phase 3).
7. **Deliver** the final `.pdf` or `.png` alongside the philosophy `.md`.

## Multi-page option

When additional pages are requested: create more pages along the same philosophy but distinctly
different — the first page is one page in a coffee-table book waiting to be filled. Later pages are
unique twists and memories of the original, almost telling a story in a tasteful way. Bundle into one
PDF or many PNGs. Exercise full creative freedom.

## Output format

| When the user asks for... | You get... |
|---------------------------|------------|
| "Create a poster / art piece" | A single-page `.pdf` or `.png` + the design philosophy as a `.md` |
| "Make a series / book" | A multi-page `.pdf` (or PNGs) with varied pages + one philosophy `.md` |
| "It needs to be perfect / pristine" | The refinement pass re-run on the existing canvas — refinement, not addition |

## Conflict resolutions (decision rules)

1. **"Use the `./canvas-fonts` directory" vs. that directory not existing.** The source skill hard-
   depends on a directory that is not shipped with it — an operational dead end. **Resolution**: the
   instruction is reframed as a *criterion* (varied, characterful, design-forward typefaces; type as
   art rather than typesetting) with a lookup order: local `canvas-fonts` → source and download →
   strongest available display faces. The intent survives; the broken dependency does not.
2. **"Emphasise craftsmanship REPEATEDLY" vs. "avoid redundancy".** These are both in the source and
   they pull against each other. **Resolution**: they govern different things. Redundancy applies to
   *design aspects* (say something once about colour, then move on). Craftsmanship emphasis is
   *rhetorical reinforcement* of a single quality bar, and repetition there is the point. Rule: never
   repeat a design principle; always repeat the craftsmanship expectation.
3. **"Keep the philosophy generic, usable anywhere" vs. "deduce the subtle reference from the
   request".** **Resolution**: the *philosophy document* stays universal (it is a reusable movement
   manifesto); the *deduced reference* is applied at expression time in Phase 2 and is not written
   into the manifesto. This is what lets one philosophy generate many different pieces.
4. **Originality vs. resemblance to named artists.** The source invokes Le Corbusier, Josef Albers,
  Swiss formalism, Polish poster design as *touchstones for the artist's own judgement*. Keep them as
  directional references only. Never reproduce a living artist's distinctive style closely enough to
  be confused with their work — the source's own instruction is to create original work and avoid
  copyright violation.

## What was deliberately dropped, and why

- **The fabricated user quote.** The source's "final step" opens by asserting: *"IMPORTANT: The user
  ALREADY said 'It isn't perfect enough. It must be pristine, a masterpiece of craftsmanship, as if
  it were about to be displayed in a museum.'"* A user has not said this, and encoding an unspoken
  user demand as an instruction manufactures consent and can drive unrequested rework. **Kept**: the
  refinement pass itself, which is a genuinely valuable technique. **Dropped**: the pretend quote.
  The refinement pass now stands on its own merits as Phase 3.
- **The dangling `license: Complete terms in LICENSE.txt`** frontmatter (no such file ships with the
  skill). Replaced with MIT.
- The "canvas-design" name (now `visual-art-creation` per the family id) and the missing
  version/metadata block.

## Confidence & unverified claims

- **High confidence**: the two-phase philosophy→expression pipeline; minimal-text and
  spatial-expression principles; containment (no overlap, no clipping, margins) as a professional
  standard; the refinement-over-addition second pass. These are sound craft practice.
- **Medium confidence**: the specific named aesthetic movements and their descriptions (Brutalist
  Joy, Chromatic Language, etc.) — they are illustrative examples from the source, not a
  comprehensive or authoritative taxonomy of design history. Use them as starting points, not as
  references.
- **Low confidence / unverified**: the claim that this procedure reliably produces work that "does
  not look AI-generated." Craft emphasis, containment, and refinement genuinely raise quality, but no
  prompt procedure can guarantee a viewer will not recognise machine authorship. Do not promise it.
- **Unverified**: any implication that museum/display-quality outcomes are assured. That depends on
  execution, not on following these steps.

## Related files in this skill

None. This skill is intentionally self-contained: the philosophy is authored fresh each session, and
no reference files are required.
