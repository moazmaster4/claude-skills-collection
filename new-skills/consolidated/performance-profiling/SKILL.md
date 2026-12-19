---
name: performance-profiling
description: Systematic performance profiling and optimization for Node.js, Python, and Go. Use when an app is slow, P50/P95/P99 latency exceeds SLA, memory grows over time (suspected leak), bundle size ballooned, database queries exceed ~100ms, or before a traffic spike (load test). Produces flamegraphs, heap analysis, N+1 detection, and before/after measured verification.
version: 2.0.0
metadata:
  source_skill: performance-profiler
  domain: engineering
  category: Performance Engineering
  languages: [nodejs, python, go]
  bundled_assets:
    - scripts/performance_profiler.py
    - references/profiling-recipes.md
---

# Performance Profiling

Systematic performance profiling for Node.js, Python, and Go applications: CPU, memory, I/O,
and database bottlenecks; flamegraphs; bundle-size analysis; N+1 detection; and load testing
with k6. **Always measure before and after.**

---

## When to Use

- The app is slow and you don't know where the bottleneck is.
- P99 latency exceeds the SLA before a release.
- Memory usage grows over time (suspected leak).
- Bundle size increased after adding dependencies.
- Preparing for a traffic spike (load test before launch).
- Database queries take >100ms.
- A dependency or PR review raises perf-risk flags in a repo you've never profiled.

**When NOT to use:** correctness bugs, feature work, or a service with no latency/throughput
requirement. Premature optimization is listed in the pitfalls for a reason — fix correctness
first, then performance.

---

## Golden Rule: Measure First

```
WRONG: "I think the N+1 query is slow, let me fix it"
RIGHT: Baseline → Profile → Confirm bottleneck → Fix ONE thing → Re-measure → Verify
```

Record a baseline **before** touching anything: `P50, P95, P99` latency, `RPS`, error rate,
and memory usage. A fix without a before/after number is not a fix — it is a guess.

---

## Modes

All modes originate from the `performance-profiler` skill. They are complementary methods for
the same job: **find the bottleneck, then prove the fix worked.** Pick the mode that matches
the suspected bottleneck class; when unknown, start with Mode 0 (static scan) and Mode 1/2/3
(CPU sampling) before anything else.

### Mode 0 — Static Repo Scan (no runtime needed)

Zero-dependency triage of perf risk indicators: large files, dependency counts, bundle-like
weight. Fastest way to find candidates before standing the app up.

```bash
# Text report
python3 scripts/performance_profiler.py /path/to/project

# JSON output for CI integration
python3 scripts/performance_profiler.py /path/to/project --json

# Custom large-file threshold (script default is 512KB)
python3 scripts/performance_profiler.py /path/to/project --large-file-threshold-kb 256
```

Reads `package.json`, `requirements.txt`, **`pyproject.toml`** (PEP 621 + Poetry), and
`go.mod`. Skips `.git`, `node_modules`, build dirs, and virtualenvs (venv binaries otherwise
pollute the large-file report). Use to spot a 6MB lockfile or a 40-dependency package.json
before running anything.

### Mode 1 — Node.js CPU & Memory

```bash
# clinic.js — best in development (NOT production; it instruments the process)
clinic flame -- node dist/server.js          # CPU flamegraph
clinic heapprofiler -- node dist/server.js   # heap profiler
clinic bubbles -- node dist/server.js        # event-loop blocking bubbles

# Built-in V8 profiler (no extra install)
node --prof dist/server.js
node --prof-process isolate-*.log | head -100

# Inspector for interactive recording
node --inspect dist/server.js   # Chrome DevTools → Performance → Record
```

Generate load while profiling — a flamegraph of an idle server is meaningless:

```bash
autocannon -c 50 -d 30 http://localhost:3000/api/tasks &
clinic flame -- node dist/server.js
```

Heap-snapshot diffing for leak hunting (protect the endpoint with auth — it dumps process
memory):

```javascript
import v8 from 'v8'
app.post('/debug/heap-snapshot', (req, res) => {
  res.json({ snapshot: v8.writeHeapSnapshot(`heap-${Date.now()}.heapsnapshot`) })
})
```

```bash
curl -X POST http://localhost:3000/debug/heap-snapshot   # snapshot 1
# ...5 minutes of load...
curl -X POST http://localhost:3000/debug/heap-snapshot   # snapshot 2
# Chrome → Memory → Compare both snapshots
```

Event-loop blocking detection:

```javascript
import blocked from 'blocked-at'
blocked((time, stack) => {
  console.warn(`Event loop blocked for ${time}ms`)
  console.warn(stack.join('\n'))
}, { threshold: 100 }) // alert if blocked > 100ms
```

A heap-growth harness (`references/profiling-recipes.md` has the full script) flags a
possible leak when heap stays >10% above baseline after an explicit `global.gc()` (run with
`--expose-gc`).

### Mode 2 — Python

```bash
# py-spy: samples a RUNNING process with no code changes and low overhead —
# the safest production profiler in this skill.
py-spy top --pid $(pgrep -f "uvicorn")
py-spy record -o flamegraph.svg --pid $(pgrep -f "uvicorn") --duration 30
py-spy record -o flamegraph.svg -- python -m uvicorn app.main:app
```

In containers, py-spy needs to see the target process namespace — profile with
`--pid 1` from inside the same container, or grant `SYS_PTRACE`.

Function-level detail with `cProfile` (dev only — it adds substantial overhead):

```python
profiler = cProfile.Profile()
profiler.enable()
run()              # e.g. 100 iterations of the hot service call
profiler.disable()
pstats.Stats(profiler).sort_stats('cumulative').print_stats(20)
```

Line-by-line memory with `memory-profiler`: `python -m memory_profiler scripts/profile_function.py`
shows per-line `Mem usage` / `Increment`, which pinpoints the allocation site.

### Mode 3 — Go

```go
import _ "net/http/pprof"   // registers /debug/pprof/* handlers
go func() { http.ListenAndServe(":6060", nil) }()
```

```bash
go tool pprof -http=:8080 http://localhost:6060/debug/pprof/profile?seconds=30  # CPU
go tool pprof -http=:8080 http://localhost:6060/debug/pprof/heap                # memory
curl http://localhost:6060/debug/pprof/goroutine?debug=1                        # goroutine leaks
```

For non-HTTP services, use `runtime/pprof` to write profiles to files directly. In the pprof
UI, the **Flame Graph** view shows the tallest bars as the hot paths.

### Mode 4 — Bundle Size

```bash
pnpm add -D @next/bundle-analyzer
ANALYZE=true pnpm build                       # treemap of the bundle
pnpm dedupe --check                           # duplicate packages
npx source-map-explorer .next/static/chunks/*.js
```

Common wins (sizes are approximate, minified — verify your own at bundlephobia.com):

```typescript
import _ from 'lodash'                        // ~71kB   → import debounce from 'lodash/debounce'  // ~2kB
import moment from 'moment'                   // ~68kB   → import dayjs from 'dayjs'               // ~7kB
import HeavyChart from '@/components/HeavyChart'          // → dynamic(() => import('...'), { loading: () => <Skeleton /> })
```

For frontend user-perceived performance, pair bundle analysis with **Core Web Vitals**
(LCP, INP, CLS) — bundle reduction is a proxy metric, Web Vitals are the outcome.

### Mode 5 — Database

```sql
-- PostgreSQL: find the slowest queries in production (pg_stat_statements)
SELECT round(mean_exec_time::numeric, 2) AS mean_ms, calls,
       round(total_exec_time::numeric, 2) AS total_ms,
       round(stddev_exec_time::numeric, 2) AS stddev_ms,
       left(query, 80) AS query
FROM pg_stat_statements
WHERE calls > 10
ORDER BY mean_exec_time DESC
LIMIT 20;

-- Then verify the plan with real timing:
EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT) SELECT ...;
```

Read the plan: **Seq Scan** on a large table → missing index; **Nested Loop** with high row
counts → N+1, switch to JOIN or batch; **Sort** → can an index satisfy the ORDER BY?

```sql
-- MySQL
SET GLOBAL slow_query_log = 'ON'; SET GLOBAL long_query_time = 0.1;
```

N+1 detection: enable ORM query logging and assert the query count in tests —
`expect(queryCount).toBe(1)` fails on the `1 + 20` pattern. In Django, `nplusone`
middleware with `NPLUSONE_RAISE = true` turns N+1 into a test failure. Drizzle/Prisma:
`db.$on('query', () => queryCount++)`.

### Mode 6 — Load Testing (k6)

Stage ramp pattern + thresholds (full script in `references/profiling-recipes.md`):

```javascript
export const options = {
  stages: [
    { duration: '30s', target: 10 }, { duration: '1m', target: 50 },
    { duration: '2m', target: 50 }, { duration: '30s', target: 100 },
    { duration: '1m', target: 50 },  { duration: '30s', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<500', 'p(99)<1000'],
    errors: ['rate<0.01'],
    task_list_duration: ['p(95)<200'],   // per-endpoint SLO, tighter than the default
  },
}
```

```bash
k6 run tests/load/api-load-test.js --env BASE_URL=https://staging.myapp.com
k6 run --out influxdb=http://localhost:8086/k6 tests/load/api-load-test.js
```

---

## Conflict Resolutions (Decision Rules)

**1. k6 threshold: `p(95)<500` (load-test script) vs `p(95)<200` (best practice).**
*Both are conditionally true.* Use `p(95)<500`/`p(99)<1000` as the **generic fleet-wide
default**; use the tighter figure (e.g. `p(95)<200`) as a **per-endpoint SLO** defined in its
own custom metric (`task_list_duration`). Set the real number from the product SLA, never
from this skill.

**2. Large-file threshold: 512KB (script default) vs 256KB (Quick Start example).**
Not a conflict — 256KB is a demonstration of the override flag. Use 512KB for a first pass;
drop to 128–256KB when hunting bundle bloat specifically.

**3. "Profile with realistic data" vs "Never load test production."**
*Both hold.* Run the load against **staging** but with **production-size data** and
production-shaped traffic. If staging cannot hold prod-size data, say so in the report and
treat the numbers as optimistic — a 10-row dev table will not expose a Seq Scan.

**4. Bundle sizes quoted in kB.**
The `moment ~68kB` figure is minified+gzip; `lodash ~71kB` is minified only. Treat all
quoted sizes as **approximate** and confirm against bundlephobia or your own build output
before quoting a number in a PR.

**5. Profiler in production: py-spy yes, clinic.js/cProfile/heapprofiler no.**
Sampling profilers (py-spy, Go pprof, V8 `--prof`) are low-overhead and production-safe.
Instrumenting profilers (clinic.js, cProfile, heapprofiler) materially slow the target —
dev/staging only. When in doubt, sample.

**6. Flat flamegraph (no hot bar).**
This is a result, not a failure: the bottleneck is **not CPU**. Move to I/O wait, lock
contention, external-service latency, GC pressure, or the database — and check that the load
generator is actually saturating the target.

---

## Step-by-Step Procedure

1. **Define the symptom in numbers** — which endpoint, which percentile, under what load. "It's slow" is not a symptom.
2. **Baseline** — record P50/P95/P99, RPS, error rate, memory. Store them; you will need them for the delta table.
3. **Static scan (Mode 0)** — one command, surfaces obvious risk (large files, dep counts, bundle weight).
4. **Hypothesize the bottleneck class** — CPU, memory, I/O, DB, or bundle. Your guess determines the mode.
5. **Profile under realistic load** — apply load (autocannon/k6) *while* sampling. Warm up first: discard the first run or run a warmup stage so JIT/compile/connection-pool effects don't pollute the sample.
6. **Confirm one root cause** — match the profiler evidence to the symptom. If the evidence doesn't match the symptom, your hypothesis was wrong; re-profile, don't guess a fix.
7. **Fix one thing** — isolate the variable so causation is provable. Bundling two fixes invalidates the measurement.
8. **Re-measure identically** — same load profile, same data volume, same warmup. Otherwise the delta is meaningless.
9. **Write the before/after report** (template below) and put it in the PR.
10. **Add a regression guard** — k6 threshold in CI (`p(95) < X`), a query-count assertion, or a bundle-size budget. A win without a guard decays back.

---

## Output Format — Before/After Report

```markdown
## Performance Optimization: [What You Fixed]

**Date:** 2026-03-01
**Ticket:** PROJ-123

### Problem
[1-2 sentences: what was slow, how it was observed]

### Root Cause
[What the profiler revealed]

### Baseline (Before)
| Metric | Value |
|--------|-------|
| P50 latency | 480ms |
| P95 latency | 1,240ms |
| P99 latency | 3,100ms |
| RPS @ 50 VUs | 42 |
| Error rate | 0.8% |
| DB queries/req | 23 (N+1) |

Profiler evidence: [link to flamegraph or screenshot]

### Fix Applied
[What changed — code diff or description]

### After
| Metric | Before | After | Delta |
|--------|--------|-------|-------|
| P50 latency | 480ms | 48ms | -90% |
| P95 latency | 1,240ms | 120ms | -90% |
| P99 latency | 3,100ms | 280ms | -91% |
| RPS @ 50 VUs | 42 | 380 | +804% |
| Error rate | 0.8% | 0% | -100% |
| DB queries/req | 23 | 1 | -96% |

### Verification
Load test run: [link to k6 output]
```

---

## Optimization Checklist — Quick Wins First

```
Database
[ ] Missing indexes on WHERE/ORDER BY columns
[ ] N+1 queries (check query count per request)
[ ] SELECT * when only 2-3 columns are needed
[ ] No LIMIT on unbounded queries
[ ] Missing connection pool (new connection per request)

Node.js
[ ] Sync I/O (fs.readFileSync) in hot path
[ ] JSON.parse/stringify of large objects in a hot loop
[ ] Missing caching for expensive computations
[ ] No compression (gzip/brotli) on responses
[ ] Dependencies required inside a request handler (hoist to module level)

Python
[ ] ORM querysets evaluated repeatedly (no .values() / prefetch_related)
[ ] N+1 via lazy FK access in a template loop
[ ] Large lists built where a generator/iterator would do
[ ] Per-request module imports or re-created clients

Go
[ ] Unbounded goroutine creation (leak) — check /debug/pprof/goroutine
[ ] Mutex contention on a shared map (sync.Map or sharding)
[ ] bytes.Buffer/string concat in a hot loop (use strings.Builder)
[ ] Global state behind a channel where a lock would suffice

Bundle
[ ] moment.js → dayjs/date-fns
[ ] Lodash (full) → lodash/function imports
[ ] Static imports of heavy components → dynamic imports
[ ] Images not optimized / not using next/image
[ ] No code splitting on routes

API
[ ] No pagination on list endpoints
[ ] No response caching (Cache-Control headers)
[ ] Serial awaits that could be parallel (Promise.all)
[ ] Fetching related data in a loop instead of a JOIN
```

---

## Common Pitfalls

- **Optimizing without measuring** — you will optimize the wrong thing.
- **Testing in development** — profile against production-like data volumes.
- **Ignoring P99** — P50 can look fine while P99 is catastrophic.
- **Premature optimization** — correctness first, then performance.
- **Not re-measuring** — always verify the fix actually improved things.
- **Load testing production** — use staging with production-size data.
- **No warmup before sampling** — the first run pays compile/JIT/pool costs.
- **Trusting the load generator blindly** — closed-loop clients with fixed sleeps hide coordinated omission; check that the client isn't the bottleneck.
- **Ignoring container CPU limits** — a cgroup quota of 0.5 CPU makes a 4-core look slow; profile with the deployment's real CPU/memory limits.
- **Quoting a bundle size you didn't measure** — library sizes drift between versions.

---

## Best Practices

1. **Baseline first, always** — metrics before touching anything.
2. **One change at a time** — isolate the variable to prove causation.
3. **Profile with realistic data** — 10 rows in dev vs millions in prod expose different bottlenecks.
4. **Set performance budgets in CI** — `p(95) < X` k6 thresholds, bundle-size budgets, query-count assertions.
5. **Monitor continuously** — Datadog/Prometheus for key paths; distributed tracing (OpenTelemetry) when the request crosses services.
6. **Cache aggressively, invalidate precisely** — and measure the hit rate.
7. **Document the win** — before/after in the PR description motivates the team and preserves the record.

---

## Confidence & Unverified Claims

**High confidence** — profiling tool usage, the measure-before/after discipline, N+1
detection patterns, EXPLAIN plan reading, and k6 staging/threshold patterns: all standard,
well-established practice, internally consistent across the source member's SKILL.md and its
reference file.

**Medium confidence** — the specific bundle-size figures (moment ~68kB, lodash ~71kB,
dayjs ~7kB, lodash/debounce ~2kB). Order-of-magnitude correct and useful for
prioritization, but version-dependent and mixed between minified and gzipped units. Verify
against your own build output before quoting in a PR.

**Low confidence / unverified** — no benchmark was run for this skill. The before/after
tables in the report template are **illustrative placeholders** (P50 480ms→48ms etc.), not
measured results from any real optimization. The `>10% heap growth after GC` leak heuristic
in the memory harness is a rule of thumb, not a calibrated threshold; treat it as a prompt
to investigate, not a verdict.

**Changes made to the inherited script** (verified working, stdlib only): added virtualenv
and cache directories to the traversal exclusion set (venv binaries at 6MB+ were dominating
the large-file report as noise), and added `pyproject.toml` dependency counting for PEP 621
`[project.dependencies]` and Poetry `[tool.poetry.dependencies]` — the original read only
`requirements.txt`, which modern Python projects rarely use.
