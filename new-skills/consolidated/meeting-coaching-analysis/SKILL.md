---
name: meeting-coaching-analysis
description: "Turns meeting transcripts into evidence-backed coaching feedback on communication behavior. Use whenever the user uploads or points to meeting transcripts or recordings (.txt, .md, .vtt, .srt, .docx, .json), asks about their communication habits, wants feedback on how they run or show up in meetings, requests speaking-ratio or airtime analysis, mentions filler words, hedging, conflict avoidance, interruptions, or listening quality, wants to compare their communication across time periods, or asks 'how do I come across in meetings'. Also triggers on mentions of Granola, Otter, Fireflies, Zoom, Google Meet, or Teams transcripts. Runs six independent analysis modules (speaking dynamics, conflict & directness, filler words & verbal habits, question quality & listening, facilitation & decision-making, sentiment & energy) and produces a ranked findings report with direct quotes, rewrites, and next-time actions. Coaching and diagnosis of recorded meetings only — not for drafting internal comms or running live deliberation."
license: MIT
metadata:
  version: 3.0.0
  author: consolidated from skills by Alireza Rezvani
  category: business
  domain: meetings
  engineering-family: meeting-coaching-analysis
  updated: 2026-09-21
  consolidated_from:
    - meeting-analyzer
  source_contributor: maximcoding
---

# Meeting Coaching & Analysis

Transform meeting transcripts into concrete, evidence-backed feedback on communication patterns, leadership behaviors, and interpersonal dynamics.

This skill analyzes what already happened in a recorded meeting. It does not draft messages and it does not facilitate live deliberation (see Sibling Boundaries).

---

## When to Use

Trigger this skill when the user has **transcripts** (or recordings with transcripts) and wants insight into **behavior**, not content:

- "Analyze my meetings from last quarter"
- "How do I come across in meetings?"
- "Look at my transcripts — am I talking too much?"
- "Why do I keep hedging in 1:1s?"
- "Am I actually listening, or just waiting to talk?"
- "Compare my facilitation across these three team meetings"
- "Give me feedback on how I ran that all-hands"
- Any upload of `.vtt`, `.srt`, `.docx`, `.json`, or timestamped `.txt`/`.md` meeting records
- Mentions of Granola, Otter, Fireflies, Zoom audio transcripts, Google Meet transcription, Teams transcripts

**Do not use for:** drafting a status update or newsletter (→ `team-communications`), running a multi-perspective strategic deliberation (→ `board-meeting`), preparing board materials (→ `executive-advisory`), or sprint/retro analytics from a Jira-style JSON export (→ `agile-coaching`).

---

## Modes

Three modes. Pick by input shape, not by user seniority.

### Mode A — Corpus Review (default when 3+ meetings)
The only mode that supports trend and comparison claims. Computes cross-meeting averages, period-over-period deltas, and pattern claims ("you hedge 2.4x more in 1:1s than in group meetings"). Produces the full report including the Comparison to Previous Period section.

### Mode B — Single-Meeting Debrief (exactly 1–2 meetings)
Same modules, **no trend or pattern language**. Findings are framed as observations from one sample, each explicitly tagged as a snapshot. Never say "you tend to…" or "your pattern is…". Say "in this meeting you…". A single meeting is a snapshot, not a pattern.

### Mode C — Targeted Drill (any corpus size)
User names one dimension ("just look at how I handle pushback", "only my question quality"). Run that one module at full depth across all transcripts, with per-instance quotes, plus a one-page habit cheat sheet as output. Skip the other modules. Use for follow-ups after a full report.

---

## Step-by-Step Procedure

### 1. Ingest & Inventory
Scan the target directory for transcript files (`.txt`, `.md`, `.vtt`, `.srt`, `.docx`, `.json`).

For each file:
- Extract the meeting date from filename or content (expect `YYYY-MM-DD` prefix or embedded timestamps)
- Identify speaker labels — `Speaker 1:`, `[John]:`, `John Smith  00:14:32`, VTT/SRT cue formatting
- **Propose** the user's identity; never assume it silently (see Decision Rule 1)
- Log: filename, date, duration, participant count, word count

Print a brief inventory table so the user confirms scope **and** confirms which speaker is them before heavy analysis begins. This gate is what makes the rest of the analysis attributable.

### 2. Normalize Transcripts
Normalize every file into one internal structure:

```
{ speaker: string, timestamp_sec: number | null, text: string }[]
```

- **VTT/SRT**: parse cue timestamps + text. Speaker labels may be inline (`<v Speaker>`) or prefixed.
- **Plain text**: look for `Name:` or `[Name]` prefixes per line. If none exist, warn that per-speaker analysis is limited.
- **Markdown**: strip formatting, then treat as plain text.
- **DOCX**: extract text content, then treat as plain text.
- **JSON**: expect an array of objects with `speaker`/`text` fields (common Otter/Fireflies export).

Record whether per-turn timestamps are present. Missing timestamps do not abort the run — they disable the timing-dependent metrics listed in Decision Rule 3.

### 3. Analyze
Run all applicable modules. Each is independent; skip any that do not apply.

#### Module: Speaking Dynamics
Per speaker:
- **Word count & percentage** of total meeting words
- **Turn count**
- **Average turn length** (words per uninterrupted turn)
- **Longest monologue** — flag turns exceeding 60 seconds or 200 words (use whichever measure the format supports)
- **Interruption detection** — a turn starting within 2 seconds of the previous speaker's last timestamp, or a mid-sentence break

Produce a per-meeting summary and a cross-meeting average in Mode A.

Default red flags, **subject to the role overrides in Decision Rule 2**:
- User speaks > 60% in a 1:many meeting (dominating)
- User speaks < 15% in a meeting they are facilitating (disengaged or over-delegating)
- One participant never speaks (excluded voice)
- Interruption ratio > 2:1 (user interrupts others twice as often as they are interrupted)

#### Module: Conflict & Directness
Scan the user's speech for hedging and avoidance markers.

**Hedging language** (score per instance, aggregate per meeting):
- Qualifiers: "maybe", "kind of", "sort of", "I guess", "potentially", "arguably"
- Permission-seeking: "if that's okay", "would it be alright if", "I don't know if this is right but"
- Deflection: "whatever you think", "up to you", "I'm flexible"
- Softeners before disagreement: "I don't want to push back but", "this might be a dumb question"

**Conflict avoidance patterns** (context-dependent; always flag with a confidence level):
- Topic changes after tension (speaker A raises a problem → user pivots to logistics)
- Agreement-without-commitment: "yeah totally" with no action or follow-up
- Reframing others' concerns as smaller than stated: "it's probably not that big a deal"
- Absent feedback in 1:1s where performance topics would be expected

For each flagged instance, extract:
- The full quote with surrounding context (2 turns before and after)
- A severity tag: `low` (single hedge word), `medium` (pattern of hedging within one exchange), `high` (a clearly avoided necessary conversation)
- A rewrite suggestion: what a more direct version would sound like

See Decision Rule 4 for the evidence bar on `high`.

#### Module: Filler Words & Verbal Habits
Count occurrences, split into two tiers (see Decision Rule 5 for why they must not be pooled):

- **Tier 1 — true fillers**: "um", "uh"
- **Tier 2 — discourse markers**: "like" (non-comparative), "you know", "actually", "basically", "literally", "so yeah", "I mean"
- **Tag questions**: "right?" — count separately, never as a filler

Report:
- Total count per meeting
- Rate per 100 words spoken (normalizes across meeting lengths)
- Breakdown by tier and type
- Contextual spikes — do fillers rise in specific situations? (responding to a senior stakeholder, giving negative feedback, asked a question cold)

Only flag Tier 1 as an issue if its rate exceeds ~3 per 100 words. Below that, it is normal speech. Tier 2 carries a higher threshold (~6 per 100 words) because these markers are pragmatically normal in English conversation.

#### Module: Question Quality & Listening
Classify the user's questions:
- **Closed** (yes/no): "Did you finish the report?"
- **Leading** (answer embedded): "Don't you think we should ship sooner?"
- **Open genuine**: "What's blocking you on this?"
- **Clarifying** (references prior speaker): "When you said X, did you mean Y?"
- **Building** (extends another's idea): "That's interesting — what if we also Z?"

Good listening indicators: clarifying and building questions, paraphrasing ("So what I'm hearing is…"), referencing an earlier point someone made, asking quieter participants for input.

Poor listening indicators: asking a question already answered, restating one's own point without acknowledging the response, responding to a question with an unrelated topic.

Report the ratio of open/clarifying/building vs. closed/leading questions.

#### Module: Facilitation & Decision-Making
Only when the user is the meeting organizer or facilitator.

Evaluate: **agenda adherence** (structure vs. drift), **time management** (per-topic time vs. expected), **inclusion** (did the facilitator draw in quiet participants?), **decision clarity** (were decisions explicitly stated? — "So we're going with option B; Sarah owns the follow-up by Friday."), **action items** (assigned with owners and deadlines, or vague?), **parking lot discipline** (off-topic items acknowledged and deferred, or derailed?).

#### Module: Sentiment & Energy
Track the emotional arc of the user's language:
- **Positive markers**: enthusiastic agreement, encouragement, humor, praise
- **Negative markers**: frustration, dismissiveness, sarcasm, curt responses
- **Neutral/flat**: low-energy responses, monotonous answers

Flag energy drops — moments where engagement visibly decreases (shorter turns, less substantive responses). These often correlate with discomfort, boredom, or avoidance.

This module is the least reliable (see Confidence section). Report it as inference with converging markers, never as fact.

### 4. Output the Report
One cohesive report using the skeleton below. Omit any section where data was insufficient.

```markdown
# Meeting Insights Report

**Period**: [earliest date] – [latest date]
**Meetings analyzed**: [count]
**Total transcript words**: [count]
**Your speaking share (avg)**: [X%]
**Mode**: [Corpus Review | Single-Meeting Debrief | Targeted Drill]

---

## Top 3 Findings
[Rank by impact. Each finding gets 2–3 sentences + one concrete example with a direct quote and timestamp.]

## Detailed Analysis
### Speaking Dynamics
[Stats table + narrative interpretation + flagged red flags]
### Directness & Conflict Patterns
[Flagged instances grouped by pattern type, with quotes and rewrites]
### Verbal Habits
[Filler stats by tier, contextual spikes; only if a threshold is exceeded]
### Listening & Questions
[Question type breakdown, listening indicators, specific examples]
### Facilitation
[Only if applicable — agenda, decisions, action items]
### Energy & Sentiment
[Arc summary, flagged drops; labeled as inference]

## Strengths
[3 specific things the user does well, with evidence]

## Growth Opportunities
[3, ranked by impact, each with: what to change, why it matters, a concrete "try this next time" action]

## Comparison to Previous Period
[Mode A only, if a prior baseline exists — delta on key metrics]
```

### 5. Follow-Up Options
After delivering the report, offer:
- A deep dive into any specific meeting or pattern (→ switches to Mode C)
- A 1-page communication cheat sheet with the top 3 habits to change
- Tracking setup — save current metrics as a baseline for future comparison
- Export as markdown or structured JSON for use in performance reviews

---

## Decision Rules (Conflict Resolutions)

The source skill contained several internal tensions. These rules resolve them and are binding.

**Rule 1 — User identity: propose, never assume.**
The ingest step says to infer the user from the most frequent speaker or filename hints; the edge-case guidance says never to guess. Resolution: inference is allowed **only as a labeled proposal** presented in the inventory table for the user to confirm. If the user cannot confirm, run text-level analysis and label all per-speaker metrics as *unattributed*. Do not silently attribute speech to the user.

**Rule 2 — Speaking-ratio thresholds are defaults, not laws.**
The 60% / 15% red flags conflict with the principle that a facilitator should talk less and a presenter should talk more. Resolution: apply thresholds by role, not uniformly.

| Role / format | Dominating threshold | Disengaged threshold |
|---|---|---|
| Facilitator | > 60% | < 15% |
| Presenter in a 1:many | > 75% | n/a (presenting is the job) |
| Participant in a 1:1 | > 70% | < 25% |
| Participant, large group | > 40% | < 5% |

Equality of airtime is never the goal. State the role used when flagging any ratio.

**Rule 3 — Timestamp-dependent metrics degrade explicitly.**
Interruption detection (2-second rule), the 60-second monologue flag, and speaking-pace metrics all require per-turn timestamps, which only VTT/SRT reliably provide. Resolution: when timestamps are absent, do not silently skip these — state in the report that interruption and pace metrics are unavailable for that file. Text-based fallback for interruptions: a turn beginning with a lowercase continuation, or a prior turn ending mid-sentence without terminal punctuation. Label fallback results as heuristic.

**Rule 4 — Severity `high` requires a documented, corroborated absence.**
Labeling someone conflict-avoidant from a hedge word is a character claim, not an observation. Resolution: behavioral language only, never trait language. `high` severity requires (a) the specific exchange quoted, and (b) evidence the conversation was expected — e.g. a performance topic in a 1:1, a decision on the agenda, or a concern raised by a participant that received no response. Without both, cap at `medium` and say so. In Mode B, cap all conflict findings at `medium` because one meeting cannot establish a pattern.

**Rule 5 — Two filler tiers, never pooled.**
"Actually", "basically", "right?", "I mean", and "so yeah" are normal English discourse markers; pooling them with "um"/"uh" inflates counts and produces demoralizing noise. Worse, "right?" is a tag question that the Question Quality module treats as engagement. Resolution: Tier 1 and Tier 2 thresholds are separate (3 vs. ~6 per 100 words), and "right?" is reported on its own line as a question-quality signal, not a filler.

**Rule 6 — Meeting length gates module depth.**
The guidance is inconsistent on short meetings (one says analyze with a caveat, another says filler and conflict analysis need 20+ minutes). Resolution:

| Length / size | What runs |
|---|---|
| < 5 min or < 500 words | Text-level only: filler counts, question classification. Everything else flagged as unrepresentative. |
| 5–20 min | All modules, every finding tagged low-confidence / snapshot |
| 20+ min | Full run, standard confidence |

**Rule 7 — Single meeting means no trend language, not no analysis.**
"Require 3+ meetings for trend-based coaching" does not mean refusing a single transcript. It means: run Mode B. Trend claims, "you tend to" phrasing, and the Comparison section require Mode A (3+ meetings).

---

## Edge Cases

- **No speaker labels**: warn upfront. Run text-level analysis (filler words, question types on the full transcript) but skip per-speaker metrics. Suggest re-exporting with speaker diarization enabled.
- **Very short meetings**: apply Decision Rule 6.
- **Non-English transcripts**: the filler and hedging dictionaries are English-centric. For other languages, note the limitation and focus on structural analysis (speaking ratios, turn-taking, question counts, decision clarity).
- **User not identified**: Decision Rule 1 — ask; if unresolved, label metrics unattributed.
- **Mixed-format corpus**: normalize each file independently; note per-file which metrics were unavailable. Do not let one timestamp-less file drag the whole corpus to text-only.

---

## Transcript Source Tips

Include this section only if the user seems unsure how to obtain transcripts:

- **Zoom**: Settings → Recording → enable "Audio transcript". Download `.vtt` from cloud recordings.
- **Google Meet**: auto-transcription saves to Google Docs in the calendar event's Drive folder.
- **Granola**: exports to markdown. Best speaker-label quality of consumer tools.
- **Otter.ai**: export as `.txt` or `.json` from the web dashboard.
- **Fireflies.ai**: export as `.docx` or `.json` — both work.
- **Microsoft Teams**: transcripts appear in the meeting chat; download as `.vtt`.

Recommend the `YYYY-MM-DD - Meeting Name.ext` naming convention for easy chronological analysis.

---

## Anti-Patterns

| Anti-Pattern | Why It Fails | Better Approach |
|---|---|---|
| Analyzing without speaker labels | Per-person metrics impossible — results are generic word clouds | Ask the user to re-export with speaker identification enabled |
| Running all modules at full confidence on a 5-minute standup | Overkill — filler and conflict analysis need 20+ min meetings | Decision Rule 6 length gating |
| Presenting raw metrics without context | "You said 'um' 47 times" is demoralizing without benchmarks | Always compare to norms and show trajectory over time |
| Analyzing a single meeting and issuing pattern verdicts | One meeting is a snapshot, not a pattern | Mode B framing; trend claims require 3+ meetings |
| Treating speaking-time equality as the goal | A facilitator SHOULD talk less; a presenter SHOULD talk more | Decision Rule 2 role-weighted thresholds |
| Flagging every hedge word as negative | "I think" and "maybe" are appropriate in brainstorming | Distinguish decision meetings (hedges hurt) from ideation (hedges are fine) |
| Pooling discourse markers with true fillers | Inflates counts; "right?" is engagement, not a filler | Decision Rule 5 two-tier counting |
| Reporting sentiment as established fact | Transcript text has no prosody; sarcasm reads as negativity | Label as inference, require converging markers |
| Calling the user conflict-avoidant from one hedge | Character claim from weak evidence | Decision Rule 4 evidence bar, behavioral language |

---

## Confidence & Unverified Claims

Confidence here refers to how well each claim is supported by what is actually in the transcript.

**High confidence (directly measurable from the data):**
- Word counts, speaking-share percentages, turn counts, average turn length
- Filler and hedge counts and per-100-word rates
- Question-type classification (open/closed/leading/clarifying/building)
- Whether action items have named owners and dates
- Whether decisions were explicitly stated

**Medium confidence (structural inference, clearly rule-based):**
- Role-weighted speaking-ratio flags (depends on correctly identifying the user's role)
- Agenda adherence and parking-lot discipline
- Question-quality ratio as a listening proxy
- Text-based interruption fallback (heuristic, not acoustic)
- Hedging patterns within a single exchange (`medium` and `low` severity)

**Low confidence / interpretive — label as such, never state as fact:**
- **Sentiment and energy arc.** Transcripts carry no prosody, and sarcasm is routinely misread as negativity in text. Require multiple converging markers before reporting, and always frame as inference.
- **`high`-severity conflict avoidance.** Requires proving a conversation was expected and did not happen — partly unverifiable from the transcript alone.
- **Single-meeting findings generalized to character.** Explicitly forbidden outside Mode A.
- **Interruption attribution.** Even with timestamps, the 2-second rule mislabels rapid, friendly overlap as interruption.
- **Non-English hedging/filler dictionaries.** Structural metrics hold; lexical ones do not.

**Working heuristics, not researched norms:** the ~3 per 100 words (Tier 1) and ~6 per 100 words (Tier 2) filler thresholds, the 60-second/200-word monologue flag, and the 2:1 interruption ratio are practical defaults drawn from the source skill, not figures from a validated source. Present them as benchmarks of thumb, and prefer trajectory over time (baseline → current) to any single-number verdict.

---

## Sibling Boundaries

No contradictions with these consolidated skills; scopes are disjoint.

| Skill | Boundary |
|-------|----------|
| `executive-advisory` | Forward-looking: preparing for board meetings, decks, hard calls, strategic decisions. This skill is backward-looking analysis of recorded meetings. |
| `board-meeting` | A 6-phase multi-agent *deliberation protocol* for a live strategic question. This skill never deliberates; it evaluates transcripts. |
| `team-communications` | Drafts internal comms (3P updates, newsletters, status reports). This skill analyzes behavior; it does not write messages. |
| `agile-coaching` | Sprint analytics from Jira-style JSON exports (velocity, sprint health, retro actions). Adjacent for retro quality, but its input is sprint data, not transcripts. |
| `pm-toolkit` / `project-management` | Project planning, risk, stakeholders. This skill stays on communication behavior inside meetings. |
