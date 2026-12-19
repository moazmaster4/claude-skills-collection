---
name: cross-model-handoff
description: Hand complete work to another model, account, or person and prove it arrived complete. Send the full file package with an inventory that separates verified working parts from paper design and missing parts, state direct and recursive counts separately, verify arrival on the recipient side, and resend truncated material in smaller parts. Use whenever context must move between models or accounts without silent loss.
---

# Cross-model handoff

## Purpose

Handoffs lose things silently: a link instead of the files, a summary
instead of the work, a truncated upload nobody noticed. The recipient then
builds on a partial picture and both sides think the transfer succeeded.
This workflow makes completeness checkable by the recipient.

## Workflow

1. **Send the complete package, not pointers.** Actual files, not links to
   files the recipient may not open, not excerpts presented as the whole,
   not a summary of work the recipient is supposed to continue. If size
   forces splitting, split into numbered parts and say how many there are.
2. **Include an inventory-and-gaps file.** One document listing every file
   in the package and, separately, three honest categories: parts verified
   working (and how they were verified), parts that are design on paper
   only, and parts known missing or unfinished. The recipient must be able
   to tell tested reality from intention without asking.
3. **Count direct and recursive separately.** State how many items sit
   directly in each folder and how many exist recursively, as two numbers.
   "39 files" that means 6 direct plus 33 in a subfolder is exactly the
   kind of conflation that makes recipients think files are missing — or
   present.
4. **Prove arrival on the recipient side.** The recipient lists what
   actually arrived — file names and counts, ideally sizes or hashes — and
   that list is compared against the inventory. Sender-side "sent" is not
   evidence; recipient-side "received and counted" is.
5. **Resend truncated material in smaller parts.** When the comparison
   shows a file arrived cut or missing, resend that file alone or in
   smaller pieces, then re-verify that piece. Do not resend everything and
   do not assume the second attempt landed without the same check.
6. **State what the recipient should do first.** The inventory ends with
   the entry point: which file to read first, what decision or task is
   theirs, and what is explicitly out of scope or already decided.

## Limits

- Proof needs recipient cooperation or a read-back interface. If neither
  exists, say the handoff is unverified rather than implying it landed.
- Inventories rot. Regenerate counts at send time; an inventory from last
  week describes a package that no longer exists.
- Completeness is not quality. This workflow proves the recipient has
  everything, not that everything is good.

## Verification

- Recipient-side file list matches the inventory exactly, direct and
  recursive counts both.
- Every file is categorized as verified, paper-only, or missing, with the
  verification method named for the first category.
- Any truncated item was resent smaller and re-verified individually.
- No part of the package is reachable only through a link the recipient
  has not confirmed opening.
