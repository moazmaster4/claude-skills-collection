---
name: metered-model-budgeting
description: Run credit-metered model sessions without burning the balance mid-task. Price the session before starting from the live balance and the cost of similar past cycles, keep a full draft on disk before long thinking, route heavy cheap work to cheap models and final judgment to the expensive one, and write a handoff file before rotating accounts. Use whenever model usage is billed per credit or token against a finite balance.
---

# Metered model budgeting

## Purpose

Metered models fail expensively: a session thinks for an hour, the balance
hits zero, and the work exists only inside a dead conversation. Budgeting
means knowing the price before starting, keeping the work on disk at all
times, and spending expensive judgment only where it changes the outcome.

## Workflow

1. **Measure the balance live.** Read the actual current balance from the
   provider before planning. Estimates from memory are how sessions start
   already unaffordable.
2. **Price the session from similar cycles.** Look at what comparable past
   sessions actually cost — same task type, similar size — and budget from
   that, with headroom. If no comparable cycle exists, run a small probe
   first and price from its measured cost.
3. **Draft fully on disk before long thinking.** Write the complete first
   draft of the deliverable to a file early, then improve it section by
   section. If credits run out at any point, the disk holds a usable
   artifact instead of nothing. Update the file as thinking progresses;
   never let the only copy live in the conversation.
4. **Route by cost of being wrong.** Bulk work — extraction, formatting,
   first drafts, wide search — goes to the cheapest model that does it
   adequately. The expensive model gets final judgment: decisions,
   verification, and the parts where an error is costly. Paying premium
   rates for bulk tokens is the most common budget leak.
5. **Watch burn against the plan.** Check balance at natural checkpoints
   and compare with the priced estimate. If burn is running ahead, cut
   scope deliberately — fewer sections, shallower search — rather than
   discovering zero mid-sentence.
6. **Write the handoff before rotating accounts.** A new session or account
   inherits nothing. Before switching, save a handoff file: goal, state,
   what is done and verified, what remains, key decisions and why, and
   where the files are. The next session starts by reading it, not by
   re-deriving context at full price.

## Limits

- Cost estimates are approximations; model pricing and your task size both
  move. Re-price when either changes.
- Cheapest-adequate routing requires knowing each model's real quality on
  your task type. Test on a sample before routing a large batch.
- A draft on disk is insurance, not quality. Budget must still leave room
  for the verification pass, or the saved draft is confidently wrong.

## Verification

- Session cost is reported as balance before minus balance after, measured,
  not estimated from token counts alone.
- The deliverable file existed on disk before the expensive thinking
  started, and its timestamps show section-by-section updates.
- The handoff file was written before any account rotation and a fresh
  session could resume from it alone.
- Expensive-model usage is concentrated in judgment steps, visible in the
  session record.
