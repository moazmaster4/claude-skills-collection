# JQL Query Cookbook

Field-tested JQL for the queries teams actually run. Corrections applied to the
original jira-expert set are marked **[FIXED]** with the reason.

## Syntax baseline

**Structure**: `field operator value`, joined by `AND` / `OR`, optionally `ORDER BY field ASC|DESC`.

**Operators**: `=`, `!=`, `~` (contains text), `!~`, `>`, `<`, `>=`, `<=`, `in`, `not in`, `is empty`, `is not empty`, `was`, `was in`, `was not`, `changed` (with `after` / `before` / `during` / `by`).

**Field-name rules that bite people**:
- `issuetype` is the field. There is no `type` field in Jira — `type = Bug` throws a field-does-not-exist error. **[FIXED]**
- Custom fields are referenced by their display name in quotes: `"Story Points"`, `"Epic Link"`, `"Acceptance Criteria"`. A lowercase `storyPoints` is not resolvable. **[FIXED]**
- `statusCategory` groups statuses into `To Do` / `In Progress` / `Done`, so queries survive workflow renaming. Prefer it over literal status names when you want the query to be portable.

## Sprint queries

Current sprint:
```jql
sprint in openSprints() ORDER BY rank
```

Specific sprint:
```jql
sprint = "Sprint 23" ORDER BY priority DESC
```

Unscheduled stories:
```jql
project = ABC AND issuetype = Story AND sprint is EMPTY
AND status != Done ORDER BY priority DESC
```

**Spillover from the most recently closed sprint** — **[FIXED]**, the original
mixed sprint and version functions (`sprint not in (latestReleasedVersion())`),
which compares two incompatible fields and returns nothing:
```jql
sprint in closedSprints() AND status != Done
ORDER BY updated DESC
```
Add `AND sprint = "<last sprint name>"` once you know it, since `closedSprints()`
returns the whole history and gets slow on old projects.

Sprint completion rate:
```jql
sprint = "Sprint 23" AND statusCategory = Done
```

## User and team queries

My open work:
```jql
assignee = currentUser() AND status != Done
ORDER BY priority DESC, created ASC
```

Unassigned:
```jql
project = ABC AND assignee is EMPTY AND status != Done
ORDER BY priority DESC
```

Team workload (use the group, not a hardcoded name list, so membership stays
self-maintaining):
```jql
assignee in membersOf("engineering-team")
AND statusCategory = "In Progress"
ORDER BY assignee, priority DESC
```

Issues I reported that are still open:
```jql
reporter = currentUser() AND status != Done ORDER BY created DESC
```

Issues I am watching:
```jql
watcher = currentUser() AND status != Done
```

## Date queries

Created today / this week / this month:
```jql
created >= startOfDay()
created >= startOfWeek() AND created <= endOfWeek()
created >= startOfMonth() AND created <= endOfMonth()
```

Not updated in 30 days:
```jql
status != Done AND updated <= -30d ORDER BY updated ASC
```

**Resolved yesterday** — **[FIXED]**, the original used `startOfDay(-1d)`;
`startOfDay()` does not accept a relative offset argument in stock Jira:
```jql
resolved >= -1d AND resolved < startOfDay()
```

Due this week / overdue:
```jql
duedate >= startOfWeek() AND duedate <= endOfWeek() AND status != Done
duedate < now() AND status != Done ORDER BY duedate ASC
```

## Status and workflow queries

Blocked — two valid encodings, pick the one the team actually uses:
```jql
project = ABC AND status = "Blocked" AND status != Done     -- status-based
project = ABC AND labels = blocked AND status != Done       -- label-based
```

In review (match several possible status names at once):
```jql
project = ABC AND status in ("Code Review", "QA Review", "Pending Approval")
ORDER BY updated ASC
```

Status changed today:
```jql
status changed after startOfDay() ORDER BY updated DESC
```

**Long-running work** — `changed before` combined with `status =`:
```jql
status = "In Progress" AND status changed before -14d
ORDER BY updated ASC
```

Reopened:
```jql
status was Done AND status != Done ORDER BY updated DESC
```

## Priority and type queries

High-priority bugs:
```jql
issuetype = Bug AND priority in (Highest, High) AND status != Done
ORDER BY priority DESC, created ASC
```

All epics:
```jql
issuetype = Epic ORDER BY status, priority DESC
```

Stories missing acceptance criteria:
```jql
issuetype = Story AND "Acceptance Criteria" is EMPTY AND status != Done
```

Stories missing estimates:
```jql
issuetype = Story AND ("Story Points" is EMPTY OR "Story Points" = 0)
AND status != Done
```
**[FIXED]** from the unresolvable `storyPoints is EMPTY`.

Technical debt:
```jql
labels = tech-debt AND status != Done ORDER BY priority DESC
```

## Epic and hierarchy queries

Two encodings are both correct, for different project models — see the decision
rule in `SKILL.md` under "Conflict resolutions":

```jql
"Epic Link" = ABC-123 ORDER BY status, rank          -- team-managed (classic)
parent = ABC-123 ORDER BY rank                        -- company-managed (hierarchy)
```

Linked issues:
```jql
issue in linkedIssues("ABC-123") ORDER BY issuetype
```

Orphaned sub-tasks:
```jql
issuetype = Sub-task AND parent is EMPTY
```

## Component and version queries

```jql
project = ABC AND component = "Frontend" AND status != Done
project = ABC AND component is EMPTY AND status != Done
fixVersion = "v2.0" ORDER BY status, priority DESC
fixVersion in releasedVersions() ORDER BY fixVersion DESC
```

## Text search

```jql
summary ~ "authentication" ORDER BY created DESC
text ~ "API integration" ORDER BY created DESC
description is EMPTY AND issuetype = Story
```

**[FIXED]** — the original set included `comment ~ currentUser()`. The `~`
operator does full-text search on a string, and `currentUser()` returns a user,
not a string, so the query errors. To find issues you commented on, use
`issue in issueHistory()` or a saved "my activity" filter.

## Reporting queries

Velocity (sum story points over the result set):
```jql
project = ABC AND sprint in closedSprints() AND statusCategory = Done
```

Bug arrival rate:
```jql
project = ABC AND issuetype = Bug AND created >= startOfMonth()
```

Cycle time base set (compute In Progress → Done per issue afterwards):
```jql
project = ABC AND resolved >= startOfMonth() AND resolved <= endOfMonth()
```

Team capacity (sum original estimates afterwards):
```jql
assignee in membersOf("engineering-team") AND sprint in openSprints()
```

Stories delivered this quarter:
```jql
project = ABC AND issuetype = Story
AND resolved >= startOfQuarter() AND resolved <= endOfQuarter()
```
**Confidence: medium** on `startOfQuarter()` / `endOfQuarter()` — they are
documented for current Jira versions but were not always present; if the query
errors, substitute `resolved >= "2026-07-01"` bounds for the quarter.

## Saved filters worth creating once

| Filter | JQL | Use |
|---|---|---|
| Daily standup | `assignee = currentUser() AND sprint in openSprints() AND status != Done ORDER BY priority DESC` | standup prep |
| Team sprint board | `project = ABC AND sprint in openSprints() ORDER BY rank` | board backing filter |
| Bugs dashboard | `project = ABC AND issuetype = Bug AND status != Done ORDER BY priority DESC, created ASC` | quality gadget |
| Tech debt backlog | `project = ABC AND labels = tech-debt AND statusCategory = "To Do" ORDER BY priority DESC` | debt grooming |
| Needs triage | `project = ABC AND status = "To Triage" AND created >= -7d ORDER BY created ASC` | intake rota |

Save a query as a named filter rather than re-typing it: filters are
permission-controlled, cacheable, and reusable in dashboard gadgets and
automation JQL conditions.

## Performance guidance

Order clauses by selectivity — the most restrictive clause first lets Jira's
index prune early:

```jql
-- Good: project first
project = ABC AND status = "In Progress" AND assignee = currentUser()

-- Worse: currentUser() is evaluated before the project narrows the set
assignee = currentUser() AND status = "In Progress" AND project = ABC
```

Prefer functions over hardcoded values, because they stay correct as time and
sprints move:

```jql
-- Good
sprint in openSprints() AND status != Done

-- Brittle: silently means nothing once Sprint 23 closes
sprint = "Sprint 23" AND status != Done
```

**[FIXED]** — the original guidance claimed absolute dates were *good* and
relative ranges *bad* (`created >= 2024-01-01` "good" vs `created >= -365d`
"bad"). That is inverted. Absolute dates make a filter rot — it silently stops
matching anything once the window passes, and it cannot be saved as a reusable
gadget. Relative ranges are what make a filter permanent. The genuine cost case
is different: very wide relative ranges (a full year) scan a lot of index, so
bound them with a project clause and prefer `>= startOfMonth()` style functions
which are optimised over arithmetic offsets.

Other real performance levers:
- Avoid leading wildcards: `summary ~ "auth"` forces a full scan of the text index.
- `membersOf()` on a very large group is slow; combine it with a project clause.
- Cap `maxResults` on API searches and page through, rather than requesting huge pages.
- Do not stack dozens of gadgets on one dashboard; each runs its own query on load.
