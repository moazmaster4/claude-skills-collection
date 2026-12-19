---
name: telegram-files-to-text
description: Pull the files from a Telegram chat or study bot — with the account owner's consent and their own sign-in — download them to the agent's machine, extract their text, and turn them into a unit map and a question bank for study. Use when books, notes, or exam files are trapped inside a chat instead of on disk.
---

# Telegram files to text

## Purpose

Turn a chat full of documents into organised study material: extracted text
per file, a map of units and topics, and a question bank whose answers come
from the source files, not from the model's memory.

## Workflow

1. **Consent and sign-in belong to the owner.** The account holder signs in
   themselves and explicitly agrees to the download. Never ask for their
   password, login code, or session files in chat, and never store them.
   If sign-in cannot be completed by the owner, stop and say so.
2. **Inventory before downloading.** List the chat's files first: name,
   type, size, and date. Agree on which files are in scope. A count agreed
   in advance is what makes "all files downloaded" checkable later.
3. **Download to the agent's machine.** Files land in the workspace where
   the agent works, not on the owner's phone. Prove the destination with
   the first file — name and size on disk — before downloading the rest in
   bulk.
4. **Extract text per file.** Pull text from PDFs and documents directly;
   OCR scanned pages and images. Keep one text file per source file, named
   so it traces back to the original. Report files that yield no usable
   text instead of silently dropping them.
5. **Build the unit map.** Organise the extracted text into units, chapters,
   and topics, noting which source file each part came from and where
   sources overlap or disagree. Flag disagreements; do not resolve them
   silently.
6. **Build the question bank.** Write questions from the extracted text
   only: multiple choice, true/false with correction, compare, and
   map-or-diagram questions where the subject needs them. Every question
   carries its answer, a short explanation, and the source it came from.
   A question whose answer is not in the sources does not belong in the
   bank.
7. **Verify against the inventory.** Downloaded count versus inventory
   count, extracted count versus downloaded count, and a spot-check that
   sampled answers really appear in their cited source text.

## Limits and rights

- Arabic OCR is weak on many engines; scanned Arabic pages need sampling
  and error reporting, and key numbers or names must be checked against
  the page image before they enter a question bank.
- Bots and channels can change or delete files; the inventory is a
  snapshot with a date, not a guarantee of completeness.
- The material belongs to its authors and to the account owner who shared
  it. Study use by that owner is the intended scope; republishing the
  files or the extracted text needs the rights holder's permission.
- Private chats stay private: extract only what the owner agreed to, and
  do not forward chat content anywhere else.
