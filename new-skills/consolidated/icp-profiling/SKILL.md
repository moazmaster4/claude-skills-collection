---
name: icp-profiling
description: 'Build research-backed psychographic profiles of Ideal Customer Profiles (ICPs) that read like real humans, not marketing avatars. Use when the user says "profile my ICP", "psychographic profile", "who is my ideal customer", "ICP research", "buyer persona", "customer persona", "audience research", "what does my ICP care about", or needs a persona grounded in real forum/social evidence before writing outreach, ads, or content. Approval-gated: the user reviews and edits the research questions before any research runs. Source skill: ICP-Psychographic_Mapper.'
license: MIT
metadata:
  version: 2.0.0
  consolidated_from:
    - ICP-Psychographic_Mapper
  category: marketing
  updated: 2026-09-17---

# ICP Psychographic Mapper

## Purpose

Build a psychographic persona that reads like a real human being, not a marketing
avatar. The person reading the profile should think: *"I know this person. I've met
them."* Not: *"This could be anyone."*

The profile must be:

- **Culturally grounded** — if the ICP is a 38-year-old American CMO, their hobbies,
  references, anxieties, and media diet must reflect American professional culture of
  that generation specifically. If the ICP is in Cairo, São Paulo, or Berlin, the same
  rule applies to that country's culture.
- **Precise** — every bullet or paragraph is a concrete, specific, usable fact. No
  filler. No generic statements that apply to all humans.
- **Evidence-based** — every claim traces back to research: real quotes, real forum
  threads, real behavior patterns observed online.
- **Approval-gated** — the user must approve or modify the research questions before
  research begins. This is non-negotiable (see Phase 2).

---

## When to use

- The user wants a persona that actually informs outbound copy, ad targeting, landing
  page messaging, or content angles — not a slide-deck avatar.
- The user is about to write cold outreach, launch a campaign, or position a product
  and needs to know what the buyer *actually* says, fears, and reads.
- The user explicitly asks for a "psychographic" profile (beyond firmographics).

**When NOT to use:** pure firmographic filtering (industry, headcount, revenue), or
when the user only needs a one-paragraph persona summary for a deck. This skill
produces a deep, research-heavy document.

---

## Modes / Frameworks

This skill has one framework with **two output modes**. Both come from the source
skill's two artifacts, which contradicted each other on format (see Conflict C1).

| Mode | Format | Length | Use when |
| --- | --- | --- | --- |
| **Bullet mode** (default) | Bullet points throughout, one fact per bullet | 1,200–2,500 words | The profile is operational reference material — the user will scan it while writing outreach, ads, or briefing a team. Fastest to act on. |
| **Narrative mode** | Paragraphs over bullets, novelistic | 3,000–5,000 words | The profile will be shared as a strategic document, onboarded to an agency, or used to align a full GTM team on a human being. |

Ask the user which mode they want at Phase 1. Default to **bullet mode** if they don't
specify.

The full narrative-mode structure lives in
[references/profile-structure.md](references/profile-structure.md) (executive summary,
12 sections, formatting guidelines). The bullet-mode section list is in Phase 5 below.

---

## Workflow

### Phase 1: Input Collection

Ask the user for:

1. **ICP Demographics** — job title(s), company size, industry/niche, location (country
   + city/region if known), seniority/experience level, age range
2. **Product Details** *(optional but recommended)* — what you sell, who the vendor is,
   what category it fits in. Needed to build the "Feelings About Vendors Like You"
   section accurately.
3. **Output mode** — bullet or narrative (default: bullet).

If the user skips product details, note it and proceed — mark the vendor-feelings
section as *"incomplete without product context."*

---

### Phase 2: Question Generation (Approval Gate — mandatory)

Before doing any research, generate 3–5 sharp, specific research questions for each of
the 14 categories below. Questions a journalist would ask, not a marketer. Not broad.
Not meta.

Present all questions to the user, organized by category, and explicitly ask:

> "Review these questions. Add, remove, or modify anything before I proceed to research.
> Once you approve, I'll go research each one."

**Do not proceed to Phase 3 until the user explicitly approves or modifies the
questions.** This gate exists because research is expensive and the user almost always
has context about their buyer that changes which questions matter.

#### The 14 question categories

1. **Identity & Personality** — character, how they carry themselves, what drives them.
   What personality archetype does this role attract (builder, operator, strategist,
   optimizer)? Introverted or extroverted at work? How do they handle pressure and
   ambiguity? Their relationship with status. What people who work with them say about
   them, positive and negative.
2. **Hobbies & Activities** — what they actually do when not working. Physical activity
   common in this demographic at this career stage. Solo vs. social split. A typical
   Saturday morning. Side projects or creative outlets they don't monetize.
3. **Cultural & Generational Influences** — what shaped them. Generation and the events
   that formed their professional worldview. Pop culture, music, sports, media of their
   formative years. Typical political/social worldview of this demographic and location.
   Their generation's relationship to work. *If the location is outside the US, adjust
   every question to that country's specific cultural context — do not export American
   framing.*
4. **Interests** — topics that captivate them beyond professional obligation. What they
   read or watch when it has nothing to do with their job. Crossover between
   intellectual interests and professional worldview. What they'd learn on a free
   weekend.
5. **Values & Beliefs** — principles they won't compromise on. What "great work" looks
   like to them and what would embarrass them professionally. What they think is
   fundamentally broken in their industry. How they define success now vs. 5 years ago.
   Ethical lines they don't cross.
6. **Opinions & Worldview** — what they believe strongly enough to defend publicly. What
   industry trend they think is overhyped and what's underrated. What most people in
   their role get wrong. A contrarian take they'd only share with trusted peers.
7. **Brand Affinities** — companies, tools, and brands they identify with. B2B tools
   they recommend without being asked. Consumer brands that reflect their lifestyle.
   Companies they hold up as a model. What draws them to a brand. Brands they avoid and
   why.
8. **Media & Information Diet** — where their attention actually goes. Named podcasts
   (not categories). Newsletters they actually open vs. archive unread. Social platforms
   and how they use each (lurker, poster, community member). Named thought leaders they
   trust. Events they attend in person. When in the day content fits.
9. **Needs (External)** — what they functionally, rationally need right now. The #1
   operational or strategic gap creating pressure. What they need in 90 days to be seen
   as successful internally. What's missing from their tech stack or team.
10. **Wants (Internal)** — what they want beneath what they'd say in a job interview. The
    version of themselves they're trying to become in 3 years. Recognition or status
    they're hungry for but wouldn't admit publicly. What "winning" *feels* like.
11. **Feelings About Vendors (The Seller)** — how they feel about people selling
    products like yours. Default emotional posture: open, skeptical, burned, curious.
    What salespeople in this space do that triggers immediate distrust. What would
    shift them from skeptical to interested. What good vs. bad cold outreach looks like
    to them.
12. **Hopes** — near-term outcomes they're optimistic about. What they're most excited to
    prove in the next 12 months. Best-case scenario for their company and role in 2
    years. The career milestone they're working toward.
13. **Dreams** — bigger, quieter aspirations they don't say out loud. What they'd build
    or become if their current role disappeared tomorrow. A "second act" they think
    about. What success looks like at 50 or 55 looking back.
14. **Fears** — what keeps them up. The professional failure that would damage their
    identity, not just their career. The market shift they're afraid of being caught
    unprepared for. The fear they'd never say in a board room. What would cause the CEO
    to lose confidence in them specifically.

---

### Phase 3: Deep Research

After approval, research **every approved question**. Do not skip questions silently —
if a question can't be answered, say so in the evidence section.

**Sources (use all that are relevant):**

- **Reddit** — subreddits where this ICP congregates (r/marketing, r/sales, r/startups,
  role-specific subs)
- **LinkedIn** — public posts, comment threads, discussions from people matching the ICP
- **X (Twitter)** — threads and public takes from this demographic
- **YouTube** — video content and comment sections on relevant channels
- **Google** — interviews, case studies, blog posts by or about this demographic
- **Quora** — questions asked and answered by this type of person
- **Industry forums** — Indie Hackers, Product Hunt, Pavilion, Exit Five, Slack archives
- **Reports and surveys** — published data on this role/industry (CMO surveys, State of X
  reports)

**For each question, extract:**

- Direct quotes from real people (name, platform, context)
- Observed behavioral patterns — what they *do*, not just what they say
- The exact language and terminology they use, not your paraphrase
- Emotional tone, especially around vendors, stress, ambition, and identity

**Rounds:**

- Round 1: answer all approved questions
- Round 2 (if needed): fill gaps, hunt for contradictory evidence, deepen weak sections

---

### Phase 4: Persona Synthesis

Build the profile from the research. **Do not build from assumptions.** Every claim must
trace back to research.

Construction rules:

- Give the persona a name, age, city, and a one-line identity statement at the top.
- Write as if describing a specific real person, not a job title.
- **Include contradictions and tensions** — real humans are not consistent. The CMO who
  believes in quality outreach but works at an AI SDR company. The founder who claims
  not to care about status but checks their LinkedIn analytics daily.
- Include details that are NOT about work — hobbies, daily routines, weekend patterns.
- Ground cultural references in the person's real context: generation, location,
  industry. American ICPs get American references; every other country gets its own.
- Mark any claim without research support as `[inferred]` so the user knows.
- Use the ICP's actual language — lift phrases directly from quotes where possible.
- **The vendor-feelings section is the most important section for outreach.** Spend the
  most research effort there. Be brutally specific about what triggers distrust and what
  earns attention.

---

### Phase 5: Output Structure

#### Bullet mode — deliver in this order

**Persona Header** — name (fictional but realistic for the demographic), age, city /
region, one-line identity that is not their job title.

1. **Identity & Personality** — traits visible at work and outside it; how they handle
   pressure, ambiguity, conflict; relationship with status; what people say about them,
   accurately rather than charitably.
2. **Hobbies & Activities** — specific activities with frequency and context; solo vs.
   social split; Saturday morning; side projects; how hobbies connect to stress relief,
   identity, or social life.
3. **Cultural & Generational Context** — generation and shaping events; regional or
   national cultural identity; political/social worldview as it intersects professional
   identity; generational relationship with work and ambition; pop-culture touchstones
   they still reference.
4. **Interests** — topics followed out of genuine curiosity; what they'd learn with a
   free weekend; intellectual crossovers that inform their professional thinking.
5. **Values & Beliefs** — what great work looks like and what would embarrass them;
   what's broken in their industry and the opinion they won't back down from; success
   now vs. 5 years ago; ethical lines; ambition as public identity or private driver.
6. **Opinions & Worldview** — contrarian takes they'd defend publicly; what people in
   their role get wrong; overhyped vs. underrated trends; how they see their competitive
   landscape.
7. **Brand Affinities** — B2B tools they trust by name; consumer brands reflecting their
   lifestyle; companies they hold up as models; what triggers loyalty vs. what makes
   them walk; brands they actively avoid.
8. **Media & Information Diet** — named podcasts they finish vs. skip; named newsletters
   they open vs. archive; platforms with usage pattern; named thought leaders they
   trust; events they attend; when in the day they consume what.
9. **Needs (External)** — what they need in 90 days to be seen as winning; the specific
   operational or strategic gap creating the most pressure; what's missing from their
   stack or team; organizational constraints blocking them.
10. **Wants (Internal)** — the version of themselves they're becoming; recognition
    they're hungry for (the real version); what winning feels like, not the metric; the
    reputation they're building.
11. **Feelings About Vendors (The Seller)** — default posture toward this vendor
    category; specific behaviors that trigger distrust; what earns a second look; good
    vs. bad cold outreach; the emotional experience they want vs. what they usually get.
12. **Hopes** — what they're excited to prove in 12 months; best-case scenario in 2
    years; the milestone they're working toward.
13. **Dreams** — the quieter ambition they don't share in board meetings; the second act
    they think about; what success looks like at 50–55 in hindsight; impact without
    constraints.
14. **Fears** — the failure that would damage their identity, not just their career; the
    market shift they fear being unprepared for; the fear they'd never say out loud; how
    burnout interacts with their decisions; what would lose them leadership's confidence.
15. **Research Evidence** — direct quotes with source (person, platform, context); key
    data points with source; behavioral patterns observed across multiple sources; all
    inferred claims flagged `[inferred]`.

#### Narrative mode

Follow
[references/profile-structure.md](references/profile-structure.md): executive summary
(2–3 paragraphs), 12 sections in the same order (Hobbies, Interests, Values, Opinions,
Brand Affinities, Media Channels, Needs, Wants, Feelings, Hopes, Dreams, Fears), ending
with a Research Evidence section. 3,000–5,000 words.

Note the structural difference: narrative mode has no Identity & Personality and no
Cultural & Generational Context section of its own — fold identity into the executive
summary and weave generational context throughout. Bullet mode keeps both as explicit
sections because scannability matters more than flow.

---

## Conflict resolutions (decision rules)

### C1 — Bullet points vs. narrative paragraphs

The source skill contradicted itself: its main file demanded *"Use bullet points
throughout — no long paragraphs"*, while its output-reference file demanded *"Write in a
narrative, humanizing style — paragraphs over bullet points where possible."*

**Resolution: both are conditionally true — kept as the two output modes above.**

- **Use bullet mode when** the profile is working material — the user will scan it while
  writing outreach copy, briefing a copywriter, or building a target list. Bullets win
  on retrieval speed.
- **Use narrative mode when** the profile is an alignment artifact — it will be read end
  to end by a GTM team, an agency, or leadership to build shared empathy for a buyer.

The underlying principle both files agree on (and which survives into both modes): no
filler, no generic statements, real language, contradictions included, and a Research
Evidence section at the end. *Confidence: high — this is a format decision, not a
factual claim, and the two source files were clearly written for two different
consumption contexts.*

### C2 — 14 sections (bullet) vs. 12 sections (narrative)

Not a real conflict; the two artifacts organize the same material differently.
Resolution: keep both lists intact, each attached to its mode. Do not merge them into a
hybrid 13-section list — that breaks both source structures.

---

## Quality Rules (non-negotiable)

1. **No generic bullets.** If a bullet could describe 80% of professionals, delete it or
   make it specific.
2. **Cultural grounding is mandatory.** A US-based 38-year-old Millennial CMO has
   specific cultural DNA — sports references, political awareness, generational
   relationship with work, regional identity. It must show up. Same rule for every other
   country and region.
3. **Real language only.** Use the words and phrases the ICP actually uses, lifted from
   research. Do not translate into marketing language.
4. **Contradictions are features.** Real humans are inconsistent. Include tensions.
5. **Every section has personality.** The profile should read like a character brief for
   a film, not a job description.
6. **Vendor feelings gets the most research effort** — it is the section that directly
   changes outreach outcomes.
7. **The approval gate is mandatory.** Do not skip Phase 2. Do not research before the
   user explicitly approves or modifies the questions.
8. **Flag, don't hide, gaps.** Missing product context, unanswerable questions, and
   inferred claims are all labelled, not smoothed over.

---

## Output artifacts

| When the user asks for... | You produce... |
| --- | --- |
| "Profile my ICP" | Approved question set → research → full persona in chosen mode |
| "Just the vendor feelings" | A standalone Section 11 with its evidence, skipping the rest |
| "Quick persona" | A 1-page bullet profile using only Categories 1, 9, 10, 11, 14 — flag that it is the abbreviated version |
| "Validate this persona" | Audit of an existing persona against these quality rules, with a gap list |

---

## Communication

- Lead with the persona, not with methodology.
- Every claim carries its source or an `[inferred]` flag.
- Confidence tagging: 🟢 supported by direct quote or observed behavior / 🟡 supported
  by pattern across sources / 🔴 inferred or single-source.

---

## Confidence & unverified claims

- **The 14-category framework itself is a creative/editorial structure, not an
  empirically validated instrument.** It is internally coherent and useful, but do not
  present it as research-backed. *Confidence: low as a validated framework, high as a
  coverage checklist.*
- **"Every claim must trace back to research"** is the source skill's standard and is
  operationally sound, but in practice web research surfaces platform-specific and
  non-representative voices (Reddit power users over-index, for instance). Present
  evidence honestly and do not overstate representativeness. *Confidence: medium.*
- **No performance claims are made here** (no "this increases reply rates by X%"). That
  is deliberate — the source skill made none either, and any such claim would be
  unsourced.
- **Research tooling**: the skill assumes web search/fetch access. If the environment
  cannot reach Reddit, LinkedIn, X, or the listed forums, say so at Phase 3 rather than
  fabricating research.
