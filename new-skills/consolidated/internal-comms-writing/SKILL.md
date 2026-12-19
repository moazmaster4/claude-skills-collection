---
name: internal-comms-writing
description: "Write internal company communications — 3P updates (Progress/Plans/Problems), company-wide newsletters, FAQ roundups, status reports, incident and leadership updates, project updates, and general internal comms. Use whenever the audience is employees rather than customers. Trigger on: '3P', 'weekly update', 'team update', 'status report', 'newsletter', 'FAQ', 'common questions', 'incident report', 'leadership update', 'company update', 'all-hands summary', 'internal comms', 'write my update', or 'summarize what my team did this week'. Even casual requests to summarize work for leadership, teammates, or the broader company should trigger this skill. NOT for customer-facing marketing copy (use page-copywriting), NOT for line-level editing sweeps of a draft (use copy-editing), and NOT for making the message sound more persuasive — internal comms informs, it does not sell."
version: 2.0.0
metadata:
  category: writing
  domain: internal-comms-writing
  source-family: internal-comms-writing
  members-merged:
    - team-communications (maximcoding, enhanced by the claude-skills team)
  consolidated: 2026-09-21
---

# Internal Comms Writing

Write polished internal communications by loading the right reference file, gathering real inputs, and outputting in the company's exact format.

## The First Rule

**Never invent facts.** Internal comms exists to keep people accurately informed; a fabricated metric or accomplishment is worse than a missing one, and it destroys trust in every subsequent update.

If you do not have a number, a link, or an outcome, ship a visible placeholder — `[metric needed]`, `[link needed]`, `[confirm with leadership]` — and list the gaps at the end. A draft with honest holes beats a draft with confident inventions. This rule outranks every formatting rule below.

## When to Use

- The audience is employees — a teammate, a team, leadership, or the whole company.
- Any of the format triggers above, including casual ones ("write my update", "summarize the week").
- The user asks to draft, edit, or format something for internal readers.

## When NOT to Use

| Situation | Use instead |
|---|---|
| Customer-facing marketing copy for a web page | `page-copywriting` |
| Line-level editing of an existing draft (clarity, voice, word choice) | `copy-editing` |
| External/public-facing content (blog posts, articles, thought leadership) | `longform-content-production` |
| Making copy more persuasive, or running conversion sweeps on it | `cro` (and see the note below — do not apply those frames here) |
| Making a *conversation* sound human and authentic | `human-tone-response` |
| Project plans, backlogs, and sprint process | `project-management` |
| Analyzing a meeting to extract decisions and actions | `meeting-coaching-analysis` |
| Publishing the finished comms as a permanent Confluence page | `confluence-docs` |

**Why not `copy-editing` for a status report:** this skill's formats are deliberately terse, factual, and metric-led. Conversion-editing sweeps like "So What" and "Zero Risk" are persuasion frames built for customers; applied to an internal update they inflate it and distort it. If an internal draft needs a line-level pass, apply only clarity, voice, and specificity — and prefer this skill's own anti-pattern table.

**Why not `human-tone-response`:** that skill rebuilds voice for conversational and personal-text contexts. Internal comms is format-driven; layering it would break the format. Keep them apart.

---

## Routing

Identify the communication type, then read the matching reference file **before writing anything**:

| Type | Trigger phrases | Reference file |
|---|---|---|
| **3P Update** | "3P", "progress plans problems", "weekly team update", "what did we ship" | `references/3p-updates.md` |
| **Newsletter** | "newsletter", "company update", "roundup", "all-hands summary" | `references/company-newsletter.md` |
| **FAQ** | "FAQ", "common questions", "what people are asking", "confusion around" | `references/faq-answers.md` |
| **Status Report** | "status report", "project update", "on track", "at risk" | `references/general-comms.md` → Status Reports |
| **Incident / Leadership Update** | "incident", "outage", "company announcement", "reorg", "leadership update" | `references/general-comms.md` → Incident / Leadership Updates |
| **General** | anything internal that doesn't match above | `references/general-comms.md` |

If the type is ambiguous, ask one clarifying question — do not guess, and do not blend two formats.

---

## Modes

| Mode | When | What you get |
|---|---|---|
| **3P Update** | Weekly team update for leadership or peers | Strict 4-line format, 30–60 seconds to read |
| **Newsletter** | Company-wide summary, sent via Slack and email | 20–25 bullets in themed sections, heavy on links |
| **FAQ Roundup** | Summarizing what employees are asking | Question + answer pairs, 1–2 sentences each |
| **Status Report** | Project or workstream health | Headline status first, then 3–5 bullets |
| **Incident / Leadership Update** | Something happened or is changing | What happened → impact → response → what's next |
| **General** | Anything else internal | Inverted pyramid, audience-confirmed first |

---

## Procedure

1. **Confirm the audience.** Who will read this — one team, leadership, or the whole company? A team update and a company-wide newsletter read differently. Never draft without knowing. Also confirm the company's size: the reference formats assume defaults (a 3P is short; a newsletter assumes a large company) that a small company will want to override.
2. **Route to the format.** Match the type and read the reference file before drafting. Do not invent a format — the value of this skill is that output already matches what the company expects.
3. **Calibrate the defaults.** The reference files carry specific defaults: newsletter length of ~20–25 bullets and section clustering for a 1000+ person company; a 30–60 second 3P; a fun emoji per team update. Treat each as a starting position and confirm or override it with the user, not as a law.
4. **Gather inputs.** Use available MCP tools (Slack, Gmail, Google Drive, Calendar) to pull real data. If none are connected, ask the user for bullet points or raw context — and say which tools would improve future drafts so they can connect them later.
5. **Draft to format.** Follow the reference file's structure, tone, and length precisely.
6. **Fact-check against sources.** Every metric, name, date, and outcome must trace to something the user provided or a tool retrieved. Replace anything untraceable with a placeholder.
7. **Present the draft.** Ask what should be added, removed, or reworded. List the open gaps.

---

## Tone & Style (all types)

- Use **"we"** — internal comms is written in the company's own voice, because the sender is part of the company. This is a voice convention, not a claim about who you are.
- Active voice; present tense for progress, future tense for plans.
- Concise. Every sentence carries information. Cut filler.
- Metrics and links wherever possible — never where they would have to be invented.
- Professional but approachable. Not corporate-speak.
- Most important information first.

---

## Anti-Patterns

| Anti-Pattern | Why It Fails | Better Approach |
|---|---|---|
| Drafting without reading the reference template first | Output won't match company format; the user has to reformat it | Always load the matching reference file before drafting |
| Inventing metrics or accomplishments | Internal comms must be factual; fabrication destroys trust | Include only data the user provided or tools retrieved; use placeholders for the rest |
| Passive voice for accomplishments | "The feature was shipped" hides who did the work | "Team X shipped the feature" — active voice credits the team |
| Walls of text for status updates | Leadership scans, doesn't read; key info gets buried | Lead with the headline, follow with 3–5 bullets |
| Sending without confirming the audience | A team update reads differently from a company-wide newsletter | Always confirm: who will read this? |
| Burying a risk below good news | Leadership trusts the update less after the first time | Headline status must state at-risk or blocked when it is |
| Speculating on cause or numbers in an incident | A confident guess that turns out wrong costs all future updates | State what is confirmed and by whom; say what is still unknown |

---

## When Tools Are Unavailable

If Slack, Gmail, Drive, and Calendar are not connected, do not stall. Ask the user to paste or describe what should be covered. You are still formatting and sharpening, which is most of the value. Name the tools that would improve future drafts so the user can connect them later.

---

## Output Format

Deliver, in this order:

1. **The draft**, in the matched format exactly — no invented sections, no added preamble.
2. **A gap list** — every placeholder you left, and what is needed to fill it.
3. **One confirmation question** about anything ambiguous in scope.

Confidence is tagged: 🟢 **sourced** (traced to a tool or the user) · 🟡 **needs verification** (you inferred it from context) · 🔴 **needs input** (placeholder — cannot be written without the user).

---

## Sibling Boundaries

**vs `copy-editing`** — *reciprocal.* That skill edits existing text with multi-pass sweeps. Do not run its conversion sweeps ("So What", "Prove It", "Zero Risk") on internal comms — those are customer persuasion frames and they distort a factual update. If an internal draft needs line-level clarity work, that skill's Clarity, Voice, and Specificity passes are safe; everything else is not.

**vs `page-copywriting`** — *reciprocal.* That skill writes pages that convert, for customers. Internal comms informs employees; it does not sell. Different audience, different format, no CTA optimization.

**vs `human-tone-response`** — *reciprocal, and never layered here.* That skill makes a conversation sound like a real person. Internal comms is format-driven; applying it would break the 3P or newsletter format. It is explicitly not for this.

**vs `longform-content-production`** — that skill produces external, public-facing content. If the piece will be published outside the company, it is not internal comms.

**vs `project-management`** — that skill owns plans, backlogs, and sprint process. Status reports *feed into* that reporting but are written here.

**vs `meeting-coaching-analysis`** — that skill analyzes a meeting to extract decisions and actions. Those outputs are excellent raw material for a 3P update; the analysis happens there, the formatting happens here.

**vs `confluence-docs`** — that skill publishes finished content as Confluence pages. Write the comms here, publish there.

---

## Confidence & Unverified Claims

- **High confidence** — the four original formats (3P, newsletter, FAQ, general), their reference templates, the tone and style rules, and the anti-pattern table. All directly traceable to the source skill, internally consistent, and validated practice rather than invention.
- **High confidence** — the No-Invented-Facts rule and the placeholder pattern. The source skill already named fabrication as a trust-destroyer in its anti-patterns; promoting it to the skill's first rule and giving it a mechanism (visible placeholders) closes the real operational hazard without inventing new doctrine.
- **Medium confidence** — the status report and incident update specs added to `references/general-comms.md`. The source skill's description promised "status reports" and "incident reports" but its routing table had no rows for them, so the trigger list and the routing contradicted each other. The added specs follow the source skill's own principles (inverted pyramid, active voice, most-important-first, no speculation) rather than importing an outside framework. Sound and consistent; not independently validated.
- **Medium confidence** — the calibration step. The reference files bake in one contributor's company defaults (a 1000+ person company, ~20–25 newsletter bullets, a fun emoji per 3P). Presenting them as universal "strict" rules is a weakness of the source material; adding an explicit confirm-or-override step preserves the validated formats without pretending they are universal. The formats themselves are retained, not rewritten.
- **Medium confidence** — reframing "use 'we' — you are part of the company" as a voice convention. The original phrasing assumes a fact about the assistant that is not true; the intent (internal comms is written in the company's first-person plural voice, because the sender is an employee) is what actually justifies the rule.
- **Low confidence / unverified** — the specific numeric defaults: 30–60 second 3P read time, 1–3 sentences per 3P section, ~20–25 newsletter bullets, 5–10 FAQ questions. These are one company's conventions carried from the source skill. Treat as starting defaults, always overridable.
