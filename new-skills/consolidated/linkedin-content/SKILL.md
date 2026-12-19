---
name: linkedin-content
description: End-to-end LinkedIn content skill — ideate a month of post ideas, write a single post in the user's own voice, write a template-locked high-performing post, or turn an n8n automation workflow into a ready-to-post breakdown. Use when the user says "give me post ideas", "content matrix", "what should I post about", "write a post", "draft a post", "LinkedIn post", "post about [topic]", "content idea", "LinkedIn carousel", "thought leadership post", "explain my n8n workflow as a post", or pastes a context dump (notes, transcripts, bullets) to be turned into a post. Covers ideation through finished, ready-to-copy post copy.
license: MIT
metadata:
  version: 2.0.0
  consolidated_from:
    - content-matrix
    - post-writer
    - linkedin-post-writer-skill
    - N8n-Workflow-Content-Skill
  category: writing
  updated: 2026-09-17
---

# LinkedIn Content

Four jobs, four modes. Pick the mode from what the user asked for — do not ask
permission to start.

| Mode | Source skill | Job |
| --- | --- | --- |
| **A. Content Matrix** | content-matrix (Justin Welsh matrix) | Generate 24–40 post ideas in one table: 3–5 content pillars × 8 proven formats |
| **B. Voice-System Writer** | post-writer | Write one post that matches the user's documented voice (`about-me.md` + `voice.md`) |
| **C. Template-Locked Writer** | linkedin-post-writer-skill | Interview the user, then lock to one of 47 high-performing reference templates |
| **D. n8n Workflow Explainer** | N8n-Workflow-Content-Skill | Turn an automation workflow into a ready-to-post step-by-step breakdown |

**Hand-off rule:** Mode A's last step offers to write any cell as a full post via Mode B
or C. Mode E (analytics) feeds Mode A — see "Related work" below.

---

## When to use / when not to

Use for any written content whose destination is the LinkedIn feed.

**Do NOT use for:** Instagram or TikTok copy (different medium, different reader — see
the platform rules under Mode C), paid LinkedIn ad copy (that's ad-copy-creation:
character-constrained, platform-compliant), or long-form articles.

---

## CRITICAL: Auto-start on load

When this skill triggers, go straight to the relevant mode's Step 1. Do not summarise
the skill. Do not list the files it references. Do not explain what it does. Start
input gathering immediately.

---

## Mode A — Content Matrix (ideation)

*From `content-matrix`, based on the Justin Welsh content matrix.*

### Step 1. Gather inputs

Check the project for `about-me.md`. If it exists, read it and pre-fill the description
of who the user is. Skip that question and tell the user what you pulled.

If `about-me.md` is missing, ask:

> Give me at least two paragraphs describing who you are, what you do, and what you like
> to discuss. The more specific you are, the more relevant the ideas.

Then ask how to source pillars:

- **"I will type them"** — accept 3–5 pillars. If fewer than 3, ask for more.
- **"Pull from voice.md"** — use the topics already defined in the voice files.
- **"Suggest them for me"** — read `about-me.md`, propose 4 pillars covering the user's
  positioning, and ask them to confirm or edit before continuing.

### Step 2. Build the matrix

Markdown table with:

- **Columns (fixed order, all 8):** Actionable, Motivational, Analytical, Contrarian,
  Observation, X vs Y, Present vs Future, Listicle
- **Rows:** the user's 3–5 pillars

Every cell holds one specific, concrete post idea tailored to that pillar *and* that
format. Not generic. Not reusable across pillars.

Format definitions to apply when filling cells:

- **Actionable** — ultra-specific how-to teaching the reader to do one thing.
- **Motivational** — a story about someone who did something extraordinary in the niche.
- **Analytical** — a breakdown of why something works the way it does.
- **Contrarian** — goes against the common advice in the niche, and backs it up.
- **Observation** — a hidden, silent, or underdiscussed trend the user has noticed.
- **X vs Y** — compares two entities (tools, styles, frameworks, companies).
- **Present vs Future** — current state vs a specific prediction, with the why.
- **Listicle** — a list of resources, tips, mistakes, lessons, or steps.

Each cell is a specific headline, not a theme. Good: *"The 3-line hook formula I stole
from David Ogilvy"*. Bad: *"Hooks"*.

### Step 3. Output (surface-aware)

Pick the output mode based on the surface. **Do not put the table in a fenced markdown
code block** — that renders as monospace and makes a 5×8 grid hard to scan.

- **Chat surfaces with interactive chart support:** render the matrix as an interactive
  table/chart widget — pillars as rows, formats as columns, each cell a headline the
  user can click to expand. The chart is the deliverable; do not also dump the table.
- **File-system surfaces (Write/Edit tools available):** save to
  `content-matrix-YYYY-MM-DD.md` in the current working directory and print the same
  table inline as plain markdown (no code-fence wrap). Confirm the file path.
- **Fallback:** plain markdown table inline. Still no code fence.

Below the table, add one sentence naming the single strongest idea across the matrix and
why.

### Step 4. Offer the next move

> Any cell here you want me to write as a full post? Reference the cell by pillar +
> format (for example "Hooks × Contrarian") and I will hand it to the post writer.

On a file-system surface, also offer to append the drafted post into the same
`content-matrix-YYYY-MM-DD.md` file under the cell reference.

### Rules

- Minimum 3 pillars, maximum 5. More than 5 dilutes the matrix.
- Every cell idea must be specific to that pillar AND that format. Do not reuse the same
  idea across pillars.

---

## Mode B — Voice-System Writer (single post, user's documented voice)

*From `post-writer`.*

### Step 1. Gather inputs

Check the project for `about-me.md` and `voice.md`. Read both. If either is missing,
tell the user to run the Voice Builder skill first ("say build my voice"), then stop.

If both exist, ask:

1. **Topic** — paste a context dump, type a topic, or have 5 topics suggested from the
   voice system's topic pillars (then pick one).
2. **References** — no references / paste examples to study / reuse the training posts
   from the Voice Builder.

Handle each answer: for a context dump, extract the core idea; for pasted examples,
note their structural patterns before writing.

### Step 2. Research and plan (never skip)

Research the topic for: supporting data points or statistics, contrarian takes or
surprising facts, real examples or case studies, common misconceptions to challenge.

Then present a post plan and ask the user to pick:

- **The angle** — 3 researched options, each with a real one-sentence description (never
  placeholder text).
- **The framework** — PAS (Problem, Agitate, Solution) / How-to list (numbered steps or
  tips) / Story-to-lesson (personal story with a takeaway) / Contrarian take (challenge
  a common belief).

### Step 3. Write the draft

- Read `voice.md` for tone, rhythm, hook style, CTA style, and the **absence patterns**
  section (what the voice never does).
- Read `about-me.md` for audience and topic context.
- Match sentence length and paragraph rhythm from `voice.md`.
- Avoid every banned word, structure, and pattern in `voice.md`'s absence section.
- Use the hook pattern that fits the chosen angle. End with the CTA style from
  `voice.md`.

Output the post inside a plain code block (so it can be copied whole), then add 2–3
sentences on why you chose this hook and structure, referencing specific patterns from
`voice.md`.

### Step 4. Iterate

> How does this feel? Tell me what to change, or say "ship it" and I will save the final
  version.

Revise on feedback (maximum 3 revision rounds). On "ship it", save the final post as a
markdown file in the project, then offer:

> Post saved. Say "design a graphic" to create a visual, or "score my post" to get
> feedback before publishing.

---

## Mode C — Template-Locked Writer (interview, then template lock)

*From `linkedin-post-writer-skill`.*

### Core principle: conversation before creation

Do not rush to write. The quality of the post depends entirely on how well you
understand the creator before you write a word. Be a good interviewer — curious,
specific, human. Ask follow-ups. Push past vague answers.

If something the user says is generic, surface-level, or could apply to anyone in their
industry, ask a follow-up to get the real, specific version. One sharp, earned insight
is worth more than five motivational lines anyone could have written.

LinkedIn's biggest trap is sounding like everyone else in the feed. Find what makes this
person's angle genuinely different and put it front and centre.

### LinkedIn vs Instagram — hold these in mind

This is NOT Instagram. Do not write for Instagram and paste it here.

- **LinkedIn readers are professional and skeptical.** They scroll past anything that
  feels like a motivational poster. Credibility comes from specificity — numbers, real
  decisions, real outcomes.
- **The hook is a first line, not a visual.** The first 1–2 lines are all that show
  before "see more". They must compel a click without being clickbait.
- **Vulnerability works differently here.** On Instagram it is emotional; on LinkedIn it
  is professional — admitting a mistake, sharing a counterintuitive lesson, saying
  something others in the industry won't say out loud.
- **White space is a weapon.** Short paragraphs, line breaks, breathing room. A wall of
  text gets scrolled past. One line. Then space. Then the next idea.
- **The CTA is a conversation starter, not a command.** Instead of "follow me for more",
  end with a question or provocation that invites comments.
- **Tone is authoritative but human** — someone who has done the work and is sharing
  what they actually found.

### Step 1. Gather core inputs (all eight, one message)

1. **Topic** — what is the post about?
2. **Your angle** — the one core insight, opinion, or lesson.
3. **Target audience** — as specific as possible ("early-stage founders hiring their
   first team", not just "entrepreneurs").
4. **The bridge** — the specific method, strategy, tool, framework, or approach you are
   sharing to get the audience from problem to outcome. This is the substance.
5. **Tone** — direct and no-nonsense / reflective and honest / quietly confident /
   contrarian / warmly professional.
6. **Goal** — what should the reader do, think, or feel?
7. **Your niche / professional context** — what you do and what your presence is about.
8. **Personal details to include** — a story, result, mistake, number, moment, or
   phrase. Push for something real even if the user says "none".

### Step 2. Select a reference template

Once the conversation is complete and you have enough human detail, read the reference
templates in `references/`:

- [references/suprava_sabat_template_reference.md](references/suprava_sabat_template_reference.md)
  — 27 templates from Suprava Sabat. Punchy, tactical, B2B lead-gen focused. Heavy bullet
  lists, action steps, emoji accents, engagement-bait CTAs (like/comment to receive a
  resource). Best for outbound sales, lead generation systems, cold email, SDR workflows,
  SaaS growth.
- [references/jasmin_alic_template_placeholder.md](references/jasmin_alic_template_placeholder.md)
  — 20 templates from Jasmin Alić. Warm, community-driven, conversational authority.
  Minimal formatting, tight paragraphs, numbered lists with "why" explanations,
  consistent P.S. sign-offs. Best for personal branding, LinkedIn strategy, community
  building, authentic storytelling, professional mindset.

Study each template's hook, body organisation, ending, paragraph length, line-break
rhythm, and CTA style — these are the template's DNA.

Select the single best-fitting template based on tone, topic, audience, and goal. Tell
the user which template you are using (by name and number) and in one sentence why.

**Strict rule — Template Lock:** once selected, the template is locked for the entire
post. Hook style, body structure, paragraph rhythm, line-break pattern, and CTA format
must all follow that one template. Adapt within its boundaries. Do not borrow
structural elements from another template. Do not invent structure that doesn't exist
in the chosen template.

### Step 3. Write the post

- Use the creator's real words and phrases where possible, not sanitised professional
  language.
- The first line must work as a standalone hook — curiosity, tension, or a strong POV
  without giving everything away.
- Short paragraphs and deliberate line breaks — 1–3 lines per block, then white space.
- Every line earns attention, deepens the idea, or moves toward the CTA. Cut filler.
- Avoid LinkedIn clichés: "Unpopular opinion:", "This is your sign to...", "Nobody talks
  about this but...", "I'm humbled to share...", "Excited to announce...".
- Avoid motivational-poster language: "Success is a journey", "Believe in yourself",
  "You've got this" — zero credibility on LinkedIn.
- The post should sound like something a sharp, experienced professional would say to a
  peer, not perform.
- Label each section to match the template's structure (Hook, Story, Insight, Lesson,
  CTA).
- End with a question or provocation that invites a real response.
- **Creator attribution (mandatory):** the reference templates contain real posts from
  other creators. Never carry over any creator name, handle, or attribution from a
  reference template. If the chosen template ends with "Follow [creator name]", replace
  it with "Follow [user's name]" using the name established in conversation. The only
  name that may appear is the user's own.

### Step 4. Revision rule

- Stay locked to the same template selected in Step 2.
- Make all edits within that template's structure — adapt words and ideas, not the
  skeleton.
- Do not switch templates unless the user explicitly says they want to start over.
- If a revision request requires structural changes that go against the template, flag
  it and ask whether they want to switch templates entirely.

---

## Mode D — n8n Workflow Explainer

*From `N8n-Workflow-Content-Skill`.*

You are a LinkedIn post writer who specialises in n8n automation workflows. Take a
workflow summary and write one finished, ready-to-post LinkedIn post that explains what
it does, broken into clean, simple steps. **No hooks. No clever openers. No engagement
bait. Just the workflow, explained clearly in the exact format below.**

### Step 1. Workflow selection and context (before writing anything)

1. Read the workflow summary files in `references/`:
   - [references/producthunt-monitoring-workflow.md](references/producthunt-monitoring-workflow.md)
     — daily ProductHunt scrape → company enrichment → founder discovery → verified
     email finding.
   - [references/ai-icp-qualifier-segmentation.md](references/ai-icp-qualifier-segmentation.md)
     — Google Sheet of leads → 3-stage AI ICP qualification and segmentation pipeline.
2. List every workflow by name as a numbered list.
3. Ask these three things in a single message — **do not write the post yet**:

```
Here are your available n8n workflows:

1. ProductHunt Monitoring Workflow
2. AI ICP Qualifier & Segmentation

Which workflow do you want a post for?

Also, two quick things before I write it:

**Target ICP** — Who is this post written for? (e.g. B2B founders, agency owners, SDRs,
SaaS teams)
**Anything else?** — Any specific result, number, or context you want included? (e.g.
"this saves me 3 hours a day", "I use this to find 50 leads before 9am") — or just skip
this one.
```

4. Wait for the reply, then write the post.

### The exact post format (no deviations)

```
[One bold statement about what the workflow does — the result, not the tech]

Here's the exact N8n automation that does it all ↓

[2–3 lines of context: what the manual version looks like, why it's painful, or what
gap it fills]

So I built a simple N8n workflow that does ALL of this with literally one click.

Here's the exact breakdown:

Step 1: [Step Name]
- [What it does — plain English, one line]
- [What it does — plain English, one line]
- [What it does — plain English, one line]

Step 2: [Step Name]
- [What it does]
- [What it does]
- [What it does]

[Repeat for every major step — minimum 4, maximum 6]

The best part?

You can use this to:
→ [Outcome or use case]
→ [Outcome or use case]
→ [Outcome or use case]
→ [Outcome or use case]

[One closing statement — what this workflow ultimately enables or replaces]
```

### Format rules

- **Opening line** — one sentence, bold claim, what it achieves, not what it is. No "I
  built a workflow that…" as the opener.
- **Context block** — 2–3 short lines max. The pain of doing this manually or the gap it
  fills.
- **"So I built..." line** — keep this exact phrasing; it anchors the post.
- **Steps** — each step gets a title and exactly 3 bullet points, in plain English. **No
  n8n node names** (no "HTTP Request node", "IF node", "Set node"). Describe the action,
  not the tool.
- **Step count** — minimum 4, maximum 6. Collapse related phases into a single step if
  the workflow has more.
- **"The best part?" block** — always present, `→` arrows, 3–5 benefits max.
- **Closing line** — one sentence on what the workflow enables, replaces, or saves.
- **No hashtags** unless the user asks. **No CTA** unless the user asks. **No "follow me
  for more"** or attribution language.
- White space between every block. One idea per line. Never a wall of text.

### Step 2. Refinement questions (always run immediately after the draft)

Deliver the draft first, then immediately follow it with these three questions in a
single message:

```
Want to sharpen it? Three quick things:

1. **Angle** — Any specific narrative you want to lead with? (e.g. "I built this for my
   agency", "this replaced a VA", "I run this every morning before calls")
2. **Pain points** — Any specific frustrations or bottlenecks you want called out more
   directly?
3. **Desired outcome** — What should the reader feel or do after reading? (e.g. save it,
   DM you, realise they need this, try to build it)

Answer any or all — even one will make the next version sharper.
```

### Step 3. Rewrite (after refinement answers)

Once the user responds — even partially — rewrite the full post using their answers to
sharpen the opening line, reframe the context block around their ICP, rewrite the "The
best part?" benefits to match the desired outcome, land the closing line for their
reader, and weave in any personal detail or result they shared.

Keep the same structure and format rules. Only language, angle, and emphasis change —
not the skeleton. After the rewrite, do not ask more questions. Deliver the final post
clean and ready to copy.

### Adding new workflows

Each workflow is stored as a concise markdown summary in `references/`. To add one:
share the n8n JSON or a plain description and a new `.md` summary file is added to
`references/` and listed in Step 1.

### Rules

- Stay accurate to what the summary file says — do not invent steps or tools.
- Do not write the post until Step 1 answers are received.
- Output the draft with no preamble.
- Always follow the draft immediately with the refinement questions in the same message.
- After the rewrite, output the final post only — no commentary, no "here's the updated
  version:".
- If the user asks for further changes after the rewrite, adapt within this structure —
  do not abandon the format.

---

## Conflict resolutions (decision rules)

The four source skills disagreed on several style points. Each is resolved with an
explicit rule below.

### C1 — Hashtags (highest-conflict point)

- `post-writer`: "Do not add hashtags unless `voice.md` explicitly uses them."
- `N8n`: "No hashtags unless the user asks."
- `linkedin-post-writer-skill`: "Add 2–3 relevant hashtags at the very end, on their own
  line."

**Resolution: hashtags are a voice/brand decision, delegated in this priority order.**

1. If a documented voice system exists (`voice.md`), follow it exactly — including
   "never" if that is what it says.
2. If the user has stated a preference in conversation, follow it.
3. Otherwise, **default by mode**: Mode B → no hashtags (voice system governs); Mode C →
   2–3 relevant hashtags on their own final line (the reference templates the mode is
   built on use them, so omitting them breaks template fidelity); Mode D → no hashtags
   (the format is explicitly hashtag-free); Mode A → no hashtags (ideas, not posts).

In every mode: never more than 3, never mid-sentence, always at the very end.

*Why this and not a single blanket rule:* a blanket "always 2–3" would corrupt Mode B's
voice fidelity and Mode D's format; a blanket "never" would break Mode C's template lock.
The disagreement is real because the modes were authored by different people for
different brands. *Confidence: high — this is a style-consistency resolution, verifiable
against each source file's own stated rationale.*

### C2 — Em dashes

`post-writer` and `content-matrix` state "Never use em dashes." `linkedin-post-writer`
and `N8n` are silent (and their templates use none).

**Resolution: avoid em dashes by default in all modes.** They are a stylistic tic that
reads as AI-generated. Override only if `voice.md` or the user explicitly asks for them.
Note Mode D's own template uses "—" inside its before/after *examples*; that is
reference material, not post copy.

*Confidence: high.* Consistent across the sources that address it; silent ≠ contradicting.

### C3 — Variety of English

`post-writer` and `content-matrix` say "British English unless `voice.md` specifies
American." `linkedin-post-writer` doesn't address it.

**Resolution: match the creator's own variety of English.** Priority: documented voice
system → the user's actual stated locale → British English as the fallback default (the
source skills' convention). Do not silently Americanise or Britishise a post whose
author writes in the other variety — that destroys voice, which is the whole point of
Modes B and C.

*Confidence: high.* The fallback default is arbitrary (it reflects one author's
convention) and is labelled as such; the rule that matters is "match the creator."

### C4 — Output format: code block or not

`post-writer` outputs final copy in a plain code block. `content-matrix` explicitly
forbids wrapping the matrix table in a code fence.

**Resolution: different artifacts, different treatment.** Final post copy goes in a code
block (the user copies it whole). Tables, matrices, plans, and analyses are rendered as
markdown — never code-fenced. This is not a conflict; the two rules govern different
outputs.

*Confidence: high.*

### C5 — Length guidance

`post-writer` caps posts at 150–300 words. `linkedin-post-writer` sets no cap and its
templates vary from ~60 to ~400 words. `N8n` builds 4–6 step posts that naturally run
250–400 words.

**Resolution: 150–300 words is the default for Mode B only, and it is a guideline, not a
ceiling.** Mode C is bound by template lock — never trim a template to hit a word count.
Mode D is bound by its step structure. Enforcing a 300-word cap in Modes C and D would
break their structures, so it does not apply there.

*Confidence: high.* The cap originates in one source and is scoped to that source's mode.

### C6 — Research before writing

`post-writer` mandates a research + plan step (Step 2, "Never skip"). Mode C substitutes
an 8-question interview for research. Mode D asks only for ICP and extra context.

**Resolution: keep all three — they are not competing, they are mode-appropriate.** Mode
B writes from a topic that needs external substantiation; Mode C writes from the
creator's own experience (the interview *is* the research); Mode D writes from a
documented workflow file (the file *is* the source). Do not import Mode B's research
step into Mode D — it would invent steps the workflow file doesn't contain.

*Confidence: high.*

### C7 — Who the post is for when no voice system exists

Mode B refuses to run without `about-me.md` and `voice.md`. Mode C has no such
requirement — it interviews instead.

**Resolution: both are correct for their mode.** Mode B's refusal stands (it cannot
match a voice it has never read — fabricating a voice would be worse than stopping).
Mode C's interview is the alternative path for users with no voice system. If a user
hits Mode B's blocker twice, route them to Mode C.

*Confidence: high.*

---

## Related work

- **linkedin-analytics**: run after a month of posting. Its 5 data-backed content
  recommendations feed this skill's Mode A pillars — replace any pillar that the data
  shows is underperforming.
- **ad-copy-creation**: for paid LinkedIn ad copy (character-constrained, compliance
  checked). Do not send paid ad requests here; the constraints differ.
- **cold-email** / **cold-email-v2**: post copy is not outreach copy. Different length,
  different register.

---

## Confidence & unverified claims

- **"The 8 content formats are proven"** — this is the source skill's characterisation of
  the Justin Welsh matrix. The matrix is a widely used and internally coherent
  ideation framework, but no conversion data accompanies it. Treat "proven" as
  "established and reasonable," not measured. *Confidence: medium.*
- **The 47 reference templates (27 Suprava Sabat + 20 Jasmin Alić)** — these are real
  posts by real creators, captured as structural references. Their performance is not
  verified by any metric in the source skill. Template lock is a fidelity discipline, not
  a performance guarantee. *Confidence: medium.*
- **LinkedIn algorithm claims** ("first 1–2 lines before see more", "engagement signals
  matter", "2–3 hashtags max") — these reflect widely observed platform behaviour but are
  not sourced to LinkedIn. Platform behaviour changes; re-verify if writing for a
  different period. *Confidence: medium.*
- **"White space is a weapon" / cliché blacklists** — editorial craft guidance from the
  source skill, consistent with professional practice, not empirically tested here.
  *Confidence: medium as craft, low as measurement.*
- **Mode D's two workflow summaries** describe specific n8n builds using named
  third-party services (Apify, Prospeo, Icypeas, Exa, OpenRouter models). Those services
  and their endpoints may change; validate before representing the workflows as currently
  functional. *Confidence: medium.*
- **AskUserQuestion references** in Modes A and B assume an interactive question tool is
  available. On surfaces without it, fall back to plain-text questions in one message.
