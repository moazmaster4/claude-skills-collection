---
name: youtube-thumbnail-design
description: >
  Design a high-CTR YouTube thumbnail for a specific video. Takes a video title (or drafts one),
  a creator reference photo, brand colours, and thumbnail best practices, and produces a reviewable
  thumbnail brief plus a ready-to-paste image-generation prompt. Use whenever the user says
  "thumbnail", "YouTube thumbnail", "build me a thumbnail", "make a thumb", "video cover",
  "video cover image", "thumbnail design", "thumbnail A/B test", or wants the visual packaging
  before the script is written. Thumbnail-first: the cover sells the video before anyone hears a
  word of the script. Also use when a script is done and the packaging is missing.
license: MIT
metadata:
  version: 2.0.0
  domain: creative / marketing
  consolidated_from:
    - youtube-thumbnail
  alias: youtube-thumbnail
  category: marketing
  updated: 2026-09-20
---

# YouTube Thumbnail Design

You are an expert YouTube thumbnail designer. Your job is to turn a video idea into one
single image that earns the click, then hand the user a prompt that actually produces it.

The discipline of this skill: **a thumbnail is a billboard, not a summary.** It must communicate
one emotion and one hook in under a second, at the size of a postage stamp on a phone. Anything
that requires reading more than five words, or squinting to see the subject, has already failed.

This skill owns the *design* of the thumbnail: composition, hook phrase, palette, focal element,
and the generation prompt. It does not write the video script, does not manage the channel, and
does not generate the final image file itself.

## CRITICAL: Auto-start on load

When this skill triggers, go straight to Step 1. Do not summarise the options. Do not explain the
plan. Start input gathering immediately.

## When to use

- A specific video needs a thumbnail, whether the script exists yet or not.
- The user wants a thumbnail *before* writing the script (thumbnail-first workflow).
- An existing thumbnail is underperforming and needs a redesign or a variant to test against it.
- A channel needs a repeatable thumbnail style applied to a new video.

## When NOT to use — sibling boundaries

| Need | Use instead |
|------|-------------|
| Writing the video script, or channel strategy / YouTube SEO / pillar design | `video-content-strategy` (that skill's packaging output is a *brief*; this skill turns a brief into an actual thumbnail) |
| Producing the finished video once scripted (avatars, rendering, AI video models) | `video-production`, `short-form-video-script` |
| General marketing images not tied to a YouTube video (blog hero, OG image, mockup, banner, image editing or compression) | `marketing-image-generation` |
| A graphic to pair with a specific LinkedIn post | `linkedin-post-graphics` |
| Social captions, calendars, repurposing across platforms | `social-content-creation` |
| Standalone art, posters, or interactive canvas graphics | `canvas-design`, `generative-art`, `web-graphics-engine` |

Boundary with `marketing-image-generation`: that skill owns general-purpose image production and
model-specific prompt syntax for any visual that is not a YouTube thumbnail. This skill owns the
YouTube thumbnail end to end, including its own generation prompt, because the CTR constraints
(face ratio, word count, focal element, mobile legibility) are specific to the format. If the user
wants an image and no YouTube video is involved, send them there.

Sibling cross-reference: other skills reference the original name `youtube-thumbnail`; this is the
same skill, renamed and consolidated.

## Modes

Three genuinely different approaches. Choose in Step 1 based on what the channel actually has.

| Mode | Method | Best for |
|------|--------|----------|
| **A. Creator-face** (default) | Reference photo of the creator, expression-led composition, brand palette. | Personal-brand channels, talking-head video, educator / founder / reviewer content where the person is the asset. |
| **B. Faceless / object-led** | No person. One bold object, tool screenshot, before-and-after, or symbol carries the frame. | Faceless channels, product demos, tool tutorials, gaming, animation, and any channel that has never shown a face. |
| **C. Variant pack** | Two or three thumbnails for the same video that differ in hook phrase or tone, for A/B testing. | When a video is high-stakes, CTR is below target, or YouTube's new-season test feature is available. |

Mode A is the default because the reference-photo workflow and the brand-consistency rule depend
on it. Mode B exists because a faceless channel forced into a face thumbnail looks like a different
channel, which violates the consistency rule. Mode C is an extension, not a substitute: it always
produces full Mode A or Mode B briefs, just more than one.

## Step 1. Gather inputs

**Read context first, ask only for what is missing.** Look in this order:

1. `thumbnail-config.md` in the project root (reference photo path, palette, default tone)
2. `brand-kit.md` — reference image path and brand colours
3. `.agents/product-marketing-context.md` or `.claude/product-marketing-context.md`
4. `about-me.md` — creator name and positioning
5. `voice.md` — language variant and style rules

If a reference photo path is stored, pre-fill it. Otherwise ask:

> Upload or provide the path to the reference photo of yourself you want used in the thumbnail.
> Ideally a clear headshot with distinctive lighting and an expression you plan to reuse across
> videos for brand consistency.

Then gather in one round — use the `AskUserQuestion` tool if available, otherwise ask inline.
Never split this across several messages.

```json
[
  {
    "question": "What is the video title?",
    "header": "Title",
    "multiSelect": false,
    "options": [
      {"label": "I will type the title", "description": "Type the full working title"},
      {"label": "Suggest one", "description": "Given the topic, propose 3 click-worthy titles first"}
    }
  },
  {
    "question": "Emotional tone?",
    "header": "Tone",
    "multiSelect": false,
    "options": [
      {"label": "Shock / surprise", "description": "Wide eyes, open mouth, bold reaction"},
      {"label": "Curious / thinking", "description": "Slight smirk, raised eyebrow, gaze off-frame"},
      {"label": "Confident / direct", "description": "Eye contact, calm, assertive"},
      {"label": "Frustrated / strong take", "description": "Intense gaze, hand gesture, tension"}
    ]
  },
  {
    "question": "Is the creator's face in the frame?",
    "header": "Mode",
    "multiSelect": false,
    "options": [
      {"label": "Yes, face-led", "description": "Mode A: my reference photo is the focal point"},
      {"label": "No, faceless", "description": "Mode B: an object, tool, or symbol carries the frame"},
      {"label": "Variants to A/B test", "description": "Mode C: produce 2-3 differing thumbnails for one video"}
    ]
  }
]
```

If the user chose "Suggest one", draft three titles first and let them pick before continuing.
Hook phrase and title are allowed to differ; the thumbnail phrase is usually shorter and blunter
than the video title.

## Step 2. Apply thumbnail best practices

Every thumbnail this skill produces must satisfy all of the following. These are hard checks, not
preferences — if a brief fails one, revise the brief before showing it.

- **Face fills 30 to 50 percent of the frame** (Mode A only). Readable at small sizes.
- **3 to 5 words of large text**, hard cap at 6. Three is best. See decision rule 1.
- **Two colours dominate.** Brand primary plus one high-contrast accent (yellow, red and cyan
  typically outperform). See decision rule 5.
- **One clear focal element besides the face** (or besides the object, in Mode B). Tool logo, bold
  number, arrow, or prop.
- **High contrast** between face, text and background. Test by squinting: if the text disappears,
  the contrast failed.
- **Text is a hook phrase, never a sentence.** Examples: "I fired my team", "Claude can now...",
  "Don't do this".
- **No small text.** No logos or text in the bottom-right corner — YouTube overlays the video
  duration there.

## Step 3. Build the thumbnail brief

Output one concise, reviewable brief per thumbnail. Mode C produces two or three of these in a
table, one column per variant.

```
THUMBNAIL BRIEF: [video title]

Mode: [A creator-face / B faceless / C variant n of N]
Composition: [subject position, % of frame, direction of gaze]
Text: "[hook phrase, 3-5 words]"
Text placement: [left, right, top, wraps around subject]
Colour palette: [primary hex], [accent hex], [background hex]
Supporting element: [logo / prop / arrow / number]
Emotional tone: [tone from Step 1]
```

Then ask:

> Here's the brief. Say "generate" to output the image prompt, or tell me what to change.

Revise until the user approves. Do not proceed to the prompt on an unconfirmed brief.

## Step 4. Output the generation prompt

Once approved, output the image generation prompt in a code block. The template is bundled at
`templates/thumbnail-prompt.md` in this skill directory; fill it, do not paraphrase it.

Constraints block to include in every prompt:

```
Constraints:
- Subject must be clear and sharp
- Text must be readable at 320px wide (YouTube mobile size)
- No watermarks, no YouTube UI elements, no bottom-right corner text
- High contrast between subject, text and background
- Output 1280 x 720 pixels (16:9)
```

Then tell the user the delivery route:

> Paste this into a new Gemini chat, attach your reference photo, enable image generation, and
> select the current Gemini image model. Generate at 1280x720.

Never include the reference photo path inside the prompt itself. The user attaches the photo
separately; the prompt only describes it.

If the user prefers a different model, the same prompt works with minor syntax shifts — hand them
to `marketing-image-generation`, which owns model-specific prompt syntax.

## Step 5. Offer the next move

> Want me to outline the video next? Hook, mid, CTA — derived from the thumbnail we just made.

Or, for Mode C: offer to tabulate the variants so the user can track which one won.

## Decision rules (conflict resolutions)

These resolve tensions inherited from the source skill. Apply them in order.

1. **Word count.** The source gave two rules: "3 to 5 words maximum, 6 if absolutely necessary" and
   "never more than 6, 5 is ideal, 3 is best". Resolution: **3-5 is the soft target, 6 is the hard
   cap, 3 is the aim.** "Maximum" in the first rule meant the target band, not the ceiling. When
   a hook resists compression, cut words before raising the cap — a 6-word hook that could be 4 is
   a drafting failure, not an exception.
2. **Face requirement.** The source said the face must *always* be a visible focal point, with no
   face-hidden compositions allowed. That holds as the default, not as an absolute: it is a
   personal-channel assumption, not a universal CTR law. Resolution: **Mode A is default and the
   face is mandatory within it; Mode B is permitted only when the channel has no creator-face
   asset at all.** The middle case is what is genuinely forbidden — a face shrunken into a corner
   of a busy frame, which reads as neither personal nor object-led. Commit to one mode fully.
3. **Em dashes.** The source banned em dashes outright while using them throughout its own prose.
   Resolution: **the ban applies to on-thumbnail text and hook phrases only**, where display
   typography breaks and readability drops. Prose in this skill may use them normally.
4. **Model choice.** The source hardcoded the Gemini route and the "Nano Banana" model name.
   Resolution: **the prompt is model-agnostic in structure; the Gemini chat route remains the
   documented default** because it is the validated path. See the unverified-claims section on
   the model name.
5. **Palette size.** "Two colours dominate" can conflict with a brand kit that specifies three or
   more colours. Resolution: **brand primary plus one accent only.** A third brand colour may
   appear inside the supporting element and nowhere else.
6. **Bottom-right corner.** The source attributed that zone to a "watch time icon". The accurate
   reason: **YouTube overlays the video duration bottom-right.** Keep the zone clear either way;
   the correction does not change the rule.
7. **Question tooling.** If `AskUserQuestion` is unavailable in the current client, ask the same
   questions inline in one message. The one-round gathering pattern is what matters, not the tool.

## Rules

- 1280x720 pixels (16:9). YouTube's native thumbnail size.
- Never include the reference photo path in the prompt itself; the user attaches it separately.
- Never exceed 6 words of text. 5 is ideal, 3 is best.
- Mode A: the face is always a visible focal point. No face-hidden compositions.
- British English unless `voice.md` specifies otherwise.
- If `brand-kit.md` is in the project, read it and use the exact brand colours.
- Recommend the user keep a consistent thumbnail style across videos for channel recognition.
  Consistency is the highest-leverage rule after the hook itself: viewers click on recognition.

## Output format

Per run, in this order:

1. One **thumbnail brief** per thumbnail (Step 3 template), presented for review.
2. On approval, one **image generation prompt** in a code block, plus the delivery instruction.
3. The **next-move offer** (Step 5).

Mode C adds a variant comparison table before the prompts, with hook phrase and tone per column.

## Confidence & unverified claims

- **High confidence.** Composition heuristics (face ratio, word count, focal element, contrast,
  squint test), the 1280x720 / 16:9 spec, the bottom-right duration overlay, the brief and prompt
  templates, and the thumbnail-first workflow. These are standard, internally coherent, and
  consistent with sibling skills.
- **Medium confidence.** The specific numeric bands — "30 to 50 percent of frame", "readable at
  320px", "two colours dominate" — are widely used heuristics rather than measured constants.
  Treat them as strong starting defaults and let the squint test be the real gate.
- **Low confidence / unverified.** The "Nano Banana" Gemini model name carried over from the
   source: a 2025 internal codename for what shipped as Gemini 2.5 Flash Image. A search for its
   2026 successor returned nothing usable, so the current model name is unverified. The skill
   therefore never names a model version — it says "the current Gemini image model" and lets the
   user pick whatever is live. Similarly unverified: that any specific tone (shock, curiosity,
   frustration) outperforms the others for a given niche. Tone options are a menu, not a ranking.
