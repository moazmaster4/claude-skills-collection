---
name: browser-screenshot-capture
description: >-
  Capture a full-page screenshot, long screenshot, or complete page capture of a
  web page via Chrome DevTools Protocol with zero external dependencies. Use when:
  the user asks for a full-page or long screenshot of a web page; a page is too tall
  for a normal viewport capture; a single-page app needs scroll-container expansion
  and lazy-load triggering before capture; an authenticated or SSO-protected page
  must be captured from an already-open tab; or a very tall page needs tiled
  capture and stitching. Handles SPAs, lazy-loaded images, and pages over 16,000px.
version: 1.1.0
metadata:
  source: full-page-screenshot
  domain: devtools
  updated: 2026-09-17
---

# Full Page Screenshot

Capture a full-page screenshot of any web page via Chrome DevTools Protocol.
Produces a single PNG that includes all content — even portions that require
scrolling. Zero external dependencies beyond Node.js 22+ and Chrome with remote
debugging enabled.

## When to Use

- The user asks for a full-page, long, or complete-page screenshot.
- A page is too tall for an ordinary viewport capture.
- A SPA needs its scroll containers expanded and lazy content loaded first.
- The target is behind authentication/SSO and must be captured from a logged-in tab.
- A very tall page needs tiled capture with stitching.

## Prerequisites

- **Node.js 22+** (uses the built-in `WebSocket`).
- **Chrome/Chromium** with remote debugging enabled.

Check environment readiness:

```bash
node "${SKILL_DIR}/scripts/full-page-screenshot.mjs" --check
```

If the Chrome check fails, instruct the user to open
`chrome://inspect/#remote-debugging` and enable **"Allow remote debugging for this
browser instance"**.

## Modes / Frameworks

| Mode | Command | Use when |
|------|---------|----------|
| **Existing-tab mode** (Option A) | `--list` then `<targetId> <output>` | The page is already open, or requires authentication/SSO — capture the user's logged-in session. |
| **URL mode** (Option B) | `--url "<url>" <output>` | A public page; a background tab is created, captured, and closed. |

**Decision rule:** authenticated or SSO pages **must** use existing-tab mode —
`--url` opens a fresh background tab with no session and will hit a login wall.

### Option A: capture an already-open tab (recommended for authenticated pages)

```bash
# 1. List available tabs
node "${SKILL_DIR}/scripts/full-page-screenshot.mjs" --list

# 2. Identify the target by title/URL, then capture
node "${SKILL_DIR}/scripts/full-page-screenshot.mjs" <targetId> /tmp/screenshot.png --width 1200 --dpr 1
```

### Option B: capture a URL

```bash
node "${SKILL_DIR}/scripts/full-page-screenshot.mjs" --url "https://example.com" /tmp/screenshot.png --width 1200 --dpr 1 --wait 15000
```

## Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `output` | Output PNG file path | `/tmp/screenshot.png` |
| `--width` | Viewport width in CSS pixels (articles: 1200, dashboards: 1440–1920) | 1200 |
| `--dpr` | Device pixel ratio (2 = Retina, but 4x file size) | 1 |
| `--wait` | Page load timeout in ms (`--url` mode only) | 15000 |
| `--css` | Custom CSS to inject before capture (e.g. hide elements) | — |

## Procedure

1. **Check the environment** — run `--check` first; never skip this.
2. **Choose the mode** by authentication requirement.
3. **Set the width for the content type** — 1200 for articles, 1440+ for dashboards
   and tables.
4. **Set `--dpr 1` for tall pages** (>10,000px) to avoid Chrome memory issues.
5. **Give SPAs enough `--wait`** — 10000–15000; never below 5000.
6. **Capture.**
7. **Verify the output:**

   ```bash
   # macOS
   sips -g pixelWidth -g pixelHeight /tmp/screenshot.png
   # Linux
   file /tmp/screenshot.png
   ```

8. **If the capture is blank or truncated**, consult the troubleshooting table
   before retrying.

## Core Capabilities

1. **SPA scroll-container expansion** — detects `overflow-y: auto/scroll`
   containers, scrolls through them to trigger lazy-loading, then removes overflow
   constraints (including Tailwind `h-[calc(...)]`) so all content renders in one
   pass.
2. **DOM stability detection** — after `readyState=complete`, monitors the DOM
   element count until it stabilizes, so SPA frameworks finish rendering.
3. **Lazy-load triggering** — scrolls the viewport incrementally to fire
   `IntersectionObserver` callbacks, then waits for all `<img>` elements to finish
   loading.
4. **Tiled capture for very tall pages** — pages exceeding 16,000px are captured in
   8,000px tiles and stitched with Python PIL; falls back to saving tiles separately
   if PIL is unavailable.
5. **Auto-discovery of Chrome** — reads the `DevToolsActivePort` file to find the
   debugging port; falls back to probing 9222, 9229, 9333.
6. **CDP proxy fallback** — when a CDP proxy holds the browser WebSocket, the script
   falls back to proxy API endpoints (`/eval`, `/screenshot`, `/scroll`).

## How It Works

```text
1.  Discover Chrome debugging port
2.  Connect via WebSocket (CDP)
3.  Attach to target / create background tab
4.  Set viewport width via Emulation domain
5.  Wait: readyState + DOM stability
6.  Detect & expand scroll containers
7.  Scroll through page (trigger lazy-load)
8.  Wait for images to complete
9.  Measure final content height
10. Page.captureScreenshot (or tiled capture)
11. Stitch tiles if needed (PIL)
12. Restore viewport, detach, clean up
```

## Anti-Patterns

| Do NOT | Do instead |
|--------|-----------|
| Use `--dpr 2` on pages > 10,000px tall | Use `--dpr 1` to avoid Chrome memory issues |
| Use `--url` for authenticated/SSO pages | Use `--list` + targetId on a tab where the user is logged in |
| Set `--wait` below 5000 for SPAs | SPAs need time to fetch and render; use 10000–15000 |
| Capture without checking `--check` first | Always verify Chrome debugging is available |
| Hardcode viewport widths for all pages | Use 1200 for articles, 1440+ for dashboards/tables |
| Skip output verification | Always verify with `sips` or `file` after capture |

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| "Cannot find Chrome debugging port" | Remote debugging not enabled | Open `chrome://inspect/#remote-debugging`, enable it |
| "WebSocket connection timeout" | CDP proxy holding the connection | Script auto-falls back to proxy API |
| Blank/white screenshot | Page not loaded yet | Increase `--wait` |
| Truncated at bottom | Scroll container not expanded | Script handles this automatically; file an issue if it persists |
| Out of memory | Very tall page + high DPR | Reduce `--dpr` to 1 and/or reduce `--width` |
| "PIL not available for stitching" | Python Pillow not installed | `pip3 install Pillow`, or accept separate tile files |

## Output Format

```text
Target: <targetId or URL>
Mode: existing tab | url
Output: <path> (<width>x<height> px verified)
Viewport: <width> CSS px @ dpr <dpr>
Notes: <tiled capture used / scroll containers expanded / custom CSS injected>
```

## Conflict Resolutions & Decision Rules

| Question | Decision rule |
|----------|---------------|
| Existing tab or `--url`? | **Existing tab whenever the page needs a session** (SSO, login wall, paywall, personalized state). `--url` only for public pages. |
| `--dpr 2` for sharper output? | **Only on short pages.** Above ~10,000px, high DPR causes Chrome memory failures — the sharper image is not worth a failed capture. Default to `--dpr 1`. |
| Increase `--wait` or retry? | **Increase `--wait`.** A blank capture is a load-timing failure, not a transient one; retrying at the same timeout reproduces the blank. |
| Tiles or single capture? | **Automatic** — the script tiles above 16,000px. If PIL is missing, accept the separate tile files rather than disabling the capture. |
| Which width? | By content type: 1200 for articles, 1440–1920 for dashboards and wide tables. Never assume one width suits all pages. |

## Confidence & Unverified Claims

- **High confidence:** the tool is self-contained (a single `.mjs` file, stdlib
  `WebSocket` plus optional Python PIL for stitching), and its CLI surface
  (`--check`, `--list`, `--url`, `--width`, `--dpr`, `--wait`, `--css`) is confirmed
  by reading the bundled script's argument parser. The mode split and the
  anti-patterns are operationally sound.
- **Medium confidence — thresholds.** The 16,000px tiling threshold, the 8,000px
  tile size, and the ">10,000px do not use dpr 2" guidance are the source skill's
  figures; they are plausible Chrome limits but were not benchmarked here. Treat
  them as practical defaults, not hard engine limits — memory limits vary by
  machine.
- **Unverified — port probing and proxy fallback.** The `DevToolsActivePort`
  discovery paths, the 9222/9229/9333 fallback list, and the CDP-proxy endpoint
  shape (`/eval`, `/screenshot`, `/scroll`) come from the source skill and the
  script. They depend on Chrome's and the proxy's current behaviour; verify against
  your environment if discovery fails.
- **Unverified — platform support.** `sips` is macOS-only; on Linux use `file` or
  `identify`. The script handles macOS and Linux Chrome paths; other platforms are
  not covered.
- **Dependency note:** tiled stitching requires Python 3 with Pillow. The capture
  itself needs only Node.js 22+.
