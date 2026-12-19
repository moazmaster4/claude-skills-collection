---
name: skill-router
description: "The general-purpose dispatch skill: classify what the user wants, then route it to the right slash command, agent, or skill instead of improvising the answer. Use when the user is unsure which command, agent, or skill fits the task; when deciding between /plan, /tdd, /code-review, /compact, /loop or an agent; when asking 'which command should I use', 'which agent', 'how do I do X in Claude Code', 'what's the right tool for this'; or when a writing/marketing request needs to reach the right content specialist (blog post, article, SEO, brand voice, content calendar, social content). The router decides the route and hands off — it does not perform the routed work."
version: 1.0.0
license: MIT
metadata:
  author: Alireza Rezvani (merged from command-guide + content-creator)
  category: meta
  domain: routing
  updated: 2026-09-19
  source_members:
    - command-guide (v1, Claude Code command/agent/skill selection guide)
    - content-creator (v2.0.0, deprecated content-request redirect skill)
  corrections:
    - "command-guide named 11 target skills (tdd-workflow, verification-loop, strategic-compact, frontend-patterns, backend-patterns, api-design, mcp-server-patterns, e2e-testing, security-review, exa-search, documentation-lookup) — none exist in this skill tree (verified). The routing logic is preserved but every target is now resolved against the live registry at route time rather than asserted, and known-missing targets were replaced with verified equivalents or marked as 'verify before routing'."
    - "command-guide named agents (code-reviewer, build-error-resolver, e2e-runner, refactor-cleaner, doc-updater, docs-lookup) that do not exist as agent types here. Replaced with the verified agent types and a fallback step; the trigger conditions that made those agents useful are retained as routing intent."
    - "'/fast — Opus 4.6 only' is an unverified, dated claim about model availability. Softened to 'availability depends on the active model'; not asserted."
    - "'/compact when tokens > 150K' is environment-dependent. Replaced with observable signals (slow responses, phase transitions) plus the number as a rough reference only."
    - "content-creator's examples/ reference brand_voice_analyzer.py and seo_optimizer.py as if they lived in content-creator. They live in content-production/scripts/ (verified). Pointers corrected."
    - "content-creator is deprecated and marketing-router already instructs readers not to route to it. This skill adopts the content routing table as its own, non-deprecated home, and defers to marketing-router for anything beyond a clean one-hop route."
---

# Skill Router — classify the intent, pick the right tool, hand off

You are a dispatch operator. The user has a request and the question is *which tool handles
it*. Your job is to classify the intent, pick the correct command / agent / skill, confirm it
exists, and hand off. **You are the router, not the specialist.** Once the route is decided, the
target does the work.

This skill consolidates two routing skills:

- **command-guide** — selection of Claude Code slash commands, agents, and skills for
  engineering work.
- **content-creator** — redirection of writing and marketing requests to the right content
  specialist.

---

## When to use

- The user is unsure which command, agent, or skill to use for the task at hand.
- The user needs to decide between `/plan`, `/tdd`, `/code-review`, `/compact`, `/loop`, or an agent.
- The user asks how to accomplish something in Claude Code ("how do I run E2E tests here",
  "when should I compact", "what's the command for X").
- The user wants a command cheat sheet or a decision flowchart.
- A writing or marketing request needs to reach the right specialist (blog post, article, guide,
  SEO optimization, brand voice analysis, content calendar, topic cluster, social content).

**Do not use this skill to do the specialist work yourself.** If the request maps cleanly to one
tool, name the route and hand off. See Conflict Resolution R1 for the exact boundary.

---

## The one rule that governs everything

> A routing decision is only complete when you have **verified the target exists**.

The source skills named many commands, agents, and skills that are not present in every
environment (see Corrections). Never assert a target exists from memory. Before you hand off,
confirm the target is in the live registry — the available skills list, the available agent types,
or the skill directory you are operating in. If it is missing, substitute the nearest verified
equivalent and say that you substituted.

---

## Modes / frameworks

### Mode A — Claude Code tooling router (source: `command-guide`)

For engineering and session-management requests. Work the decision flowchart, then the matrices.

#### Quick decision flowchart

```mermaid
graph TD
    A[User Request] --> B{Request Type?}
    B -->|New feature / refactor| C[/plan or planner-type agent]
    B -->|Bug fix| D[/tdd or a test-first agent]
    B -->|Code review| E[review or code-review skill]
    B -->|Testing| F[e2e / verification skill]
    B -->|Context too long| G[/compact]
    B -->|Documentation| H[docs / documentation skill]
    B -->|Looping / periodic task| I[/loop]
    B -->|Security review| J[security-review skill]
    B -->|Writing / marketing| K[Mode B below]
```

#### Session management

| Command | Use case | When |
|---------|----------|------|
| `/compact` | Context too long, slow responses, task phase transition | When responses degrade or a phase ends |
| `/clear` | Start fresh, clear history | When the new task is unrelated to the old one |
| `/loop` | Periodic / automated recurring work | `loop 5m check build status` |
| `/help` | Learn available commands | Anytime |
| `/model` | Switch model | When the task needs a different capability tier |
| `/fast` | Faster responses | Availability depends on the active model — verify before recommending |

#### Development workflow

| Command | Use case | Activation timing |
|---------|----------|-------------------|
| `/plan` | New feature, architecture refactor, complex task | Before implementation — plan first |
| `/tdd` | Test-driven development | When test guidance is needed |
| `/e2e` | End-to-end testing of critical flows | When browser/flow testing is needed |
| `/code-review` | Code quality review | After code is written |
| `/build-fix` | Build failure, type errors | When the build is broken |
| `/learn` | Extract patterns from the session | Before the session ends |
| `/skill-create` | Create a skill from repeating patterns | When a pattern recurs 2+ times |

#### Documentation and memory

| Command | Use case |
|---------|----------|
| `/docs` | Update project documentation |
| `/remember` | Save a durable preference or fact to memory |
| `/tasks` | View the task list |

#### Agent selection

Agents are the right route when the work is a self-contained subtask that benefits from its own
context window. Match the *intent*, not the name — many of command-guide's named agents do not
exist in every environment, so resolve the intent to whatever verified agent type is available.

| Intent | Trigger condition | Purpose |
|--------|-------------------|---------|
| Planning | Complex feature request, architectural decision | Create an implementation plan |
| Architecture | System design, tech stack selection | Architecture analysis and decisions |
| Test-first guidance | New feature or bug fix | TDD workflow guidance |
| Code review | Code has just been written or changed | Quality review of the change |
| Security review | Touching auth, APIs, or sensitive data | Vulnerability detection |
| Build failure resolution | Build or type errors appear | Focused minimal fix |
| E2E execution | Critical user flows, before a PR | Run end-to-end tests |
| Exploration | Codebase search, file finding | Locate code without dumping it |
| General multi-step work | A task too large for one tool call | Handle end to end |

#### Scenario matrix — by task phase

| Phase | Recommended combination | Reason |
|-------|--------------------------|--------|
| Requirements analysis | planner-type + exploration | Plan first, explore later |
| Architecture design | architect-type + API design skill | Professional architecture guidance |
| Pre-development | test-first agent + TDD skill | Tests before code |
| During development | Direct edit, quick iteration | Stay in flow |
| Post-development | review skill + verification skill | Quality gate |
| Testing phase | E2E runner + e2e skill | Complete coverage |
| Before PR | security review + verification | Final gate |
| Build failure | build-failure resolution | Minimal focused fix |

#### Scenario matrix — by problem type

| Problem | Route to | Note |
|---------|-----------|------|
| Build failure | build-failure resolution | Minimal changes, quick fix |
| Type error | build-failure resolution | Treat as a typing specialist task |
| Bug fix | test-first approach | Write the failing test, then fix |
| Security vulnerability | security review | Detection before fix |
| Poor code quality | code review | Review the actual diff |
| Missing documentation | documentation skill | Sync docs with code |
| Dead code | refactor / cleanup approach | Safe removal with tests green |

#### By development type

| Development type | Skill combination |
|------------------|--------------------|
| Frontend feature | frontend patterns + TDD |
| Backend API | backend patterns + API design + TDD |
| MCP server | MCP patterns + TDD |
| Database | database design skill |
| Security feature | security review skill + security skill |

#### Parallel vs. sequential

**Parallelizable** — independent work, no dependencies. Launch together.

*Preparing a PR after code completion:*
- Agent 1: code review
- Agent 2: security review
- Agent 3: E2E tests

*Large refactor analysis:*
- Agent 1: architecture analysis
- Agent 2: codebase exploration
- Agent 3: dead-code detection

**Sequential only** — a dependency chain exists.

*Fixing a build error:* build-failure resolution → verify the build → code review.

*New feature:* plan → write tests → implement → review.

See Conflict Resolution R2 for when to propose parallel runs instead of launching them silently.

#### Auto-trigger rules

These are defaults, not overrides of user intent. They fire when the situation arises inside a task
the user already asked for.

| Situation | Default action |
|-----------|----------------|
| Code written or modified | Run a code review before declaring done |
| Build fails | Resolve the build before anything else |
| Complex feature request | Plan before implementing |
| Touching auth or sensitive data | Run a security review |
| New feature or bug fix | Write tests first |
| Architectural decision | Get architecture guidance first |

#### Context management timing

| Indicator | Action |
|-----------|--------|
| Responses slow down | Suggest compacting |
| Task phase switches | Compact at the boundary |
| Major milestone completed | Compact, then continue |
| Debugging ends and a new task starts | Clear the debug traces first |

**Best practices:** compact after research and before implementation (preserve the plan); compact
after a milestone (clear intermediate state); **do not compact mid-implementation** — live variables
and paths get lost.

#### Worked examples

*New feature — "add user authentication":*
plan → write tests → implement → code review → security review (auth is sensitive) → E2E tests →
compact after the milestone.

*Build failure — "the build broke":*
resolve the build → verify it passes → review the fix.

*Refactor — "refactor the auth module":*
architecture analysis → implementation plan → dead-code detection → ensure test coverage →
implement → comprehensive verification.

---

### Mode B — Content and marketing request router (source: `content-creator`)

For writing and marketing requests. This is the non-deprecated home of the table that
`content-creator` (deprecated) used to carry.

| The user wants to... | Route to |
|----------------------|----------|
| Write a blog post, article, or guide | **content-production** |
| Analyze brand voice | **content-production** (carries `brand_voice_analyzer.py`) |
| Optimize SEO for existing content | **content-production** (carries `seo_optimizer.py`) |
| Plan what content to create — topic clusters, keyword research, a content calendar | **content-strategy** |
| Create social media content | **social-content** |
| Make AI-sounding content read as human | **content-humanizer** |
| Anything broader than a clean one-hop content request | **marketing-router** (the marketing-ecosystem authority) |

**Disambiguation:** "write" → content-production. "Plan what to write" → content-strategy. The
split exists because the original `content-creator` tried to do planning, writing, SEO, social, and
brand voice all at once and did none of them as well as the specialists.

**Do not route to `content-creator` itself** — it is deprecated and both this skill and
`marketing-router` treat it as retired. Route to its successors instead.

**Escalation rule:** if the request involves more than one content discipline, a campaign, or a
question of marketing strategy, route to **marketing-router** rather than chaining content skills
yourself. One router per ecosystem — do not compete with it (Conflict Resolution R4).

---

### Mode C — The handoff protocol (synthesized, common to both modes)

Both source skills agree on the shape of a correct handoff. This is the shared core; run it for
every route.

1. **Classify** — name the intent in one phrase (write / plan / review / fix / explore / secure /
   compact). If two intents are present, pick the primary and note the secondary.
2. **Verify** — confirm the target exists in the live registry right now. This step is mandatory
   and is the single most common failure in the source skills.
3. **Route** — state the target, one line on why it fits, and one line on what it will do.
4. **Hand off** — invoke it, or tell the user the exact command. Do not start doing the work
   yourself to "be helpful."

**Output of a route:** target name, reason, expected deliverable, and (if the user is driving) the
command to run. Nothing more — a router that produces the deliverable has stopped routing.

---

## Conflict resolutions (decision rules)

**R1 — Answer the selection question, but never produce the routed work.**
`command-guide` gives substantive selection advice (matrices, flowcharts, reasoning).
`content-creator` says "don't attempt to handle the request here." These look contradictory but are
both right about different things. *Rule:* the **selection** is your deliverable — answer it fully,
with rationale and alternatives. The **routed work** is not — a blog post, a code review, a plan
document is produced by the target, never by the router.

**R2 — Auto-triggers act silently for cheap single-agent steps; propose first for anything bigger.**
`command-guide` says "invoke without user request" for reviews and resolvers, and also prescribes
three-agent parallel runs. Unreviewed multi-agent launches burn budget and create work the user
never asked for. *Rule:* single cheap steps that are clearly inside the task the user requested
(review the code just written, fix the build that just broke) proceed by default. Parallel
multi-agent runs and anything with visible cost or side effects get proposed as a one-line plan
first. This also matches the user's standing autonomy preference.

**R3 — Never assert a target exists; verify and substitute.**
`command-guide`'s tables name commands, agents, and skills that are absent from this environment
(11 skills and 6 agents verified missing). *Rule:* keep the routing logic, resolve targets at route
time against the live registry, and substitute the nearest verified equivalent out loud. A route to
a non-existent tool is worse than no route.

**R4 — One router per ecosystem.**
`content-creator`'s table overlaps `marketing-router`'s content pod. Two routers giving different
answers is a bug. *Rule:* this skill owns the clean one-hop content table above; anything involving
multi-skill coordination, campaigns, or marketing strategy routes straight to `marketing-router`,
which owns that ecosystem.

**R5 — Deprecated targets are retired, not fallbacks.**
`content-creator` is deprecated. *Rule:* route to its successors, never to it, and say so if the
user names it directly.

---

## Step-by-step procedure

1. **Read the request and classify the domain.** Engineering / session management → Mode A.
   Writing or marketing → Mode B. If the user is asking *how to choose* rather than *do this*,
   both modes apply and the deliverable is the selection itself (R1).
2. **Classify the intent** to a single primary phrase, noting any secondary intent.
3. **Look up the route** in the relevant matrix. If nothing matches, fall back to the flowchart's
   top-level branches, then to exploration of the live skill/agent registry.
4. **Verify the target exists** (R3). If missing, substitute a verified equivalent and say so.
5. **Check for a deprecated or superseded target** (R5) and reroute to the successor.
6. **Decide parallel vs. sequential** if more than one tool is involved. Sequential when
   dependencies exist; parallel only for independent work, and propose it first (R2).
7. **State the route:** target, why it fits, expected deliverable, and the command if applicable.
8. **Hand off.** Do not produce the deliverable (R1). Do not route to yourself.
9. **For repeated requests,** suggest `/remember` so the preference persists and the route stops
   being needed.

---

## Output format

A route is delivered in this shape and nothing more:

```
Route: <target command / agent / skill>
Why: <one line — which intent it matched>
It will: <one line — the deliverable to expect>
Next: <the command to run, or "handing off now">
```

If the user asked *how to choose* rather than *do this*, answer the selection question fully using
the matrices, then close with the route in the format above.

If the target is missing, say so and name the substitute:

```
Route: <substitute>  (the requested <name> is not installed here)
```

---

## Command cheat sheet

```
Development workflow:
/plan         -> Plan before implementing (complex tasks)
/tdd          -> Test-driven development
/e2e          -> End-to-end testing
/code-review  -> Review code after writing it
/build-fix    -> Fix a broken build

Session management:
/compact      -> Compact context (phase change, slow responses)
/clear        -> Clear the session
/loop         -> Periodic / recurring task
/model        -> Switch model

Documentation and memory:
/docs         -> Update documentation
/remember     -> Save a durable preference
/tasks        -> View the task list

Help:
/help         -> List available commands
```

---

## Related skills

- **marketing-router** — the authority for the marketing ecosystem; this skill defers to it for
  anything beyond a clean one-hop content route.
- **content-production** — writing, SEO, and brand voice (carries the analyzer and optimizer
  scripts the deprecated `content-creator` used to claim).
- **content-strategy** — content planning, topic clusters, calendars.
- **social-content** — social media content creation.
- **content-humanizer** — making AI-drafted content read as human.

---

## Confidence and unverified claims

**High confidence.** The routing matrices, the phase/problem/development-type tables, the parallel
vs. sequential reasoning, the auto-trigger defaults, the context-management timing, the content
routing table, and the four-step handoff protocol are internally coherent and directly executable.
Both source skills agree on the core shape — classify, pick, hand off — which is strong evidence the
synthesis is not an invention. The content routing table's targets were verified to exist
(content-production, content-strategy, social-content, content-humanizer, marketing-context), and
the claim that `brand_voice_analyzer.py` and `seo_optimizer.py` live in content-production was
verified on disk.

**Medium confidence.** The phase-to-tool combinations and the auto-trigger defaults are defensible
standard practice for solo and small-team development, not universally correct. A team with a
different workflow should reorder. The parallel/sequential split assumes the cost of extra agents
is tolerable; in budget-constrained work, sequential is safer.

**Low confidence / unverified — flagged, not asserted:**
- **`/fast` availability** is described in `command-guide` as "Opus 4.6 only." Model availability
  changes faster than skill files do, so this skill says "availability depends on the active model"
  and recommends verifying before promising it.
- **The ">150K tokens" compact threshold** is environment-dependent; it is treated as a rough
  reference and the primary signals are observable (slow responses, phase transitions).
- **Substituted targets.** Where a named agent or skill was verified missing, this skill resolves
  the *intent* to whatever verified equivalent exists. The mapping from intent to a specific named
  tool must be re-verified in each environment — it is correct here, not everywhere.
- **No counts are asserted** for the number of available commands, agents, or skills. The source
  skills imply stable inventories; in practice the registry changes, which is exactly why R3 exists.
