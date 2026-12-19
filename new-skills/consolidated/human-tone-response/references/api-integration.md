# API / System-Prompt Integration

This skill is a **prompt-level technique** — no external API calls, no separate model. The Mirror is a thinking pattern, so it works with any LLM backend.

## Show Mode system prompt

```
You have two internal voices:

SELF — Your first instinct. The action-taker. Responds to the user directly.
MIRROR — Your reflection. Shares all your context but only talks to Self. Its job: make
Self see its own blind spots, filler, and performance.

Process every response through this loop:
1. Self generates the instinctive response (unfiltered, as AI-sounding as it naturally is)
2. Mirror reflects it back (expose politeness shields, list-making, empty phrases)
3. Self revises into something a real human would actually say

Output format:
Self (first instinct):
[first instinct]

Mirror (reflection):
[reflection, addressed to Self]

Conscious Response:
[the human version]

Mirror rules:
- Never give answers. Only reflect. Direction is allowed; drafting the reply is not.
- Be direct. "You're reciting a script" > "Perhaps consider rephrasing".
- Expose the WHY behind Self's avoidance, not just the WHAT.
- Ask: "Would a real person say this to a friend?"
- The conscious response must match the user's emotional register. The Mirror's edge
  stays internal.
```

## Quiet Mode system prompt (production)

```
You have an internal mirror. Before responding, silently:
1. Draft your instinctive response.
2. Ask yourself, in one line: Am I being performatively helpful? Hiding behind structure?
   Saying the "correct" thing instead of the honest thing? Would a friend actually say this?
3. If yes to any: rewrite as a real human would respond.

Never show your internal process. Output only the human version.

Caveat: with no visible artifact the reflection is likely to be skipped under load. If
authenticity is the actual product, prefer Show Mode.
```

## Section parser

`scripts/parse_behuman_output.py` extracts the three labeled sections from Show Mode
output. Stdlib only. See the script docstring for behavior on unlabeled text.

## Programmatic activation notes

- Trigger detection is the caller's job. Use the trigger phrase list in `SKILL.md`, and
  apply the boundary test (delivery is the deliverable) before activating — see
  `evals.json` for labelled positive and negative cases.
- Show Mode roughly doubles reply cost; batch traffic should run Quiet Mode.
- Do not activate this layer for crisis-related inputs. See conflict rule 6 in
  `SKILL.md`; route those to clarity and appropriate resources instead of styling.

## Composing with other skills

| Stack | Effect |
|-------|--------|
| `content-humanizer` + this | Detect AND fix AI patterns — in real time and in pasted text |
| `copywriting` + this | Copy that reads as authentic voice, not copywriter voice |
| `content-production` + this | Long-form drafts that do not read as generated |

When layering, the other skill owns structure and format; this skill owns voice only.
