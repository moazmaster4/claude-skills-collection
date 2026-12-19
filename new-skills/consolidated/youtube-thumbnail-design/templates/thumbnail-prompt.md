# Thumbnail Generation Prompt Template

Fill every bracketed field from the approved thumbnail brief. Do not paraphrase the section
headings; the image model uses them as structure. Never insert the reference photo's file path
here — the user attaches the photo to the chat separately, and this prompt only describes it.

For Mode B (faceless), delete the "Reference photo" and expression lines and describe the object
instead. For Mode C, emit one filled copy of this template per variant.

---

```
Using the attached reference photo of me, generate a YouTube thumbnail at 1280 x 720 pixels (16:9).

Composition:
- Place me [left / right / centre] filling [30-50]% of the frame
- My expression: [tone details — e.g., shocked with wide eyes and open mouth]
- My gaze: [direction — e.g., looking directly at camera / looking off-frame toward the text]

Text:
- Display "[hook phrase]" in large bold sans-serif typography
- Text colour: [hex]
- Text outline: [colour, thickness for readability]
- Text placement: [specific area]

Colour palette:
- Primary: [hex]
- Accent: [hex]
- Background: [hex] — [describe treatment: flat, gradient, blurred scene, etc.]

Supporting element: [specific description of the supporting visual]

Constraints:
- Face must be clear and sharp
- Text must be readable at 320px wide (YouTube mobile size)
- No watermarks, no YouTube UI elements, no bottom-right corner text
- High contrast between face, text, and background
```

---

Delivery instruction to give the user alongside the prompt:

> Paste this into a new Gemini chat, attach your reference photo, enable image generation, and
> select the current Gemini image model. Generate at 1280x720.

The skill deliberately does not name a model version. "Nano Banana", the name carried over from
the source skill, was a 2025 codename and its current successor is unverified — see the
"Confidence & unverified claims" section of SKILL.md.
