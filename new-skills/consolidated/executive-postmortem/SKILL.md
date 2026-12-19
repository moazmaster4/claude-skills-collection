---
name: executive-postmortem
description: "Rigorous, blameless analysis of a business or executive failure AFTER it happened — a missed quarter, a lost deal, a flopped feature, a failed hire, a botched launch, a churned flagship account, a blown budget. Produces a precise event definition, 5-Whys root cause analysis done properly, root cause vs contributing factor separation, the warning signs that were missed, what was in vs out of the company's control, and an owned and dated change register with a verification date. Use when asking 'what went wrong and why', after a quarter/deal/launch/hire/feature missed, when a post-mortem risks turning into a blame session or a whitewash, when the same failure keeps recurring in different forms, or when leadership needs to answer 'what did we learn' to a board or team. Triggers: 'post-mortem', 'postmortem', 'what went wrong', 'why did we miss', 'why did we lose that deal', 'why did the launch fail', 'why did that hire not work out', 'root cause', '5 whys', 'change register', 'blameless retrospective', 'lessons learned', 'why does this keep happening', 'incident review for the Q3 miss'."
license: MIT
metadata:
  version: 2.0.0
  author: consolidated from skills by Alireza Rezvani
  category: business
  domain: executive-postmortem
  updated: 2026-09-21
  consolidated_from:
    - postmortem
  original_command: "/em:postmortem <event>"
triggers:
  - post-mortem
  - postmortem
  - what went wrong
  - why did we miss
  - why did we lose that deal
  - why did the launch flop
  - why did that hire not work out
  - root cause analysis
  - 5 whys
  - change register
  - blameless retrospective
  - lessons learned
  - why does this keep happening
  - retro on the miss
---

# Executive Post-Mortem — Honest Analysis of What Went Wrong

**Command style:** `/em:postmortem <event>`

Not blame. Understanding. The failed deal, the missed quarter, the feature that flopped, the hire
that didn't work out. What actually happened, why, and what changes as a result.

This is the deep, single-purpose method. `executive-advisory` lists it as one of five adversarial
sub-modes and routes to it; the full procedure lives here.

---

## Companion Skills — Read the Boundary First

| Skill | Direction | Use it when |
|-------|-----------|-------------|
| **plan-premortem** | *Forward* from assumptions | You have a **plan not yet committed**. Imagine it failed in 12 months, work backwards, harden it, set kill switches. Before budget, headcount, or a board presentation. |
| **executive-postmortem** (this skill) | *Backward* from an outcome | You have a **failure that already happened**. Establish what occurred, why, and what changes. |
| **incident-response-management** | *Sideways*, on a live technical event | The failure is an **operational or security incident** — an outage, a breach, SEV1–SEV4, a war room. It owns severity classification, incident command, MTTD/MTTR, forensic chain of custody, regulatory notification deadlines, and the technical Post-Incident Review. |
| **executive-advisory** | *Around* it | You want a multi-functional C-suite read on the situation, or a board/investor framing of the failure. |

**The pre-mortem / post-mortem pair shares a 5-Whys lineage but differs in direction:** pre-mortem
reasons forward from assumptions, post-mortem backward from an outcome. Use `plan-premortem` before
you commit; use this skill after you know.

**Handoff rule to incident-response:** if the failure involved a live service, customer data,
regulatory exposure, or a security event, run `incident-response-management` first. Its Post-Incident
Review answers *how the system broke*. Then run this skill on the same event when the RCA surfaces a
**systemic organizational cause** — outdated criteria, missing ownership, unsafe reporting norms —
because that layer is this skill's specialty, not the PIR's.

---

## Why Most Post-Mortems Fail

They become one of two things:

**The blame session** — someone gets scapegoated, defensive walls go up, actual causes don't get
examined, and the same problem happens again in a different form.

**The whitewash** — "We learned a lot, we're going to do better, here are 12 vague action items."
Nothing changes. Same problem, different quarter.

A real post-mortem is neither. It's a rigorous investigation into a system failure. Not "whose fault
was it" but "what conditions made this outcome predictable in hindsight?"

**The purpose:** extract the maximum learning value from a failure so you can prevent recurrence and
improve the system.

---

## When to Use

- A quantifiable outcome missed its target: a quarter, a deal, a launch, a budget, a hiring plan,
  a product release, a retention number.
- The same class of failure keeps recurring wearing different clothes — a reliable sign that previous
  post-mortems stopped at contributing factors.
- A post-mortem is already being planned and you want it to produce change rather than theater.
- The organization must answer "what did we learn" to a board, an investor, or a team, credibly.
- Emotions are still high enough that the analysis is at risk of tipping into scapegoating or
  rationalization, and a structured method is needed to hold the line.

**When NOT to use:**

- **The event is not over.** A live incident, an unfolding outage, or an active security event needs
  `incident-response-management` — command, triage, mitigation come first. Post-mortem comes after
  resolution.
- **The plan is not yet committed.** Nothing has failed; you are anticipating. Use `plan-premortem`.
  Running a post-mortem on an unexecuted plan produces fictional root causes.
- **The real question is a decision, not a failure.** "Should we pivot or persevere?" is a
  `executive-advisory` / hard-call question. A post-mortem can *inform* it, but it cannot *make* it.
- **There is an active legal, regulatory, or HR conduct matter.** Analysis here creates a written
  record. See *Conflict Resolution C1* and *Safety Guardrails* below — do not begin documenting
  before consulting counsel or HR.
- **Nobody with authority to fund the change register is in the room.** You will produce a document
  that cannot be acted on. Reschedule rather than burn the exercise.
- **The purpose is to build a case against a person.** Say so plainly and stop. That is a performance
  or conduct process, not a post-mortem, and mislabeling it damages every future post-mortem.

---

## Modes / Frameworks

The method has one core procedure, run at three depths.

| Mode | When | What it produces |
|------|------|------------------|
| **Full** *(default)* | Any significant failure; anything headed to a board or leadership review | The complete 7-step analysis and full output format |
| **Cluster** | The failure has several independent causes that do not share one chain — a quarter missed for four unrelated reasons | Multiple parallel 5-Whys chains (one per causal branch), then a shared change register. Use when a single 5-Whys chain feels forced, not when it feels hard. |
| **Light** | A small, contained, non-recurring miss where the cost of a full analysis exceeds the learning | Event definition + one 5-Whys chain + a 3-row change register. Explicitly label the output "Light" so nobody mistakes it for a full treatment. |

**Choosing between Full and Cluster:** a single chain is right when the contributing factors cascade
from one underlying condition. Switch to Cluster when removing one factor would not have prevented
the others — that is the signature of independent causes, and forcing them into one chain manufactures
a false root cause.

---

## Safety Guardrails — Read Before Step 1

An incident-retrospective skill has real psychological and legal blast radius. These are not
caveats; they are operating constraints.

1. **Blameless applies to the *system*, not to *conduct*.** Analyze processes, criteria, ownership,
   incentives, and norms without naming individuals as causes. Individual conduct — dishonesty,
   harassment, willful negligence, cover-up — is real and is handled by a separate track. See
   *Conflict Resolution C1*.
2. **Name roles and decision points, not people, in the shared document.** "The deal was advanced
   without a qualified champion" is the system-level fact. "Priya advanced the deal" adds blame and
   subtracts learning. Exceptions: the change register (owners must be named to be accountable) and
   the conduct track.
3. **State the confidentiality rule out loud before starting.** Default: post-mortem content is
   **not** performance-review evidence and is not cited in evaluation or compensation discussions.
   If the organization cannot commit to that, people will stop being honest in the room, and the
   next failure will have no warning signs to miss. Say it, then honor it.
4. **Tier the output.** System-level findings circulate widely — that is where the learning lives.
   Interpersonal and conduct details go only to the HR or legal channel. Do not bundle them into the
   all-hands version.
5. **Participation is consent, not subpoena.** People close to the failure may be carrying shame or
   fear. Invite, allow written input, and let someone decline to walk the timeline aloud. Retelling
   is not required for the facts to be assembled.
6. **Independent facilitator when there is a conflict of interest.** If the person who caused or
   enabled the failure is also the person who commissioned or runs the post-mortem, the analysis
   will not be trusted no matter how good it is. Hand the pen to someone with no stake in the
   outcome.
7. **Legal exposure check first.** Where the event could attract litigation, regulatory action, or
   employment claims, consult counsel on privilege and document scope **before** creating a written
   record. A rigorous post-mortem is also discoverable evidence. This guardrail outranks every step
   below when it applies.

---

## The Framework

### Step 0: Timing and Convening

- **Factual timeline: within roughly 48–72 hours.** Capture dates, numbers, and decisions while
  memory and artifacts are intact. This mirrors the post-incident discipline of writing the record
  promptly rather than at a convenient date.
- **Full analysis: about 1–2 weeks.** Soon enough that memory has not decayed into convenient
  narrative, late enough that the people in the room can discuss it without performing.
- **Too soon** produces a room full of people defending themselves. **Too late** produces a room full
  of people who have already decided the story. Both ruin the analysis.
- Assemble the people who *saw it happen* at different altitudes: the operator, the manager, and
  whoever flagged a concern early. A post-mortem run only by people above the failure produces the
  whitewash; run only by people inside it produces the blame session.

### Step 1: Define the Event Precisely

Before analysis: describe exactly what happened.

- What was the expected outcome?
- What was the actual outcome?
- When was the gap first visible?
- What was the impact (financial, operational, reputational)?

Precision matters. "We missed Q3 revenue" is not precise enough. "We closed $420K in new ARR vs
$680K target — a $260K miss driven primarily by three deals that slipped to Q4 and one deal that was
lost to a competitor" is precise.

### Step 2: The 5 Whys — Done Properly

The goal: get from **what happened** (the symptom) to **why it happened** (the root cause).

Standard bad 5 Whys:

- Why did we miss revenue? Because deals slipped.
- Why did deals slip? Because the sales cycle was longer than expected.
- Why? Because the customer buying process is complex.
- Why? Because we're selling to enterprise.
- Why? That's just how enterprise sales works.

→ Conclusion: Nothing to do. It's just enterprise.

Real 5 Whys:

- Why did we miss revenue? Three deals slipped out of quarter.
- Why did those deals slip? None of them had identified a champion with budget authority.
- Why did we progress deals without a champion? Our qualification criteria didn't require it.
- Why didn't our qualification criteria require it? When we built the criteria 8 months ago, we were
  in SMB, not enterprise.
- Why haven't we updated qualification criteria as ICP shifted? No owner, no process for criteria
  review.

→ Root cause: Qualification criteria outdated, no owner, no review process.
→ Fix: Update criteria, assign owner, add quarterly review.

**Two failure signatures to watch for:**

- **The fatalistic chain** — it terminates on "that's just how the market/enterprise/hiring works."
  That is not a root cause; it is a stopped inquiry. Ask instead what the organization did or failed
  to own inside that constraint.
- **The person-terminated chain** — it terminates on "because Ravi didn't do his job." Ask why the
  system expected one person's diligence to be the control. The root cause is nearly always one
  level below the person.

**The test for a good root cause:** Could you prevent recurrence with a specific, concrete change?
If yes, you've found something real.

Five "whys" is a name, not a law. Stop when the chain reaches an actionable condition; keep going
when it stops short of one. In **Cluster** mode, run one chain per causal branch.

### Step 3: Distinguish Contributing Factors from Root Cause

Most events have multiple contributing factors. Not all are root causes.

**Contributing factor:** Made it worse, but isn't the core reason. If removed, the outcome might have
been different — but the same class of problem would recur.

**Root cause:** The fundamental condition that made the outcome probable. Fix this, and this class of
problem doesn't recur.

Example — failed hire:

- Contributing factors: rushed process, reference checks skipped, team under pressure to staff up
- Root cause: No defined competency framework, so interview process varied by who happened to conduct
  interviews

**The distinction matters.** If you address only contributing factors, you'll have a
different-looking but structurally identical failure next time.

### Step 4: Identify the Warning Signs That Were Ignored

Every failure has precursors. In hindsight, they're obvious. The value of this step is making them
obvious prospectively.

Ask:

- At what point was the negative outcome predictable?
- What signals were visible at that point?
- Who saw them? What happened when they raised them?
- Why weren't they acted on?

**Common patterns:**

- Signal was raised but dismissed by a senior person
- Signal wasn't raised because nobody felt safe saying it
- Signal was seen but no one had clear ownership to act on it
- Data was available but nobody was looking at it
- The team was too optimistic to take negative signals seriously

This step is particularly important for systemic issues — "we didn't feel safe raising the concern"
is a much deeper root cause than "the deal qualification was off."

**Handle the naming question deliberately here.** "Who dismissed the signal" is the question most
likely to produce a scapegoat and least likely to produce change. Record the *decision point* and the
*norm that let it pass* — "the concern reached the weekly review and was deprioritized because no
escalation path existed for pre-loss risk" — and record the conduct separately if it warrants a
conduct track.

### Step 5: Distinguish What Was in Control vs. Out of Control

Some failures happen despite correct decisions. Some happen because of incorrect decisions. Knowing
the difference prevents both overcorrection and undercorrection.

- **In control:** Process, criteria, team capability, resource allocation, decisions made
- **Out of control:** Market conditions, customer decisions, competitor actions, macro events

For things out of control: what can be done to be more resilient to similar events?
For things in control: what specifically needs to change?

**Warning:** "It was outside our control" is sometimes used to avoid accountability. Be rigorous.
Test every out-of-control claim against one question: *what would we have had to build earlier to
absorb this?* If the honest answer is something, the resilience gap is in control even though the
event was not.

### Step 6: Build the Change Register

Every post-mortem ends with a change register — specific commitments, owned and dated.

**Bad action items:**

- "We'll improve our qualification process"
- "Communication will be better"
- "We'll be more rigorous about forecasting"

**Good action items:**

- "Ravi owns rewriting qualification criteria by March 15 to include champion identification as a hard
  requirement. New criteria reviewed in weekly sales standup starting March 22."
- "By March 10, Elena adds deal-slippage risk flag to CRM for any open opportunity >60 days without a
  product demo"
- "Maria runs a 30-min retrospective with enterprise sales team every 6 weeks starting April 1,
  reviews win/loss data"

**For each action:**

- What exactly is changing?
- Who owns it?
- By when?
- How will you verify it worked?
- **Who verifies**, and **what happens if it slips** — a date without an enforcer is a wish. Name a
  verification owner and a default escalation, e.g. "if not shipped by the due date it is raised at
  the next leadership review without being asked."

### Step 7: Verification Date

The most commonly skipped step. Post-mortems are useless if nobody checks whether the changes
actually happened and actually worked.

Set a verification date: "We'll review whether qualification criteria have been updated and whether
deal slippage rate has improved at the June board meeting."

Without this, post-mortems are theater. Where the natural venue is a board meeting, use
`board-meeting-protocol` to place the item properly on the agenda and to prepare for the questions
directors will ask about it.

---

## Conflict Resolutions — Explicit Decision Rules

**C1. Blameless analysis vs. individual accountability.** *(high confidence)*
The member's thesis ("not blame, understanding") collides with its own Step 5 warning that
"out of our control" can be used to dodge accountability — and with the reality that some root
causes genuinely are individual conduct. Three readings were considered: never name a person (pure
blamelessness — refuted, because it cannot address dishonesty or willful negligence and becomes a
shield); name and blame where due (refuted, because it suppresses the honesty the rest of the method
depends on); and the chosen split — **blameless for the system, separate track for conduct.**
Rule: analyze the system without naming individuals as causes; if the evidence indicates
misconduct, dishonesty, or willful negligence, route it to the HR or legal track, say so in the
post-mortem as a referral without detailing it, and keep the two records separate. Blamelessness is
a claim about *how to fix systems*, not a claim that nobody is ever at fault.

**C2. 5 Whys as the only root-cause method.** *(medium confidence)*
A single causal chain is inadequate when a failure has several independent causes, and forcing one
manufactures a false root cause. Rather than import a rival framework, **Cluster mode** runs one
5-Whys chain per causal branch inside this method, consistent with the member's own Step 3, which
already holds that most events have multiple contributing factors. Escalation rule: if you cannot
state one root cause that would have prevented the others, you are in Cluster mode whether you
planned to be or not.

**C3. Honest record vs. discoverable evidence.** *(medium confidence)*
A rigorous postmortem is a written admission of what went wrong, which is precisely what an
adversary would want. Rule: where litigation, regulatory action, or employment claims are plausible,
consult counsel on privilege and scope *before* documenting, and treat that guardrail as prior to
Step 1. This tension is inherent and cannot be resolved by a skill; it can only be surfaced early.

**C4. Universal blamelessness vs. repeated individual failure.** *(medium confidence)*
Pure blamelessness can be gamed: the same person producing the same failure quarter after quarter
is a pattern the system cannot absorb indefinitely. Rule: if the change register's actions repeatedly
name the same owner and repeatedly slip, that is signal, not noise — escalate it to the conduct or
capability track. The remedy here is candor about a pattern, not abandonment of the method.

---

## Output Format

A blank copy is provided in `templates/postmortem_template.md`.

```
EVENT: [Name and date]
EXPECTED: [What was supposed to happen]
ACTUAL: [What happened]
IMPACT: [Quantified]
MODE: [Full | Cluster | Light]

TIMELINE
[Date]: [What happened or was visible]
[Date]: ...

5 WHYS
1. [Why did X happen?] → Because [Y]
2. [Why did Y happen?] → Because [Z]
3. [Why did Z happen?] → Because [A]
4. [Why did A happen?] → Because [B]
5. [Why did B happen?] → Because [ROOT CAUSE]

(For each additional causal branch: [BRANCH 2] [Why ...] → Because ...)

ROOT CAUSE: [One clear sentence]

CONTRIBUTING FACTORS
• [Factor] — how it contributed
• [Factor] — how it contributed

WARNING SIGNS MISSED
• [Signal visible at what date] — why it wasn't acted on

WHAT WAS IN CONTROL: [List]
WHAT WASN'T: [List]

CHANGE REGISTER
| Action | Owner | Due Date | Verification | Verify-by | If slipped |
|--------|-------|----------|--------------|-----------|------------|
| [Specific change] | [Name] | [Date] | [How to verify] | [Name] | [Escalation] |

VERIFICATION DATE: [Date of check-in]

CONDUCT REFERRALS (if any — detail stays in the HR/legal channel)
• [Referred on date] — [nature, one line]
```

---

## The Tone of Good Post-Mortems

Blame is cheap. Understanding is hard.

The goal isn't to establish that someone made a mistake. The goal is to understand why the system
produced that outcome — so the system can be improved.

"The salesperson didn't qualify the deal properly" is blame.
"Our qualification framework hadn't been updated when we moved upmarket, and no one owned keeping it
current" is understanding.

The first version fires or shames someone. The second version builds a more resilient organization.

Both might be true simultaneously. The distinction is: which one actually prevents recurrence?

---

## Confidence and Unverified Claims

**High confidence** — the 7-step procedure, the root-cause vs contributing-factor distinction, the
change-register quality bar, and the blame/understanding reframing are carried verbatim from the
validated member and are internally coherent and operationally executable.

**Medium confidence** — the additions made in consolidation: Cluster mode for multi-cause failures
(C2), the timing guidance in Step 0, the verification-owner and escalation columns in the change
register, and the conflict resolutions C3 and C4. These extend the member's own logic rather than
replacing it, but they are not drawn from a validated source skill.

**Unverified or deliberately non-quantitative:**

- The 48–72 hour and 1–2 week timing windows in Step 0 are practice guidance, not measured
  optima. They are stated as ranges because no source in the member or its siblings establishes an
  empirically optimal delay. Treat as a starting default to calibrate against your own organization,
  not as a rule.
- The claim that blamelessness produces honest reporting is a widely held practice position shared
  with the `incident-response-management` sibling, not a result this skill can cite a study for.
  Its mechanism is plausible — people report problems when reporting is safe — but it is asserted
  here as practice, not as evidence.
- No statistical claims are made anywhere in this skill about post-mortem effectiveness, recurrence
  reduction, or failure rates. Any such figure would be invented.
- The legal and employment guidance in C3 and in the *Safety Guardrails* is directional: **consult
  qualified counsel.** It is not legal advice and is jurisdiction-independent, which means it is
  necessarily incomplete for any specific situation.
