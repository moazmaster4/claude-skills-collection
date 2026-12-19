---
name: agent-waves
description: Run many parallel agents or model calls in controlled waves with a ledger and backoff, instead of one simultaneous burst that rate-limits, fails together, and loses track of what finished. Use for batch research, extraction, classification, or generation over hundreds of items.
---

# Agent waves

## Why waves

Providers rate-limit bursts. When 100 requests fire at once and all fail, you
have spent the quota and learned nothing. Waves trade a little speed for
survivable failure: each wave is small enough to succeed, and its results are
recorded before the next wave starts.

## Workflow

1. **Define the unit of work** so one agent finishes one item independently:
   one source, one company, one file. If units share state, they are not
   parallel units.
2. **Write the ledger first.** One row per item: id, status
   (pending/running/done/failed), output path, error. The ledger is the
   single source of truth for progress and resume.
3. **Size the wave to the provider,** not to your impatience. Start small,
   measure success rate and latency, then grow. On rate-limit errors, shrink
   the wave and back off — do not retry the same burst.
4. **Verify each wave's output before launching the next.** Count successful
   distinct items only. Scripted or templated filler that looks like output
   is a failure, not a success.
5. **Checkpoint between waves.** If the process dies, resume from the ledger:
   done items are skipped, failed items are retried with the error attached,
   nothing is redone blindly.
6. **Stop conditions:** a wave with zero successes, repeated identical
   errors, or output quality collapsing. Report the measured state — done X
   of Y, failed Z, remaining — instead of pushing more waves into a wall.

## Reporting

Progress is numbers from the ledger, not impressions: items done, failed,
remaining, current wave size, last error class. "Almost finished" without
counts is not a status.
