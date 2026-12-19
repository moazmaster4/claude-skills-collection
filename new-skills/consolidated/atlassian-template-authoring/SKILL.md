---
name: atlassian-template-authoring
description: >-
  Create, modify, and govern reusable Jira and Confluence templates, blueprints,
  custom layouts, and standardized content structures. Use when: building org-wide
  templates or custom blueprints, scaffolding a Confluence template (meeting notes,
  decision log, runbook, project kickoff, sprint retro, how-to guide), deploying
  templates via the Atlassian MCP, versioning and deprecating templates, or setting
  up template governance (owners, stewards, approval workflow, usage thresholds).
  Includes a storage-format template scaffolder script.
version: 1.1.0
metadata:
  source: atlassian-templates
  domain: devtools
  updated: 2026-09-17
---

# Atlassian Template & Files Authoring

Specialist in creating, modifying, and managing reusable templates for Jira and
Confluence. Ensures consistency, accelerates content creation, and maintains
org-wide standards — with an explicit governance lifecycle so templates do not
proliferate or rot.

## When to Use

- Building an org-wide template, blueprint, or standardized page layout.
- Scaffolding a Confluence template in storage format (six built-in types or
  custom sections).
- Deploying, updating, or batch-deploying templates via the Atlassian MCP.
- Versioning, deprecating, or archiving templates and providing a migration path.
- Setting up template governance: owners, stewards, committee, approval workflow,
  usage thresholds, deprecation triggers.

**Scope boundary:** this skill is the *template factory and its governance*. For
space architecture, macro reference, and content health audits, use
`confluence-docs`; for permission schemes and org admin, use
`atlassian-administration`.

## Modes / Frameworks

| Mode | Source | Purpose |
|------|--------|---------|
| **Scaffold mode** | `template_scaffolder.py` | Generate ready-to-deploy storage-format markup for a built-in or custom template. |
| **Hand-author mode** | `atlassian-templates` wiki-markup examples | Write or edit a template by hand in wiki markup, then convert. |
| **MCP deploy mode** | `atlassian-templates` MCP operations | Create/update/batch-deploy templates through the Confluence and Jira MCP servers, with validation checkpoints. |
| **Governance mode** | `governance-framework.md` | Ownership, approval workflow, change impact, usage thresholds, deprecation. |

### The two markup representations — and when to use each

Templates can be expressed two ways, and this is a genuine asset, not a
duplication:

- **Wiki markup** (`{panel:title=...}`, `{tasks}`, `{info}`) — compact and
  readable; best when a human is reading or hand-editing the template.
- **Confluence storage format XHTML** (`<ac:structured-macro ac:name="panel">`) —
  the actual payload the API and MCP accept; best when deploying programmatically.

**Decision rule:** author and review in wiki markup; convert to storage format
(automatically, via `template_scaffolder.py`) before any MCP/API deployment. The
scaffolder emits storage format directly, so prefer it for deploy mode.

## Procedure

### Template creation

1. **Discover** — interview stakeholders to understand the need.
2. **Analyze** — review existing content patterns for a de-facto structure already
   in use.
3. **Design** — create the structure with placeholders. Follow the design patterns
   in [references/template-design-patterns.md](references/template-design-patterns.md):
   variable placeholders with meaningful defaults, conditional sections (role-based,
   complexity-based, optional deep dives via Expand), and reusable components
   (header block, decision log, change history, action items).
4. **Implement** — build with macros and formatting.
5. **Test** — validate with sample data; **confirm the template renders correctly
   in preview before publishing**.
6. **Document** — create usage instructions.
7. **Publish** — deploy via MCP (see below) or manually.
8. **Verify** — confirm deployment success; **roll back to the previous version if
   errors occur**.
9. **Train** — educate users.
10. **Monitor** — track adoption and gather feedback.
11. **Iterate** — refine based on usage.

### Scaffold a template

```bash
python3 scripts/template_scaffolder.py --list
python3 scripts/template_scaffolder.py meeting-notes
python3 scripts/template_scaffolder.py decision-log --format json
python3 scripts/template_scaffolder.py custom --sections "Overview,Goals,Action Items" --macros toc,status
```

Built-in types: `meeting-notes`, `decision-log`, `runbook`, `project-kickoff`,
`sprint-retro`, `how-to-guide`. Each emits a `name`, storage-format `body`, and
`labels`.

### Template modification

1. **Assess** — review the change request and its impact on existing content.
2. **Version** — create a new version; keep the old one available.
3. **Modify** — update structure/content.
4. **Test** — validate changes do not break existing usage; preview before
   publishing.
5. **Migrate** — provide a migration path for existing content.
6. **Communicate** — announce changes to users.
7. **Support** — assist users with migration.
8. **Archive** — deprecate the old version after transition; **confirm the
   deprecated template is unlisted, not deleted**.

### Blueprint development

1. Define blueprint scope and purpose.
2. Design the multi-page structure.
3. Create page templates for each section.
4. Configure page creation rules.
5. Add dynamic content (Jira queries, user data).
6. Test the blueprint creation flow end-to-end with a sample space.
7. **Verify all macro references resolve correctly before deployment.**
8. **HANDOFF TO** Atlassian Admin for global deployment.

### Deploy via MCP

All MCP calls use the exact parameter names expected by the Atlassian MCP server;
replace angle-bracket placeholders with real values before executing.

Create a Confluence page template:

```json
{
  "tool": "confluence_create_page",
  "parameters": {
    "space_key": "PROJ",
    "title": "Template: Meeting Notes",
    "body": "<storage-format template content>",
    "labels": ["template", "meeting-notes"],
    "parent_id": "<optional parent page id>"
  }
}
```

Update an existing template (version must be incremented):

```json
{
  "tool": "confluence_update_page",
  "parameters": {
    "page_id": "<existing page id>",
    "version": "<current_version + 1>",
    "title": "Template: Meeting Notes",
    "body": "<updated storage-format content>",
    "version_comment": "v2 — added status macro to header"
  }
}
```

Create a Jira issue description template via field configuration:

```json
{
  "tool": "jira_update_field_configuration",
  "parameters": {
    "project_key": "PROJ",
    "field_id": "description",
    "default_value": "<template markdown or Atlassian Document Format JSON>"
  }
}
```

Batch-deploy to multiple spaces — repeat the create call per space key, and after
each create verify with `confluence_get_page` (assert the response succeeds and the
page body is non-empty) before proceeding to the next space.

**Validation checkpoint after every deployment:**

- Retrieve the created/updated page and assert it renders without macro errors.
- Check that `{jira}` embeds resolve against the target Jira project.
- Confirm `{tasks}` blocks are interactive in the published view.
- If any check fails: revert using `confluence_update_page` with
  `version: <current + 1>` and the previous version body.

## Template Libraries

### Confluence template types

| Template | Purpose | Key macros |
|----------|---------|------------|
| **Meeting Notes** | Structured meeting records — agenda, decisions, action items | `{date}`, `{tasks}`, `{panel}`, `{info}`, `{note}` |
| **Project Charter** | Org-level scope, stakeholder RACI, timeline, budget | `{panel}`, `{status}`, `{timeline}`, `{info}` |
| **Sprint Retrospective** | What went well / didn't / actions | `{panel}`, `{expand}`, `{tasks}`, `{status}` |
| **PRD** | Goals, user stories, functional and non-functional requirements, release plan | `{panel}`, `{status}`, `{jira}`, `{warning}` |
| **Decision Log** | Option analysis, decision matrix, implementation tracking | `{panel}`, `{status}`, `{info}`, `{tasks}` |
| **Runbook** | Operational procedures with rollback and escalation | `{code}`, `{warning}`, `{expand}`, `{anchor}` |
| **How-To Guide** | Task documentation with troubleshooting | `{toc}`, `{info}`, `{expand}` |

**Standard sections across all Confluence templates:** header panel with metadata
(owner, date, status); clearly labelled content sections with inline placeholder
instructions; an action-items block using the `{tasks}` macro; related links and
references.

Copy-paste-ready **Meeting Notes** template (wiki markup):

```
{panel:title=Meeting Metadata|borderColor=#0052CC|titleBGColor=#0052CC|titleColor=#FFFFFF}
*Date:* {date}
*Owner / Facilitator:* @[facilitator name]
*Attendees:* @[name], @[name]
*Status:* {status:colour=Yellow|title=In Progress}
{panel}

h2. Agenda
# [Agenda item 1]
# [Agenda item 2]

h2. Discussion & Decisions
{panel:title=Key Decisions|borderColor=#36B37E|titleBGColor=#36B37E|titleColor=#FFFFFF}
* *Decision 1:* [What was decided and why]
* *Decision 2:* [What was decided and why]
{panel}

{info:title=Notes}
[Detailed discussion notes, context, or background here]
{info}

h2. Action Items
{tasks}
* [ ] [Action item] — Owner: @[name] — Due: {date}
* [ ] [Action item] — Owner: @[name] — Due: {date}
{tasks}

h2. Next Steps & Related Links
* Next meeting: {date}
* Related pages: [link]
* Related Jira issues: {jira:key=PROJ-123}
```

### Jira template types

| Template | Purpose | Key sections |
|----------|---------|--------------|
| **User Story** | Feature requests in As a / I want / So that format | Acceptance Criteria (Given/When/Then), Design links, Technical Notes, Definition of Done |
| **Bug Report** | Defect capture with reproduction steps | Environment, Steps to Reproduce, Expected vs Actual, Severity, Workaround |
| **Epic** | High-level initiative scope | Vision, Goals, Success Metrics, Story Breakdown, Dependencies, Timeline |

**Standard sections across all Jira templates:** a clear summary line; acceptance
or success criteria as checkboxes; a related-issues and dependencies block;
Definition of Done (for stories).

## Governance

See [references/governance-framework.md](references/governance-framework.md) for
the full framework with concrete thresholds. Summary:

- **Roles** — one **Template Owner** per template (quarterly usage review, archives
  templates with <5 uses in 90 days, responds to change requests within 14 days,
  escalates changes affecting >50 users); one **Template Steward** per team/domain
  (monthly usage pull via CQL, flags when >30% of users delete or heavily modify a
  section); a **Template Committee** of 3–5 people once the org has 20+ templates
  (quarterly 45-min meeting; approve if a template serves >1 team and does not
  duplicate an existing one by >60% content overlap).
- **Quality gates before every deployment:** example content provided for each
  section; tested with sample data in preview; version comment added to the change
  log; a feedback mechanism in place.
- **Change impact:** low (owner decides — typo, clarifying, optional sections);
  medium (owner + 1 reviewer — new required sections, variable or macro changes);
  high (committee — removing sections from widely-used templates, merging or
  splitting, changing org standards).
- **Deprecation:** triggered when a template is replaced, its process is retired,
  it has zero usage in 6 months, or it is redundant. Announce 30 days ahead, mark
  DEPRECATED, point to a replacement, then **archive — never delete**.
- **Versioning:** major (2.0) for structural changes, minor (1.1) for content
  updates, patch (1.0.1) for typo/formatting fixes.

## Handoff Protocols

| Partner | Receives FROM | Sends TO |
|---------|---------------|----------|
| **Senior PM** | Template requirements, reporting templates, executive formats | Completed templates, usage analytics, optimization suggestions |
| **Scrum Master** | Sprint ceremony needs, team-specific requests, retro format preferences | Sprint-ready templates, agile ceremony structures, velocity tracking templates |
| **Jira Expert** | Issue template requirements, custom field display needs | Issue description templates, field config templates, JQL query templates |
| **Confluence Expert** | Space-specific needs, global template requests, blueprint requirements | Configured page templates, blueprint structures, deployment plans |
| **Atlassian Admin** | Org-wide standards, global deployment requirements, compliance templates | Global templates for approval, usage reports, compliance status |

## Output Format

```text
Template: <name> (v<version>)
Mode: scaffold | hand-author | MCP deploy | governance
Type: Confluence page template | Jira issue template | blueprint
Markup: wiki markup (for review) | storage format (for deployment)
Quality gates: <which of the four passed>
Deployment: <space(s)/project(s) and MCP verification result>
Rollback: <how to revert — update_page with previous version body>
```

## Conflict Resolutions & Decision Rules

| Conflict | Resolution | Confidence |
|----------|------------|------------|
| **Wiki markup vs storage format for the same template.** | Not a conflict — two representations for two jobs. **Author and review in wiki markup; deploy in storage format.** Use `template_scaffolder.py` to produce the storage-format payload. | High |
| **Archive vs delete deprecated templates.** | **Always archive, never delete.** Both the modification workflow and the governance framework agree (archive keeps historical reference and existing pages intact; deletion orphans content). | High |
| **Old template kept available vs forced migration on update.** **Keep both during a transition.** Create the new version alongside the old, announce with a migration guide, deprecate the old after 90 days, then archive. Existing documents do not need to be migrated. | High |
| **Who approves a change?** By impact: low → owner; medium → owner + one reviewer; high → committee. Escalate to committee when a change affects >50 users. | High |
| **Template scope: this skill vs `confluence-docs`.** | This skill builds and governs the *template artifacts* and their lifecycle; `confluence-docs` applies templates *inside a space* and maintains the macro/space-architecture references. If the request is "make a reusable template", it is here; if it is "create pages from the template in this space", delegate. | High |
| **`{tasks}` checkbox syntax differs across examples.** The wiki-markup example uses `* [ ] item` inside `{tasks}`; the storage-format scaffolder renders task tables differently. | Both are valid in their respective formats. Do not mix syntaxes inside one template — pick the format first, then use that format's syntax consistently. | Medium |

## Confidence & Unverified Claims

- **High confidence:** the creation/modification/blueprint workflows, quality gates,
  governance roles and thresholds, and the archive-not-delete policy are internally
  coherent and operationally executable. `template_scaffolder.py` is self-contained,
  stdlib-only, and produces well-formed storage-format XHTML.
- **Unverified — MCP tool names and parameters.** `confluence_create_page`,
  `confluence_update_page`, `confluence_get_page`, and
  `jira_update_field_configuration`, their parameter names (`space_key`, `page_id`,
  `version`, `version_comment`), and the batch-deploy contract are reproduced from
  the source skill and were not validated against a real Atlassian MCP server.
  Confirm against the deployed MCP server's tool schema before executing —
  parameter casing in particular (`space_key` vs `spaceKey`) varies between MCP
  implementations.
- **Unverified — Jira field-configuration default values.** Setting a template as
  a `description` field default via `jira_update_field_configuration` is plausible
  but unverified; Atlassian Document Format JSON as a default value may not render
  as expected. Test in one project first.
- **Unverified — governance thresholds.** The 5-uses/90-days archive trigger, the
  >30% section-deletion friction flag, the 14-day change-request SLA, the >50-user
  escalation trigger, the >60% content-overlap duplicate rule, the 90-day
  deprecation window, and the 20-template committee threshold are the source
  skill's proposed values — reasonable defaults, not industry standards. Calibrate
  them against actual usage data before enforcing.
- **Unverified — macro availability.** `{timeline}`, `{jirachart}`, and
  `{contentbylabel}` availability and parameter names depend on Confluence edition
  and installed apps. Verify a macro exists before designing a template around it.
- **Note:** the full TEMPLATES.md / HANDOFFS.md files referenced by the source
  skill's cross-links are not bundled; the libraries above summarize them. Generate
  full examples on request or via the scaffolder.
