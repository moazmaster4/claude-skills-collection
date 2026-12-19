---
name: browser-automation
description: >-
  Build production-grade web automation with Playwright. Use when the user asks
  to scrape a website, extract structured data from pages or tables, automate
  form filling or multi-step browser workflows, capture screenshots or PDFs of
  web pages, manage login sessions at scale, run authenticated downloads, build
  browser-based data pipelines, or evade bot detection while automating a
  browser. NOT for writing test suites or E2E test assertions — use the
  e2e-testing skill for that.
version: 2.0.0
metadata:
  family: browser-automation
  domain: engineering
  tier: powerful
  source_members:
    - browser-automation
  bundled_assets:
    - scripts/scraping_toolkit.py
    - scripts/form_automation_builder.py
    - scripts/anti_detection_checker.py
    - references/playwright_browser_api.md
    - references/data_extraction_recipes.md
    - references/anti_detection_patterns.md
  language: python
  framework: playwright (async API)
---

# Browser Automation

Production-grade web automation workflows with Playwright: data extraction,
form filling, screenshot/PDF capture, session management, and anti-detection
hardening for automation that runs at scale.

This skill is advisory guidance plus three stdlib-only generator/audit scripts.
It is **not** a testing skill — there are no assertions, no test runner, no
fixtures. Testing concerns belong to the `e2e-testing` skill.

## When to use

- Scraping structured data (tables, listings, search results, product cards)
- Automating multi-step browser workflows (login, fill forms, download files)
- Capturing full-page or element screenshots and PDFs
- Extracting data from SPAs and JavaScript-heavy sites
- Building repeatable, schedulable browser data pipelines
- Hardening an existing Playwright automation against bot detection
- Managing authenticated sessions across many runs

## When NOT to use

- **Writing E2E/browser test suites or assertions** → use the `e2e-testing`
  skill (it covers locator priority, web-first assertions, flaky-test taxonomy,
  BrowserStack, TestRail).
- **Testing API endpoints** → hit the API directly; if the site exposes one, an
  API call is faster, more reliable, and less detectable than rendering a page.
- **Load testing or performance benchmarking** → use a performance profiler.

> Boundary rule: `e2e-testing` mentions "browser automation" in its triggers
> because it drives browsers too. The dividing line is the *goal*: extracting
> data or completing a real-world task (this skill) vs. asserting application
> behavior (e2e-testing). If the user wants a `.spec.ts` file with `expect()`,
> that is e2e-testing. If they want a JSON file of scraped prices or a filled-in
> form, that is this skill.

## Why Playwright

- **Auto-wait built in** — no explicit `sleep()` for most actions
- **Multi-browser from one API** — Chromium, Firefox, WebKit, no code changes
- **Network interception** — block resources, mock responses, capture API calls
- **Browser contexts** — isolated sessions without new browser processes
- **Codegen** — `playwright codegen` records actions and emits a script
- **Async-first** — Python `async`/`await` for high-throughput scraping

## Modes

Each mode is a distinct way to get the job done. Pick by what the user asked for.

### Mode 1 — Extract (source: browser-automation)

Pull structured data out of pages. Core mechanics:

**Selector priority (most → least reliable):**
1. `data-testid`, `data-id`, custom data attributes — stable across redesigns
2. `#id` — unique but can change between deploys
3. Semantic elements: `article`, `nav`, `main`, `section`
4. Class-based: `.product-card`, `.price` — brittle when classes are generated
5. Positional: `nth-child()`, `nth-of-type()` — last resort

Use XPath only when CSS cannot express the relationship (ancestor traversal,
text-based selection).

**Pagination strategies:** next-button, URL-based (`?page=N`), infinite scroll,
load-more button. Complete handlers for all four are in
`references/data_extraction_recipes.md`.

**Extraction primitives:**
- Tables → JSON via `<thead>`/`<tbody>` mapping
- Listings → arrays via a field-selector map (supports `::attr(name)` for
  attributes and `::html` for markup)
- Nested/threaded data → recursive in-page evaluation (comment trees, category
  trees, accordions)

### Mode 2 — Form & Workflow (source: browser-automation)

Drive multi-step forms and real-world tasks. Break a multi-step flow into one
function per step; each function fills fields, clicks "Next"/"Continue", and
waits for the next step via URL change or a DOM selector — never a fixed timer.

Covers: login flows, multi-page forms, native `<select>` and custom dropdowns,
file uploads (standard inputs plus drag-and-drop zones via `expect_file_chooser`),
and downloads via `expect_download`.

`scripts/form_automation_builder.py` generates a ready-to-run script from a JSON
field spec:

```json
[
  {"selector": "#email", "type": "email", "value": "user@example.com"},
  {"selector": "#country", "type": "select", "value": "US"},
  {"selector": "#terms", "type": "checkbox", "value": "true"},
  {"selector": "button[type='submit']", "type": "click", "is_submit": true}
]
```

Add `"step": N` to group fields into multi-step functions. Supported types:
`text`, `password`, `email`, `textarea`, `select`, `checkbox`, `radio`,
`file`, `click`.

### Mode 3 — Capture (source: browser-automation)

- Full page: `await page.screenshot(path="full.png", full_page=True)`
- Element: `await page.locator("div.chart").screenshot(path="chart.png")`
- PDF (Chromium only): `await page.pdf(path="out.pdf", format="A4", print_background=True)`
- Visual regression baselines: store in version control as
  `{page}_{viewport}_{state}.png`

### Mode 4 — Authenticated Session (source: browser-automation)

Reuse login state instead of re-authenticating every run:

```python
# Save (cookies + localStorage)
await context.storage_state(path="state.json")
# Restore
context = await browser.new_context(storage_state="state.json")
```

**Validate before a long job:** make one lightweight request to a protected
page and confirm you were not redirected to login. Repeated re-logins from a
single account are what trip security alerts.

### Mode 5 — Stealth (source: browser-automation)

Apply in priority order (stop when the target stops blocking you):

1. **WebDriver flag removal** — `navigator.webdriver` via init script (critical)
2. **Custom user agent** — rotate real UAs; never the default headless UA
3. **Realistic viewport** — set a common real-world size
4. **Request throttling** — randomized delays between actions
5. **Navigator hardening** — `plugins`, `languages`, `platform`, and friends
6. **Chrome channel** — `channel="chrome"` instead of bundled Chromium
7. **WebGL/canvas fingerprint** overrides — only for advanced anti-bot
8. **Proxy rotation** — only for high-volume or repeated scraping
9. **Behavioral simulation** (mouse movement, typing speed, scroll) — only for
   sites with behavioral analysis

Full stack, detection-vector tiers, proxy patterns, and self-test URLs are in
`references/anti_detection_patterns.md`.

## Conflict resolutions (decision rules)

These are contradictions found inside the source material, resolved explicitly.

### R1 — Default viewport: 1280x720, not 800x600

The original skill body said the Playwright default viewport is "800x600 ...
a red flag". **That is wrong.** Playwright's `new_context()` default viewport is
**1280x720**, which is also what the skill's own audit script reports.
Correction: an unset viewport is a *common-among-bots* signal because 1280x720
is over-represented in automation, not because it is tiny. The fix is the same
either way — set a realistic, varied viewport — but the stated reason must be
right. **Confidence: high** (verified against Playwright's documented
`new_context` default; also internally consistent with
`scripts/anti_detection_checker.py`).

### R2 — "Never use fixed waits" vs. the randomized throttle sleeps in the recipes

The anti-pattern section condemns hardcoded waits; the pagination recipes are
full of `wait_for_timeout(random.randint(500, 1500))`. Both are conditionally
true — the rule and the recipes are doing different jobs.

- **Use a condition** (`wait_for_selector`, `wait_for_url`, `expect_response`,
  `wait_for_load_state`) whenever you are waiting for the *page* to be ready.
  A fixed wait there is both flaky and slow.
- **Use a randomized throttle sleep** when the goal is *politeness or
  anti-detection* — spacing out requests so you do not hammer a server or look
  like a machine. Nothing will ever signal "ready" for this; the delay is the
  point.
- Never substitute a constant `sleep(5)` for either of the above.

**Confidence: high.**

### R3 — `add_init_script`: context-level, not page-level

The examples use both `page.add_init_script(...)` and
`context.add_init_script(...)`. Prefer **context-level**: it applies to every
page and popup in the context, and it survives navigation. Page-level only
covers the page it was added to and must be re-added after some navigations.
**Confidence: high.**

### R4 — `human_delay` signature

Workflow 2 calls `human_delay(800, 2000)` (milliseconds) while
`references/anti_detection_patterns.md` defines `human_delay(action_type="browse")`
(seconds, no numeric args). The two are incompatible. Use the reference version
as the source of truth — it picks a realistic delay band per action type — and
import it rather than re-implementing. If you need a raw numeric throttle, use
the `RateLimiter` class from the same reference. **Confidence: high.**

### R5 — Headed vs. headless

Develop headed (`headless=False`) to watch and debug; deploy headless. Toggle
with an env var so the same code works in both:

```python
headless = os.environ.get("HEADLESS", "true") == "true"
```

Running headed in production/CI is an anti-pattern (resource waste, no display).
**Confidence: high.**

### R6 — `--headless=new` is dated advice

The reference recommends `args=["--headless=new"]`. Since Chrome 132 the new
headless mode *is* the default and `--headless=old` was removed, so this flag is
now redundant in current Chrome and may eventually be unknown to future
versions. Harmless today, but do not treat it as load-bearing. Prefer
`channel="chrome"` if you need a real-browser fingerprint. **Confidence: medium.**

## Step-by-step procedure

1. **Scope the job.** What is the output (JSON/CSV/JSONL, a downloaded file, a
   screenshot)? Is there a public API that makes scraping unnecessary?
2. **Check `robots.txt` and terms of service** (see Ethics below). If the target
   is off-limits, stop and tell the user.
3. **Prototype in headed mode.** Use `playwright codegen` to discover
   selectors; verify them in DevTools before committing.
4. **Pick the mode** (Extract / Form & Workflow / Capture / Authenticated
   Session / Stealth) and grab the matching recipe from `references/`.
5. **Scaffold with a script** if the job is shaped for one:
   - `scripts/scraping_toolkit.py --url <url> --selectors '.title,.price' [--paginate] [--json]`
   - `scripts/form_automation_builder.py --url <url> --fields fields.json`
6. **Write defensively.** Try/except around interactions, fallback selectors on
   `TimeoutError`, error-state screenshot on unexpected failure, retry with
   exponential backoff for network operations, `browser.close()` in `finally` or
   an `async with` block.
7. **Throttle.** Randomized delays between actions; honor HTTP 429 and
   `Retry-After`.
8. **Validate the output.** Check for nulls, unexpected types, and duplicate
   keys. Deduplicate by a unique key. Write incrementally for large jobs rather
   than holding everything in memory.
9. **Audit for detection vectors** if the site has anti-bot protection:
   `scripts/anti_detection_checker.py --file scraper.py --verbose`
   (risk score 0–100; exit 0 = pass, 1 = moderate/high, 2 = critical).
10. **Switch to headless** for production and re-run once end to end.

## Tools reference

| Script | Purpose | Key flags | Output |
|--------|---------|-----------|--------|
| `scripts/scraping_toolkit.py` | Generate a Playwright scraping skeleton | `--url`, `--selectors`, `--paginate`, `--output`, `--json` | Python script or JSON config |
| `scripts/form_automation_builder.py` | Generate a form-fill script from a field spec | `--url`, `--fields`, `--output`, `--json` | Python script or JSON config |
| `scripts/anti_detection_checker.py` | Audit a Playwright script for detection vectors | `--file`, `--verbose`, `--json` | Risk report + score, exit code |

All three are **stdlib-only** (no `pip install` needed). Run
`python3 <script> --help` for full usage.

## Output format

- **Data extraction:** JSON array by default; JSONL for large/streaming jobs;
  CSV when the consumer is a spreadsheet. Helpers (`to_json`, `to_jsonl`,
  `to_csv`, `clean_text`, `clean_url`, `deduplicate`, `parse_price`) are in
  `references/data_extraction_recipes.md`.
- **Capture:** PNG (full page / viewport / element) or PDF (Chromium only).
- **Automation runs:** a run log with per-step status, plus an
  `error-state.png` captured on any unexpected failure.
- **Stealth audit:** the checker's risk report (risk score, severity-grouped
  findings, per-finding fix).

## Anti-patterns

- **Hardcoded constant waits** as a substitute for a condition — flaky and slow
  (see R2 for the politeness exception)
- **No error recovery** — a linear script dies on the first hiccup
- **Ignoring `robots.txt`** — fetch and parse it first; respect `Crawl-delay`
  and disallowed paths; identify your bot in the UA when running at scale
- **Credentials in source** — use env vars, a gitignored `.env`, or a secrets
  manager
- **No rate limiting** — 1–3 s randomized delays for polite scraping; watch for
  429s
- **Selector fragility** — generated class names (`.css-1a2b3c`) or deep
  `div > div > div > span:nth-child(3)` chains
- **Leaked browser processes** — always `close()` via `try/finally` or
  `async with`
- **Headed in production** — see R5

## Ethics and legality

Browser automation and anti-detection are dual-use. Apply this gate before
building, in this order:

1. **`robots.txt` and ToS come first.** If the target's `robots.txt` disallows
   the path or the terms forbid automated access, do not proceed without the
   user explicitly confirming they have permission. Say so plainly.
2. **Rate-limit yourself.** Treat the target's infrastructure as shared. A
   scraper that degrades someone's service is not a technical success.
3. **Do not defeat authentication you do not own.** Stealth techniques are for
   avoiding false-positive blocks on legitimate access (your own accounts, your
   own licensed data, publicly available pages). They must not be used to bypass
   paywalls, login walls, or CAPTCHAs protecting accounts you have no right to.
4. **Personal data.** If the extraction will collect personal data, say so and
   stop unless the user confirms a lawful basis and a retention plan.
5. **Be identifiable at scale.** Add a contactable bot identifier to the
   User-Agent when running at volume, so the operator can reach you instead of
   just blocking you.

Defensibility test: would the operator of the target site, reading this
automation's behavior, agree it is fair use of their service? If not, stop and
escalate to the user.

## Confidence & unverified claims

- **High:** all Playwright API usage (locator vs `query_selector` semantics,
  `wait_until` options, storage state, `route` interception, `>>` shadow-DOM
  piercing, `expect_download`/`expect_file_chooser`). These match the stable
  Playwright Python async API.
- **High:** the viewport default correction (R1) — verified.
- **Medium:** the anti-detection detection-vector tiers and the specific
  fingerprint evasions. The *vectors* are real and well documented. The
  *evasions* are a moving target: anti-bot vendors (Cloudflare, DataDome,
  PerimeterX) update detection constantly, so any concrete override (WebGL
  vendor string, canvas XOR noise, plugin list) may be defeated or may itself
  become a fingerprint. Treat the stealth stack as a starting point to validate
  against the self-test URLs, not as a guarantee.
- **Medium:** market-share figures in the viewport table and the "real browsers
  report 3-5 plugins" claim — plausible, from analytics/MDN knowledge, not
  re-verified against a current source.
- **Low:** the hardcoded browser-version User-Agents (Chrome 120 / Firefox 121)
  in the references are stale as of 2026 and are copied verbatim only to
  preserve the validated pattern. **Regenerate with current versions** before
  use; a stale UA is itself a detection signal.
- **Low:** third-party detection-test URLs (`bot.sannysoft.com`, `creepjs`,
  `browserleaks`) were accurate at authoring time; verify they are still live
  before relying on them.
- **Unverified:** whether `channel="chrome"` is available in the execution
  environment depends on Chrome being installed — check before recommending.

## Cross-references

- **e2e-testing** — browser *testing* (assertions, fixtures, flaky-test
  taxonomy, BrowserStack, TestRail). This skill is for data extraction and
  workflow automation, not testing.
- **api-test-suite-builder** — when the site has a public API, hit it directly
  instead of scraping the rendered page: faster, more reliable, less detectable.
- **performance-profiler** — profile slow automation before adding concurrency.
- **env-secrets-manager** — manage credentials for authenticated workflows.
