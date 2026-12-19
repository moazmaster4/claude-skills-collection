---
name: social-account-to-text
description: Turn a whole public social-media account into searchable text — one text file per post, combining spoken words from video, OCR of images and carousels, and captions — for research, study, or RAG. Use when a task needs what an account actually published across hundreds of posts, not a sample of its titles.
---

# Social account to text

## Purpose

Convert a public account's posts into a clean, searchable text corpus where
every post keeps its source link, date, and a label saying how its text was
produced (transcribed speech, OCR, caption, or a mix).

## Workflow

1. **Scope before downloading.** Agree on the account, the date range or post
   count, and the purpose. Public content only: no private accounts, no
   followers-only material, no bypassing access controls.
2. **Download without cookies.** Fetch public posts and media with a tool
   such as `yt-dlp` from known public URLs. Do not embed cookie text in code
   or prompts. If the platform demands sign-in or blocks discovery, say so
   and work from the public URLs you can actually reach — a partial list
   labelled partial beats an invented complete one.
3. **Stop at rate limits.** HTTP 429, CAPTCHA, or checkpoint responses are a
   hard stop for that platform in that session, not a cue to retry faster or
   rotate identities. Record where you stopped in the ledger so the run can
   resume later.
4. **Transcribe the audio locally.** Extract each video's audio track and
   transcribe it on your own machine (see the `local-whisper-transcription`
   skill). Label the result as machine transcription; names and numbers can
   be wrong.
5. **OCR the images.** Run OCR over photos, carousel slides, and on-screen
   text frames. Keep the OCR output separate from transcribed speech so a
   reader can tell what was said from what was shown.
6. **Assemble one file per post.** Caption, transcribed speech, and OCR text
   in labelled sections, with the post URL and date at the top. One file per
   post keeps citations precise and lets later processing cite a single post.
7. **Apply a real-text quality gate.** A post passes only if it contains
   actual readable text above a minimum length — not empty files, not OCR
   noise, not music-only transcripts. Count passed, failed, and skipped
   separately; "processed 862" must never silently mean "862 usable".

## Batch rules

- Keep a ledger: post URL, status, route per text section, output file.
  Resume from the ledger after any interruption instead of re-downloading.
- Work in small waves with pauses; bursts are how rate limits arrive.
- Verify media files actually open (for example with `ffprobe`) before
  counting them as downloaded.

## Limits and rights

- Account discovery without sign-in is unreliable: lists can be incomplete,
  and view counts and other metrics may be unavailable. Report the
  denominator you actually reached.
- OCR quality varies by language and image style; Arabic OCR in particular
  can be weak. Spot-check samples and report the error level you observed.
- The content belongs to its creator. This workflow is for study, research,
  and personal knowledge bases. Republishing, selling, or training products
  on someone else's corpus needs the owner's permission and a check of the
  platform's terms.
- Deleted or private posts stay deleted and private; do not reconstruct
  them from caches or third-party mirrors.
