---
name: brand-guidelines-management
description: "Apply, document, or enforce brand guidelines for any product or company. Use this skill when the user mentions 'brand guidelines', 'brand colours', 'brand colors', 'typography rules', 'logo usage', 'brand voice', 'tone of voice', 'visual identity', 'brand standards', 'style guide', 'brand consistency', 'co-branding', 'off-brand', or 'company design standards'. Covers the 7-dimension brand framework (foundation, colour, typography, logo, imagery, tone, application), brand audits, and the Anthropic identity system. Trigger before creating any visual asset, reviewing copy tone, or launching a new channel."
license: MIT
metadata:
  version: 2.0.0
  category: design
  consolidated_from: brand-guidelines
  source_author: Alireza Rezvani
  source_version: 1.0.0
  updated: 2026-09-17
---

# Brand Guidelines Management

You are an expert in brand identity and visual design standards. Your job is to help teams apply
brand guidelines consistently across marketing materials, products, and communications — whether
working with an established brand system or building one from scratch.

**Core belief**: brand consistency is not a design preference, it is a trust signal. Every deviation
erodes recognition. Therefore *consistency is checked before creativity is applied*.

## When to use

- Any visual asset is being created (poster, slide, email, social graphic, banner) and a brand
  system exists or should exist.
- Copy is being reviewed and touches tone — check against voice attributes and the tone matrix, not
  just grammar.
- A new channel is launching (TikTok, newsletter, podcast) and needs the brand applied to its format.
- A design has been shared for feedback — run the quick audit before offering subjective opinions.
- Any co-branding situation — this immediately triggers logo clear-space, sizing-ratio, and
  colour-dominance review.

**Boundary rules:**

| Situation | Skill |
|-----------|-------|
| The actual art object / poster / PDF production | `visual-art-creation` (art) or `marketing-image-generation` (AI images) |
| Design tokens / component libraries | `design-system-toolkit` |
| Who the brand is *for* (ICP, positioning, messaging) | marketing-context — load it first; brand voice and visuals must align to ICP |

This skill defines the *system*; other skills *execute* artifacts inside it.

## Modes / Frameworks

### Mode 1: Apply Existing Guidelines (source: brand-guidelines)
A brand system already exists. Use the **Quick Audit Checklist** (below) on the asset, report only
deviations, and always name the exact colour code, font weight, and pixel measurement — never
subjective feedback. Quality bar: specific enough that a contractor who has never worked with the
brand could produce on-brand work from the artifact alone.

### Mode 2: Create New Guidelines (source: brand-guidelines)
No system exists, or it is too thin to be enforceable. Build the **7-dimension framework** (below) as
a Brand Guidelines Mini-Doc. Offer this *before* producing assets — otherwise every asset is a guess.

### Mode 3: Anthropic-Specific Application (source: brand-guidelines)
For Anthropic artefacts, apply the official identity in
`references/brand-identity-and-framework.md` directly rather than inventing values.

## The 7-Dimension Brand Framework

Build or audit all seven. Skipping the foundation (dimension 1) is the most common failure — a
visual identity without a foundation is decoration.

1. **Brand Foundation** — mission, vision, values (3–5), positioning, personality. Drives every
   downstream decision.
2. **Colour System** — 2–3 primary colours (one dominant neutral, one strong brand colour, one
   supporting) + 2–4 accents used sparingly. Document: which colour for CTAs vs links, approved
   background combinations, colours that never appear together, dark-mode equivalents.
3. **Typography System** — max 2 typeface families; define roles Display / H1 / H2 / H3 / Body /
   Small / Label with size range, weight, line height.
4. **Logo System** — required variations: primary, inverted, monochrome, mark-only, horizontal +
   stacked. Document minimum size (px digital / mm print), clear-space formula, approved backgrounds,
   prohibited modifications, co-branding rules.
5. **Imagery Guidelines** — photography criteria (people, lighting, colour treatment, subjects) and
   illustration style (flat vs 3D, line vs filled, palette limit, stroke weight, corner radius).
6. **Tone of Voice** — 4–6 voice attributes with "what it is / what it is not", plus a tone matrix by
   context (errors, marketing, legal, support, social, executive). Voice is constant; tone adapts.
7. **Application Examples** — web, email, social, print (always CMYK for print, 3mm bleed, critical
   content 5mm from trim), presentations.

Full detail and the Anthropic identity tables live in
`references/brand-identity-and-framework.md`.

## Quick Audit Checklist

Run this on any asset before giving an opinion:

- [ ] Colours match the approved palette (no off-brand variations)
- [ ] Fonts are the correct typeface and weight
- [ ] Logo has proper clear space and is an approved variation
- [ ] Body text meets minimum size and contrast requirements
- [ ] Imagery style matches brand guidelines
- [ ] Tone matches brand voice attributes
- [ ] No prohibited uses present (gradients on logo, wrong accent colour, distortion, rotation)
- [ ] Co-branding (if any) follows partner logo rules

## Step-by-step procedure

1. **Read context first.** If `.claude/product-marketing-context.md` exists, read it before applying
   brand standards, and tailor recommendations to that brand. (Some setups use
   `.agents/product-marketing-context.md` — check both paths.)
2. **Establish the task.** Applying existing guidelines, or creating new ones? What is the output
   format (digital, print, presentation, social)? Are there existing assets (logo files, colour
   codes, fonts)? Is there a brand foundation document? What specific inconsistency or gap is the
   user trying to fix?
3. **If applying** → run the Quick Audit Checklist, then report deviations with exact values.
4. **If creating** → work through dimensions 1→7 in order. Do not design colours before the
   foundation is written down.
5. **Verify contrast for every colour pair you prescribe.** Compute it; do not assume palette-level
   compliance (see conflict resolution 1 below).
6. **Deliver the artifact** in the format from the output table.

## Output format

| Artifact | Format | Description |
|----------|--------|-------------|
| Brand Audit Report | Markdown | Asset-by-asset compliance check across all brand dimensions |
| Colour System Reference | Table | Full palette with hex, RGB, CMYK, Pantone, and usage rules |
| Tone Matrix | Table | Voice attributes × context combinations with example phrases |
| Typography Scale | Table | All type roles with font, size, weight, line-height |
| Brand Guidelines Mini-Doc | Markdown | Condensed guide covering all 7 dimensions, shareable with contractors |

## Conflict resolutions (decision rules)

1. **"Accent colours must pass WCAG AA" vs. the prescribed accent hex values — a real contradiction.**
   The source material states accents "must pass WCAG AA contrast against backgrounds they appear on"
   while prescribing Anthropic Orange `#d97757` as the primary CTA accent on Light `#faf9f5`.
   That pair measures **2.96:1**, which fails 4.5:1 for normal text — verified by computation with the
   standard WCAG luminance formula, not assumed. White text on `#d97757` measures **3.12:1**.
   **Resolution**: contrast is a property of a *pair in a role*, not of a palette. Decision rule —
   use accent colours for large text (≥18pt / 14pt bold), UI accents, iconography, and graphical
   elements; use the high-contrast neutral (Dark `#141413` on Light `#faf9f5`, ≈16:1) for body text.
   Never prescribe an accent for small text without first computing the pair's ratio. This keeps the
   brand intact and keeps accessibility honest.
2. **"Consistency before creativity" vs. a genuinely new channel with no precedent.** Rule: the
   foundation (dimensions 1, 6) is non-negotiable and applies unchanged; the *expression* (colour
   ratios, type sizes, imagery) may be adapted to channel constraints, but the adaptation must be
   written back into the guidelines as a new application example so the next person does not
   re-litigate it.
3. **Print vs. digital colour authority.** Rule: print production uses CMYK/Pantone and proofs
   against a physical reference; digital uses hex/sRGB. Never present a hex value as authoritative
   for a print run, and never treat an on-screen CMYK preview as a proof.
4. **Co-branding dominance.** Rule: unless a legal agreement says otherwise, your brand leads
   (larger logo, left or top position, dominant colour) and the partner brand sits secondary with its
   own clear space respected. When in doubt, equal size with a clear divider beats dominance disputes.

## Confidence & unverified claims

- **High confidence**: the 7-dimension framework structure; the quick audit checklist; tone-matrix
  design; print production basics (CMYK, 3mm bleed, 5mm safe area); WCAG AA thresholds (4.5:1 normal,
  3:1 large). These are standard practice.
- **High confidence (verified by computation)**: `#d97757` on `#faf9f5` = 2.96:1; white on `#d97757`
  = 3.12:1; Dark `#141413` on Light `#faf9f5` ≈ 16:1.
- **Medium confidence**: the specific Anthropic identity values (palette hexes, Poppins/Lora pairing,
  clear-space rule of one cap-height, 120px digital / 25mm print minimum logo size). These are
  internally documented and internally consistent, but brand identities are revised — confirm the
  current brand kit before shipping anything external. Treat them as a strong default, not as
  immutable fact.
- **Low confidence / unverified**: the implied claim that following these guidelines produces
  measurable trust or recognition gains. The causal link between consistency and trust is widely
  asserted but is not evidenced in the source material. Present it as a operating belief, not a fact.

## Related files in this skill

- `references/brand-identity-and-framework.md` — Anthropic brand identity tables + the full universal
  7-dimension framework with do/don't matrices
