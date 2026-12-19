---
name: video-summarizer
description: >
  Watch, analyze, and summarize videos that Claude cannot stream directly — extract a timestamped
  transcript plus auto-scaled still frames, read them together, and write structured notes.
  Use whenever the user says "watch this video", "summarize this video", "take notes on this video",
  "what's in this video", "analyze this reel/short", "transcribe this video", "make a TL;DR of this
  video", pastes a YouTube/Vimeo/TikTok/X/Loom/Instagram URL with a question about its content, or
  wants a video's visual style, on-screen text, or editing patterns understood. Works on any site
  yt-dlp supports and on local video files. Does NOT write scripts or produce video — for strategy
  and scripting see video-content-strategy / short-form-video-script; for producing video see
  video-production / demo-video-production.
license: MIT
metadata:
  version: 2.0.0
  consolidated_from: [watch-video]
  category: media
  domain: video-summarizer
  source-members:
    - watch-video (Newuxtreme/watch-video-skill, pipeline engine vendored from
      bradautomates/claude-video, MIT)
  updated: 2026-09-20
---

# Video Summarizer

Claude cannot stream video. This skill fakes it: a Python pipeline downloads the video (or takes a
local path), extracts auto-scaled JPEG frames with ffmpeg, pulls a timestamped transcript (native
captions first, Whisper API fallback), and prints a markdown report listing every frame path. Claude
then `Read`s each frame, aligns it to the spoken text, and writes a structured notes file.

**What this skill owns:** extraction and comprehension of an *existing* video — transcript, frames,
timeline, quotes, visual notes. **What it does not own:** deciding what video to make, writing
scripts, or producing output video. Sibling boundaries:

| If the user wants… | Use this skill instead |
|---|---|
| Video strategy, channel building, YouTube SEO, what to post | `video-content-strategy` |
| A Reel / TikTok / Shorts script (incl. reverse-engineering a reference) | `short-form-video-script` |
| To *produce* a video (AI models, avatars, Remotion, Hyperframes) | `video-production` |
| A product demo / walkthrough / GIF from screenshots | `demo-video-production` |
| To summarize a *written* source (article, paper, thread) | `research-summarizer` |

## When to use

- The user pastes a video URL (or gives a local path) and asks what's in it, for a summary, for
  notes, for a transcript, or for analysis of its content or style.
- The user wants a video's *visual* layer understood — on-screen text, B-roll, graphics, editing
  cadence, UI screenshots shown in a tutorial — not just the spoken words.
- The user wants a durable notes artifact from a video they can re-read, link, or feed to another
  agent.

**Do not use when:** the user wants a script written or a video produced (see the table above); or
the question about a video is answerable from its title/description alone without watching it.

### Trigger policy — the heavyweight-pipeline guard

The upstream skill (`watch-video`) shipped as **slash-command-only** — it refused to fire on
"summarize this video" or a bare URL, on the theory that auto-firing a download + frame extraction +
Whisper pipeline could burn tokens on long videos the user never meant to process. That guard is
sound in spirit, but slash-only is the wrong mechanism for a consolidated skill (users will not
memorize command names, and every other skill in this collection auto-triggers). This skill keeps
the *guard* and drops the *mechanism*:

1. **Every invocation runs the cheap path first** (Mode A below) unless the ask explicitly needs
   vision. Most "what's in this video" questions are answered from the transcript in seconds.
2. **Mode B/C is gated on intent or explicit request** — the user asked for notes, a timeline, visual
   analysis, style reverse-engineering, or said "watch"/"analyze"/"frames".
3. **Confirm before anything over 30 minutes** — frame coverage is capped at 100 frames regardless,
   so a sparse 100-frame scan of an hour-long video is rarely worth the download. Ask the user which
   section to zoom into instead, and run Mode C.

## Modes

Four modes. Pick by the question, not by the video length:

| Mode | Name | When | Cost | Transcript source |
|---|---|---|---|---|
| **A** | Transcript-skim | Ad-hoc question about content — "what does this video say about X", "any tips in this one" | Seconds, no frames | yt-dlp captions / page transcript |
| **B** | Full pipeline | Notes, timeline, quotes, visual layer, style/editing analysis, tutorials where screens matter | Download + frames + transcript | captions, else Whisper |
| **C** | Focused pipeline | Long video, or the question is about one specific moment | Same as B but bounded to a window | captions/Whisper, filtered to range |
| **D** | Frames-only | No captions and no Whisper key, or the video is visual/music-only (no speech worth transcribing) | Download + frames, no API call | none — `--no-whisper` |

**Decision rule:** default to A. Escalate to B only when the ask is about the visuals or asks for a
kept artifact. Use C whenever the video is over 10 minutes *and* the user's interest is localized —
or whenever a >30 min video is being processed at all. Use D when the report says
`Transcript: none available` and the user declines to add a key, or when speech is irrelevant.

Modes B/C/D are the same pipeline with different flags; Mode A skips the pipeline entirely.

## Dependencies

- **ffmpeg + ffprobe** on PATH — frame and audio extraction
- **yt-dlp** on PATH — downloading and caption fetching
- **Python 3.9+** — the bundled scripts use `from __future__ import annotations` so 3.9 works
- **Optional:** a Whisper API key for videos without native captions. Set `GROQ_API_KEY`
  (preferred — cheaper/faster, runs `whisper-large-v3`) or `OPENAI_API_KEY` in
  `~/.config/watch/.env`. Without one, captioned videos work fine; uncaptioned videos are
  frames-only (Mode D).

```
python3 scripts/setup.py --check    # silent preflight: exit 0 = ready, 2/3/4 = missing binaries/key/both
python3 scripts/setup.py --json     # machine-readable status
python3 scripts/setup.py            # installer: scaffolds .env, checks binaries, installs via brew on macOS
```

On macOS the installer auto-installs missing binaries via Homebrew. On Linux/Windows it prints exact
install commands. The installer never writes a key to disk — only placeholders.

## Pipeline

```
python3 scripts/watch.py "<youtube-url-or-local-path>" [flags]
```

Flags worth knowing:

| Flag | Default | Use |
|---|---|---|
| `--start T` / `--end T` | none | Focus on a section (`SS`, `MM:SS`, or `HH:MM:SS`). Denser fps inside the range. **Required for any >10 min video where the question is about one part** (Mode C). |
| `--max-frames N` | `80` | Lower the cap for a tighter token budget. Hard max is 100 — the script clamps it. |
| `--resolution W` | `512` | Frame width in px. Bump to `1024` only if on-screen text is unreadable. |
| `--fps F` | auto | Override auto-fps; clamped to 2 fps. Rarely needed. |
| `--whisper groq\|openai` | auto | Force a Whisper backend. |
| `--no-whisper` | off | Skip transcription entirely (Mode D). |
| `--out-dir DIR` | tmp | Keep working files somewhere specific. |

The script writes everything to a tmp working directory and prints a markdown report to **stdout**
(capture it). Progress logs go to stderr. The report contains:

- Header — Title, Uploader, Duration, `Transcript source:` (`captions` / `whisper (groq)` /
  `whisper (openai)` / `none available`), frame count and fps
- `## Frames` — one `- \`<absolute-path>\` (t=MM:SS)` line per frame, chronological
- `## Transcript` — `[MM:SS] text...` lines
- Footer — `Work dir: <path>`

### Auto-fps budgets (full-video mode, default `--max-frames 80`)

| Duration | Frames extracted | Note |
|---|---|---|
| ≤30 s | up to 30 (≈1 fps) | dense — short videos get near-frame-by-frame |
| 30 s–1 min | ~40 | |
| 1–3 min | ~60 | |
| 3–10 min | ~80 | |
| >10 min | the `--max-frames` cap (80 by default; 100 max) | sparse — a warning is printed; prefer `--start`/`--end` |

> Corrected from the upstream docs, which stated ">10 min → 100 frames". The code computes
> `min(max_frames, budget)`, and `max_frames` defaults to 80, so a long video yields 80 frames unless
> `--max-frames 100` is passed explicitly. Do not promise 100.

Focused-mode budgets (`--start`/`--end` given) are denser at every length, up to the same cap.

## Step-by-step procedure

### Mode A — transcript-skim (default for ad-hoc questions)

1. Get the transcript the fastest way available: fetch the YouTube page, use `yt-dlp --write-subs`,
   or use a transcript site.
2. Skim it and answer directly. Do not extract frames, do not download the video.
3. If the answer turns out to depend on what's *shown* (on-screen text, a UI, a chart, an edit), say
   so and offer to run Mode B.

### Mode B / C — full or focused pipeline

**1. Preflight, then run.**

```
python3 scripts/setup.py --check && python3 scripts/watch.py "<source>"
```

For Mode C, always pass the range:

```
python3 scripts/watch.py "<source>" --start 2:15 --end 2:45
```

**2. Read every frame.** Read all listed frame paths in a single message (parallel `Read` calls) —
the Read tool renders JPEGs as images. Pair each frame with the transcript line at its `t=MM:SS`
timestamp. The budget is already capped at ≤100 frames, so reading all of them is both feasible and
correct: do not subsample further.

**3. Write the summary to a durable location — never inside the work dir.** The report footer prints
`Work dir: <path>`; that directory holds the full downloaded video and all frames and is deleted in
step 4. Write notes to the current working directory (or a path the user specified), e.g.
`./<slug>-notes.md`. If the user said "save notes somewhere permanent" and did not say where, ask.

**4. Clean up.** After the notes file is written and confirmed present outside the work dir, delete
the work dir with `rm -rf <work-dir>`. If the user passed a non-tmp `--out-dir`, ask before deleting.

## Output format

```markdown
# <Title>

**Source:** <URL or local path>
**Duration:** <mm:ss>
**Uploader:** <if from YouTube>
**Transcript source:** <captions / whisper (groq) / whisper (openai) / none>

## One-line summary
<≤20 words — the core claim or hook of the video>

## TL;DR
<3–5 bullet points capturing the main arguments, moments, or beats>

## Timeline
- **[00:00]** <what's happening visually + the key line being said>
- **[00:15]** ...
<one row per meaningful beat, not per frame>

## Key quotes
> "<verbatim quote>" — [mm:ss]

## Visual notes
<what the video shows that the transcript alone would miss — setting, B-roll, on-screen text,
graphics, transitions, subject's emotion>

## Takeaways (optional)
<Only include if the content is directly relevant to the user's domain or goals. Omit otherwise.>
```

## Conflict resolutions (decisions made during consolidation)

These are the contradictions found inside the single source skill and how they were resolved. The
rules above are authoritative.

1. **Slash-only trigger vs. auto-trigger.** Upstream fired only on the literal `/watch-video`
   command and told Claude to *never* auto-invoke on phrases or bare URLs. That made the skill
   undiscoverable in a consolidated collection. **Resolution:** auto-trigger on explicit asks, but
   keep the cost guard structurally — Mode A first, Mode B/C only on vision-dependent or
   artifact-producing asks, and user confirmation for >30 min. See "Trigger policy".
2. **Self-destroying notes file.** Upstream step 3 said to write notes to `<work-dir>/<slug>-notes.md`
   and step 4 said to `rm -rf` the work dir — which deletes the notes the README promises the user
   can "keep, link to, or feed to another agent." **Resolution:** notes are always written *outside*
   the work dir (cwd or a user-specified path), verified present, and only then is the work dir
   removed. This is a load-bearing fix — follow it exactly.
3. **"Read all frames" vs. fixed-interval sampling.** The README prescribed reading every frame for
   short videos, every 5 s for medium, every 10 s for long. The SKILL.md said read all frames,
   noting the budget is already capped at 100. These cannot both hold. **Resolution:** the
   fixed-interval table is stale v1 guidance from before auto-fps existed — the extractor now
   pre-scales the budget by duration, so subsampling on top of it double-thins coverage. Read all
   extracted frames. The 5 s / 10 s table is dropped.
4. **Whisper "fall back to OpenAI" wording.** The `--whisper` flag help reads "Default: prefer Groq,
   fall back to OpenAI," which implies mid-run failover; the gotchas section correctly says there is
   none — a backend is chosen once at run start and the run stays on it, retrying Groq twice on 429
   before erroring. **Resolution:** the precise rule is stated in Dependencies and Gotchas: backend
   selection happens once per run (Groq if its key is set, else OpenAI, else whatever `--whisper`
   forces); on Groq rate-limit exhaustion the remedy is to re-run with `--whisper openai`, not to
   expect automatic switch-over.
5. **Two different stories for a Groq 403.** One section blamed Cloudflare's default-Python-UA block
   (which the custom `User-Agent` header already clears); the troubleshooting section blamed an
   invalid key. **Resolution:** ordered diagnosis — with the custom UA in place, a 403 means check
   the key's validity and scope first; only if the key is confirmed good, suspect a WAF/regional
   block. Do not retry a 403 — it is a non-429 4xx and the script exits immediately by design.

## Common gotchas

- **Groq 403** — the script already sends `watch-skill/1.0 (+claude-code; python-urllib)`, which
  clears Cloudflare's default-Python-UA block. With that in place, a 403 almost always means an
  invalid or wrong-scope key. Verify it at the provider console. It is not retried.
- **Long video + no captions can exceed the Whisper upload limit** — the extractor produces mono
  16 kHz 64 kbps mp3 at roughly 0.5 MB/min, and the Whisper APIs accept roughly 25 MB per request,
  so an uncaptioned video past about 50 minutes will fail upload with a hard 4xx (not retried).
  **Mitigation:** run Mode C with `--start`/`--end` to bound the window, or transcribe the audio
  yourself in chunks (`ffmpeg -i audio.mp3 -f segment -segment_time 600 chunk_%03d.mp3`) and pass the
  resulting VTT in by hand. The script does not chunk for you.
- **No captions + no Whisper key** — the report says `Transcript: none available` and points at
  `setup.py`. Tell the user they can add a Groq key to `~/.config/watch/.env`, or proceed with
  `--no-whisper` (Mode D).
- **YouTube Shorts / age-gated / members-only / region-locked** — yt-dlp may fail. Surface its stderr
  verbatim; do not retry silently.
- **Local file with no audio track** — Whisper audio extraction errors out cleanly. Use
  `--no-whisper` for frames-only.
- **No automatic Groq → OpenAI failover** — see conflict 4 above. On Groq 429 exhaustion, re-run with
  `--whisper openai`.
- **Sparse-frame drift on long videos** — ffmpeg uses fast seek (`-ss` before `-i`, keyframe snap) for
  speed, so a frame's computed `t=` timestamp can drift slightly from its true presentation time.
  Good enough for notes; do not cite frame timestamps as frame-exact evidence.
- **World-readable key file** — `setup.py` warns if `~/.config/watch/.env` is group/world readable.
  Fix with `chmod 600`.

## What NOT to do

- **Never invent video content** from the title, thumbnail, or description. If the pipeline fails,
  say it failed and surface the error. Fabricating a summary of an unwatched video is the one
  unrecoverable error in this skill.
- **Never write the summary before reading the frames** in Modes B/C. The transcript alone misses
  on-screen text, B-roll, graphics, and emotion — the whole reason the pipeline exists.
- **Never write notes into the work dir** and then delete it (conflict 2).
- **Never silently retry** a failed download or a non-4xx Whisper error. Report it.
- **Never skip cleanup.** Frame dumps plus downloaded videos are large; leaving them is disk waste.

## Confidence & unverified claims

- **High confidence** — everything about the pipeline's mechanics, flags, auto-fps budgets, frame
  caps, and failure modes: read directly from the vendored source, which ships with the skill under
  `scripts/`. The corrected ">10 min" budget row was verified against `frames.auto_fps`, which
  computes `min(max_frames, budget)` with `max_frames` defaulting to 80.
- **Medium confidence** — Python 3.9 compatibility. The scripts use `from __future__ import
  annotations` throughout, which makes the `X | Y` and `list[dict]` annotations lazy strings, so 3.9
  should work. Not executed against a 3.9 interpreter here; treat as "should work, not proven."
- **Low confidence / unverified** — the Whisper per-request file-size ceiling (~25 MB) and the
  resulting ~50-minute practical limit. Could not be confirmed against live provider docs at
  consolidation time; the figure is from general knowledge of OpenAI-compatible transcription
  endpoints. The *arithmetic* is what matters and is sound regardless of the exact ceiling: mono
  16 kHz 64 kbps audio is ~0.5 MB/min, so long videos eventually exceed any fixed per-request cap,
  and the script does not chunk. Verify the current limit at `console.groq.com/docs` or
  `platform.openai.com/docs` before quoting a number to the user.
- **Not verified** — whether the vendored upstream (`bradautomates/claude-video`) has shipped fixes
  or newer auto-fps tables since this snapshot. The bundled copy is the source of truth for behavior.

## Engine attribution

The pipeline scripts under `scripts/` are vendored from
[bradautomates/claude-video](https://github.com/bradautomates/claude-video) (MIT), via
[Newuxtreme/watch-video-skill](https://github.com/Newuxtreme/watch-video-skill). See
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for the full upstream license. The wrapper guidance
in this file — modes, trigger policy, conflict resolutions, output template — was written for this
consolidated skill.
