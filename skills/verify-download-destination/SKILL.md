---
name: verify-download-destination
description: Prove which browser and device will receive files before downloading anything from a signed-in site. Name the receiving browser and device before the first click, download one small file and verify it on disk by name and size, and only then run the bulk download against an expected inventory with a final reconciliation. Use whenever an agent downloads from an account session, a chat, a drive, or any site where the download could land on the user's phone instead of the agent's machine, or the reverse.
---

# Verify download destination

## Purpose

Downloads go to the device running the browser, which is not always the
device the user thinks it is. Discovering that after clicking through a
whole list wastes the run and can dump files onto the user's phone. Prove
the destination with one file first.

## Workflow

1. **Name the receiver before the first click.** State explicitly: which
   browser, on which device, signed in as whom, and which folder files will
   land in. If the session lives on the user's own device, say so — signing
   in there changes the destination, and that is a decision for the user,
   not a shortcut.
2. **Download exactly one small file.** Pick the smallest item in the list.
   One file, then stop.
3. **Verify on disk.** Check the expected folder for that file by name and
   size, and confirm it opens or parses. "The browser showed a download
   toast" is not verification; the file on the receiving disk is.
4. **Only then go bulk.** Write the expected inventory first: how many
   files, their names or types, approximate total size. Download against
   that list, keeping a ledger of done / failed / skipped so an
   interruption resumes instead of restarting.
5. **Reconcile at the end.** Compare the inventory with what is actually on
   disk: count, names, sizes. Report verified files only. A file that was
   clicked but never landed counts as missing, not downloaded.
6. **Stop on unknown outcomes.** If a download's result is unknown — no
   file, no error, a stalled progress bar — stop and resolve that one
   before clicking more. Repeating clicks on an unknown state is how
   duplicates and wrong-device dumps happen.

## Limits

- Some sites force downloads through the signed-in device only; if that
  device is the user's phone and they did not agree to receive files there,
  the correct move is to stop and ask, not to proceed quietly.
- File sizes from a listing can differ from sizes on disk (compression,
  re-encoding); reconcile by name and presence first, size as a sanity
  check, not an exact match requirement.
- Verification proves arrival, not content quality; a corrupt or wrong file
  can still land successfully.

## Verification

- The receiving browser, device, and folder were named before downloading.
- One pilot file was confirmed on disk by name and size before the bulk run.
- Final report reconciles expected inventory against files on disk, with
  missing and failed items named.
