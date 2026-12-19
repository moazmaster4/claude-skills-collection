---
name: course-from-masters
description: Turn a knowledge base of masters into a sequential course of lessons without inventing numbers or attributing claims to sources. Use when the knowledge already exists as reference documents and people need to learn it in order.
---

# Course from masters

## Purpose

Convert reference knowledge into teachable sequence: lessons that build on
each other, with every figure traceable to the material behind that lesson.

## Workflow

1. **Design the curriculum from the masters.** Group masters into units and
   lessons in dependency order: what must be understood before what. Each
   lesson names the exact masters it is built from.
2. **Fix a lesson skeleton.** Explanation, worked example, execution steps,
   common mistakes, exercise and checklist, summary — the same sections in
   every lesson, sized so lessons stay comparable.
3. **Write the knowledge directly.** No source attribution, no author names,
   no file names or group codes in the prose. The lesson teaches the idea;
   provenance lives in the masters, not in the student's face.
4. **Bind every number to its source and condition.** A figure may appear
   only if it exists in that lesson's masters, stated with the condition
   under which it was observed. Numbers change with market and offer; say
   so instead of presenting them as constants.
5. **Show both sides of disagreements.** Where masters conflict, the lesson
   presents both positions and the condition that decides between them.
6. **Gate acceptance.** A checker validates structure and length; a fidelity
   gate verifies every number against the lesson's masters. A lesson that
   fails either gate is rewritten, not shipped. One supervisor writes the
   progress checkpoint so parallel lesson writers never collide.

## Evidence

Three full courses have been produced this way — 30, 40, and 60 lessons,
130 in total — and the fidelity gate demonstrably works: it rejected a
lesson containing a percentage that existed nowhere in its masters.

## Limits

- The course can be no better than the masters; thin or biased masters make
  thin or biased lessons.
- Fidelity checking proves numbers exist in sources, not that the teaching
  order works. Someone must still read lessons as a student.
- Removing attribution removes authority cues; the writing must earn trust
  through clarity and worked examples instead.

## Verification

- Lesson count per unit reconciles with the curriculum; no gaps, no extras.
- Every number in a sampled lesson is found in its named masters with its
  condition.
- No author names, file names, or internal codes appear in lesson prose.
- Numbered lists are sequential after edits — renumbering bugs survive
  automated checks, so grep the numbering before delivery.
