---
name: proxy-watchdog
description: Monitor local proxies and the services behind them, and recover them in dependency order when they die. Health means a real request answered, not a process existing. Restart only the dead layer, prove the port replies, and never restart a service whose consumer was intentionally stopped. Use wherever a local proxy chain feeds agents or tools.
---

# Proxy watchdog

## Purpose

Local proxy chains die quietly: the process list looks fine while requests
hang, or a reboot kills two layers and the survivor logs errors forever.
A watchdog's job is to detect real failure, restart exactly what died in
the right order, and prove service with evidence.

## Workflow

1. **Map the dependency chain first.** Write down the layers in order —
   for example upstream session, bridge, proxy, consumer — and which layer
   each consumer actually needs. Recovery order comes from this map, not
   from guesswork during an outage.
2. **Check with a real request.** Periodically send an actual small request
   through each layer and require a sane response within a timeout.
   Process existence, an open port, or a recent log line are not health;
   a hung process passes all three.
3. **Restart only the dead layer, in order.** When a layer fails its real
   request, restart that layer, then re-check it before touching anything
   downstream. If several layers are dead, restore from the most upstream
   one forward, proving each before starting the next.
4. **Prove the port replies.** After a restart, send the real request
   again and record the response. "Started" is not "serving". Then confirm
   consumers reconnect and their output actually resumes — files or
   results increasing between two checks.
5. **Respect intentional stops.** If a consumer was stopped on purpose by
   its owner, do not restart its proxy just because the chain is down.
   A watchdog that resurrects deliberately stopped work creates the
   incident it exists to prevent. Record intentional stops where the
   watchdog can read them.
6. **Do not knock on a rate-limited provider.** If the failure is an
   upstream 429 or cooldown, waiting is the fix. Repeated restart-and-probe
   cycles against a rate limit make the limit longer, not shorter.
7. **Log every action with its evidence.** Time, layer, check result,
   action taken, post-restart proof. When the same layer dies repeatedly,
   the log is what turns anecdotes into a pattern worth fixing.

## Limits

- A watchdog restarts; it does not diagnose root causes. Repeated deaths
  need a human or agent reading the log, not a faster restart loop.
- Health checks cost requests. Keep them small and infrequent enough that
  the cure is cheaper than the disease, especially against metered or
  rate-limited upstreams.
- Automatic restart of anything holding a session can lock accounts if it
  loops. Cap restart attempts per window and escalate instead of looping.

## Verification

- Every "healthy" claim in the log is backed by a real request response,
  with latency or status recorded.
- Every restart is followed by a successful probe of that layer before
  downstream layers were touched.
- Intentionally stopped consumers stayed stopped across watchdog cycles.
- Recovery of the whole chain is shown by consumer output rising between
  two counts, not by services merely running.
