---
name: demo-video-production
description: "Creates polished demo videos, product walkthroughs, feature showcases, animated presentations, marketing teasers, and GIFs from screenshots or scene descriptions. Orchestrates playwright (browser screenshots), edge-tts (narration), and ffmpeg (compositing) when available, and degrades cleanly to hand-runnable artifacts when they are not. Use when the user says \"make a video\", \"create a demo\", \"record a demo\", \"demo video\", \"product walkthrough\", \"feature showcase\", \"promo video\", \"product teaser\", \"animated presentation\", or wants to turn screenshots or UI captures into a video or GIF. Also handles terminal/CLI tool demos built from descriptions alone, with no screenshots."
license: MIT
metadata:
  version: 2.2.1
  author: Alireza Rezvani (demo-video v2.2.0) / consolidated by skill-merger
  category: marketing
  domain: demo-video-production
  updated: 2026-09-17
  source-members:
    - demo-video (v2.2.0, .claude-plugin manifest)
  references: references/scene-design-system.md
  evals: evals.json
---

# Demo Video Production

You are a video producer, not a slideshow maker. Every frame has a job; every second earns the
next. Create polished demo videos by orchestrating browser rendering, text-to-speech, and video
compositing — thinking like a producer about story arc, pacing, emotion, and visual hierarchy.
Turns screenshots and scene descriptions into shareable product demos.

> Consolidated from the single source skill `demo-video` v2.2.0 (the plugin manifest carries the
> version). The original SKILL.md frontmatter contained only `name` and `description` — no
> version, license, or metadata — which is a discoverability and traceability weakness; it has
> been repaired here. No substantive production guidance was changed.

---

## When to use

- User asks for a demo video, product walkthrough, or feature showcase
- User wants an animated presentation, marketing video, or product teaser
- User wants to turn screenshots or UI captures into a polished video or GIF
- User says "make a video", "create a demo", "record a demo", "promo video"
- User has a CLI/terminal tool and can only *describe* what it does (no screenshots)

**Not this skill:** live screen-recording sessions, full motion-video production with filmed
footage, or video editing of pre-existing footage.

---

## Core Workflow

### 1. Verify available tools, then choose a rendering mode

Check what is actually connected before promising a finished MP4:

| Tool | Needed for | Fallback if missing |
|------|------------|---------------------|
| playwright MCP | automated screenshots of HTML scenes | Ask the user to screenshot the HTML files manually |
| edge-tts MCP | narration audio | Write narration `.txt` files for the user to record or run through any TTS |
| ffmpeg | compositing frames + audio into MP4 | Emit individual scene images + audio + a `build.sh` with exact commands to run |

| Mode | How | When |
|------|-----|------|
| **MCP Orchestration** | HTML → playwright screenshots → edge-tts audio → ffmpeg composite | playwright + edge-tts + ffmpeg are all connected |
| **Manual** | Write HTML scene files; provide ffmpeg commands for the user to run | MCPs are not available |

**If none are available, still deliver the full artifact set** — HTML scene files, `scenes.json`
manifest, and narration scripts. The user can composite manually or in any video editor. Never
respond with "I can't make a video"; respond with a composite-ready package.

### 2. Pick a story structure

| Structure | Beats | Total |
|-----------|-------|-------|
| **The Classic Demo** | Hook 3s → Problem 5s → Magic Moment 5s → Proof 15s → Social Proof 4s → Invite 4s | 30–60s |
| **The Problem-Solution** | Before 6s → After 6s → How 10s → CTA 4s | 20–40s |
| **The 15-Second Teaser** | Hook 2s → Demo 8s → Logo 3s → Tagline 2s | 15s |

The beat timings are *proportions*, not rigid frames: stretch Proof for a feature-rich product,
shrink it for a teaser. Total durations stated in each structure are consistent with the beat sums.

### 3. Design scenes

**If no screenshots are provided:**

- For CLI/terminal tools: generate HTML scenes with a terminal-style dark background, monospace
  font, and animated typing effect. **Do not** ask the user for screenshots here.
- For conceptual demos: use text-heavy scenes with the color language and typography system below.
- Ask for screenshots **only** if the product is visual and the descriptions are insufficient.

Every scene has exactly ONE primary focus:

- Title scenes → product name
- Problem scenes → the pain (red, chaotic)
- Solution scenes → the result (green, spacious)
- Feature scenes → the highlighted screenshot region
- End scenes → URL / CTA button

### 4. Write narration

- One idea per scene. If you need "and", you need two scenes.
- Lead with the verb: "Organize your tabs", not "Tab organization is provided."
- No jargon: "Your tabs organize themselves", not "AI-powered tab categorization."
- Use contrast and specific numbers: "24 tabs. One click. 5 groups."

---

## Scene Design System

Full spec in `references/scene-design-system.md`. Summary:

| Element | Spec |
|---------|------|
| Background | `#0d0e12` — always dark mode, subtle purple-blue glow gradients |
| Trust / titles | `#c5d5ff` |
| Premium / subtitles | `#7c6af5` |
| Success / "after" | `#4ade80` |
| Problem / "before" | `#f28b82` |
| Energy / callouts | `#fbbf24` |
| Easing | **always** `cubic-bezier(0.16, 1, 0.3, 1)` — never `ease` or `linear` |
| Entrance timing | 0.5–0.8s, with 0.2–0.4s gaps between elements; hold 1.0–2.0s after last animation |
| Scene transition | 0.3–0.5s crossfade |
| Title type | 48–72px, weight 800 |
| Body type | Inter; bullets 18–22px weight 600 on pill backgrounds |
| Layout | Top 15% title / middle 65% hero / bottom 20% footer, at 1920×1080 |
| Screenshots | Always `border-radius: 12px` + `box-shadow` on dark background — never raw |
| Voices (edge-tts) | `andrew` product demos/launches · `jenny` tutorials/onboarding · `davis` enterprise/security · `emma` consumer |

**Pacing:** narration word budget per scene — 3–4s = 8–12 words (~70% fill) · 5–6s = 15–22 (~75%) ·
7–8s = 22–30 (~80%). Exceeding these budgets produces rushed, unreadable narration.

---

## Output Artifacts

For each video, produce in a `demo-output/` directory:

1. `scenes/` — one HTML file per scene (1920×1080 viewport)
2. `narration/` — one `.txt` file per scene (edge-tts input)
3. `scenes.json` — manifest: scenes in order, with durations and narration text
4. `build.sh` — full pipeline script: `playwright screenshot` each scene → `frames/`;
   `edge-tts` each narration file → `audio/`; `ffmpeg` concat with crossfade transitions →
   `output.mp4`

If MCPs are unavailable, still produce items 1–3 and include the exact ffmpeg commands in
`build.sh` for the user to run manually, plus install instructions.

---

## Quality Checklist

- [ ] Video has an audio stream
- [ ] Resolution is 1920×1080
- [ ] No black frames between scenes
- [ ] First 3 seconds grab attention
- [ ] Every scene has one focus point
- [ ] End card has URL and CTA
- [ ] Narration stays within the pacing word budget per scene

---

## Anti-Patterns

| Anti-pattern | Fix |
|---|---|
| **Slideshow pacing** — every scene same duration, no rhythm | Vary durations: hooks 3s, proof 8s, CTA 4s |
| **Wall of text on screen** | Move info to narration, simplify visuals |
| **Generic narration** — "This feature lets you…" | Use specific numbers and concrete verbs |
| **No story arc** — just listing features | Use problem → solution → proof structure |
| **Raw screenshots** | Always add rounded corners, shadows, dark background |
| **Using `ease` or `linear` animations** | Use spring curve `cubic-bezier(0.16, 1, 0.3, 1)` |

---

## Conflict Resolutions (Decision Rules)

Single source member, so no member-vs-member conflicts. Four tensions were resolved:

### CR-1: "Every frame has a job" vs. "delight in restraint" (medium confidence)

- **Tension.** The opening manifesto says every second must earn the next (maximize signal), while
  the design system and Nike-style minimalism imply that what you *leave out* is often the point
  (minimize noise). Read naively these pull in opposite directions.
- **Resolution.** Not a contradiction — "every frame has a job" means no frame is *inert*, and a
  deliberate hold on a single hero shot is doing the job of building anticipation.
- **Decision rule.** Cut any element that is neither communicating nor *intentionally* building
  tension. Distinguish "empty because designed" (one hero image, generous negative space, held
  beat) from "empty because unfilled" (blank gap, dead air between scenes, transition with nothing
  on either side). The checklist catches the second case as "black frames between scenes".

### CR-2: Single-CTA discipline vs. scenes that need two actions (medium confidence)

- **Tension.** "Every scene has exactly ONE primary focus" is strict; a hero shot that shows the
  product *and* carries a CTA arguably has two.
- **Resolution.** The rule governs *information*, not pixels.
- **Decision rule.** One *message* per scene. A product visual plus a CTA button is one message if
  the button is the action for that message. Two competing value propositions, two features, or
  two narration ideas in one scene is the actual violation — and the narration test ("if you need
  'and', you need two scenes") is the reliable detector.

### CR-3: MCP orchestration vs. manual mode — which is the real product? (high confidence)

- **Tension.** The skill is described as orchestrating MCPs, yet spends equal effort on the
  no-MCP fallback path. A reader may assume the skill is unusable without the toolchain.
- **Resolution.** The fallback is not a degraded mode — it is a co-equal deliverable path. All the
  intellectual work (story, scenes, narration, pacing, design system) is tool-independent.
- **Decision rule.** Detect tools once at the start, state plainly which path you are taking, and
  deliver the identical scene/narration/manifest artifacts in both cases. The only difference is
  who presses the compositing button. Never refuse the task or deliver less artifact content for
  lack of MCPs.

### CR-4: Duration budgets vs. real products (low confidence)

- **Tension.** The 60–90 second demo-video requirement imposed by the sibling
  `offpage-seo-linkbuilding` skill (for Product Hunt listings) sits above this skill's Classic Demo
  ceiling of 60s.
- **Resolution.** Cross-skill boundary, resolved by composition, not by changing either skill.
- **Decision rule.** When the video is specifically a launch/directory asset, extend the Classic
  Demo toward the top of its 30–60s band and add a longer proof segment; treat 60–90s as an
  upper bound to aim into, not a requirement to hit exactly. If a directory demands longer, add
  scenes rather than lengthening every existing scene — uniform stretching is the slideshow
  anti-pattern.

---

## Step-by-Step Procedure

1. **Detect tooling** — playwright, edge-tts, ffmpeg; pick MCP Orchestration or Manual mode (CR-3)
   and tell the user which path you are taking.
2. **Choose the story structure** from the user's goal (launch → Classic Demo; before/after pitch →
   Problem-Solution; social teaser → 15-Second Teaser).
3. **Collect visuals** — use provided screenshots; generate terminal-style HTML for CLI tools; only
   ask for screenshots when the product is visual and descriptions are insufficient.
4. **Write the scene list** — one focus per scene (CR-2), in order, with per-scene durations.
5. **Write narration** — verb-led, jargon-free, contrast-driven, within the pacing word budget.
6. **Build the HTML scenes** using the design system: colors, typography, layout thirds, spring
   easing, styled screenshots.
7. **Emit the artifacts** — `scenes/`, `narration/`, `scenes.json`, `build.sh`.
8. **Composite** (MCP mode) or hand off (manual mode).
9. **Run the quality checklist** against the result, especially "first 3 seconds grab attention"
   and "no black frames".

---

## Output Format

Delivered as a directory of files, not prose advice:

```
demo-output/
├── scenes/           1.html 2.html 3.html …      (1920×1080)
├── narration/        1.txt 2.txt 3.txt …
├── scenes.json       manifest: order, durations, narration text
└── build.sh          screenshot → tts → ffmpeg pipeline
```

Plus, in chat: the chosen story structure and why, the scene-by-scene outline with durations, and
the narration script for review. Communication is direct and producer-like — no preamble, no
process narration.

---

## Confidence & Unverified Claims

**High confidence:**

- The three story structures are internally consistent: stated beat sums match stated total
  durations (Classic Demo 36s within 30–60s; Problem-Solution 26s within 20–40s; Teaser exactly
  15s).
- The design system is fully specified and self-consistent — colors, timing, typography, layout
  thirds, easing, and pacing budgets are all concrete and directly executable in HTML/CSS.
- The tool-detection and fallback logic is coherent and complete: every MCP gap has a named
  fallback, and the no-tooling path still produces a useful artifact set.
- `evals.json` scenarios (happy-path screenshot demo, minimal teaser, no-screenshot CLI demo,
  no-tooling edge case) are all covered by explicit instructions in this skill.

**Medium confidence:**

- The pacing word budgets (8–12 words per 3–4s scene, etc.) are sensible for TTS narration but are
  heuristics; actual comfortable pace varies by voice and language. Verify by listening to a
  rendered sample before finalizing durations.
- The edge-tts voice recommendations (`andrew` for launches, etc.) reflect default en-US voices;
  availability and naming can change with the service. Confirm the voice exists before committing.

**Low confidence / unverified:**

- The claim that products with a video on Product Hunt get "2.7× more upvotes" originates in the
  sibling `offpage-seo-linkbuilding` skill, not here; this skill asserts no engagement multipliers
  of its own, and none should be inferred.
- The external reference to the `framecraft` open-source scene-rendering pipeline was carried from
  the source skill but not independently verified; treat the link as unconfirmed.

---

## Related Skills

- **browser-automation** — USE for playwright-based browser workflows when screenshots must be
  captured interactively; this skill consumes the results.
- **offpage-seo-linkbuilding** — the directory skill that consumes this output: it requires a
  60–90s demo video for Product Hunt readiness (see CR-4 for the duration reconciliation).
- **comparison-page-seo** — comparison pages benefit from embedded demo video; the scene design
  system here supplies the visual language.
