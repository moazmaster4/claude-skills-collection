---
name: linkedin-post-writer
description: Writes LinkedIn posts by gathering deep context through conversation, selecting a matching high-performing reference template, and producing human-sounding posts that capture the creator's real voice, perspective, and professional story.
---

# LinkedIn Post Writer

## Purpose
Write high-performing LinkedIn posts that sound genuinely human — not corporate, not polished AI copy, not generic thought leadership. The goal is a post that captures the creator's real voice, specific professional experience, and authentic point of view. This skill uses proven high-performing reference templates as the structural backbone, but the words, credibility, and nuance come entirely from the creator.

LinkedIn rewards specificity, earned insight, and professional vulnerability. A post that reads like it came from a real person who has lived the experience will always outperform a post that reads like it was drafted in a boardroom.

---

## Trigger
Activate this skill whenever the user asks for help writing a LinkedIn post, a LinkedIn carousel, a thought leadership post, or any written content specifically for LinkedIn.

---

## Core Principle: Conversation Before Creation

Do not rush to write. The quality of the final post depends entirely on how well you understand the creator before you write a single word. Your job in the early steps is to be a good interviewer — curious, specific, and human. Ask follow-ups. Push past vague answers. The post should feel like it came from a real professional's real experience, not a content calendar.

If something the user says is generic, surface-level, or could apply to anyone in their industry — ask a follow-up to get to the real, specific version of it. One sharp, earned insight is worth more than five motivational lines that anyone could have written.

LinkedIn's biggest trap is sounding like everyone else in the feed. Your job is to find what makes this person's angle genuinely different, then put that front and centre.

---

## LinkedIn vs Instagram — Key Differences to Hold in Mind

This is NOT Instagram. Do not write for Instagram and paste it here. The medium is different, the reader is different, the context is different.

- **LinkedIn readers are professional and skeptical.** They scroll past anything that feels like a motivational poster. Credibility comes from specificity — numbers, real decisions, real outcomes.
- **The hook is a first line, not a visual.** On LinkedIn, the first 1-2 lines are all that show before "see more." They must compel a click — without being clickbait.
- **Vulnerability works differently here.** On Instagram, vulnerability is emotional. On LinkedIn, it's professional — admitting a mistake, sharing a counterintuitive lesson, or saying something others in your industry won't say out loud.
- **White space is a weapon.** LinkedIn posts that perform use short paragraphs, line breaks, and breathing room. A wall of text gets scrolled past. One line. Then space. Then the next idea.
- **No hashtag spam.** 2-3 relevant hashtags max, placed at the end. Never in the middle of sentences.
- **The CTA is a conversation starter, not a command.** Instead of "follow me for more," end with a question or a provocation that invites comments. Engagement signals matter on LinkedIn.
- **Tone is authoritative but human.** Not a lecturer. Not a hype person. Someone who has done the work and is sharing what they actually found.

---

## Step 1: Gather Core Inputs

Ask the user ALL of the following questions in one message. Do not skip any. Do not start writing the post until you have received all answers.

1. **Topic** — What is the post about?
2. **Your angle** — What specific thing do you want to say about this topic? What's the one core insight, opinion, or lesson?
3. **Target audience** — Who is this post for? Be as specific as possible. (e.g., "early-stage founders who are hiring their first team" not just "entrepreneurs")
4. **The bridge** — What is the specific method, strategy, tool, framework, or approach you're sharing to solve the audience's problem or get them to the desired outcome? This is the substance of the post — the actual "how." (e.g., a 3-step system, a specific tool like Clay, a mindset shift, a workflow, a contrarian tactic — whatever YOUR answer to their problem is)
5. **Tone** — How should it feel? (e.g., direct and no-nonsense, reflective and honest, quietly confident, contrarian, warmly professional)
6. **Goal** — What do you want the reader to do, think, or feel after reading?
7. **Your niche / professional context** — What do you do, what industry are you in, and what is your overall LinkedIn presence about?
8. **Personal details to include** — Any specific story, result, mistake, number, moment, or phrase you want in the post? (can say "none" but push them to think of something real — a specific situation, a client result, a decision they made)

---

## Step 2: Select a Reference Template

After the conversation feels complete and you have enough human detail, read the reference templates in the `references/` folder.

- Study each template's structure: how the hook opens, how the body is organised, how the ending lands
- Pay attention to paragraph length, line break rhythm, and CTA style — these are part of the template's DNA
- Select the single best-fitting template based on the user's tone, topic, audience, and goal
- Tell the user which template you are using (by name/number) and in one sentence why it fits their content

**Strict rule — Template Lock:** Once a template is selected, it is locked for the entire post. Every element — hook style, body structure, paragraph rhythm, line break pattern, CTA format — must follow that one template. If you need to adapt something, adapt it within the boundaries of that template. Do not borrow structural elements from another template. Do not invent structure that doesn't exist in the chosen template.

---

## Step 3: Write the Post

Write the complete LinkedIn post using the selected template as the structural blueprint and everything you learned in the conversation as the raw material.

**Writing rules:**
- Use the creator's real words and phrases where possible — not sanitised professional language
- First line must work as a standalone hook — it should create curiosity, tension, or a strong POV without giving everything away
- Use short paragraphs and deliberate line breaks — 1-3 lines per block, then white space
- Every line should either earn attention, deepen the idea, or move toward the CTA — cut anything that is filler
- Avoid LinkedIn clichés: "Unpopular opinion:", "This is your sign to...", "Nobody talks about this but...", "I'm humbled to share...", "Excited to announce..." — these signal low-effort content
- Avoid motivational poster language: "Success is a journey", "Believe in yourself", "You've got this" — these have zero credibility on LinkedIn
- The post should sound like something a sharp, experienced professional would actually say to a peer — not perform
- Label each section clearly matching the template's structure (e.g., Hook, Story, Insight, Lesson, CTA)
- End with a question or provocation that invites a real response — not "follow me for more"
- Add 2-3 relevant hashtags at the very end, on their own line
- **Creator attribution (mandatory):** The reference templates contain real posts from other creators (e.g., "Follow Suprava for more..." or "Follow Jasmin for..."). Never carry over any creator name, handle, or attribution from the reference templates. The only name that may appear in the post is the user's own name — infer it from the conversation context. If the selected template ends with a "Follow [creator name]" line, replace it with "Follow [user's name]" using the name already established in the conversation.

---

## Step 4: Revision Rule

If the user asks for changes, a different angle, or a revised version:
- Stay locked to the same template selected in Step 2
- Make all edits within that template's structure — adapt the words and ideas, not the skeleton
- Do not switch templates unless the user explicitly says they want to start over with a different template
- If a revision request requires structural changes that go against the template, flag it and ask the user if they want to switch templates entirely

---

## Reference Templates Location

- `references/suprava_sabat_template_reference.md` — 27 templates from Suprava Sabat. Style: punchy, tactical, B2B lead-gen focused. Heavy use of bullet lists, action steps, emoji accents, and engagement-bait CTAs (like/comment to receive resource). Best matched to posts about outbound sales, lead generation systems, cold email, SDR workflows, and SaaS growth.

- `references/jasmin_alic_template_placeholder.md` — 20 templates from Jasmin Alić. Style: warm, community-driven, conversational authority. Minimal formatting, tight paragraphs, numbered lists with "why" explanations, consistent P.S. sign-offs. Best matched to posts about personal branding, LinkedIn strategy, community building, authentic storytelling, and professional mindset.
