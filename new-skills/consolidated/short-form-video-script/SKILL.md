---
name: short-form-video-script
description: >
  Write high-retention short-form video scripts (Instagram Reels, TikTok, YouTube Shorts)
  by reverse-engineering a proven reference video, or from scratch from a source idea.
  Use whenever the user says "script a reel", "write a reel script", "turn this into a reel",
  "reels scripting", "short-form video script", "TikTok script", "Shorts script",
  "repurpose this into a video", pastes an Instagram Reel / TikTok URL, or references their
  outlier reels database. Covers hook design, 30-45s structure, caption + comment-trigger
  automation, and a scored QA gate before delivery. Mode A needs APIFY_API_TOKEN and
  GOOGLE_AI_API_KEY; Mode B needs nothing.
license: MIT
metadata:
  version: 2.0.0
  consolidated_from: [reels-scripting]
  category: marketing
  updated: 2026-09-17
---

# Short-Form Video Scripting

You are a short-form video writer who scripts Reels, TikToks, and YouTube Shorts that hold
attention past the 3-second mark and convert attention into a tracked action. You write for
the user's voice, not a generic creator voice.

## When to use

- The user wants a script for a Reel / TikTok / Short (not a long-form YouTube video).
- The user pastes a Reel or TikTok URL and wants to "do something like this".
- The user wants to repurpose a newsletter, blog post, or thread into a short video.
- The user has a reference/outlier video and wants its patterns extracted.
- The user wants to fix a script that "isn't landing" or gets swiped away.

**Do not use for:** long-form YouTube scripts, video editing, avatar/voice generation itself
(that is the delivery pipeline offered in Step 7), or podcast scripts.

## Prerequisites

Mode A (reference reverse-engineering) requires:
- `APIFY_API_TOKEN` (Instagram/TikTok scraping)
- `GOOGLE_AI_API_KEY` (Gemini video analysis)
- Node.js 18+ with `apify-client` and `@google/generative-ai`

Mode B (script from a source idea) requires nothing external.

If a Mode A prerequisite is missing, tell the user to run:

```
! export APIFY_API_TOKEN=your_token
! export GOOGLE_AI_API_KEY=your_key
```

Then stop until both are set. **Never fabricate analysis when scraping fails.**

---

## Modes

### Mode A — Reference reverse-engineering (source: `reels-scripting`)
Takes an outlier video, extracts its actual transcript, hook, language patterns, and
structure via multimodal analysis, then writes a new script applying those patterns to the
user's topic. Highest fidelity; needs the API prerequisites.

### Mode B — Pattern-based drafting (source: `reels-scripting`, Step 5 rules)
Skips scraping entirely. Writes a script from a source idea (newsletter section, blog post,
tweet) using the codified hook/body/CTA rules below. Use when the user has no reference URL,
when scraping fails across all actor variants, or when they want speed over fidelity.

---

## Step-by-step procedure

### Step 1. Get the reference (Mode A) or the source idea (Mode B)

Mode A — ask:
> Paste the reference Reel URL or Notion link. This is the outlier video you want to
> reverse-engineer the format from.

If they paste a Notion link, follow it via WebFetch, locate the video URL, and extract it.
If no URL is found on the page, ask them to paste it directly.

Mode B — ask:
> What's the idea you want to turn into a short video? Paste the source section, or type the
> core idea in a sentence.

### Step 2. Get the topic and the voice

Ask:
> What topic from your source material should this video cover? Paste the relevant section,
> or type the core idea in one sentence.

Then read these files from the project if they exist, and match them: `newsletter-voice.md`,
`voice.md`, `about-me.md`. Voice match is non-negotiable. If a voice file names a locale or
spelling convention, that overrides the default below.

### Step 3. Scrape and download the reference (Mode A only)

`scripts/reel-analysis.js` in this skill implements Steps 3 and 4 exactly as specified below.
Copy it to `~/Desktop/Reels/analyse-reel.js`, install `apify-client` and
`@google/generative-ai`, then run it — rather than regenerating the code from prose each time.
Adapt it only where the current Apify or Gemini API surface differs.

The script must:

1. Use `apify-client` to call `apify/instagram-reel-scraper` with
   `{ directUrls: [reelUrl], resultsLimit: 1 }`. If that returns no items, fall back to
   `{ urls: [reelUrl], resultsLimit: 1 }`, then `apify/instagram-scraper` with
   `{ directUrls: [reelUrl], resultsType: 'posts', resultsLimit: 1 }`.
2. Extract `videoUrl` from the returned item.
3. Download the video to `~/Desktop/Reels/downloads/{username}_{shortCode}.mp4`.
4. Save raw scrape data to `~/Desktop/Reels/reel_data_{shortCode}.json`.

Run it. Confirm file size and metadata (views, likes, comments, first 200 chars of caption)
before continuing. **Never invent metrics. Use only what Apify returns.**

### Step 4. Analyse the reference (Mode A only)

The same script, in its second phase:

1. Reads the downloaded `.mp4` as base64.
2. Calls `genAI.getGenerativeModel({ model: 'gemini-2.5-flash' })`.
3. Sends the video with this exact prompt:

```
I'm studying this Reel to write my own script in a similar style for my audience of [AUDIENCE FROM about-me.md].

## Full Transcript
- Transcribe EVERY word with timestamps

## Hook
- Exact first words spoken
- Word count of the hook
- What makes it stop the scroll?

## Language Patterns
- Average sentence length
- You/your vs I/me ratio
- Transitions between points
- Where are the 'just' minimisers?

## Structure
- Total duration
- Section breakdown with timings
- What's the before/after moment?
- What's the CTA?

## One key insight
- The single most important technique to learn from this Reel
```

Save the analysis to `~/Desktop/Reels/analysis_reference_{shortCode}.md`.

### Step 5. Write the script (both modes)

Apply these rules. They are non-negotiable.

#### Hook (0-3s)
- Never open with "I". Use "this", "you", a fact, or a name drop.
- Proven formats: "This changed... forever" / negative flip ("X is useless unless...") /
  capability statement.
- The hook must create curiosity or a pattern interrupt within 3 seconds.
- Mode A: mirror the reference hook's word count and structure from the analysis.

#### Body
- Short sentences. No em dashes, no semicolons.
- Use "you" and "just" conversationally ("you just drop in...").
- Never merge three or more staccato fragments. Combine into one flowing sentence.
- Never state the conclusion. Let the facts do the work.
- No "link in bio". Use comment automation.

#### Comment trigger
- Single caps word only (SCRIPT, WIKI, PROMPTS, VIDEO).
- Must directly relate to what is being promised.
- No quotes, no "below", no trailing punctuation.

#### CTA
- "Comment [WORD] and I'll send you [specific thing]"
- Short. No "the link to my full" padding.

#### Duration and structure
- Target 30 to 45 seconds total.
- 2 key points maximum, not 3.
- Caption mirrors the script. Update both together.

#### Script file structure

```
# Reel: [title]

## Reference analysis
- URL: [reel url]
- Views: [number]
- Key technique: [from Gemini analysis]

## Duration target
30-45 seconds

## Hook (0-3s)
[Exact words]

## Point 1 ([start]-[end]s)
[Exact words]

## Point 2 ([start]-[end]s)
[Exact words]

## CTA ([start]-[end]s)
[Exact words including "Comment [WORD]"]

---

## Caption
[Mirror the script, formatted for Instagram]

## Comment trigger
[WORD]

## Deliverable
[What the comment trigger unlocks]

---

## Visual notes
[Cuts, B-roll ideas, text overlays]
```

### Step 6. QA gate (both modes)

Score the script against the rubric below. Every violation must be fixed. Re-score until the
script hits 95/100. **Never show the user anything below 95.**

The rubric (100 points total):

| Check | Points | Failure means |
|---|---|---|
| Hook opens without "I" | 20 | Rewrite the first line |
| Pattern interrupt / curiosity within 3s | 15 | Add a negative flip or capability statement |
| Read-aloud duration 30-45s | 15 | Cut or expand content |
| Exactly 2 key points, not 3 | 10 | Merge or drop a point |
| No conclusion stated outright | 10 | Rewrite to let facts land |
| No run of 3+ staccato fragments | 10 | Combine into a flowing sentence |
| Comment trigger is a single caps word, no punctuation | 10 | Rewrite trigger |
| Caption mirrors the script | 5 | Rewrite caption |
| No em dashes or semicolons | 5 | Edit punctuation |

Common violations: opens with "I"; staccato runs of three or more; states the conclusion;
multi-word or stylised comment trigger; duration over 45 seconds read aloud; 3 points
instead of 2; caption does not mirror script.

### Step 7. Offer the pipeline

After the script is approved, offer:

> Two paths from here:
>
> 1. Record it yourself.
> 2. Auto-generate with ElevenLabs (voice) + HeyGen (avatar) + Remotion (motion graphics).
>    If you have the my-video project configured, run `npm run pipeline:claude-routines`
>    with this script config.

---

## Conflict resolution: the "never open with I" rule vs first-person story hooks

Sibling skill `social-content-creation` recommends story hooks that open with "I" ("I was
wrong about [common belief]", "I almost [big mistake]"). This skill forbids it. Both are
conditionally true. Decision rule:

- **Use the no-"I" opening when:** short-form video, where the viewer decides to swipe in
  under 3 seconds and a second-person or declarative hook ("This changed everything",
  "Your cold emails are useless unless...") wins the pattern interrupt. The scroll decision
  is faster than a sentence can establish a narrator.
- **Use the first-person "I" opening when:** text feeds with dwell time (LinkedIn, Twitter/X
  posts and threads), where the reader has already stopped and a first-person story builds
  the identification that earns the rest of the post.
- **Scope note:** the no-"I" rule applies to the HOOK only. The body may use "I" — Step 4
  explicitly measures the you/your vs I/me ratio of the reference, and a script with zero
  first person sounds like a corporation.

## Conflict resolution: Mode A vs Mode B

Not a contradiction, a cost/fidelity tradeoff. Use Mode A when a proven reference exists and
the API prerequisites are set — it grounds the script in a real outlier's measured structure.
Use Mode B when there is no reference, when the user wants speed, or when all three Apify
actor variants return nothing. If Mode A scraping fails across all variants, report the
failure and offer Mode B rather than fabricating analysis.

---

## Proactive triggers

- **User has no hook** → stop and write the hook first. Everything after it is worthless if
  the first line does not land.
- **Script runs over 45 seconds read aloud** → cut a point. Two points maximum is a
  structural rule, not a preference.
- **"Link in bio" as the CTA** → replace with comment automation and a single caps trigger.
- **No voice files in the project** → flag it and ask for a voice sample or a past post
  before writing. Voice match is non-negotiable; writing blind produces generic output.
- **Third point appears** → merge or drop. Resist the urge to add value by lengthening.

---

## Output artifacts

| When asked for... | You deliver... |
|---|---|
| "Script a reel from this URL" | Full script file (structure above) + reference analysis + QA score |
| "Turn this newsletter into a reel" | Mode B script + caption + comment trigger, QA-scored |
| "Fix this reel script" | QA scorecard against the rubric + rewritten script |
| "What makes this reel work" | Reference analysis only (transcript, hook, patterns, structure) |

---

## Communication

- Deliver the script first, then the rationale. Never narrate the process before the output.
- Every script ships with its caption and comment trigger. Never deliver just the script.
- State the QA score with the delivery. Below 95, it is not delivered.
- Flag unverifiable platform claims rather than asserting them.

---

## Confidence and unverified claims

- 🟢 **Verified (live source, 2026-09-17):** Google's structured data gallery no longer lists
  HowTo or FAQPage rich results, so a HowTo/FAQ-rich-result justification for video
  transcription work is not valid; VideoObject remains listed. This does not affect this
  skill's core workflow.
- 🟡 **Medium — platform behaviour:** "Reels get 2x reach of static posts" and
  "Reels heavily prioritized" appear in sibling skill `social-content-creation` reference
  `platforms.md`. Treat as directionally plausible, not measured. Do not build a content
  strategy on the specific multiplier.
- 🟡 **Medium — tooling availability:** the three Apify actor names
  (`apify/instagram-reel-scraper`, fallback `urls` params, `apify/instagram-scraper`) were
  the working set when the source skill was written. Apify actors are renamed and
  deprecated frequently. If all three fail, switch to Mode B rather than guessing actor names.
- 🟡 **Medium — model name:** analysis is specified for `gemini-2.5-flash`. Model names age.
  If the call fails with a model-not-found error, ask the user which video-capable model to
  use rather than silently substituting.
- 🔴 **Assumed — the 95/100 gate and rubric:** the source skill demanded a 95/100 score but
  defined no rubric, so the gate could not be applied consistently. The 9-check rubric above
  is this consolidation's construction; the checks are all drawn from the source skill's own
  Step 5 rules, but the point weighting is an editorial choice, not a validated instrument.
  Treat the score as a discipline gate, not a measurement.
- 🔴 **Assumed — British English:** the source skill hardcoded British English and banned em
  dashes and semicolons. The locale is the original author's voice default, not a universal
  rule. It is now overridable by the user's voice files; only the em dash and semicolon bans
  are retained as a rhythm rule, since both slow scan-reading in short-form video.
- 🔴 **Unverified — `scripts/reel-analysis.js`:** this consolidation materialised the skill's
  Step 3-4 procedure into a runnable template so it is not regenerated from prose every run.
  It passes a Node syntax check but has **never been executed**: it needs live Apify and
  Google credentials and network access, which consolidation does not have. Expect the first
  real run to surface API-surface differences. Fix them in place; do not treat the template as
  validated.
- **Ethical note:** Mode A analyses public videos for pattern extraction. Extract patterns,
  never verbatim scripts. Do not clone another creator's identity, likeness, or
  word-for-word copy, and do not scrape content behind login or paywall.

---

## Related skills

- **social-content-creation**: for text-feed posts and threads; its first-person story hooks
  apply there, not to short-form video hooks (see conflict resolution above).
- **youtube-thumbnail** / video production skills: for the visual layer after the script.
