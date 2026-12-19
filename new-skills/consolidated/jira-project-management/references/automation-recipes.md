# Jira Automation Recipes

Rule structure, smart values, and production-ready recipes. This file merges and
de-duplicates the original `AUTOMATION.md` and `automation-examples.md`.

## Rule structure

```
TRIGGER → [CONDITION(s)] → ACTION(s)
```

- **Trigger** — the event that starts the rule. Required, exactly one.
- **Condition** — narrows when the rule fires. Optional, multiple allowed.
- **Action** — what the rule does. Required, one or more.

## Triggers

**Issue**: created, transitioned, updated, commented, assigned, linked, deleted.

**Sprint and board**: sprint started, sprint completed, issue moved between
sprints, backlog item moved to sprint.

**Scheduled**: cron-based (daily / weekly / custom), and "issue stale"
(no updates for X days).

**Version**: version created, version released.

## Conditions

| Condition | Matches when |
|---|---|
| Issue fields condition | A field matches a value (e.g. priority = High) |
| JQL condition | The issue matches a JQL query — preferred for precision |
| Related issues condition | Linked or sub-task issues match criteria |
| User condition | The actor matches (reporter, assignee, group) |
| Advanced compare | Complex field comparisons |

Operators: `=`, `!=`, `>`, `is empty`, `is not empty`, `changed`, `changed to`, `changed from`.

## Actions

**Issue**: edit issue, transition issue, assign issue, comment on issue, create
issue, create sub-tasks, clone issue, delete issue, link issues, log work.

**Notification**: send email, send Slack message, send Microsoft Teams message,
send web request.

**Lookup and branch**: lookup issues (JQL), create branch (if/then/else),
for each (loop over found issues).

## Smart values

```
{{issue.key}}                        # PROJ-123
{{issue.summary}}                    # title
{{issue.description}}
{{issue.status.name}}
{{issue.priority.name}}
{{issue.assignee.displayName}}
{{issue.reporter.displayName}}
{{issue.issuetype.name}}
{{issue.project.key}}
{{issue.created}} / {{issue.updated}}
{{issue.fixVersions}} / {{issue.labels}} / {{issue.components}}

{{transition.from_status}} / {{transition.to_status}} / {{transition.transitionName}}
{{initiator.displayName}} / {{initiator.emailAddress}} / {{initiator.accountId}}

{{now}} / {{now.plusDays(7)}} / {{now.minusHours(24)}}
{{issue.created.plusBusinessDays(3)}}

{{#if issue.priority.name == "High"}} ... {{/if}}
{{#if issue.assignee}} Assigned to {{issue.assignee.displayName}} {{else}} Unassigned {{/if}}
```

Derived values:
```
{{issue.created.diff(now).days}}
{{issue.components.first.lead.accountId}}
{{#issue.subtasks}} - {{key}}: {{summary}} ({{status.name}}) {{/}}
```

## Recipes

### Assignment

**Auto-assign by component**
```yaml
Trigger: Issue created
Condition: Component is not EMPTY
Action: Edit issue — assignee = component lead
```

**Conditional assignee by priority**
```yaml
Trigger: Issue created
Condition: issuetype = Bug
Action:
  - If: priority = Highest  → assign to on-call engineer
  - Else if: priority = High → assign to team lead
  - Else: assign to next available team member
```

**Round-robin / workload balancer**
```yaml
Trigger: Issue created
Condition: issuetype = Story AND assignee is EMPTY
Action:
  - Lookup: assignee in (dev1, dev2, dev3) AND sprint in openSprints() AND status != Done
  - Assign to the member with the fewest open issues
```

**Reassign to reporter when waiting on them**
```yaml
Trigger: Issue transitioned to "Waiting for Feedback"
Action:
  - Assign issue to reporter
  - Comment: "Please provide additional information"
```

**Clear assignee on return to backlog**
```yaml
Trigger: Issue transitioned to "Backlog"
Condition: Assignee is not EMPTY
Action:
  - Assign to Unassigned
  - Comment: "Returned to backlog, assignee cleared"
```

### SLA and escalation

**Stale high-priority warning**
```yaml
Trigger: Scheduled (daily, 09:00)
Condition: status != Done AND updated <= -5d AND priority in (High, Highest)
Action:
  - Comment: "This {{issue.priority.name}} issue has not been updated in 5+ days."
  - Slack #engineering-alerts: "{{issue.key}} is stale ({{issue.assignee.displayName}})"
```

**Escalate overdue critical issues**
```yaml
Trigger: Scheduled (hourly)
Condition: priority in (Highest, High) AND duedate < now() AND status != Done
Action:
  - Transition to "Escalated"
  - Assign to project manager
  - Slack notification
```

**Auto-escalate aged bugs**
```yaml
Trigger: Scheduled (every 4 hours)
Condition: issuetype = Bug AND priority = High AND status = Open AND created <= -24h
Action:
  - Edit: priority = Highest
  - Comment: "Auto-escalated: High-priority bug open for 24+ hours."
  - Email project lead
```

**Auto-close inactive issues**
```yaml
Trigger: Scheduled (daily, 10:00)
Condition: status = "Waiting for Customer" AND updated <= -30d
Action:
  - Transition to Closed
  - Comment: "Auto-closed due to inactivity"
  - Email reporter
```

**Auto-close resolved issues**
```yaml
Trigger: Scheduled (daily)
Condition: status = Resolved AND updated <= -7d
Action:
  - Transition: Resolved → Closed
  - Comment: "Auto-closed after 7 days in Resolved status."
```

> **Two different auto-close clocks, both correct.** The 7-day rule closes work
> that is *done and unclaimed*; the 30-day rule closes work *blocked waiting on
> a customer*. Do not unify them into one global "close after N days" rule —
> they serve opposite purposes.

### Sprint

**Sprint start notice**
```yaml
Trigger: Sprint started
Action:
  - Slack #team: "Sprint {{sprint.name}} started — goal: {{sprint.goal}}, committed {{sprint.issuesCount}} issues"
```

**Spillover handling — two modes, pick deliberately**

*Mode A — flag for review (default)*
```yaml
Trigger: Sprint completed
Condition: status != Done
Action:
  - Comment: "Spilled over from Sprint {{sprint.name}}. Reason needs review."
  - Add label: spillover
  - Email {{issue.assignee.emailAddress}}
```

*Mode B — auto-move to next sprint*
```yaml
Trigger: Sprint completed
Condition: status != Done
Action:
  - Add issue to next sprint
  - Comment: "Moved from {{sprint.name}}"
```

Use **Mode A** unless the team has a demonstrated low, stable spillover rate.
Auto-moving hides the signal that planning is overcommitting; forcing a written
reason per item is what makes the next planning conversation evidence-based.
Switch to Mode B only when spillover has been under ~10% for several sprints and
the review step has become pure ceremony.

**Remove completed items from the active sprint**
```yaml
Trigger: Issue transitioned to Done
Condition: sprint in openSprints()
Action:
  - Remove issue from sprint
  - Comment: "Removed from active sprint (completed)"
```

**Auto-populate the sprint field**
```yaml
Trigger: Issue transitioned to "In Progress"
Condition: sprint is EMPTY
Action: Add issue to current sprint
```

### Parent / sub-task sync

**Sub-tasks done → move parent to review**
```yaml
Trigger: Issue transitioned to Done
Condition: issuetype = Sub-task AND all sibling sub-tasks are Done
Action (on parent):
  - Transition: In Progress → In Review
  - Comment: "All sub-tasks completed. Ready for review."
```

**Parent cancelled → cancel sub-tasks**
```yaml
Trigger: Issue transitioned
Condition: issue has sub-tasks AND transition is to "Cancelled"
Action:
  - For each sub-task: transition to "Cancelled"
```

**Epic progress tracking**
```yaml
Trigger: Issue transitioned to Done
Condition: epic link is not EMPTY
Action:
  - Comment on epic: "{{issue.key}} completed"
  - Update epic custom field "Progress"
```

### Field automation

**Auto-set due date on critical bugs**
```yaml
Trigger: Issue created
Condition: issuetype = Bug AND priority = Highest
Action: Set duedate = {{now.plusDays(1)}}
```

**Set fix version from component**
```yaml
Trigger: Issue created
Condition: component = "Mobile App"
Action: Set fixVersion = "Mobile v2.0"
```

### Notifications

**High-priority bug to the team channel**
```yaml
Trigger: Issue created
Condition: issuetype = Bug AND priority in (Highest, High)
Action:
  - Slack #engineering:
      "High Priority Bug Created
       {{issue.key}}: {{issue.summary}}
       Reporter: {{issue.reporter.displayName}}
       Priority: {{issue.priority.name}}
       {{issue.url}}"
```

**Blocker escalation chain**
```yaml
Trigger: Issue updated (priority changed to Blocker)
Action:
  - Email project lead and scrum master
  - Slack #blockers: "{{issue.key}} marked as Blocker by {{initiator.displayName}}"
  - Comment: "Blocker escalated. Notified PM + SM."
  - Add label: blocker-active
```

**Mention notification**
```yaml
Trigger: Issue commented
Condition: comment contains @mention of the assignee
Action:
  - Email {{issue.assignee.emailAddress}}:
      Subject: "You were mentioned in {{issue.key}}"
      Body: "{{comment.author.displayName}} mentioned you: {{comment.body}}"
```

### Quality gates

**Require test cases before QA**
```yaml
Trigger: Issue transitioned to "Ready for QA"
Condition: issuetype = Story AND "Test Cases" is EMPTY
Action:
  - Transition back to "In Progress"
  - Comment: "Test cases required before QA"
```

**Auto-create the test issue**
```yaml
Trigger: Issue transitioned to "Ready for QA"
Condition: issuetype = Story
Action:
  - Create linked issue: type Test, summary "Test: {{issue.summary}}",
    link "tested by", assignee QA team
```

**Flag regression bugs**
```yaml
Trigger: Issue created
Condition: issuetype = Bug AND affects version in released versions
Action:
  - Add label: regression
  - Set priority = High
  - Comment: "Regression in a released version"
```

**Require documentation for customer-facing work**
```yaml
Trigger: Issue transitioned to Done
Condition: issuetype = Story AND labels contains "customer-facing"
          AND "Documentation Link" is EMPTY
Action:
  - Reopen issue
  - Comment: "Documentation required for customer-facing feature"
```

**Auto-create the doc sub-task**
```yaml
Trigger: Epic transitioned to "In Progress"
Action:
  - Create sub-task: type Task, summary "Documentation for {{issue.summary}}",
    assignee {{issue.assignee}}
```

### Time tracking

**Log-work reminder**
```yaml
Trigger: Issue transitioned to Done
Condition: "Time Spent" is EMPTY
Action: Comment: "Reminder: please log your time"
```

**Estimate overrun warning**
```yaml
Trigger: Work logged
Condition: time spent > original estimate * 1.5
Action:
  - Comment: "Time spent exceeds estimate by 50%"
  - Notify assignee and project manager
```

### Approvals

**Route large stories for approval**
```yaml
Trigger: Issue created
Condition: issuetype = Story AND "Story Points" >= 13
Action:
  - Transition to "Pending Approval"
  - Assign to product owner
  - Email notification
```

**Multi-step budget approval**
```yaml
Trigger: Issue transitioned to "Request Approval"
Condition: budget estimate > $10,000
Action:
  - If: budget > $50,000 → assign to CFO, email executive team
  - Else if: budget > $10,000 → assign to Director, comment "Director approval required"
  - Add label: pending-approval
```

**Require security review**
```yaml
Trigger: Issue transitioned to "Ready for Release"
Condition: labels contains "security"
Action:
  - Transition to "Security Review"
  - Assign to security-team
  - Email security@company.com
```

### Integrations

**Release notes**
```yaml
Trigger: Version released
Action:
  - Lookup: fixVersion = "{{version.name}}" AND status = Done
  - Create Confluence page: "Release Notes — {{version.name}}"
    listing resolved issues with types and summaries
```

**GitHub mirror**
```yaml
Trigger: Issue transitioned to "In Progress"
Condition: labels contains "needs-tracking"
Action:
  - Web request to GitHub API:
      title:   "{{issue.key}}: {{issue.summary}}"
      body:    "{{issue.description}}"
      assignee: "{{issue.assignee.name}}"
```

## Best practices

1. **Name rules by what they do and to whom** — "Auto-assign Backend bugs to
   @dev-lead", never "Rule 1".
2. **Add conditions before actions** — an unconditioned action fires on every
   matching event and is how automation does damage.
3. **Prefer JQL conditions** over field conditions — they are precise, testable,
   and survive field-value renames.
4. **Test in a sandbox project first.** Automation mistakes are destructive and
   bulk-visible.
5. **Guard against loops** — Rule A triggering Rule B triggering Rule A. Cap
   executions per rule and check the audit log after enabling.
6. **Use branches (if/else) over separate rules** — fewer rules, easier to audit.
7. **Keep actions focused** — a rule that edits five fields and sends three
   notifications is four rules pretending to be one.
8. **Document the *why*** — put the business reason in the rule description, not
   just the mechanics.
9. **Disable before deleting** — leave it off for a week and watch for side
   effects; deletion removes the evidence.
10. **Export rules as JSON** before major changes — that is your rollback.
11. **Avoid hourly scheduled rules over large datasets** — scheduled JQL scans
    are the usual cause of automation performance alerts.
12. **Check the audit log weekly** while rules are new, quarterly once stable.
