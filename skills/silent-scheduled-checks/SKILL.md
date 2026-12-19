---
name: silent-scheduled-checks
description: Run recurring checks that stay silent while things are healthy and speak only on a defined, measurable failure. Give every check a precise stall definition, written reporting conditions, one self-repair attempt verified before reporting, and no repeat alerts for a known issue — while never letting silence hide the failure of the check itself. Use for any scheduled monitoring of pipelines, services, queues, or long-running agent work.
---

# Silent scheduled checks

## Purpose

A check that reports "all fine" every half hour trains the user to ignore
it, and a check that stays silent through a real stall is worse than none.
The fix is a written contract: exactly what counts as failure, exactly when
to speak, silence otherwise.

## Workflow

1. **Define the stall measurably.** "Stuck" is not a definition. Write it
   as numbers, for example: work remaining greater than zero AND zero new
   outputs in the last 35 minutes. Note the completion case explicitly:
   remaining equals zero means finished, not stalled, and must never alert.
2. **Write the reporting conditions before scheduling.** Report only on:
   a rule violation in new output, a stall by the definition above, or a
   regression in the instructions or configuration the work runs under.
   Everything else — routine progress, expected idle, a known issue already
   reported — is silence.
3. **Measure, do not eyeball.** Each run records the numbers it checked
   (remaining, new outputs since last run, timestamps) in a log, even when
   it stays silent. Silence with a log is auditable; silence without one
   is just absence.
4. **Self-repair once, verify, then report.** On a defined failure, attempt
   the known fix once (restart the dead layer, in dependency order), then
   prove recovery with evidence — output counts rising between two checks,
   a real request answered — before telling the user. Report what failed,
   what was done, and the proof it works now. If the repair fails, report
   that instead; do not loop repairs silently.
5. **Never repeat a known alert.** If the same issue was already reported
   and nothing changed, stay silent. A new message requires new information:
   it got worse, it recovered, or a decision is now needed.
6. **The check itself can fail — loudly.** If the check cannot run, cannot
   read its inputs, or its own tooling errors, that is a reportable event,
   not a silent skip. Silence must only ever mean "checked, healthy".

## Limits

- A stall definition tuned for one pipeline misfires on another; thresholds
  (window length, zero-output rule) must be set from the work's real pace.
- Self-repair is only for known, reversible fixes. Anything destructive,
  costly, or previously stopped by the owner on purpose is reported, never
  auto-restarted.
- Silent checks hide slow degradation that never crosses the threshold;
  review the logged numbers periodically, not only the alerts.

## Verification

- The stall definition and reporting conditions exist in writing, with
  numbers, before the schedule starts.
- Logs show each run's measurements, including silent runs.
- Every alert sent matches a written condition, and no alert repeats a
  known unchanged issue.
- A simulated check failure produces a report, proving silence cannot hide
  a broken check.
