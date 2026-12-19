# Engine selection worksheet

One page. Fill it in before touching any setting. Saving tokens is easy; saving them without
breaking the model's outputs is the whole job.

## 1. What is the payload actually made of?

Tick one dominant category — the engine is chosen by payload shape, not by vibe.

- [ ] Structured machine output: terminal, build logs, test runners, `git`, CI, stack traces
      → **RTK** territory
- [ ] Human prose: chat history, documentation, natural language
      → **Caveman** territory
- [ ] Both, interleaved (a coding agent's real traffic)
      → **stacked**, `["rtk", "caveman"]`
- [ ] Browser / Playwright MCP accessibility trees
      → **MCP accessibility filter** (already on by default — tune, do not enable)

## 2. Does it repeat?

This question decides whether you need compression at all.

- [ ] The **same** requests recur often → fix the **cache** first. It is the only lossless lever.
      Read `/api/cache/stats` and check the hit rate before touching compression.
- [ ] Payloads are **novel** almost every time → compression is the right lever; the cache
      cannot help you.

If you ticked the first box and then enabled compression anyway, you may have solved a
problem you do not have while creating one you did — compression can perturb cache keys.

## 3. What is the fidelity budget?

Be honest about what the model must still be able to see.

| If losing this is acceptable… | …then this is safe |
|---|---|
| Repeated boilerplate, ANSI codes, timing noise, near-identical lines | `rtk` |
| Filler words, redundant phrasing, politeness in chat history | `standard` caveman |
| Some connective tissue in long prose | `aggressive` |
| Nothing — the request is about to fail from context exhaustion anyway | `ultra`, as recovery |

`ultra` is documented as a **recovery** mode for context pressure, not a default. Do not run it
prophylactically.

## 4. Measure — do not assume

```bash
./scripts/compression-preview.sh <real-payload-file> --show
```

Record the result here, then read the `--show` output for the winner:

| Mode | original | compressed | savings_pct | Can a human follow it? |
|---|---|---|---|---|
| `off` (control) |  |  | 0% | yes |
| `lite` |  |  |  |  |
| `standard` |  |  |  |  |
| `aggressive` |  |  |  |  |
| `ultra` |  |  |  |  |
| `rtk` |  |  |  |  |
| `stacked` |  |  |  |  |

**Rule: a mode whose compressed text a human cannot follow is disqualified, whatever its
savings_pct says.** The published ranges (RTK 60–90%, Caveman 46%, stacked 78–95%) are vendor
figures and were not reproduced on your payload.

## 5. Apply, then verify on real traffic

```bash
curl -X PUT "$OMNIROUTE_BASE_URL/api/settings/compression" \
  -H "Authorization: Bearer $OMNIROUTE_API_KEY" -H "Content-Type: application/json" \
  -d '{ "mode": "<winner>", "enabled": true }'
```

Then check the two things no statistic measures:

- [ ] Baseline captured **before** the change (`/api/cache/stats`, `/api/settings/compression`)?
- [ ] Cost per 1k requests, before → after?
- [ ] **Model output still correct** on a task you already know the right answer to?

If the last box cannot be ticked, roll back with `{"enabled": false}` and step the intensity
down one level instead of going straight to off.

## 6. Not sure? Default posture

Novel large payloads, coding agent, no strong opinion: **`rtk`**. It targets the payload type
agents produce most often, it does not touch prose, and it is the single most conservative of
the big-win options. Move to `stacked` only when `rtk` alone proves insufficient on your numbers.
