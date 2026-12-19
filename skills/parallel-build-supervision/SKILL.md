---
name: parallel-build-supervision
description: Supervise a long parallel build — many agents or workers producing files over hours — without collisions, silent death, or false recovery claims. Separate scopes with one owner per slice, one supervisor, an append-only checkpoint, gradual parallelism measured against memory, and recovery proven by output rising between two checks. Use for large file-producing runs, not short tasks.
---

# Parallel build supervision

## Purpose

Parallel workers fail in three quiet ways: two workers write the same slice,
a worker dies and nobody notices, and a restart is declared "recovered"
while nothing is actually being produced. This workflow makes each failure
visible and measurable.

## Workflow

1. **Split into disjoint slices, one owner each.** Partition the work so no
   two workers can write the same output. Record the partition before
   starting; a worker that finishes early takes a new unowned slice, never
   half of someone else's.
2. **One supervisor assigns and records.** A single supervisor hands out
   slices and is the only writer of the checkpoint. Workers report results;
   they never edit shared state. This removes write collisions and gives
   one place that knows the true state.
3. **Checkpoint is append-only.** Each completed unit appends one line:
   unit id, worker, status, output paths. Lines are never rewritten or
   deleted, so a crash loses at most the in-flight unit and progress can be
   recounted from the file at any time.
4. **Raise parallelism gradually, measured.** Start with few workers and
   increase while watching memory and error rate on the actual machine.
   The stable ceiling is an empirical number for that environment — in one
   long build 8 workers were stable while 10, 12, and 24 collapsed on
   memory. When failures appear, drop back below the last stable level.
5. **Check production, not process existence.** On a fixed interval, count
   completed units from the checkpoint and new output files on disk. A
   running process that produces nothing is stalled, whatever its status
   says. Define "stalled" in writing before the run, for example: work
   remains and zero new outputs in the last interval.
6. **Recover in dependency order.** When shared services and workers die
   together (reboot, daemon restart), restart shared services first, prove
   each one answers a real request, then restart workers. Restarting
   workers against a dead service just manufactures errors.
7. **Prove recovery by rising output.** After a restart, take two counts a
   few minutes apart. Recovery is real only when completed units or output
   files increased between the checks. Report those two numbers, not the
   intention to recover.

## Limits

- Designed for long, file-producing builds. For a handful of tasks this is
  overhead; run them directly.
- Ceilings do not transfer between machines or providers. Measure again
  whenever the environment changes.
- Append-only checkpoints grow; archive by segment, never by editing.
- A supervisor is a single point of failure by design — keep its state in
  the checkpoint file so a new supervisor can resume from disk.

## Verification

- Completed count comes from recounting the checkpoint, and distinct units
  are counted once even if a unit was retried.
- No slice has two owners in the assignment record.
- Every recovery claim cites two output counts showing an increase.
- Remaining work is stated as total minus verified done, never estimated
  from elapsed time.
