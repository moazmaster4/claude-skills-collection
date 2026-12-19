---
name: linkedin-profile-optimization
description: "Rebuild a LinkedIn profile for maximum conversions. Produces new headline options, an about section, rewritten experience entries, a featured-section strategy, and 4 self-contained image generation prompts (banner, profile picture, 2 featured tiles). Use whenever the user says 'optimize my profile', 'fix my LinkedIn', 'rewrite my headline', 'profile review', 'LinkedIn audit', 'rebuild my profile', 'my LinkedIn isn't working', or asks for help with any part of their LinkedIn profile. Also trigger when the user uploads a LinkedIn profile PDF or screenshot for review."
license: MIT
metadata:
  version: 2.0.0
  author: consolidated
  category: marketing
  source_member: profile-optimizer
  updated: 2026-09-17
---

# LinkedIn Profile Optimization

Rebuild a LinkedIn profile so it converts visitors into the outcome the user actually wants: booked calls, inbound leads, newsletter subscribers, or job opportunities.

The profile is treated as a conversion surface, not a resume. Every section serves the chosen goal.

## When to use

Use this skill when the user wants to improve their LinkedIn profile itself. Do not use it for post performance (see `linkedin-post-scoring`) or for a content calendar.

## CRITICAL: Auto-start on load

When this skill triggers, go straight to Step 1. Do not summarise. Do not explain what you will produce. Start input gathering immediately.

---

## Step 1. Gather inputs

Check the project for `about-me.md`. If it exists, pre-fill name, audience, topics, and point of view from it. Skip those questions and tell the user exactly what was pulled.

Call AskUserQuestion in two batches.

### Batch 1

```json
[
  {
    "question": "What is the primary goal of your LinkedIn presence?",
    "header": "Goal",
    "multiSelect": false,
    "options": [
      {"label": "Booked calls", "description": "Drive discovery calls or demos"},
      {"label": "Inbound leads", "description": "Attract prospects who reach out to you"},
      {"label": "Newsletter subscribers", "description": "Grow your email list from LinkedIn"},
      {"label": "Job opportunities", "description": "Get recruiters and hiring managers to reach out"}
    ]
  },
  {
    "question": "What is your main offer or service?",
    "header": "Offer",
    "multiSelect": false,
    "options": [
      {"label": "Coaching", "description": "1-on-1 or group coaching"},
      {"label": "Consulting", "description": "Advisory or strategy work"},
      {"label": "Agency services", "description": "Done-for-you services for clients"},
      {"label": "Freelance", "description": "Project-based or contract work"}
    ]
  },
  {
    "question": "Do you have brand colours (hex codes)?",
    "header": "Colours",
    "multiSelect": false,
    "options": [
      {"label": "No, suggest for me", "description": "Pick colours based on my positioning"},
      {"label": "Yes, I will paste them", "description": "I have specific hex codes to use"}
    ]
  },
  {
    "question": "Any social proof you want highlighted?",
    "header": "Proof",
    "multiSelect": false,
    "options": [
      {"label": "Years of experience", "description": "e.g. 10+ years in marketing"},
      {"label": "Client results", "description": "e.g. Helped 200+ clients"},
      {"label": "Media features", "description": "e.g. Featured in Forbes"},
      {"label": "I will type my own", "description": "Let me paste specific proof points"}
    ]
  }
]
```

### Batch 2

```json
[
  {
    "question": "What external links do you want in your Featured Section? (max 2)",
    "header": "Links",
    "multiSelect": false,
    "options": [
      {"label": "Booking page + newsletter", "description": "Primary link to book calls, secondary to subscribe"},
      {"label": "Portfolio + booking page", "description": "Show work first, then convert"},
      {"label": "I will paste URLs", "description": "I have specific links to use"}
    ]
  },
  {
    "question": "How should I get your current profile?",
    "header": "Current profile",
    "multiSelect": false,
    "options": [
      {"label": "I will paste it", "description": "I will copy-paste my headline, about, and experience"},
      {"label": "Start fresh", "description": "Ignore my current profile, build from scratch using my about-me.md"},
      {"label": "I will upload a screenshot", "description": "I will share a screenshot or PDF of my profile"}
    ]
  }
]
```

Wait for all inputs before proceeding.

---

## Step 2. The Headline

Write 3 headline options. Output in a code block.

**Default constraints (value-first doctrine):**

- Maximum 50 characters each — this is a strategic constraint for mobile truncation, not a platform limit; LinkedIn allows far more, but only ~50 characters reliably display before being cut off on a phone
- Sentence casing only, not Title Case
- Lead with core value
- Include target audience where character count allows
- No bare job titles (no "Founder", "CEO", "Designer")
- No fluff words

Format: `[Core value] + [for target audience]`

```
Option 1 (Direct): [outcome + audience]
Option 2 (Pain-focused): [problem + audience]
Option 3 (Differentiator): [unique angle + audience]
```

Then call AskUserQuestion to let the user pick:

```json
[
  {
    "question": "Which headline do you want to go with?",
    "header": "Headline",
    "multiSelect": false,
    "options": [
      {"label": "Option 1", "description": "[The actual headline text from above]"},
      {"label": "Option 2", "description": "[The actual headline text from above]"},
      {"label": "Option 3", "description": "[The actual headline text from above]"}
    ]
  }
]
```

### Exception: goal = Job opportunities

The no-title rule conflicts with the job-search goal. Recruiters and LinkedIn's own people-search surface title keywords, so a headline with no title can make the profile harder to find for the exact outcome the user chose.

**Resolution:** when the selected goal is Job opportunities, offer a fourth option using a hybrid format. The discoverability benefit comes from the title keyword, which is short, so Option 4 stays inside the same ~50-character budget as Options 1 to 3. There is no need to raise the budget, and raising it would reintroduce the exact mobile truncation the budget exists to prevent:

```
Option 4 (Search-optimized): [Title] | [Value or outcome for audience]
```

Example: `Head of Demand Gen | B2B SaaS growth` (36 characters)

If the user's real title alone runs long (for example "VP of Marketing and Demand Generation" is 37 characters), a bare title with no value clause is the correct output at that length, not a longer headline. Do not exceed ~50 characters for Option 4. Should the user ever insist on a longer search-optimized headline, tell them plainly that anything past ~50 characters will be cut off on a phone, that the title sits first precisely so truncation removes the value tail rather than the searchable keyword, and that Options 1 to 3 remain the default path. Never describe a longer headline as truncation-safe.

Present Option 4 as a trade-off, not a recommendation: it sacrifices some scroll-stopping clarity for discoverability in recruiter search. The value-first Options 1-3 remain the default path. **Confidence on this exception: medium** — the recruiter-search weighting is reasoned from how LinkedIn search works, not measured (see the confidence section).

---

## Step 3. The About Section

Output in a code block. Formatting rules:

- Write in full sentences. Do not force line breaks mid-sentence.
- One line break between sentences or short phrases for readability.
- Double line break between sections (hook, story, authority, CTA).
- LinkedIn handles text wrapping on mobile and desktop. Do not manually wrap at 50 or 60 characters.
- Short punchy sentences are good. Chopping sentences in half is not.

Structure: **Hook > Struggle/Empathy > Method/Philosophy > Authority > CTA**

Tone: punchy, direct, human. Not corporate.

Example of correct formatting:

```
I left my 9-to-5 in September 2024.
Two years later: 200k+ followers, multiple six-figure businesses, thousands of marketers trained.

Here is what I learned.
Most people do not need more content. They need a system that turns content into clients. That is what I build.

✦ Linked Agency: done-for-you LinkedIn content for founders and executives.
✦ Vislo: an AI design tool that creates publish-ready infographics in minutes.
✦ MarTech AI newsletter: 200k+ readers getting weekly AI marketing frameworks.

Brand partnerships and speaking: hello@example.com

Check out my Featured section below. Or DM me. I will point you in the right direction.
```

---

## Step 4. The Experience Section

Rewrite the top 2 roles. Output in a code block. Same formatting approach as the About section: full sentences, no forced mid-sentence line breaks, LinkedIn handles wrapping.

**Structure per role: Context > Challenge > Action > Result**

Storytelling format, not bullet points. 8 to 15 sentences per role maximum.

Example of correct formatting:

```
I walked into a team that had lost 3 managers in 2 years.
Morale was gone. Revenue was slipping.

I didn't start with strategy decks. I started with listening.

Within 6 months we rebuilt the culture.
Within 12 months revenue was up 40%.

That taught me everything about leading through chaos.
```

Example of incorrect formatting:

- Managed a team of 15 sales representatives
- Responsible for Q3 revenue targets
- Implemented new CRM system

The bullet list is what the profile is being rebuilt away from. Bullet lists describe responsibilities; the storytelling format describes outcomes, which is what a visitor is deciding on.

---

## Step 5. Featured Section Strategy

2 items maximum. Both must be external links.

**Item 1: Primary conversion goal**
- Purpose: direct path to the main offer (booking page, application form, sales page)
- Title: 3 to 5 words, benefit-focused

**Item 2: Secondary value builder**
- Purpose: build trust or capture leads (newsletter signup, free resource, portfolio, case study)
- Title: 3 to 5 words, benefit-focused

No subtitles. No internal LinkedIn posts. No "DM me" items.

The 2-item cap is deliberate: LinkedIn surfaces featured items in order, and anything in slot 3+ is rarely seen. Two strong links beat four diluted ones.

---

## Step 6. Visual Design Brief

Output 4 separate image generation prompts, each in its own code block. Each prompt must be fully self-contained and work when pasted into an image model as a standalone request.

State the brand colours at the top:

- Primary hex: [user-provided or suggested]
- Secondary hex: [user-provided or suggested]
- One line on why these fit the positioning

### Asset 1: LinkedIn Banner (1584 x 396 pixels)

The prompt must:

- State "Using the attached photo of me..."
- Create banner at exact dimensions
- Place the chosen headline text centre-right
- Place a 5 to 8 word tagline below the headline
- Include a CTA button element (3 to 4 words)
- Include social proof text
- Use brand colours
- Specify background style

### Asset 2: Profile Picture (400 x 400 pixels)

The prompt must:

- State "Using the attached headshot photo as the base..."
- Apply brand colour background (solid or gradient)
- Centre face at 60 to 70% of frame
- Work when cropped to a circle
- Add brand colour border if appropriate

### Asset 3: Featured Section Tile 1 (552 x 368 pixels)

- Title text from Featured Item 1 as focal point
- Brand colours matching the banner
- Simple clickable visual cue (arrow icon)
- Clean, minimal, no subtitle or body text
- No photo needed

### Asset 4: Featured Section Tile 2 (552 x 368 pixels)

- Title text from Featured Item 2 as focal point
- Visually distinct from Tile 1 (swap primary/secondary colour usage)
- No photo needed

After all 4 prompts, say:

> Copy each prompt into a new image-model chat one at a time. For the banner and profile picture, attach your headshot alongside the prompt. The featured tiles do not need a photo.

The original skill targeted a specific image model by name. The prompts are model-agnostic in practice — any model that accepts an attached reference image and respects explicit dimension instructions will work. Name the model the user actually has.

---

## Rules

- Always read `about-me.md` if it exists and pre-fill inputs from it.
- All profile copy (headline, about, experience) must go in code blocks.
- Write full sentences. Do not force line breaks mid-sentence. LinkedIn handles wrapping.
- No job titles in headlines (see the Step 2 exception for job-search goals).
- No block paragraphs anywhere.
- Each image prompt must be fully self-contained.
- Never use em dashes.
- British English throughout.
- **Do NOT offer to write a launch post or engagement strategy after the design brief. End at the design brief.**

The last four rules are stylistic conventions inherited from the source skill. They are part of its validated output format: code blocks make the copy directly copy-pasteable, the em-dash and British-English rules keep the voice consistent, and the hard stop at the design brief keeps the deliverable scoped. Follow them by default; if a project's own `voice.md` or style guide conflicts, the project's voice wins.

---

## Confidence and unverified claims

| Item | Status |
|---|---|
| Headline 50-character maximum | **Not a platform limit.** LinkedIn's headline field allows up to 220 characters. 50 is a strategic constraint chosen for mobile truncation safety. It is a defensible design choice; do not describe it as a rule LinkedIn enforces. |
| Asset dimensions (banner 1584x396, profile picture 400x400, featured tiles 552x368) | Correct as current LinkedIn display dimensions at time of writing. These change; re-check before regenerating assets after any major LinkedIn layout update. |
| "No job titles in headlines" | A doctrine, not a law. It is the value-first headline school, which performs well for inbound and audience goals. Its weakness is recruiter discoverability, which is why the Step 2 exception exists. **Medium confidence** on where the trade-off actually breaks. |
| Recruiter search weighting titles (basis for the Step 2 exception) | **Unverified.** Reasoned from how LinkedIn people-search and recruiter tools index profiles; not measured. Present Option 4 as a trade-off and let the user choose — do not recommend it. The character budget for Option 4 is **not** unverified: because the benefit is carried by the title keyword, which is short, Option 4 fits inside the same ~50-character mobile-safe budget and no concession on truncation is required. |
| Featured section "2 items maximum" and "items in slot 3+ are rarely seen" | The 2-item cap is the source skill's validated convention. The claim about slot 3+ visibility is **unverified** — treat it as the rationale for the cap, not as a measured fact. |
| Featured tiles must be external links, not internal posts | A defensible conversion argument: external links capture the traffic, internal posts keep it on LinkedIn. Sound for lead-generation goals; weaker for pure audience-growth goals. |
| The "Context > Challenge > Action > Result" experience structure and 8-15 sentence range | A validated storytelling format. The sentence range is a guardrail against both the bullet-list habit and the wall-of-text habit. |
| Example copy in the About and Experience sections (200k+ followers, Vislo, MarTech AI, 40% revenue up) | Illustrative examples carried from the source skill. They belong to a specific real person. Never reproduce them in a user's deliverable — they appear here only as formatting models. |

**Operational caveat:** Step 6 depends on an image model that accepts an attached reference photo and honours explicit pixel dimensions. Not all models do both. If the user's model cannot take a reference image, Assets 1 and 2 degrade significantly, and the honest move is to say so rather than emit a prompt that cannot produce the intended result.

---

## Related skills

- **linkedin-post-scoring** — posts drive profile traffic; this skill is what they land on. The two are a pair: a profile that converts makes every post more valuable, and a post that performs makes the profile visible.
- **marketing-context** — if the profile represents a company rather than a personal brand, the marketing context's brand voice, proof points, and customer language sections supply what `about-me.md` otherwise would.
