# Color Contrast Guide

The `contrast_checker.py` script validates color pairs against WCAG 2.2 contrast
requirements. Flags below are verified against the script source.

```bash
# Check a single color pair (positional arguments)
python3 scripts/contrast_checker.py "#777777" "#ffffff"

# Output:
# Contrast Check: #777777 on #ffffff
#   Contrast Ratio: 4.48:1
#   Normal text (4.5:1 required):
#     AA:  FAIL (4.48 < 4.5)
#     AAA: FAIL (4.48 < 7.0)
#   Large text (3.0:1 required):
#     AA:  PASS (4.48 >= 3.0)
#   UI components (3.0:1 required):
#     AA:  PASS
#   Verdict: FAIL — does not meet AA for normal text

# Suggest accessible alternatives for a foreground color
python3 scripts/contrast_checker.py --suggest "#777777"

# Extract and check every color pair in a CSS file
python3 scripts/contrast_checker.py --batch src/styles/globals.css

# Machine-readable output
python3 scripts/contrast_checker.py "#777777" "#ffffff" --json
```

Available flags: foreground and background as **positional** args (`#RRGGBB`,
`#RGB`, `rgb(r,g,b)`, or named colors), `--suggest COLOR`, `--batch CSS_FILE`,
`--json`, `--demo`.

There is **no** `--fg` / `--bg` / `--file` / `--tailwind` / `--level` flag —
earlier versions of this guide documented them. To check a whole stylesheet use
`--batch` (it only checks rules that declare **both** a foreground and a
background in the same rule — a rule with only `color` is skipped, since its
background is unknown). To check a Tailwind project, resolve the classes to
their hex values and check those pairs, or use the palette mapping below as a
shortcut.

## Common Contrast Fixes

| Original Color | Contrast on White | Fix | New Contrast |
|----------------|------------------|-----|--------------|
| `#aaaaaa` | 2.32:1 | `#767676` | 4.54:1 (AA) |
| `#999999` | 2.85:1 | `#767676` | 4.54:1 (AA) |
| `#888888` | 3.54:1 | `#767676` | 4.54:1 (AA) |
| `#777777` | 4.48:1 | `#757575` | 4.60:1 (AA) |
| `#66bb6a` | 3.06:1 | `#2e7d32` | 5.87:1 (AA) |
| `#42a5f5` | 2.81:1 | `#1565c0` | 6.08:1 (AA) |
| `#ef5350` | 3.13:1 | `#c62828` | 5.57:1 (AA) |

## Tailwind CSS Accessible Palette Mapping

Approximate ratios for the default Tailwind palette on white. Recompute against
a customized theme before relying on a specific figure.

| Inaccessible Class | Contrast on White | Accessible Alternative | Contrast |
|---------------------|------------------|----------------------|----------|
| `text-gray-400` | 2.68:1 | `text-gray-600` | 5.74:1 |
| `text-blue-400` | 2.81:1 | `text-blue-700` | 5.96:1 |
| `text-green-400` | 2.12:1 | `text-green-700` | 5.18:1 |
| `text-red-400` | 3.04:1 | `text-red-700` | 6.05:1 |
| `text-yellow-500` | 1.47:1 | `text-yellow-800` | 7.34:1 |

## Screen Reader Utility Class

Every project should include this utility class for visually hiding content
while keeping it accessible to screen readers:

```css
/* Visually hidden but accessible to screen readers */
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border-width: 0;
}

/* Allow the element to be focusable when navigated to via keyboard */
.sr-only-focusable:focus,
.sr-only-focusable:active {
  position: static;
  width: auto;
  height: auto;
  padding: inherit;
  margin: inherit;
  overflow: visible;
  clip: auto;
  white-space: inherit;
}
```

Tailwind CSS includes this as `sr-only` by default. For other frameworks:
- **Angular**: add to `styles.scss`
- **Vue**: add to `assets/global.css`
- **Svelte**: add to `app.css`
