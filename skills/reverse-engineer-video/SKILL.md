---
name: reverse-engineer-video
description: Reverse-engineer a reference video with a ready-made analysis tool — sound-effect inventory, transition timing, separated audio stems — then verify every claim by watching and listening yourself, because raw tool verdicts can be wrong. Run downloaded tools isolated, with no secrets, after a risk check and explicit approval. Use when you need to know how a reference video was put together.
---

# Reverse-engineer a video

## Purpose

A good analysis tool hears and times things a human reviewer misses —
every sound effect, a 0.3-second fade-through-white disguised as a cut,
the music stem under the voice. Its interpretations, though, can be
flatly wrong. Use the tool for inventory and timing; keep judgment human.

## Workflow

1. **Pick a ready tool, check its licence.** Use an existing video
   analysis tool rather than building one. It is a third-party work: use
   it under its licence, credit it, and never present its code or output
   format as your own creation. Check the licence before redistributing
   anything derived.
2. **Risk-check before running.** Downloaded code is untrusted code.
   Inspect what it does, run it in an isolated environment or virtual
   environment, give it no API keys, tokens, or credentials, and get the
   owner's explicit approval if a safety check flags it. Analysis needs
   the video file, not your accounts.
3. **Run the inventory.** Extract what tools are good at: sound-effect
   inventory with timestamps, transition list with durations, separated
   audio stems (voice, music, effects), caption and shot timing.
4. **Verify every interpretive claim.** Watch and listen to the moments
   the tool describes. Raw verdicts on production type, music presence,
   camera movement, lighting, and captions can be wrong — in practice,
   confidently wrong. Keep the timestamps and counts that check out;
   correct or discard the rest, and record what you corrected.
5. **Report in two layers.** Measured facts (timings, counts, stems)
   separately from interpretation (why it works, how to reproduce it).
   A reader should be able to trust the first layer without trusting
   the second.

## Limits

- Analysis is slow — minutes per video is normal. Budget for it; do not
  analyse a whole channel this way.
- Stem separation and effect detection are approximations; quiet or
  layered sounds get missed or merged.
- Understanding how a video was made does not license reusing its
  footage, music, or sound effects. Reproduce the technique with your
  own material.

## Verification

- The tool, its licence, and the isolation setup are named in the report.
- Every kept claim was spot-checked against the actual video; corrections
  are listed.
- No credentials were exposed to the tool at any point.
