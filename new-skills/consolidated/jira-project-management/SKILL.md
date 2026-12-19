---
name: jira-project-management
description: >-
  Atlassian Jira configuration and project management: project setup, boards and
  backlogs, JQL advanced search, workflow design, custom fields, automation
  rules, dashboards and reporting, bulk operations, and Jira governance. Use
  when: creating or configuring a Jira project (Scrum, Kanban, bug tracking),
  writing or debugging a JQL query, designing or reviewing a Jira workflow,
  creating sprints or sprint boards, building a Jira dashboard, writing Jira
  automation rules, running bulk issue changes, cleaning up a stale backlog,
  setting up Jira permissions or custom fields, or answering "how do I find /
  track / automate X in Jira?" Ships a natural-language JQL builder and a
  workflow anti-pattern validator.
version: 2.0.0
metadata:
  source: jira-expert
  domain: business / project
  engineering-family: jira-project-management
  consolidated-from:
    - jira-expert
  updated: 2026-09-19
  python-tools:
    - scripts/jql_query_builder.py
    - scripts/workflow_validator.py
  reference-docs:
    - references/jql-cookbook.md
    - references/workflow-design.md
    - references/automation-recipes.md
  tech-stack: jira, jql, workflows, automation, scrum, kanban, dashboards
license: MIT
---

# Jira Project Management

Master-level Jira configuration and operations: project setup, JQL advanced
search, workflow design, automation, reporting, and governance.

This skill consolidates the former `jira-expert` skill (single-member family).
It is self-contained — every script and reference it needs lives under this
directory. The two Python tools do the load-bearing work: `jql_query_builder.py`
turns a plain-language request into validated JQL, and `workflow_validator.py`
mechanically checks a workflow definition for the defects that cause issues to
get stuck.

## When to use

- Create or reconfigure a Jira project — Scrum, Kanban, or bug tracking.
- Write, debug, or optimise a JQL query; build a saved filter.
- Design or review a workflow — statuses, transitions, conditions, validators,
  post-functions, schemes.
- Set up sprints, boards, or backlog views.
- Build or tune a dashboard and its gadgets.
- Write Jira automation rules (triggers, conditions, actions, smart values).
- Run bulk transitions or bulk field edits safely.
- Configure custom fields, issue links, permission schemes, or security levels.
- Clean up a stale or orphaned backlog.
- Decide whether something is a Jira config question or belongs to an adjacent
  role (see the boundary table below).

**Not for:** org-wide Atlassian user/licence/SSO administration (that is
`atlassian-administration`); writing and ordering the backlog itself
(`backlog-sprint-management`); Scrum ceremony facilitation and velocity
forecasting (`agile-coaching`); portfolio-level risk and budget reporting
(`project-management`).

## Scope boundaries

| Question | Owner |
|---|---|
| How is this Jira project, board, or workflow configured? | **this skill** |
| What JQL finds the issues I mean? | **this skill** |
| Is this workflow free of dead ends and traps? | **this skill** (validator) |
| How do I automate this Jira behaviour? | **this skill** |
| Add a user, change a permission scheme org-wide, configure SSO/SCIM? | `atlassian-administration` |
| Is this story well written, small enough, and ordered correctly? | `backlog-sprint-management` |
| How much can we safely commit to this sprint, and will we finish it? | `backlog-sprint-management` (sizing) / `agile-coaching` (forecast) |
| How do we run the retrospective / is the team healthy? | `agile-coaching` |
| What is the portfolio risk, budget, or executive RAG status? | `project-management` |

This skill configures the *instrument*; the adjacent skills play it. The handoff
points are explicit in "Handoff protocols" below so nothing falls between them.

## Modes

The skill operates in six modes. They are complementary, not competing — pick by
what the user asked for.

### Mode 1 — Project setup
Stand up a Jira project end to end: template, key, lead, schemes, issue types,
initial board. Output: a project-config checklist plus the commands to create it.

### Mode 2 — JQL and search
Translate intent into correct, performant JQL. Use `scripts/jql_query_builder.py`
for natural-language input and `references/jql-cookbook.md` for field syntax and
curated queries. Output: the query, an explanation of each clause, and a note on
whether it should be saved as a filter.

### Mode 3 — Workflow design
Design statuses, transitions, conditions, validators, and post-functions per
`references/workflow-design.md`, then run `scripts/workflow_validator.py` on the
result before deploying. Output: the workflow definition, a health score, and the
list of defects to fix.

### Mode 4 — Automation
Design triggers → conditions → actions using `references/automation-recipes.md`.
Output: the rule in the recipe YAML form, plus the test plan for it.

### Mode 5 — Reporting and dashboards
Assemble filters, gadgets, and dashboards that answer a stated question.
Output: the gadget set, the backing JQL per gadget, and the sharing scope.

### Mode 6 — Governance and hygiene
Permission schemes, security levels, custom-field governance, stale-issue
cleanup, bulk operations. Output: an audit checklist and the safe-execution plan
(preview-first) for any bulk change.

## Conflict resolutions

These are the places where the source material contradicted itself or carried
advice that does not survive contact with real Jira. Each has an explicit
decision rule.

### R1 — Field name: `type` vs `issuetype` — **resolved**
The original scripts and several examples used `type = Bug`. There is no `type`
field in Jira; the query errors. **Rule: always use `issuetype`.** Corrected in
both scripts and the cookbook.

### R2 — Custom field reference: `storyPoints` vs `"Story Points"` — **resolved**
JQL resolves custom fields by their display name in quotes. **Rule: use
`"Story Points"`, `"Epic Link"`, `"Acceptance Criteria"`.** The unquoted
camelCase form is unresolvable.

### R3 — Status matching: literal status vs `statusCategory` — **conditional**
`status = "In Progress"` is precise but breaks when a team renames a status;
`statusCategory = "In Progress"` survives renames but merges several statuses.
**Use the literal status when you need to distinguish sibling statuses (e.g.
"In Review" vs "QA Review"); use `statusCategory` for portable saved filters,
dashboards, and automation conditions.**

### R4 — Epic linkage: `"Epic Link"` vs `parent` — **conditional**
Both are correct for different project models. **Use `"Epic Link" = ABC-123` in
team-managed (next-gen) projects and classic Jira Software; use `parent = ABC-123`
in company-managed projects with the issue hierarchy enabled.** If unsure, test
which resolves — a wrong guess returns zero rows, not an error, so verify against
a known epic before trusting either.

### R5 — Spillover: auto-move vs flag-for-review — **conditional, default flag**
Both recipes existed in the source with no guidance on when to use which.
Auto-move preserves flow but erases the signal that planning is overcommitting;
flag-and-review forces a written reason per item, which is what makes the next
planning conversation evidence-based. **Default to flag-for-review. Switch to
auto-move only when spillover has been under ~10% for several sprints and the
review has become pure ceremony.** See `references/automation-recipes.md`.

### R6 — Auto-close clocks: 7 days vs 30 days — **both kept**
The 7-day rule closes work that is *done and unclaimed* (Resolved → Closed); the
30-day rule closes work *blocked waiting on a customer*. **Do not unify them into
one global "close after N days" rule — they serve opposite purposes.**

### R7 — JQL performance: absolute vs relative dates — **resolved, original was inverted**
The source marked `created >= 2024-01-01` as "good" and `created >= -365d` as
"bad". That is backwards in practice: absolute dates make a filter silently rot
once the window passes, and cannot back a permanent dashboard gadget. **Rule:
prefer relative ranges and date functions in saved filters; the genuine cost case
is a very wide range (a full year) scanning a lot of index — bound it with a
project clause and prefer `startOfMonth()` over arithmetic offsets.**

### R8 — Fabricated JQL functions — **resolved**
The source used `startOfSprint()` / `endOfSprint()` in a burndown query and
`issuesWithFixVersions()` in a function list. Neither exists in Jira; both
queries error. **Rule: for a sprint burndown use `sprint = "Sprint 23"` (or
`sprint in openSprints()`) with `status changed to Done during (...)` bounded by
`startOfWeek()`/`endOfWeek()`, or pull the burndown from the board's built-in
report rather than JQL.** Verified functions that do exist: `openSprints()`,
`closedSprints()`, `futureSprints()`, `startOfDay/Week/Month/Year()` and their
`endOf*` counterparts, `membersOf()`, `currentUser()`, `issueHistory()`,
`linkedIssues()`, `releasedVersions()`, `unreleasedVersions()`.

### R9 — `comment ~ currentUser()` — **resolved**
The `~` operator does text search on a string; `currentUser()` returns a user.
The query errors. **Rule: to find issues you participated in, use
`issue in issueHistory()`.**

### R10 — MCP tool names — **conditional**
The source shows `mcp jira create_project --name ...`. Tool and parameter names
differ between the available Jira MCP servers and the Jira REST API. **Rule:
treat those commands as illustrative of the operations, not as literal tool
names. Discover the actual tool surface available in this environment first
(`mcp list` / the server's tool schema), and fall back to the REST API
(`POST /rest/api/3/project`, `GET /rest/api/3/search?jql=...`) when no MCP tool
covers the operation.** Never present an unverified tool name as executable.

## Step-by-step procedure

1. **Classify the request** into one of the six modes. If the request is really
   backlog content, ceremony facilitation, or portfolio finance, hand off to the
   sibling skill per the boundary table instead of doing it here.
2. **Discover the execution surface.** Find out what Jira tooling is actually
   available (MCP server tools, REST credentials, CLI). Do not assume a tool name
   from a document (see R10). If nothing is connected, deliver the config/JQL as
   instructions the user can apply manually.
3. **Read the current state before changing it.** For workflows: export the
   existing scheme and version-control it, so rollback is a re-import. For bulk
   edits: run the JQL and *review the result set* first.
4. **Do the mode's work.**
   - Modes 1/3/5: produce the artifact (project config, workflow definition,
     dashboard layout) against the reference docs.
   - Mode 2: run `jql_query_builder.py` on the natural-language request, then
     sanity-check the output by eye — the builder is a pattern matcher, and an
     ambiguous phrase can still resolve to the wrong pattern.
   - Mode 4: express the rule as trigger → conditions → actions, with a
     loop-guard and a test plan.
5. **Validate mechanically.**
   - Workflow: run `scripts/workflow_validator.py` on the definition and fix
     every error before deployment. Treat warnings as review items.
   - JQL: run the syntax check; verify against a known issue when a field could
     be the wrong one (custom fields especially).
   - Automation: run in a sandbox project with sample issues first.
6. **Deploy to a test target first** — a test project for workflows and
   automation; a preview for bulk changes. Confirm behaviour, then promote.
7. **Document the rationale** in the artifact itself: rule descriptions, status
   and transition descriptions, and the *why* behind each custom field.
8. **Hand off** per the protocol below, and state the monitoring step: what to
   check in the audit log, and when.

## Tooling

### jql_query_builder.py — natural language to JQL

```bash
python3 scripts/jql_query_builder.py "high priority bugs in PROJ assigned to me"
python3 scripts/jql_query_builder.py "overdue tasks in PROJ" --format json
python3 scripts/jql_query_builder.py --patterns          # list all 21 patterns
```

Matches a phrase against a library of 21 named patterns, falls back to a
keyword-driven dynamic builder, and runs a syntax check (quote/paren balance,
AND/OR placement, ORDER BY shape). Corrections applied: `type` → `issuetype`,
`storyPoints` → `"Story Points"`, `status = "To Do"` → `statusCategory = "To Do"`
for the backlog pattern, and a tighter exact-match guard so a bare word like
"open" no longer silently resolves to "my open bugs".

### workflow_validator.py — workflow anti-pattern checker

```bash
python3 scripts/workflow_validator.py workflow.json
python3 scripts/workflow_validator.py workflow.json --format json
```

Input is JSON with `states`, `initial_state`, `transitions` (each `{name, from,
to}`), and an optional `terminal_states` list. It checks state count, dead-end
states, orphan states, missing terminal states, duplicate transition names,
undefined state references, circular paths with no exit, and self-transitions;
it returns a 0–100 health score and a severity-rated findings list.

Corrections applied: the severity counts used singular keys (`error`) while the
text report read plural keys (`errors`), so the human-readable summary always
reported "Errors: 0" even with findings present; and a state with no outgoing
transitions was reported twice (as both `dead_end_state` and `circular_no_exit`).

**Caveat:** a state counts as terminal only when its lowercased name is one of
`done`/`closed`/`resolved`/`completed`, or it is declared in `terminal_states`.
A workflow whose done-state is named "Released" or "Shipped" must declare it, or
every state will be flagged as unable to complete.

## Output format

Deliver in this shape unless the user asked for something else:

```
## <mode> — <one-line outcome>

**Artifact**
<the JQL / workflow JSON / rule YAML / config — the thing the user applies>

**Why each clause/element is there**
<one line per non-obvious element>

**Validation**
<validator score and findings, or the manual check performed>

**Deploy**
<test target → promote path; for bulk ops, the preview step>

**Watch**
<what to check afterwards, and when>
```

Keep it dense. The artifact is the deliverable; the prose exists so the user can
defend the choice later.

## JQL quick reference

Operators: `=`, `!=`, `~`, `!~`, `>`, `<`, `>=`, `<=`, `in`, `not in`,
`is empty`, `is not empty`, `was`, `changed` (`after` / `before` / `during` / `by`).

Functions: `startOfDay()`, `endOfDay()`, `startOfWeek()`, `endOfWeek()`,
`startOfMonth()`, `endOfMonth()`, `startOfYear()`, `endOfYear()`,
`openSprints()`, `closedSprints()`, `futureSprints()`, `currentUser()`,
`membersOf("group")`, `issueHistory()`, `linkedIssues("KEY")`,
`releasedVersions()`, `unreleasedVersions()`.

Full field-by-field syntax and ~40 curated queries: `references/jql-cookbook.md`.

Reporting starter set:

| Report | JQL |
|---|---|
| Sprint report | `project = PROJ AND sprint = "Sprint 23"` |
| Team velocity | `assignee in membersOf("team") AND sprint in closedSprints() AND statusCategory = Done` |
| Bug trend | `issuetype = Bug AND created >= -30d` |
| Blocker analysis | `priority = Blocker AND status != Done` |
| Overdue | `duedate < now() AND status != Done ORDER BY duedate ASC` |

## Handoff protocols

**From Senior PM / product owner** — project structure requirements, workflow and
field needs, reporting requirements, integration needs.
**To Senior PM** — cross-project metrics, issue trends, workflow bottlenecks,
data-quality insights.

**From Scrum Master** — sprint board configuration requests, workflow
optimisation needs, backlog filtering requirements, velocity tracking setup.
**To Scrum Master** — configured sprint boards, velocity reports, burndown
charts, team capacity views.

**Escalate to Atlassian administrator** — a new project permission scheme, an
org-wide custom workflow scheme, user provisioning or deprovisioning, licence or
billing questions, any system-wide configuration change.

**To Confluence / template skills** — documentation pages that complement Jira
workflows, and templates derived from a working Jira configuration.

## Best practices

**Data quality** — enforce required fields with validators; keep issue-key naming
consistent per project type; schedule regular cleanup of stale and orphaned
issues.

**Performance** — avoid leading wildcards in `~` text searches; use saved filters
rather than re-running complex JQL ad hoc; bound wide date ranges with a project
clause; limit gadget counts per dashboard; archive completed projects rather than
deleting them, to preserve history.

**Governance** — document the rationale for custom statuses and transitions;
version-control permission and workflow schemes before changing them; require
change-management review for org-wide scheme updates; run a permission audit
after any role change.

**Bulk operations** — use JQL to find the target set, then *preview the full
change set* before executing; bulk edits are hard to reverse. Run in small
batches first. Monitor the background task to completion, not just to submission.

## Confidence and unverified claims

Labelled so the user can weigh each recommendation.

**High confidence** — internally coherent, and consistent with how Jira behaves:
the workflow design rules and validator defect taxonomy; the automation
trigger/condition/action structure and smart values; the two Python tools (both
executed and regression-tested here); permission and bulk-operation safety
procedure; the scope boundaries with sibling skills.

**Medium confidence** — correct as far as they go, but depend on the target
instance:
- `startOfQuarter()` / `endOfQuarter()` are used in the cookbook's
  quarter-bounded report. They are documented for current Jira versions but were
  not always present; if the query errors, substitute explicit date bounds.
- The two auto-close clocks (7 vs 30 days) and the ~10% spillover threshold in R5
  are reasoned defaults, not measured constants. Tune to the team's actual SLA
  and spillover history.
- The validator's `MAX_RECOMMENDED_STATES = 10` ceiling encodes the source's own
  "5 statuses beats 15" advice; treat it as a strong warning, not a physical law.

**Low confidence / corrected** — the source asserted these and they do not hold:
- `startOfSprint()` / `endOfSprint()` and `issuesWithFixVersions()` do not exist
  as JQL functions; queries using them error (R8).
- `comment ~ currentUser()` is invalid because `~` takes a string, not a user (R9).
- `sprint not in (latestReleasedVersion())` mixed two incompatible fields and
  returned nothing; replaced with a valid spillover query.
- `type = Bug` and `storyPoints is EMPTY` are unresolvable field references (R1, R2).
- `startOfDay(-1d)` — `startOfDay()` does not accept a relative offset argument;
  replaced with `resolved >= -1d AND resolved < startOfDay()`.
- The MCP tool names (`mcp jira create_project`) are illustrative only, and were
  **not** verified against any live server in this environment (R10). Discover
  the real tool surface before presenting a command as runnable.

One web search was used to check the JQL function list; it returned no citable
primary links, so the function reference above rests on domain knowledge rather
than a fetched source. Where that conflicted with the source files, the safe
(i.e. certainly-valid) form was kept and the doubtful form flagged.
