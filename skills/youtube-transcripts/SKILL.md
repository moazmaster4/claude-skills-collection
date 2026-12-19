---
name: youtube-transcripts
description: Get the transcript of a YouTube video for research, study, summarization, or RAG. Try official and auto captions first without any account; when captions are missing or the platform blocks the request, fall back to local transcription of the audio. Use whenever a task needs what a video actually says, not its title or description.
---

# YouTube transcripts

## Purpose

Turn a video URL into a clean, timestamped text file you can search, quote,
and cite — with an honest record of which route produced it.

## Workflow

1. **Captions first.** Request the video's subtitle tracks (manual captions
   preferred, auto captions second) in the languages you need, without
   downloading the video. Tools such as `yt-dlp` can list and fetch subtitle
   tracks; check what is actually available before assuming a language exists.
2. **Clean the caption file.** Strip duplicate rolling lines (auto captions
   repeat), keep timestamps at paragraph level, and join fragments into
   sentences. Save both the raw caption file and the cleaned text.
3. **Handle the block honestly.** Caption access without an account is not
   guaranteed: platforms rate-limit (HTTP 429), refuse (403), or demand
   sign-in. When that happens, say so in the report. Do not retry in a tight
   loop, and never paste cookie text into code or prompts. If the user offers
   their own account session, that is their decision, made explicitly, with
   the session kept in an external file — never embedded.
4. **Fall back to local transcription.** Download the audio track only, then
   transcribe locally (see the `local-whisper-transcription` skill). Mark the
   result as machine transcription: names, numbers, and technical terms can
   be wrong and must be checked before quoting.
5. **Verify.** Report per video: route used (manual captions / auto captions
   / local transcription), language, word count, and any gap (missing
   sections, music-only stretches, unintelligible parts). A transcript with no
   route label is not finished.

## Batch rules

- Process in small waves with pauses; a burst of parallel requests is how
  rate limits arrive.
- Keep a ledger: URL, status, route, output file. Resume from the ledger
  after any interruption instead of starting over.
- Count successes distinctly. "Attempted 100" is not "transcribed 100".

## Limits and rights

- Auto captions mishear names and numbers; verify before citing figures.
- Transcripts are for study and research. Republishing someone else's
  transcript or video needs the owner's permission.
- If a video has no speech, say so; do not invent a summary from its title.
