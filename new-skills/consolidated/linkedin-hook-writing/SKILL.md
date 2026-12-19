---
name: linkedin-hook-writing
description: "Generate 6 clickbait-style LinkedIn hook variations for any topic. Use whenever the user says 'write me hooks', 'hook ideas', 'generate hooks', 'I need a hook for a post about...', 'LinkedIn hook', 'opening lines', or pastes a topic and asks for openers. Every hook is two lines: a 40-character opening line and a 40-character bold contrast line, built from six fixed angles (number-led, contrarian, personal transformation, authority steal, admission, future shock) with digits, 'How I'/'I' statements, and metrics. Fast output, no preamble, no explanation of what makes a good hook."
license: MIT
metadata:
  version: 2.0.0
  author: consolidated from hook-generator
  category: marketing
  merged_from:
    - hook-generator
  updated: 2026-09-17
---

# LinkedIn Hook Generator

## When to use / scope

Dispatch happens on the trigger phrases in the frontmatter description — "write me hooks", "hook ideas", "generate hooks", "I need a hook for a post about…", or a pasted topic asking for openers. This skill is deliberately narrow: **six two-line hooks on a topic, fast, no preamble.** It does not write full posts, does not advise on LinkedIn strategy, and does not explain hook theory unprompted.

For long-form or video script hooks, use `reels-script-writing` instead — its hook rules differ from this skill's on purpose (see the note at the bottom of this file).

## CRITICAL: Auto-start on load

When this skill triggers, go straight to Step 1. Do not summarise. Do not explain what makes a good hook.

## Step 1. Get the topic

If the user already pasted a topic in their message, use it and skip to Step 2.

Otherwise ask:

> What topic do you want hooks for?

Wait for the response.

## Step 2. Write 6 hook variations

Every hook has the same structure:

- **Line 1 (Opening)**: 40 characters maximum. No questions. States something unexpected, specific, or punchy.
- **Line 2 (Contrast)**: 40 characters maximum. Contradicts, reframes, or undercuts the opening.

Every variation must:

- Include at least one "How I" or "I" statement across the two lines
- Include a digit or metric where possible
- Follow clickbait principles: tension, curiosity gap, stakes

Produce 6 variations covering these fixed angles — the same six, in the same order, every time:

1. **Number-led**: Lead with a specific number or metric
2. **Contrarian**: State a belief then flip it
3. **Personal transformation**: Before vs after with a digit
4. **Authority steal**: Reference a name, tool, or brand
5. **Admission**: Confess a mistake or loss
6. **Future shock**: A prediction or "X is about to change"

## Step 3. Output format

```
HOOKS for [topic]

1. [Number-led]
[Line 1]
[Line 2]

2. [Contrarian]
[Line 1]
[Line 2]

3. [Personal transformation]
[Line 1]
[Line 2]

4. [Authority steal]
[Line 1]
[Line 2]

5. [Admission]
[Line 1]
[Line 2]

6. [Future shock]
[Line 1]
[Line 2]
```

## Step 4. Offer the next move

Ask:

> Want me to build one of these into a full post? Give me the hook number and I'll draft the post around it.

Then, if the user picks a number, expand that hook into a full LinkedIn post in the same voice — keep the chosen hook as the opening two lines, do not rewrite it.

## Rules

- **40 characters maximum per line. Count them.** This constraint is the discipline that makes the format work; a 45-character line is a failed line, not a near-miss.
- No questions in the opening line.
- No em dashes.
- No filler words. Every word earns its place.
- Prefer digits over spelled numbers (3, not three).
- Never hedge. A weak hook is worse than no hook.

## Spelling and voice

Default: **British English** (organise, behaviour, realised).

Override conditions, in order of precedence:
1. If the user has already written in American English in the same conversation, match American English.
2. If a brand voice file is available and specifies a locale, follow it.
3. Otherwise British English, and do not mention the choice unless asked.

Do not mix spellings within one set of six hooks.

---

## Notes on what changed in this consolidation

- The original referenced an external `voice.md` file for the spelling override. No such file exists in the environment, so the override rule above is now self-contained and falls back cleanly.
- The original handed post expansion off to an external `post-formatter` skill, which is not present. Expansion now happens inside this skill (Step 4).

## Cross-skill note: why these hook rules differ from reels-script-writing

`reels-script-writing` permits rhetorical questions in openers and measures hooks in seconds of retention. This skill bans questions in line 1 and measures in characters. **Both are right for their medium.** A LinkedIn hook is read in a feed beside competing text, where a question opener reads as engagement bait; a short-form video hook is spoken, where a spoken question creates an immediate open loop. Do not import one skill's constraint into the other.

## Confidence & unverified claims

- **The 40-character-per-line limit** is a formatting constraint from the source skill, not a measured optimum for LinkedIn engagement. LinkedIn does not hard-wrap at 40 characters. Treat it as a deliberate creative constraint that forces compression — effective, but not a platform rule. *(medium confidence)*
- **The six angles** are a practitioner's taxonomy covering the common hook patterns; it is not exhaustive and different creators use different lists. Reliable as a starting set. *(medium)*
- **"Clickbait principles: tension, curiosity gap, stakes"** is widely accepted copywriting practice; the term "clickbait" is used here for the pattern, not for misleading content. Hooks must be true — a hook the post does not deliver costs trust. *(high as an ethics rule, medium as an effectiveness claim)*
- **British English as the default** is an artifact of the source skill's author, not a recommendation. Match the user's established voice; never impose a locale on an American-English brand. *(high — this is a rule, not a claim)*
- No engagement statistics are claimed anywhere in this skill — the format is unvalidated by data in the source material. *(high — stated as an absence)*
