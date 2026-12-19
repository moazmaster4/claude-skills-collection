---
name: brand-voice-profiling
description: >
  Build a durable, reusable voice profile for a real person or brand from a short interview plus 3
  to 5 sample pieces of their writing. Works for any format: LinkedIn posts, newsletters, essays,
  emails, blog posts, tweets, or any other published writing. Use whenever the user says "build my
  voice", "learn my voice", "train on my writing", "train on my posts", "set up my content system",
  "onboard me", "I want Claude to sound like me", "analyze my writing style", "what's my voice",
  "make a voice profile", "capture my tone", or drops a batch of writing samples into chat at the
  start of a project. Also for first-time users who need a voice foundation before any drafting
  happens, and for rebuilding a profile after a rebrand or deliberate style change. Produces two
  files in the project root, about-me.md and voice.md, that every later drafting skill reads. NOT
  for making a single reply sound human right now (use human-tone-response), NOT for de-AI-ifying an
  existing draft (use content-humanization).
license: MIT
version: 2.0.0
metadata:
  category: writing
  domain: brand-voice-profiling
  source-family: brand-voice-profiling
  members-merged:
    - voice-builder (Cowork project skill, claude-skills team)
  consolidated_from: [voice-builder]
  assets-vendored:
    # sample-content.md was recreated at consolidation; the member referenced a
    # file that did not exist in its own directory. See "Fixes applied at consolidation".
    - references/sample-content.md
  updated: 2026-09-21
---

# Brand Voice Profiling

Build a personalised voice profile inside a project from a short interview plus 3 to 5 sample
pieces of writing. The profile is a durable artifact: once it exists, every later drafting skill in
the project references it instead of guessing.

Two files, both in the project root:

1. **about-me.md** — who the user is, their audience, their topic pillars, their point of view.
2. **voice.md** — the integrated voice profile: how the voice writes *and* what the voice avoids,
   in one document.

## When to use

- The user explicitly asks: "build my voice", "learn my voice", "train on my writing",
  "I want Claude to sound like me", "set up my content system", "onboard me".
- The user **drops a batch of writing samples** into chat at the start of a project, with no other
  instruction. The samples themselves are the trigger.
- A new project is starting and no `voice.md` / `about-me.md` exist yet, while drafting is clearly
  coming.
- The user has rebranded, changed audience, or deliberately changed their style, and the old profile
  is now wrong.

## When NOT to use

| Don't use for… | Use instead |
|---|---|
| Making the assistant's **own next reply** sound like a real person in conversation | `human-tone-response` — that skill changes live composition via a self/mirror loop; it does not produce a reusable profile. |
| **De-AI-ifying an existing document or piece of copy** | `content-humanization` — that skill takes an artifact in and returns a less robotic artifact out. |
| **Line-editing** an existing draft for grammar, clarity, or style consistency | `copy-editing` |
| **Brand guidelines, visual identity, tone-of-mouth style guides** as a design-system document | `brand-guidelines-management` |
| Defining **brand positioning, ICP, or messaging hierarchy** for a company | `product-marketing-gtm` — this skill captures *how* one voice writes, not *what* a company sells. |
| **Content strategy** — what topics to cover, what calendar to run | `content-strategy` |
| Actually **writing the post / article / newsletter** once the profile exists | `longform-content-production`, `linkedin-content`, `social-content-creation` — this skill hands off and stops. |

**Hard scope line:** this skill produces a *profile artifact*, never finished content. It ends at
Step 6 with a handoff. If the user wants drafting, that is a sibling skill and the profile is its
input.

## Fixes applied at consolidation

Three defects in the member skill were corrected. They change behavior, so they are recorded here
rather than buried:

1. **Broken asset reference (high severity).** The member's Step 3 told users to type "use samples"
   to load `references/sample-content.md`, but **no such file existed** in the member directory —
   the fallback path was dead and would have failed at exactly the moment the user needed it. A real
   starter set has been written to `references/sample-content.md` in this consolidated skill: five
   pieces in one consistent voice, plus a calibration section listing the patterns a correct profile
   should detect. If you load it, tell the user it is a composite fictional author ("Marta
   Oyelaran") and that they can swap in their own writing later.
2. **Contradictory rule (high severity).** The member's Rules section contained both "Keep voice.md
   under 500 words" and "Do not produce an voice.md file." Read literally, the second forbids the
   skill's own Step 5 output. It is a garbled survival of a real rule: **do not produce a *separate*
   negative-signals file** — absence signals belong *inside* voice.md. The rule is restated below in
   that form.
3. **Absolute em-dash ban vs. the fidelity rule (medium severity).** The member banned em dashes in
   every output *and* every draft, while also stating "Work from what is in the samples. Do not
   invent patterns that are not there." If a user's samples use em dashes, the ban forces the
   profile to misrepresent the voice — the two rules cannot both hold. Resolution is below under
   *Decision rules*.

## CRITICAL: Auto-start behavior, scoped

**When the trigger is a voice-building request or a batch of dropped samples, go straight to Step 1.
Your next message is the interview questions. Nothing else.**

Do NOT: summarize this skill; describe what files it creates; explain how it works; say "here's what
this skill contains"; ask if the user wants to run it; confirm installation; or offer options like
"want me to run this now?"

Do THIS: go to Step 1 and send the interview questions as your first and only response.

**But scope it.** The member version fired on *any* load, including a read-only lookup of how the
skill works. That misfires whenever the skill is loaded for reference, and a misfire costs the user
an unsolicited interview. Auto-start fires **only** when the user's message is itself a
voice-building request or a sample drop. If this skill is loaded for any other reason, answer the
question asked and do not start the interview.

## Step 1. Run the About Me interview

Prefer the **AskUserQuestion tool** if your runtime exposes it — it renders as an interactive form,
which is a better experience than typing answers into chat. AskUserQuestion accepts a maximum of 4
questions per call, so send two calls: Batch 1, wait for answers, then Batch 2.

**Fallback if the tool is unavailable:** the member hard-required AskUserQuestion and told you never
to type the questions as chat text. In a runtime without that tool, obeying that instruction
deadlocks the skill. Fall back to sending **all six questions in a single chat message** (never
drip them one at a time), then proceed identically. Note in your head that the experience is worse,
not that the user did something wrong.

### Batch 1 (your very first action, no text before it)

```json
[
  {
    "question": "What is your name and what do you do?",
    "header": "About you",
    "multiSelect": false,
    "options": [
      {"label": "Founder", "description": "I run my own company or consultancy"},
      {"label": "Marketing lead", "description": "I lead marketing at a company"},
      {"label": "Creator", "description": "I create content as my main thing"},
      {"label": "Sales leader", "description": "I lead a sales team or run BD"}
    ]
  },
  {
    "question": "Who are you writing for?",
    "header": "Audience",
    "multiSelect": false,
    "options": [
      {"label": "Founders and CEOs", "description": "Decision makers running companies"},
      {"label": "Marketers", "description": "Marketing professionals at any level"},
      {"label": "Job seekers", "description": "People looking for their next role"},
      {"label": "Other professionals", "description": "A different group entirely"}
    ]
  },
  {
    "question": "What are the 3 to 5 topics you want to be known for?",
    "header": "Topics",
    "multiSelect": true,
    "options": [
      {"label": "AI and automation", "description": "How AI tools change work"},
      {"label": "Marketing", "description": "Strategy, content, growth"},
      {"label": "Leadership", "description": "Management, hiring, culture"},
      {"label": "Personal brand", "description": "Building an audience and reputation"}
    ]
  },
  {
    "question": "What is your point of view on your industry, the thing you believe that others do not?",
    "header": "Hot take",
    "multiSelect": false,
    "options": [
      {"label": "Most advice is wrong", "description": "The consensus in your industry is broken"},
      {"label": "People overcomplicate it", "description": "The answer is simpler than people think"},
      {"label": "A big shift is coming", "description": "Something is about to change and most people are not ready"}
    ]
  }
]
```

### Batch 2 (send immediately after Batch 1 answers return, no commentary between)

```json
[
  {
    "question": "What is the one thing you want people to think when they see your name?",
    "header": "Brand promise",
    "multiSelect": false,
    "options": [
      {"label": "This person is practical", "description": "They give me things I use immediately"},
      {"label": "This person is honest", "description": "They tell me what others will not"},
      {"label": "This person is ahead", "description": "They see what is coming before everyone else"}
    ]
  },
  {
    "question": "What is one thing you refuse to write about?",
    "header": "Off limits",
    "multiSelect": false,
    "options": [
      {"label": "Politics", "description": "No political takes, ever"},
      {"label": "Personal life", "description": "Keep it professional only"},
      {"label": "Competitors", "description": "No naming or shaming other people or brands"}
    ]
  }
]
```

The option labels are starting points, not a ceiling. If the user's real answer is not among them
(and it often is not for the "hot take" and "off limits" questions), take their free-text answer and
use it verbatim. After both batches, move to Step 2. If any answer is blank or skipped, ask that
specific question once more in chat, then move on.

## Step 2. Write about-me.md

Create `about-me.md` in the project root:

```
# About Me

## Name and role
[From question 1]

## Audience
[From question 2, expanded into 2 to 3 sentences on who the reader is]

## Topic pillars
[3 to 5 topics from question 3, one line each]

## Point of view
[From question 4, the contrarian or distinctive belief, written as a clear statement]

## Brand promise
[From question 5, the one thought the author wants to own in the reader's head]

## Off limits
[From question 6, topics or angles never to write about]
```

Keep it under 300 words. Every line should be something Claude would reference when writing. Do not
duplicate audience or topic content into voice.md later.

## Step 3. Ask for the samples

Say this, with sample content inside a plain code block (triple backticks, no language tag) so the
user can copy-paste exact formatting without losing line breaks or whitespace:

> Now paste 3 to 5 pieces of writing you want me to learn from. These can be LinkedIn posts,
> newsletter issues, essays, blog posts, emails, tweets, or any other writing you have published.
> They can be yours or someone whose voice you admire. One piece per message or all at once. If you
> do not have any samples ready, type "use samples" and I will load a starter set you can swap out
> later.

Wait for the user to paste. **Minimum 3 samples before moving to analysis.** If they paste fewer
than 3, ask for more — pattern detection on one or two samples produces confidence that the data
does not support.

If the user types "use samples", load `references/sample-content.md` from this skill folder. Tell
them the author the samples are from so they know what voice they are borrowing, and remind them
they can replace these with their own writing later.

## Step 4. Analyse the samples

Read every sample. Look for patterns across all of them, not individual quirks from one piece.
Extract:

**Voice signals**
- Average sentence length
- Paragraph rhythm (single line breaks, blank lines, staccato versus flowing)
- Hook or opening style (contrarian, question, data point, story, confession, observation)
- Point of view (first person, second person, observational)
- Tone (deadpan, warm, blunt, playful, clinical)
- Signature phrases or recurring words
- CTA or closing style

**Structural signals**
- Length range
- Lists versus prose
- How they open, how they close
- How they handle transitions

**Topic signals**
- Subjects that come up across multiple samples
- Who the audience appears to be
- What the author stands for

**Absence signals** — the highest-value and most-skipped category
- Words and punctuation consistently absent (for example, em dashes in 0 of 5 samples)
- Hook types the author never uses
- Tones the author never hits
- Structures the author avoids

Optional cross-check: the sibling skill `longform-content-production` ships a lexical voice analyzer
(`scripts/brand_voice_analyzer.py`) that counts formality/tone/perspective keywords. It is a crude
hardcoded heuristic, not a profiler, and it disagrees with sample-based judgment at short lengths —
treat it as a second opinion on voice drift, never as the source of the profile. Do not depend on
it; this skill stands alone without it.

## Step 5. Write voice.md

Create `voice.md` in the project root. This is a single integrated profile covering both how the
voice writes and what the voice avoids. **One file** — do not produce a separate negative-signals
file; the absence signals live inside this document.

```
# Voice Profile

## Who I sound like
[2 to 3 sentences describing the overall voice in plain language]

## Tone
[3 to 5 attributes the voice consistently hits, followed by 1 to 2 tones the voice never hits, drawn from gaps in the samples]

## Sentence rhythm
[Average length, pacing, paragraph structure. Include avoidance patterns: e.g. never staccato fragments, never tricolons, no sentences over 25 words]

## Hook patterns
[3 to 5 hook types observed, with one example each from the samples. Note any hook types absent across all samples, e.g. never rhetorical questions, never "imagine a world where"]

## How I open
[1 to 2 sentences. Note opening moves the voice avoids if a clear pattern of avoidance exists across samples]

## How I close
[1 to 2 sentences, include CTA style. Note closing moves the voice avoids, e.g. never motivational summaries, never "in conclusion"]

## Signature phrases
[Recurring words or phrases from the samples]

## Off-limits
[Words, punctuation, or constructions absent from every sample. Only list items the samples clearly avoid. Examples: no em dashes (0 of 5 samples), no hashtags, no corporate jargon by name]

## What this voice never does
[3 to 5 specific behaviours drawn from gaps in the samples. Be specific. If the samples never use the "not X, but Y" construction, list it. If they avoid a specific vocabulary set, name the words]
```

Fill every section from the actual samples. No generic filler. If a pattern is not present, say so.
Do not duplicate audience or topic pillars from about-me.md.

**Off-limits and What this voice never does are drawn from observation, not from a generic
banned-words template.** Every item must be backed by absence across the samples. "0 of 5 samples
contained an em dash" is evidence; "em dashes are bad writing" is not.

## Step 6. Confirm and hand off

Tell the user:

> Your voice profile is built. Two files are now in your project: about-me.md and voice.md. Every
> time you work in this project, I will reference both automatically. You can open and edit either
> file anytime.
>
> You are ready to go. Here is what you can do next:
>
> - Say "write a post" to draft a LinkedIn post in your voice
> - Say "write my newsletter" to draft an issue in your voice
> - Say "write an article" to draft a long-form piece in your voice
> - Say "score my post" to get feedback on a draft
> - Say "make this sound human" to de-AI a draft that went flat
>
> Each of those is a separate skill, and each reads these two files. Pick one and go.

Do not offer to write the content yourself from inside this skill. The profile is the deliverable.

## Decision rules — resolving conflicts in the source

- **Sample fidelity beats every default, including defaults stated as absolutes.** The member
  carried two hardcoded defaults — an em-dash ban and British English — that could contradict the
  samples. Resolution:
  - **Em dashes:** default to *avoiding* them in the profile documents and in drafts, because em
    dashes are a well-known AI-writing tell and a default-avoid is the safer prior. **But record
    their actual presence as a voice signal**, and if the samples use them consistently, the
    profile must say so and later drafting must follow the samples, not the default. The default
    yields to the evidence; the evidence is never deleted to fit the default.
  - **Spelling variety:** match the samples' variety (American, British, or other). Where the
    samples are indeterminate, match the spelling the user used in their interview answers, and note
    the indeterminacy in voice.md rather than silently picking one.
- **Samples contradict each other** → note the contradiction in voice.md rather than smoothing it
  over. A profile that hides a real inconsistency will produce drafts the user cannot explain.
- **Fewer than 3 samples** → ask for more. Do not proceed on 1–2 samples and present a confident
  profile.
- **"Use samples" and real samples both arrive** → the real samples win. The starter set exists to
  unblock, not to mix into a real profile.
- **Interview answer is not among the option labels** → take the free text verbatim. The options are
  a convenience, not a constraint, and forcing a wrong label into about-me.md corrupts every later
  draft.
- **User asks for a brand voice, not a personal one** → run the same workflow; about-me.md becomes
  the brand's identity, and sample pieces are the brand's published writing. Note in about-me.md
  that it is a brand profile.

## Rules

- When this skill triggers on a voice-building request or sample drop, go straight to Step 1. No
  summary, no explanation, no preamble. When it is loaded for any other reason, do not auto-start.
- Always output sample content inside a plain code block (triple backticks, no language tag) so the
  user can copy-paste without losing line breaks or whitespace.
- Work from what is in the samples. Do not invent patterns that are not there.
- Minimum 3 samples for pattern detection. Ask for more if fewer than 3.
- If samples contradict each other, note the contradiction in voice.md rather than smoothing it over.
- Keep about-me.md under 300 words.
- Keep voice.md under 500 words.
- Never invent metadata, quotes, or dates for the profile. If a field cannot be filled from the
  samples, say so in that field.
- Do not produce a separate negative-signals file. Absence signals live inside voice.md.

## Confidence & unverified claims

- **High** — the six-step flow, the interview question set, the four signal categories (voice /
  structural / topic / absence), the about-me.md and voice.md structures, and the sibling
  boundaries. Internally consistent after the fixes above, and the boundary claims match what the
  merged sibling skills (`human-tone-response`, `content-humanization`) actually declare.
- **Medium** — the absence-signals method itself. Counting what never appears across 3–5 short
  samples is genuinely informative and is the member's most valuable contribution, but absence is
  weaker evidence than presence: with only 3 samples, a pattern can be absent by chance. Treat
  off-limits items as strong hints and let drafting skills confirm them against user feedback rather
  than treating them as hard rules.
- **Medium** — the interview option labels (Founder / Marketing lead / Creator / Sales leader, and
  the audience, topic, hot-take, brand-promise, off-limits sets). They are a reasonable starting
  taxonomy, not a validated one, and they skew toward a personal-brand creator audience. Enterprise
  or technical users will frequently fall outside them; the decision rule above handles that.
- **Low / unverified** — the claim that em dashes are a reliable AI-writing tell. The default-avoid
  posture is retained because it is the safer prior and it is the member's original intent, but the
  underlying signal was not verified against any corpus at consolidation time, which is exactly why
  it yields to sample evidence rather than overriding it.
- **Low** — the optional `brand_voice_analyzer.py` cross-check from `longform-content-production`.
  Its keyword lists are tiny, it reports a raw max as "dominant", and it was observed giving
  confident readings on 24-word inputs. It is mentioned as a second opinion with an explicit
  do-not-depend-on-it warning, not as part of the method.
- **Explicitly not claimed** — this skill does not verify that the profile will produce content the
  user likes. It produces an accurate description of how the samples read. Whether the user *wants*
  to sound that way is a separate question, and the Step 6 handoff leaves it to them.
