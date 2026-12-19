---
name: local-whisper-transcription
description: Transcribe audio or video locally with faster-whisper when no captions exist. Choose the model size by available memory, chunk long files, and resume interrupted batches from a checkpoint instead of restarting.
---

# Local whisper transcription

## Purpose

Produce a usable transcript on your own machine — no uploads, no API keys —
for lectures, reels, calls you own, and videos without captions.

## Choose the model by the machine, not by hope

- Small model: fast, fits modest memory, more errors on names and dialect.
- Medium model: the usual balance for clear speech.
- Large turbo-class model: best accuracy, needs the most memory and time.
Measure free memory before a batch; a model that swaps is slower than a
smaller one that fits.

## Workflow

1. **Extract audio** as mono 16 kHz WAV/FLAC with ffmpeg. Keep the original
   file untouched.
2. **Set the language explicitly** when you know it; auto-detection on short
   or musical clips guesses wrong. For mixed-language speech, transcribe in
   the dominant language and flag foreign segments.
3. **Chunk long files** at silence boundaries (roughly 10–20 minute pieces),
   transcribe each chunk, and stitch with corrected timestamps. Chunking is
   also the resume unit.
4. **Checkpoint every item.** Ledger fields: source file, model, language,
   status, output path, word count. On restart, skip finished items.
5. **Classify non-speech honestly.** Music-only, silent, or unintelligible
   items get that label in the ledger. Counting them as transcripts inflates
   the result.

## Quality checks

- Spot-check names, numbers, and technical terms against the audio before
  quoting; these are the first things ASR gets wrong.
- Arabic and other dialect-heavy speech: expect more errors, prefer the
  larger model, and say so in the report.
- Report the model used beside every transcript. Accuracy claims without a
  model name mean nothing.
