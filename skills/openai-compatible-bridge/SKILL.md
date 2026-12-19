---
name: openai-compatible-bridge
description: Build a small local bridge that exposes a chat service you have an account with through an OpenAI-compatible API, so tools that speak that protocol can use it. Localhost only, health/models/chat endpoints, a strict gate that the returned model name matches the requested one literally, and silent waiting after rate limits. This is a general pattern; review the target platform's terms of service before building or publishing a bridge for any specific service.
---

# OpenAI-compatible bridge

## Purpose

Many tools only speak the OpenAI chat-completions protocol. A thin local
bridge translates that protocol to a service you already use, so your own
tools can call it without each tool learning a new API. The bridge is a
pattern, not a product: what it may connect to is governed by the target
platform's terms.

## Workflow

1. **Check the terms first.** Before writing code, read the target
   platform's terms of service and API policy. If automated access or
   proxying is prohibited, stop. This step is not optional and its answer
   is not transferable between platforms.
2. **Bind to localhost only.** The bridge listens on `127.0.0.1` and nothing
   else. It holds your session; exposing it on a network exposes your
   account. One bridge instance serves one account.
3. **Implement the minimal surface.** Three endpoints are enough:
   a health/readiness check that answers only when the upstream session is
   actually usable, a models list naming exactly what the bridge can serve,
   and chat completions that translate request and response shapes,
   including streaming if your tools need it.
4. **Gate on the returned model name.** After each upstream call, compare
   the model identifier in the response with the name the client requested,
   literally. If they differ, fail the request loudly instead of silently
   serving a different model under the requested name. Silent substitution
   is how benchmarks and budgets get quietly corrupted.
5. **Respect rate limits by waiting silently.** On HTTP 429 or an explicit
   cooldown signal, stop calling and wait; do not retry in a loop and do
   not hammer with health checks. Surface the wait to the client as a
   proper error or delay, and resume only after the cooldown.
6. **Keep credentials out of everything.** Session material lives in the
   platform's own storage or a local secret store, never in code, logs,
   prompts, or a repository. If a credential ever appears in a log or chat,
   treat it as exposed and rotate it.
7. **Test end to end with a real client.** Point an actual
   OpenAI-compatible tool at the bridge, list models, send a chat, and
   confirm the reply and the returned model name. A bridge that only
   passes its own unit tests is not verified.

## Limits

- This describes a general pattern. Publishing or distributing a bridge
  for a specific platform requires reviewing that platform's terms first;
  some prohibit exactly this.
- Upstream interfaces change without notice. Expect maintenance, and make
  failures loud rather than degrading silently.
- Session-based access can expire or rotate; the bridge must report
  "not ready" honestly instead of queueing requests into a dead session.
- Never use a bridge to evade rate limits, quotas, or access controls.
  Waiting out a limit is compliance; routing around it is not.

## Verification

- The listening socket is bound to localhost, confirmed from the OS, not
  from configuration intent.
- A real client completed a chat round-trip and the returned model name
  matched the requested name character for character.
- A simulated or observed 429 produced waiting, not retries.
- No credential value appears in code, logs, or version control history.
