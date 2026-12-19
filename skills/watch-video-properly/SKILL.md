---
name: watch-video-properly
description: Actually watch a video before answering about it — extract frames with ffmpeg, transcribe the audio, search the transcript by keyword and timestamp, and pull the exact frame at the moment that matters. Use whenever a task asks what a video shows or says; never answer from its title, thumbnail, or description.
---

# Watch video properly

## Purpose

Replace guessing from metadata with evidence from the video itself: what is
said, what is shown, and at what timestamp each thing happens.

## Workflow

1. **Get the file or a stream you can process.** Download the video when you
   have the right to, or work from a local copy the user provides. Note the
   duration and resolution before analysing anything.
2. **Transcribe with timestamps.** Use existing captions when available;
   otherwise transcribe locally (see the `local-whisper-transcription`
   skill). Keep segment timestamps — a transcript without timing cannot
   answer "when does he say that".
3. **Extract frames.** Use `ffmpeg` to sample frames at a fixed interval
   (for example one frame every few seconds, denser for short clips) and
   save them with their timestamps in the filenames.
4. **Search before concluding.** Grep the transcript for the keywords the
   question is about. If a claimed quote, number, or event is not in the
   transcript, say it was not found instead of confirming it from memory of
   the title.
5. **Pull the exact moment.** For a specific claim or scene, extract frames
   at that timestamp (and a few seconds around it) and inspect those, not
   the interval samples. To cut a clip, use the transcript timestamps to set
   start and end, then verify the cut file's duration.
6. **Cross-check audio against picture.** On-screen text, charts, and
   demonstrations often carry information the narration never mentions, and
   narration sometimes contradicts what is shown. Report both when they
   differ.

## Verification

- Every factual claim about the video cites a timestamp.
- Quotes are copied from the transcript and marked as caption or machine
  transcription; machine transcripts mishear names and numbers.
- If a segment is music-only, silent, or unintelligible, say so for that
  range instead of summarising over it.
- State what you sampled: frame interval, transcript route, and any part of
  the video you did not inspect.

## Limits and rights

- Sampled frames are a sample: a one-second visual can fall between frames.
  When precision matters, extract denser frames around the moment in
  question.
- Visual interpretation depends on the reviewing model or human; describe
  what the frame shows before interpreting it.
- Watching for study and research is the intended use. Re-uploading,
  clipping for republication, or monetising someone else's video needs the
  owner's permission.
