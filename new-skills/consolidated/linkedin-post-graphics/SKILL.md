---
name: linkedin-post-graphics
description: >
  Create a graphic to pair with a specific LinkedIn post. Decides between an editable HTML/CSS
  structured graphic and an AI-generated infographic prompt, then produces the finished artifact.
  Use whenever the user says "design a graphic", "create a visual", "make an image", "graphic for
  my post", "LinkedIn image", "infographic for my post", "carousel image", "turn this post into a
  graphic", "visual for this post", or wants any visual content to accompany a specific LinkedIn
  post. Also triggers when the user finishes writing a post and wants a matching graphic.
license: MIT
metadata:
  version: 2.0.0
  domain: creative / marketing
  consolidated_from:
    - graphic-designer
  category: marketing
  updated: 2026-09-20
---

# LinkedIn Post Graphics

Produce one graphic that **recaps a specific LinkedIn post visually**. The graphic is not an
abstract illustration and not a stock photo. It summarises the post's key information in a format
the reader can scan in under three seconds.

Two genuinely different production routes, chosen up front:

- **Mode A: HTML/CSS structured graphic.** A single self-contained HTML file, fully editable,
  exported by screenshot. Best when the post has structure worth preserving exactly.
- **Mode B/C: AI image prompt.** A complete, paste-cold prompt for an image model. Best when the
  post is conceptual, narrative, or benefits from a hand-made look.

The skill never generates the post itself, never scores it, and never touches the profile.

## CRITICAL: Auto-start on load

When this skill triggers, go straight to Step 1. Do not summarise. Do not explain the options.
Start input gathering immediately.

## When to use / when not to

Use when a visual is being built **for a specific, already-written LinkedIn post** (or a post the
user is actively finishing).

| Need | Use instead |
|------|-------------|
| Writing the post itself, or a month of post ideas | `linkedin-content` |
| Scoring a draft before publishing | `linkedin-post-scoring` |
| Profile banners, profile picture, featured tiles | `linkedin-profile-optimization` |
| Hooks / opening lines only | `linkedin-hook-writing` |
| General marketing images not tied to a post (blog hero, OG image, product mockup, ad creative, image editing or compression) | `marketing-image-generation` |
| Interactive 2D/3D canvas graphics | `web-graphics-engine` |

Boundary with `marketing-image-generation`: this skill owns the **post-pairing** decision (which
route fits this post, then execute it). That skill owns general-purpose image production and
model-specific prompt syntax. If the user wants an image but no post is involved, send them there.

## Modes

| Mode | Method | Best for |
|------|--------|----------|
| **A: HTML/CSS structured graphic** | Single self-contained HTML file with inline CSS, screenshot to export | Numbered steps, frameworks, comparisons, data tables, 7+ items, anything the user will revise |
| **B: Whiteboard infographic** | Hand-drawn marker-style image prompt, photographic medium | Workflows, tips, concepts, stories, a human/authored tone |
| **C: Branded infographic** | Flat editorial image prompt in brand colours | Professional/polished posts, data-led posts, evergreen reference content |
| **D: Auto-select** | Analyse the post and pick the mode | User says "you decide" |

Modes A and B/C are not three qualities of one thing. Mode A is deterministic, editable, and
reversible. Modes B and C are generative, one-shot, and not editable after generation. Choose on
that axis first, aesthetics second.

## Mode selection decision rules

Run these in order. First rule that fires wins.

1. **Data or comparison heavy?** The post contains a table, a side-by-side, multi-column data, or
   more than 6 items. → **Mode A.** Image generation becomes illegible past roughly 6 points; HTML
   scales to 10+ blocks without losing legibility.
2. **Structure must be exact?** The user will want to edit wording, reorder blocks, or match a
   framework precisely. → **Mode A.** Generated images cannot be revised.
3. **Conceptual or narrative?** The post teaches a concept, tells a story, recaps a workflow, or
   shares tips with no hard data. → **Mode B** (human tone) or **Mode C** (polished tone).
4. **No extractable structure at all?** A pure announcement, opinion, or reaction post with no
   points, steps, or numbers. → See "Fallback: nothing to recap" below. Do not force an
   infographic.
5. **Ambiguous?** → **Mode A**, then offer Mode B or C as a follow-up. Mode A costs nothing to
   produce and is reversible, so it is the safe default when the signal is weak.

Resolution of the original overlap: "numbered steps" appears in both the Mode A trigger and the
Mode B trigger. Rule 1 and Rule 2 settle it: numbered steps with data or with more than 6 items go
to Mode A; a short tip list of 3 to 6 items can go either way and defaults to A only if the user
will revise.

## Step 1. Read the post

Check the project for the most recent post file. If found, read it. If not, say:

> Paste the post you want a graphic for.

Wait for the post.

If `about-me.md` exists, read it for the author name, brand colours, and tagline before asking
anything. Say exactly what was pulled from it.

Then ask one question, offering the four modes. If an interactive question tool is available, use
this payload; otherwise ask the same question as plain text with the same four options.

```json
[
  {
    "question": "What type of graphic fits this post best?",
    "header": "Style",
    "multiSelect": false,
    "options": [
      {"label": "HTML/CSS graphic", "description": "Clean structured layout. Framework, comparison, steps, data. Fully editable, screenshot to export."},
      {"label": "Whiteboard infographic", "description": "Hand-drawn marker style on a whiteboard or notebook page. Recaps the post visually. Generated in Gemini."},
      {"label": "Branded infographic", "description": "Professional infographic using your brand colours. Recaps the post visually. Generated in Gemini."},
      {"label": "You decide", "description": "Analyse the post and pick the best format automatically"}
    ]
  }
]
```

If "You decide", run the mode selection rules above.

## Step 2. Extract the content

Both routes use the same extraction so the two modes stay interchangeable.

- **Headline**: the post's hook or main idea, shortened to 5 to 8 words.
- **Points**: 3 to 6 key points, steps, or takeaways, one short line each (maximum 10 words per
  line). If the post has more than 6, either drop to the strongest 6 for Modes B and C, or keep all
  of them in Mode A.
- **Numbers**: any stat, metric, or figure worth highlighting.
- **Footer**: author name (from `about-me.md` if available) plus a CTA or tagline.

Do not copy the full post text. Distil.

Word budget, all modes: headline 8 words maximum, each point 10 words maximum, and for Modes B and
C a hard ceiling of 40 words on the entire image. Mode A may carry more words because text is real
and crisp, but every element must still be large enough to read on a mobile screen.

## Mode A: HTML/CSS structured graphic

Design constraints:

- **1080 x 1350 pixels** (4:5). This is the tallest standard aspect that displays fully in the
  LinkedIn feed and matches the portrait carousel document spec. For a square in-feed preview
  instead, use **1080 x 1080**. Offer both; default to 4:5.
- Dark background (`#1a1a2e`) when no brand palette is known, with high-contrast light text. If the
  user's brand palette is light, use it and invert the text colour rules: dark text on the light
  background. Never put light text on a light brand colour.
- Clean sans-serif font (Inter, system-ui).
- One accent colour for highlights and dividers only.
- 40px minimum padding on all sides.
- No stock photo backgrounds.
- Let the post content dictate how many sections the graphic has. 3 steps = 3 blocks. 10 tips = 10
  blocks. The constraint is legibility, not a fixed number.

Produce a single self-contained HTML file with inline CSS. Include the viewport meta tag. A
starting scaffold is in `templates/structured-graphic.html`; fill in the extracted content and
extend the block list to match the post.

Save the HTML file, then export:

> Open the HTML in your browser and screenshot it.

If an automated capture route is available in this environment (`browser-screenshot-capture`), offer
to export the PNG directly instead of asking the user to screenshot by hand. Hand-screenshot stays
the fallback.

## Mode B: Whiteboard infographic prompt

Output the complete prompt in a code block. Fill in the content sections from Step 2.

```
Generate a single image of a physical, hand-drawn infographic on a large whiteboard or notebook page.

Crucial Style Instructions (Read First):
Medium: The image must look like a photograph of a real whiteboard or large paper notepad.
Texture: All elements must look created by hand using colored marker pens (black, blue, red, green) and highlighters (yellow/orange). Lines should be slightly imperfect, wobbly, and have the texture of ink on a surface.
No Digital Fonts: All text, headings, and bullet points must appear handwritten or hand-printed in marker pen.

Layout: Structure the 1080x1350 image as follows:

TITLE (large, bold marker, top of page):
[Insert headline from the post]

CONTENT (hand-drawn sections with marker pen):
[Insert 3 to 6 key points, each as a short hand-written line with a bullet, number, or small icon drawn next to it]

[If there are stats or numbers, draw them large with a circle or box around them]

Use multi-colored markers for emphasis. Keep text large and legible. Make everything look hand-drawn with slight imperfections. Make it look like a photograph of an actual notebook page.

Always include the handwritten text "[Author name from about-me.md] | Repost" at the bottom of the image, in the same hand-drawn marker style.
```

## Mode C: Branded infographic prompt

Ask the user for brand colours if not already known. If `about-me.md` exists, check there first.

```
Generate a professional infographic image at 1080x1350 pixels.

Style: Clean, modern, editorial. Flat design with sharp edges and strong typography. No 3D effects, no gradients, no stock photos.

Colour palette:
- Background: [primary brand colour or dark neutral]
- Text: [white or high-contrast colour]
- Accent: [secondary brand colour]

Layout:
HEADLINE (top, large bold text):
[Insert headline from the post]

BODY (structured sections, each with an icon or number):
[Insert 3 to 6 key points as short lines, each with a visual marker: numbered circle, checkmark, or simple icon]

[If there are stats, display them as large feature numbers with a label underneath]

FOOTER:
[Author name from about-me.md] | [CTA or tagline if appropriate]

Keep text large and scannable. Maximum 40 words on the entire image. No decorative borders. No watermarks. No logos unless the user provides one.
```

After Mode B or C, tell the user:

> Paste this into Gemini or your image generator. The prompt is ready to go.

The prompts are tuned for Gemini, which is what the original technique targeted. They work with
other image models unchanged because the style instructions describe medium and texture rather than
model-specific syntax. If the user is on Midjourney, DALL-E, Flux, or Ideogram and wants
model-specific prompt syntax, hand off to `marketing-image-generation`.

## Fallback: nothing to recap

If the post has no points, steps, framework, or numbers, say so plainly instead of forcing an
infographic. Offer one of:

- **Minimal quote card** (Mode A, one-block variant): the post's strongest single line set large on
  a branded background, footer only. Valid when the post has one quotable line even without
  structure.
- **Hand off to `marketing-image-generation`** for an illustrative or conceptual image that does not
  recap the post.

Do not silently produce an abstract illustration. The rule that the graphic must recap the post is
the skill's core promise, and a post with nothing to recap breaks it.

## After either route

Say:

> Graphic ready. Say "score my post" when you want feedback before publishing.

That hands off to `linkedin-post-scoring`, which scores against the author's real performance data.

## Footer contract (all modes)

Standardise the footer so the modes are interchangeable:

- Left element: author name, from `about-me.md` if present, otherwise ask once.
- Right element: a CTA or tagline. Mode B's default CTA is "Repost" (renders handwritten). Mode C
  takes the user's tagline, or "Repost" if none is known.
- Never invent an author name. If none is available, use a placeholder and flag it.

## Rules

- Always read the post before designing. The graphic must recap the post content, not illustrate an
  abstract concept.
- Mode A must be a single self-contained HTML file with inline CSS.
- Mode B and C prompts must be fully self-contained. The user pastes them cold into an image model
  and gets the graphic.
- Extract and distil the post content. No copying the full post text.
- Mode B: always hand-drawn marker look, imperfect lines, coloured pens, notebook or whiteboard
  texture.
- Mode C: always clean, flat, modern, in the user's brand colours.
- Never use em dashes in any output. This is a corpus-wide convention across the LinkedIn skill
  family; it applies to the graphic text, the prompts, and every sentence this skill writes.
- British English throughout.

## Confidence and unverified claims

- **High confidence.** Mode A build spec, both prompt templates, the extraction fields, the footer
  contract, and the mode-selection rules. These are carried verbatim or near-verbatim from the
  validated source technique and are internally coherent.
- **Medium confidence.** Canvas dimensions. 1080x1350 (4:5) and 1080x1080 (1:1) are the standard
  tall and square social feed sizes and are consistent with the dimension table in
  `marketing-image-generation`. The original source used 1200x1400 for Mode A, which is not a
  standard aspect and is not documented anywhere in the sibling set; it was dropped here in favour
  of 1080x1350 for that reason. Exact in-feed cropping behaviour on specific LinkedIn surfaces is
  not verified from primary documentation and is asserted only as a design preference, not a fact.
- **Medium confidence.** The claim that image generation becomes illegible past roughly 6 points.
  It is a practical rule of thumb consistent with the 40-word ceiling in the source's Mode C
  prompt, not a measured result. Treat it as a heuristic.
- **Low confidence / unverified.** That Gemini specifically is the best target model for these
  prompts. The source technique names Gemini, so that target is preserved, but no benchmarking was
  done. The prompts are written to be model-agnostic.
- **Not verified.** `about-me.md` and a "most recent post file" are assumed to exist in the project
  by convention. Neither was present when this skill was consolidated. Both code paths degrade
  gracefully: if absent, ask for the post and the author name directly.

## Related work

- `linkedin-content` writes the posts this skill turns into graphics.
- `linkedin-post-scoring` scores the post before publishing; the closing line hands off to it.
- `linkedin-profile-optimization` owns banner and profile visuals, not post visuals.
- `marketing-image-generation` owns general image production and model-specific prompt syntax.
- `browser-screenshot-capture` can automate the Mode A PNG export.
