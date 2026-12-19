# Design System Documentation

## System Info

| Field | Value |
|-------|-------|
| **Name** | [Design System Name] |
| **Version** | [X.Y.Z] |
| **Owner** | [Team/Person] |
| **Status** | Active / Beta / Deprecated |
| **Last Updated** | YYYY-MM-DD |

---

## Design Principles

The following principles guide all design decisions in this system:

1. **[Principle 1 Name]** - [One sentence description. Example: "Clarity over cleverness - every element should have an obvious purpose."]

2. **[Principle 2 Name]** - [One sentence description. Example: "Consistency breeds confidence - similar actions should look and behave the same."]

3. **[Principle 3 Name]** - [One sentence description. Example: "Accessible by default - every component must meet WCAG 2.1 AA standards."]

4. **[Principle 4 Name]** - [One sentence description. Example: "Progressive disclosure - show only what is needed, reveal complexity on demand."]

---

## Color Palette

### Brand Colors
| Name | Hex | RGB | Usage |
|------|-----|-----|-------|
| Primary | #[XXXXXX] | rgb(X, X, X) | Primary actions, links, key UI elements |
| Secondary | #[XXXXXX] | rgb(X, X, X) | Secondary actions, accents |
| Accent | #[XXXXXX] | rgb(X, X, X) | Highlights, badges, notifications |

### Neutral Colors
| Name | Hex | Usage |
|------|-----|-------|
| Gray-900 | #[XXXXXX] | Primary text |
| Gray-700 | #[XXXXXX] | Secondary text |
| Gray-500 | #[XXXXXX] | Placeholder text, disabled states |
| Gray-300 | #[XXXXXX] | Borders, dividers |
| Gray-100 | #[XXXXXX] | Backgrounds, hover states |
| White | #FFFFFF | Page background, card background |

### Semantic Colors
| Name | Hex | Usage |
|------|-----|-------|
| Success | #[XXXXXX] | Success messages, positive indicators |
| Warning | #[XXXXXX] | Warning messages, caution indicators |
| Error | #[XXXXXX] | Error messages, destructive actions |
| Info | #[XXXXXX] | Informational messages, tips |

### Accessibility
- All text colors must meet WCAG 2.1 AA contrast ratio (4.5:1 for normal text, 3:1 for large text)
- Test with color blindness simulators
- Never use color as the only indicator of state

---

## Typography Scale

### Font Family
- **Primary:** [Font Name] (headings and body)
- **Monospace:** [Font Name] (code blocks, technical content)
- **Fallback Stack:** [System font stack]

### Type Scale

> Placeholder scale. Replace with the **generated** `typography.textStyles`
> values (they are the canonical ones, derived from the 1.25 modular ratio).
> The ad-hoc sizes below are illustrative only and do not divide evenly on the
> ratio, which is why H3/H4 here disagree with `token-generation.md`.

| Name | Size | Weight | Line Height | Usage |
|------|------|--------|-------------|-------|
| H1 | 48px / 3rem | Bold (700) | 1.2 | Hero headings |
| H2 | 36px / 2.25rem | Bold (700) | 1.3 | Page titles |
| H3 | 28px / 1.75rem | Semibold (600) | 1.4 | Section headings |
| H4 | 24px / 1.5rem | Semibold (600) | 1.4 | Subsection headings |
| H5 | 20px / 1.25rem | Semibold (600) | 1.5 | Card titles, labels |
| Body | 16px / 1rem | Regular (400) | 1.5 | Default body text |
| Small | 14px / 0.875rem | Regular (400) | 1.5 | Secondary text |
| Caption | 12px / 0.75rem | Regular (400) | 1.5 | Labels, metadata |

---

## Spacing System

### Base Unit: 8px (8pt grid) — 4px half-step allowed

The canonical base unit is **8px**, matching `design_token_generator.py`. The
4px half-step exists only for sub-rhythm details (icon-to-text gaps, dense
inline grouping) — never build layout structure on it.

| Token | Value | Usage |
|-------|-------|-------|
| space-xs | 4px | Half-step: tight spacing (icon padding) |
| space-sm | 8px | Compact elements (inline items) |
| space-md | 16px | Default spacing (paragraph gaps, card padding) |
| space-lg | 24px | Section spacing |
| space-xl | 32px | Large section gaps |
| space-2xl | 48px | Major layout sections |
| space-3xl | 64px | Page-level spacing |

### Layout Spacing
- **Page margin:** space-md (mobile), space-lg (tablet), space-xl (desktop)
- **Card padding:** space-md
- **Form field gap:** space-xs (4px half-step, sub-rhythm only) or space-sm
- **Section gap:** space-2xl

---

## Component Library

### Component Status Legend
- **Stable** - Production ready, fully documented and tested
- **Beta** - Functional but may change, use with awareness
- **Deprecated** - Scheduled for removal, migrate to replacement
- **Planned** - On roadmap, not yet available

### Components

| Component | Status | Description | Variants |
|-----------|--------|-------------|----------|
| Button | Stable | Primary action triggers | Primary, Secondary, Outline, Ghost, Danger |
| Input | Stable | Text input fields | Default, Error, Disabled, With icon |
| Select | Stable | Dropdown selection | Single, Multi, Searchable |
| Checkbox | Stable | Multi-select toggle | Default, Indeterminate, Disabled |
| Radio | Stable | Single-select option | Default, Disabled |
| Toggle | Stable | Binary on/off switch | Default, With label |
| Modal | Stable | Overlay dialog | Small, Medium, Large, Fullscreen |
| Toast | Stable | Temporary notification | Success, Error, Warning, Info |
| Card | Stable | Content container | Default, Interactive, Elevated |
| Badge | Stable | Status indicator | Solid, Outline, Dot |
| Avatar | Stable | User representation | Image, Initials, Icon |
| Table | Beta | Data display grid | Default, Sortable, Selectable |
| Tabs | Beta | Content organization | Default, Underline, Pill |
| Tooltip | Stable | Contextual information | Default, Rich content |
| [New Component] | Planned | [Description] | [Variants] |

---

## Usage Guidelines

### Do
- Use components as documented (do not override internal styles)
- Follow the spacing system for consistent layouts
- Test components across supported browsers and screen sizes
- Use semantic colors for their intended purpose
- Reference design tokens instead of hardcoded values

### Do Not
- Modify component internals without contributing changes back
- Create one-off components when an existing component fits
- Use brand colors for semantic purposes (error, success)
- Skip accessibility requirements for "internal" tools
- Mix design system versions across a single application

---

## Contribution Process

### Proposing a New Component
1. **Check existing components** - Verify no existing component solves the need
2. **Create proposal** - Document use case, behavior, variants, accessibility requirements
3. **Design review** - Present to design system team for feedback
4. **Build** - Implement component following system patterns
5. **Review** - Code review + design review + accessibility audit
6. **Document** - Add to component library with usage guidelines
7. **Release** - Publish in next minor version

### Updating an Existing Component
1. **File issue** - Describe the change and justification
2. **Impact assessment** - Identify all instances of current usage
3. **Design + develop** - Implement change with backward compatibility
4. **Migration guide** - Document breaking changes if any
5. **Release** - Publish with changelog entry

### Reporting Issues
- File bug reports with reproduction steps and screenshots
- Tag with component name and severity
- Include browser/OS information for rendering issues
