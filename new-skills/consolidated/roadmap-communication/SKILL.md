---
name: roadmap-communication
description: Produce roadmap narratives, stakeholder updates, release notes, changelogs, and feature announcements tuned to their audience. Use when writing a Now/Next/Later or timeline roadmap, a board/exec or engineering or customer update, user-facing or internal release notes, a changelog from git history, or a feature announcement. Covers what to say, to whom, in which format.
version: 2.0.0
metadata:
  source_skills:
    - roadmap-communicator (/root/.claude/skills/roadmap-communicator, mirrored at /root/.claude/skills/product-team/roadmap-communicator)
  domain: business / product
  bundled_assets:
    - references/roadmap-templates.md
    - references/communication-templates.md
    - scripts/changelog_generator.py
---

# Roadmap Communication

Create clear roadmap communication artifacts for internal and external stakeholders: the roadmap itself, the updates that travel with it, and the release artifacts that prove progress.

## When To Use

Use this skill when producing any of these artifacts:

- A **roadmap** in any format (Now/Next/Later, timeline/quarterly, theme-based, OKR-aligned).
- A **stakeholder update** for board/executives, engineering, or customers.
- **Release notes** — user-facing or internal.
- A **changelog** generated from git history or piped commit subjects.
- A **feature announcement**.

Do **not** use this skill when:
- You need to *decide* the roadmap priorities — that is discovery/strategy work; come back here once priorities exist and only the communication remains.
- The task is generic team status writing (standups, incident comms) with no roadmap or release content — use a team-communications skill instead.
- You need full release orchestration (cutting artifacts, deploy gates, rollout coordination across environments) — that is release management; this skill only writes the *communication* layer of a release.

## Roadmap Modes

Four formats. They are genuinely different mechanisms, not four skins of one — pick by what the audience needs from you.

### Mode 1 — Now / Next / Later
- **Use when** uncertainty is high and you need strategic flexibility. Communicates direction **without false precision**.
- The invariant is **ordering plus commitment level**, not calendar width. The three columns are "committed / probable / directional".
- See `references/roadmap-templates.md`.

### Mode 2 — Timeline / Quarterly
- **Use when** there are fixed-date commitments and launch coordination is the point (external promises, marketing dates, partner integrations).
- Every date you print is a promise. **Requires active risk and dependency management** — a timeline roadmap without a visible risk column is a liability.
- Realized in the reference as the Quarterly Roadmap Template (Theme / Key Initiatives / Success Metrics / Risks per quarter).

### Mode 3 — Theme-Based
- **Use when** planning is outcome-led and you need cross-team alignment. Groups initiatives by problem space or strategic objective rather than by time.
- Best when several teams contribute to the same outcomes and a date-based view would fracture the story.

### Mode 4 — OKR-Aligned
- **Use when** the organization governs through objectives and key results and roadmap items must justify their budget by alignment.
- Guideline from the reference: every initiative should map to an objective or key result; **mark items without alignment as candidate de-scope** (see Confidence section — this is a default, not a law).

### Mode selection rule
> Need to communicate direction without being held to dates? **Now/Next/Later.**
> Audience is coordinating against dates? **Timeline/Quarterly.**
> Multiple teams, one outcome story? **Theme-based.**
> Funding gated on objective alignment? **OKR-Aligned.**
> Unknown audience or mixed? Default to **Now/Next/Later** — it is the safest under uncertainty and degrades most gracefully.

## Conflict Resolutions (Explicit Decision Rules)

**R1 — "3 formats" vs "4 templates".** The original skill text names three formats while its own bundled reference carries four templates (including OKR-Aligned). *Resolution: four.* The OKR-aligned template is a distinct mechanism (alignment gating), and dropping a bundled validated template loses content for no gain. The three-format count was an under-documentation, not a boundary. **Confidence: high.**

**R2 — Now/Next/Later "no false precision" vs the reference's fixed quarter windows (Now = 0-1q, Next = 1-2q, Later = 2+q).** These collide: hard-coding quarter windows reintroduces exactly the false precision the format exists to avoid.
- *Use the quarter values when* your planning cadence is genuinely quarterly — they are correct, sensible defaults.
- *Do not treat them as the definition when* your cadence differs (weekly release trains, monthly SaaS cycles, multi-quarter hardware). Scale the windows to your cadence and **say the windows out loud in the artifact** so the audience knows what the columns mean.
- The invariant that must survive either way: **Now = committed, Next = probable, Later = directional and explicitly non-committal.** If you cannot keep dates loose, switch to Mode 2 (Timeline) and own the promise.
**Confidence: high.**

**R3 — Changelog output vs user-facing release notes.** The script groups changes by conventional-commit type (`feat`, `fix`, `chore`...). That grouping is internal-facing by construction and can bury user value under "Chores".
- *Use the changelog for* the exhaustive internal record — engineering and auditors want completeness by type.
- *Use release notes for* customers — curated by **user job or workflow**, leading with the outcome, with implementation detail omitted unless it changes behavior.
- **Never ship the raw changelog as user-facing release notes.** Treat the changelog as an input to release notes, not a substitute.
**Confidence: high.**

**R4 — Label drift in the feature announcement framework.** The skill body and the template describe the same six steps with different labels ("Problem context" vs "The problem"; "What changed" vs "The new capability"). *Resolution: one canonical wording* — see the framework below. **Confidence: high.**

## Step-By-Step Procedure

1. **Identify the artifact.** Roadmap, stakeholder update, release notes, changelog, or announcement. If the ask is ambiguous, ask which audience reads it and what decision they will make from it.
2. **Identify the audience and its decision style** (see Stakeholder Patterns). Explicitly name the audience in the artifact's framing.
3. **Select the mode** using the mode selection rule above.
4. **Draft from the matching template** in `references/roadmap-templates.md` or `references/communication-templates.md`.
5. **Strip what this audience cannot use.** Executives do not need implementation detail; engineers do not need the value narrative; customers do not need rollback criteria. Each artifact omits more than it includes.
6. **Surface risk, dependencies, and trade-offs.** Never hide a dependency to make a date look achievable. Include a "Decisions needed" or "Risks" line wherever the audience has the power to act on it.
7. **Name owners and next actions.** Every commitment in the artifact has an owner; every open item has a next action.
8. **Check terminology consistency** across all artifacts produced in the same cycle — the same initiative must have the same name in the roadmap, the update, and the release notes.
9. **Run the Communication Quality Checklist** (below) before sending.

## Stakeholder Update Patterns

### Board / Executive
- Outcome and risk oriented.
- Focus on progress against strategic goals.
- Highlight trade-offs and the decisions only they can make.

### Engineering
- Scope, dependencies, and sequencing clarity.
- Status, blockers, and resourcing implications.

### Customers
- Value narrative and timing window.
- What is available now vs upcoming.
- Clear expectation setting — no date you cannot keep.

These three are the core set. The pattern generalizes to other audiences (sales, support, partners): pick the audience, identify what decision it makes, and frame around that. When writing for an audience outside the core three, state the assumed decision style explicitly so the reader can correct it.

## Release Notes Guidance

### User-Facing
- Lead with user value, not internal implementation details.
- Group by workflows or user jobs.
- State migration and behavior changes explicitly — the thing the user has to *do* differently.
- Include Known Limitations when they exist; silence here generates support tickets.

### Internal
- Include technical detail, operational impact, and known issues.
- Capture rollout plan, rollback criteria, and monitoring notes.

## Changelog Generation

```bash
# From a git range
python3 scripts/changelog_generator.py --from v1.0.0 --to HEAD

# From piped subjects (any VCS or non-git source)
git log --pretty=format:%s v1.0.0..HEAD | python3 scripts/changelog_generator.py --stdin

# No git available / smoke test
python3 scripts/changelog_generator.py --demo

# Plain text instead of markdown
python3 scripts/changelog_generator.py --from v1.0.0 --format text
```

Features: reads a git log range; parses conventional-commit prefixes (`feat:`, `fix:`, `feat(scope):`); groups entries by type; emits markdown or plain text. Non-conventional subjects fall through to an **Other** section rather than being dropped.

Operational notes: the default range is `HEAD~50`, which fails on repos with fewer than 50 commits — pass an explicit `--from` on small or shallow repos. The script needs `git` on `PATH` for range mode; use `--stdin` or `--demo` when it is absent. Apply **R3** before publishing the result externally.

## Feature Announcement Framework

Canonical six steps (see R4):

1. **The problem** — the pain or unmet job, in the audience's words.
2. **The new capability** — what is now possible.
3. **Why this matters** — the outcome, not the mechanism.
4. **Who should use it** — the primary beneficiary.
5. **How to start** — the shortest path to first value.
6. **Feedback channel** — where responses land and who reads them.

## Communication Quality Checklist

- [ ] Audience-specific framing is explicit (the artifact names who it is for).
- [ ] Outcomes and trade-offs are clear.
- [ ] Terminology is consistent across artifacts in this cycle.
- [ ] Risks and dependencies are not hidden.
- [ ] Next actions and owners are specified.
- [ ] Commitment level matches the chosen format (no dates in a Now/Next/Later; no vague "soon" in a Timeline) — see R2.

## Confidence & Unverified Claims

**High confidence** — internally coherent and directly grounded in the source skill:
- The four roadmap modes and their use-when conditions (R1).
- The three stakeholder patterns and release-notes guidance.
- The changelog script's behavior (verified by reading it, including its fallback handling).

**Medium confidence** — reasonable practice, but situation-dependent:
- The Now/Next/Later default windows (0-1 / 1-2 / 2+ quarters) are sensible defaults, not a standard. R2 downgrades any reading of them as mandatory.
- "Silence about Known Limitations generates support tickets" — directionally sound operational wisdom, not a measured result.

**Low confidence / unverified** — treat as defaults you may override:
- "Mark items without objective alignment as candidate de-scope" (Mode 4 guideline). Sound hygiene in an OKR-governed org, but it would wrongly categorize compliant-only, infrastructure, or tech-debt work that is necessary yet maps to no key result. **Exception rule:** allow an explicit "enabling" lane for work that is required but does not advance a key result, rather than auto-flagging it for de-scope.
- The claim that the three stakeholder audiences are exhaustive — they are the documented core, not the full set; the pattern extends to other audiences as noted.

No factual claim in this skill was verified against external sources. All content derives from the member skill and its bundled assets.
