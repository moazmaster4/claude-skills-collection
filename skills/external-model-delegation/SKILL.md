---
name: external-model-delegation
description: Delegate a task to an external model or agent service and accept its output only after verification. Brief with scope, expected file count, and prohibitions up front; prove the brief actually sent by reloading the conversation; resend once on failure; never switch models mid-task under congestion; and accept output by counting and checking files on disk, not by trusting the executor's report.
---

# External model delegation

## Purpose

External executors fail in ways their own reports hide: the brief never
sent, half the files produced, a summary claiming completeness that the
disk contradicts. Delegation works when sending is proven and acceptance
is measured, not narrated.

## Workflow

1. **Write a brief that can be checked.** Open with scope: exactly what is
   in and out. State the expected output in countable terms — number of
   files, their names or naming pattern, where they land. List
   prohibitions explicitly: what not to touch, send, publish, or invent.
   A brief without a countable expectation cannot be verified later.
2. **Prove the brief sent.** After sending, reload the conversation or
   task view and confirm your message is actually there, complete and
   untruncated. Interfaces drop, truncate, and misdirect messages; the
   send button is not evidence.
3. **Resend once on failure.** If the brief did not land, send it once
   more and re-prove. If it fails again, stop and diagnose the channel
   instead of flooding it with copies that may all execute later.
4. **Do not switch models under congestion.** When the chosen model is
   slow or queued, waiting preserves the quality you selected it for.
   Switching to whatever responds fastest silently changes the executor
   whose output quality your verification was calibrated against.
5. **Monitor production, not promises.** While it runs, watch for actual
   output appearing — files, commits, artifacts — on an interval. A
   session that reports progress without producing anything is stalled,
   whatever it says.
6. **Accept by counting on disk.** When it claims completion, count the
   files, check names against the brief, open a sample, and run whatever
   structural checks the task defines. Compare against the expected count
   from step 1. The executor's summary is a claim; the disk is the fact.
7. **Report the gap honestly.** Delivered versus expected, what failed
   checks, what is missing. Partial delivery reported as partial is
   usable; partial delivery reported as complete poisons downstream work.

## Limits

- Interface details of any specific service change; treat click-paths as
  examples, keep the proof and counting steps as the rules.
- Verification depth is bounded by your checks. Structural checks catch
  missing and malformed output, not subtle wrongness — sample-reading
  remains necessary for quality.
- Some services cannot expose output as files. Then define the countable
  equivalent before delegating, or accept that verification is weaker and
  say so.

## Verification

- The sent brief was seen in the reloaded conversation, complete.
- At most one resend occurred, and it was re-proven the same way.
- Acceptance cites file counts and check results from disk, compared with
  the brief's expected count.
- The model that produced the output is the model that was briefed.
