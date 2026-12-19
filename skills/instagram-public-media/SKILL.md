---
name: instagram-public-media
description: Download known public Instagram posts and reels for study, archiving, or analysis, without logging in. Works from explicit URLs or shortcodes; discovering a whole account without access is unreliable and must be reported as such.
---

# Instagram public media

## Purpose

Save specific public posts/reels you already have links to, so they can be
studied frame by frame, transcribed, or archived before they disappear.

## Workflow

1. **Start from known links.** Collect the exact post/reel URLs or shortcodes
   first. Downloading a known public item and discovering everything an
   account ever posted are different problems; only the first is dependable
   without an account.
2. **Download and probe.** Fetch the media file, then verify it with a media
   probe (duration, resolution, audio stream present). A file that exists is
   not proof it is complete or playable.
3. **Record metadata separately.** Caption, date, and URL go into a sidecar
   record, not into the filename. Note what the platform does not expose
   without login (for example view counts) as unavailable, never estimated.
4. **Transcribe and OCR if the goal is text.** Speech goes through local
   transcription; on-screen text through OCR. Keep a quality gate: an item
   whose text is empty or garbage is flagged, not silently counted as done.

## Failure modes — stop, do not push

- Rate limit (429), login wall, or checkpoint: stop that route. Retrying
  harder converts a pause into a block.
- Account discovery returning a partial list: report it as partial with the
  count found, never as the account's full archive.
- Private or age-gated content: out of scope. Do not look for workarounds.

## Rights

Downloaded media stays the creator's property. Use it for private study and
analysis; republishing, reposting, or commercial reuse needs permission.
Keep the source URL with every file so attribution is never lost.
