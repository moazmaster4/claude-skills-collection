# Jira Workflow Design

Workflow design rules: statuses, transitions, conditions, validators,
post-functions, and schemes. Companion to `scripts/workflow_validator.py`, which
mechanically checks the output of this process.

## Starting points

Simplified:
```
To Do → In Progress → Done
```

Software development:
```
Backlog → Selected for Development → In Progress → In Review → Done
      ↑__________________________________|  (reopen)
```

Bug tracking:
```
Open → In Progress → Fixed → Verified → Closed
  ↑                    |        |
  |_______Reopened_____|________|
```

By team type:

- **Engineering**: `Backlog → Ready → In Progress → Code Review → QA → Done`
- **Support**: `New → Triaged → In Progress → Waiting on Customer → Resolved → Closed`
- **Design**: `Backlog → Research → Design → Review → Approved → Handoff`

## Design principles

1. **Mirror the actual process** — do not force teams into artificial states. If a
   status exists on paper but nobody puts work in it, it is noise.
2. **Minimize statuses** — each status must represent a distinct work state where
   the item waits for a *different* action. Aim for 5; treat 10 as the ceiling
   (the validator warns at >10 and errors at >15).
3. **Clear ownership** — every status should have an obvious responsible party.
4. **Allow rework** — always provide a path back for rejected or reopened items.
5. **Separate "waiting" from "working"** — distinguish `In Review` (waiting on
   someone else) from `Reviewing` (actively working). This is what makes
   cycle-time analysis meaningful.

## Status categories

Jira maps every status to one of four categories. They drive board columns and
let JQL survive status renaming:

| Category | Meaning | JQL | Example statuses |
|---|---|---|---|
| `To Do` | Not started | `statusCategory = "To Do"` | Backlog, Open, New |
| `In Progress` | Active work | `statusCategory = "In Progress"` | In Progress, In Review, Testing |
| `Done` | Completed | `statusCategory = Done` | Done, Closed, Released |
| `Undefined` | Legacy/unused | — | Avoid; fix the mapping instead |

## Transitions

| Property | Description |
|---|---|
| **Name** | Button label — name it as an *action*: "Start Work", not "In Progress" |
| **Screen** | Form shown during the transition (optional) |
| **Conditions** | Who can trigger the transition |
| **Validators** | Rules that must pass before the transition executes |
| **Post-functions** | Actions executed after the transition completes |

### Patterns

Start work:
```
Condition: Only Assignee
Validator: Issue must have an assignee
Post-function: Set resolution to None
```

Submit for review:
```
Condition: Assignee or project admin
Validator: All sub-tasks must be Done
Post-function: Add comment "Submitted for review by {user}"
```

Approve:
```
Condition: Must be in "Reviewers" group
Validator: Must add comment
Post-function: Set resolution to "Done", fire event
```

## Conditions

| Condition | Use when |
|---|---|
| Only Assignee | Only the assigned user can transition |
| Only Reporter | Only the creator can transition |
| Permission Condition | User must have a specific permission |
| Group Condition | User must be in a specified group |
| Sub-Task Blocking | All sub-tasks must be resolved |
| Previous Status | Issue must previously have been in a specific status |
| User Is In Role | User must hold a project role (Developer, Admin) |

Combining: add multiple conditions to one transition for AND logic; create
parallel transitions with different conditions for OR logic.

## Validators

| Validator | Checks |
|---|---|
| Required Field | A specific field must be populated |
| Field Has Been Modified | A field must change during this transition |
| Regular Expression | A field must match a regex pattern |
| Permission Validator | The user must hold a permission |
| Previous Status Validator | The issue was previously in a required status |

Patterns:
```
# Require a comment on rejection
Validator: Comment Required        When: transition = "Reject"

# Require a fix version before release
Validator: Required Field = "Fix Version/s"   When: transition = "Release"

# Require time logged before closing
Validator: Required Field = "Time Spent" (> 0)   When: transition = "Close"
```

## Post-functions

| Post-function | Action |
|---|---|
| Set Field Value | Assign a value to any field |
| Update Issue Field | Change assignee, priority, etc. |
| Create Comment | Add an automated comment |
| Fire Event | Trigger a notification event |
| Assign to Lead | Assign to the project lead |
| Assign to Reporter | Assign back to the creator |
| Clear Field | Remove a field value |
| Copy Value | Copy a field from the parent or a linked issue |

**Execution order matters.** Standard sequence:

1. Set issue status (automatic, always first)
2. Add comment (if configured)
3. Update fields
4. Generate change history (automatic, always last)
5. Fire event (triggers notifications)

"Generate change history" and "Fire event" must always be last. If you add
custom post-functions, reorder so this still holds — otherwise change history
and notifications fire before your field updates land.

## Workflow schemes

A scheme maps issue types to workflows within a project — one scheme per
project, and different issue types may use different workflows:

```
Project: MYPROJ
Workflow Scheme: "Engineering Workflow Scheme"

  Bug         → Bug Tracking Workflow
  Story       → Development Workflow
  Task        → Simple Workflow
  Epic        → Epic Workflow
  Sub-task    → Sub-task Workflow (inherits parent transitions)
```

## Deployment and audit

1. **Deploy to a test project first** — verify every transition, condition, and
   post-function against sample issues before associating the scheme with a
   production project.
2. **Test with real users** — workflows that look correct on paper confuse teams
   in practice. Watch two people use it before you roll it out.
3. **Add descriptions to statuses and transitions** — the workflow is its own
   documentation; an undescribed status is an undocumented process.
4. **Use global transitions carefully** — a "Cancel" reachable from any status is
   convenient but can bypass gates like "documentation required".
5. **Audit quarterly** — remove statuses with under 5% usage, after checking that
   no automation or filter references them.
6. **Version-control exported schemes** before changing them, so a rollback is a
   re-import rather than a reconstruction.

## Common defects the validator catches

| Defect | Why it matters |
|---|---|
| Dead-end state (no outgoing transitions, not terminal) | Issues get stuck with no way out |
| Orphan state (no incoming transitions, not initial) | Probably unreachable; the team thinks work goes there but it never does |
| No terminal state | Nothing can ever be complete; every report shows zero done |
| Circular path with no exit to a terminal state | Issues entering can never be resolved |
| Undefined state referenced by a transition | The transition silently fails |
| Duplicate transition names from one state | Users guess which button does what |
