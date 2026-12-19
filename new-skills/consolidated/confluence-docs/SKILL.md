---
name: confluence-docs
description: >-
  Atlassian Confluence expert for creating and managing spaces, knowledge bases,
  and documentation. Use when: building or restructuring a Confluence space,
  designing page hierarchies with permission structures, authoring or standardizing
  documentation templates, embedding Jira reports in pages, running knowledge base
  or content-health audits, establishing documentation standards, or setting up
  collaborative workflows. Includes space-structure and content-audit scripts plus
  macro, template, and space-architecture references.
version: 1.1.0
metadata:
  source: confluence-expert
  domain: devtools
  updated: 2026-09-17
---

# Confluence Docs Expert

Master-level expertise in Confluence space management, documentation architecture,
content creation, macros, templates, and collaborative knowledge management.

## When to Use

- Build or restructure a Confluence space; design page hierarchies.
- Author or standardize documentation templates and page layouts.
- Embed Jira reports, charts, and issue links in pages.
- Run a knowledge base audit or content-health audit.
- Establish documentation standards, taxonomies, and review cycles.
- Set up collaborative documentation workflows.

**Scope boundary:** this skill covers *content architecture*. Org-wide permission
scheme design and Atlassian administration belong to `atlassian-administration`;
building and governing reusable template *artifacts* belongs to
`atlassian-template-authoring`.

## Modes / Frameworks

| Mode | Purpose | Artifact |
|------|---------|----------|
| **Space architecture** | Choose an org pattern and design the page tree | [references/space-architecture-patterns.md](references/space-architecture-patterns.md), `space_structure_generator.py` |
| **Content authoring** | Write pages with macros, layouts, and templates | [references/macro-cheat-sheet.md](references/macro-cheat-sheet.md), [references/templates.md](references/templates.md) |
| **Governance & audit** | Review cycles, archiving, content health | `content_audit_analyzer.py` |
| **MCP operations** | Create/update/search pages programmatically | inline below |

## Atlassian MCP Integration

**Primary tool:** Confluence MCP Server.

```javascript
// Create a new space
create_space({ key: "TEAM", name: "Engineering Team", description: "Engineering team knowledge base" })

// Create a page under a parent
create_page({ spaceKey: "TEAM", title: "Sprint 42 Notes", parentId: "123456", body: "<p>Meeting notes in storage-format HTML</p>" })

// Update an existing page (version must be incremented)
update_page({ pageId: "789012", version: 4, body: "<p>Updated content</p>" })

// Delete a page
delete_page({ pageId: "789012" })

// Search with CQL
search({ cql: 'space = "TEAM" AND label = "meeting-notes" ORDER BY lastModified DESC' })

// Retrieve child pages for hierarchy inspection
get_children({ pageId: "123456" })

// Apply a label to a page
add_label({ pageId: "789012", label: "archived" })
```

> **Parameter casing differs across this skill's examples** (`spaceKey`,
> `parentId`, `pageId`) and the sibling `atlassian-template-authoring` skill's
> (`space_key`, `page_id`). See the conflict table below — confirm casing against
> your deployed MCP server before executing.

## Procedure

### Space creation

1. Determine the space type (Team, Project, Knowledge Base, Personal).
2. Create the space with a clear name and description.
3. Set the space homepage with an overview.
4. Configure space permissions: View, Edit, Create, Delete; admin privileges.
5. Create the initial page tree structure.
6. Add space shortcuts for navigation.
7. **Verify:** navigate to the space URL and confirm the homepage loads; check that
   a **non-admin test user** sees the correct permission level.
8. **HANDOFF TO:** the team for content population.

For a generated starting structure, feed a team/project description JSON to the
bundled generator:

```bash
python3 scripts/space_structure_generator.py team_info.json
python3 scripts/space_structure_generator.py team_info.json --format json
```

It produces a recommended page tree, labels, and permission suggestions based on
team type and size.

### Page architecture

Recommended structure:

```text
Space Home
├── Overview & Getting Started
├── Team Information
│   ├── Team Members & Roles
│   ├── Communication Channels
│   └── Working Agreements
├── Projects
│   ├── Project A
│   │   ├── Overview
│   │   ├── Requirements
│   │   └── Meeting Notes
│   └── Project B
├── Processes & Workflows
├── Meeting Notes (Archive)
└── Resources & References
```

Every space homepage should include: the space purpose (one paragraph), 5–7 quick
links, a Recently Updated macro filtered to the space, a getting-started link, and
contact info for the space owner and key contributors.

### Template creation

1. Identify a repeatable content pattern.
2. Create a page with structure and placeholders.
3. Add instructions inside the placeholders so authors know what to write.
4. Format with appropriate macros.
5. Save as a template.
6. Share with the space, or make it global.
7. **Verify:** create a test page from the template and confirm all placeholders
   render correctly **before sharing with the team**.
8. **USE:** the references for advanced template patterns.

### Documentation strategy

1. **Assess** the current documentation state.
2. **Define** goals and audience.
3. **Organize** the content taxonomy and structure.
4. **Create** templates and guidelines.
5. **Migrate** existing documentation.
6. **Train** teams on best practices.
7. **Monitor** usage and adoption.
8. **REPORT TO:** the product owner / Senior PM on documentation health.

### Knowledge base management

Article types: how-to guides, troubleshooting docs, FAQs, reference documentation,
process documentation.

Quality standards: clear title and description; structured with headings; updated
date visible; owner identified; reviewed quarterly.

### Content governance and audit

Review cycles: critical docs monthly, standard docs quarterly, archive docs
annually.

Archiving strategy: move outdated content to an Archive space (or section), label
with `archived` and the date, maintain for 2 years then delete, and keep the audit
trail. Do **not** delete archived content directly — see the conflict table.

Run a content-health audit with the bundled analyzer:

```bash
python3 scripts/content_audit_analyzer.py pages.json
python3 scripts/content_audit_analyzer.py pages.json --format json
```

It flags stale pages (90 days untouched / 180 days outdated), low-engagement
content (<5 views), orphaned pages, and oversized documents (>5000 words; ideal
range 200–3000), then produces a health score with actionable recommendations.
Feed it a page inventory exported via MCP `search`/`get_children`.

**Content quality checklist:** clear descriptive title; owner/author identified;
last updated date visible; appropriate labels applied; links functional; formatting
consistent; no sensitive data exposed.

## Essential Macros

> Full macro reference with all parameters: [references/macro-cheat-sheet.md](references/macro-cheat-sheet.md).

**Content:** `{info}` / `{note}` / `{warning}` / `{tip}` panels; `{expand:title=...}`;
`{toc:maxLevel=3}`; `{excerpt}` + `{excerpt-include:Page Name}`.

**Dynamic:** `{jira:JQL=project = PROJ AND status = "In Progress"}`;
`{jirachart:type=pie|jql=project = PROJ|statType=statuses}`;
`{recently-updated:spaces=@all|max=10}`; `{contentbylabel:label=meeting-notes|maxResults=20}`.

**Collaboration:** `{status:colour=Green|title=Approved}`; `{tasks}` with
`- [ ]` / `- [x]` items; `@username` mentions; `{date:format=dd MMM yyyy}`.

**Layout:** `{section}` + `{column:width=50%}` for two-column layouts;
`{panel:title=...|borderColor=#ccc}`; `{code:javascript}`.

The cheat sheet also documents the **storage-format XHTML** equivalents
(`<ac:structured-macro ac:name="toc" />` etc.) for programmatic authoring, plus
Page Properties / Page Properties Report, Children Display, Include Page, Chart,
Roadmap Planner, Anchor, and Recently Updated.

## Templates Library

> Full library with complete markup: [references/templates.md](references/templates.md).

| Template | Purpose | Key sections |
|----------|---------|--------------|
| **Meeting Notes** | Sprint/team meetings | Agenda, Discussion, Decisions, Action Items (tasks macro) |
| **Project Overview** | Project kickoff & status | Quick Facts panel, Objectives, Stakeholders table, Milestones (Jira macro), Risks |
| **Decision Log** | Architectural/strategic decisions | Context, Options Considered, Decision, Consequences, Next Steps |
| **Sprint Retrospective** | Agile ceremony docs | What Went Well (info), What Didn't (warning), Action Items (tasks), Metrics |

The reference also includes full copy-paste-ready Technical Specification,
Requirements Document, How-To Guide, and Status Report templates.

## Space Permissions

> Full permission scheme details: see the space-architecture reference.

| Scheme | View | Edit/Create | Admin |
|--------|------|-------------|-------|
| **Public Space** | All users | Team members | Space admins |
| **Team Space** | Team members | Team members | Team leads (others: no access) |
| **Project Space** | Stakeholders | Project team | PM |

## Decision Framework

**Escalate to Atlassian Admin** when you need: an org-wide template, cross-space
permissions, blueprint configuration, global automation rules, or space
export/import.

**Collaborate with the Jira Expert** when embedding Jira queries and charts,
linking pages to issues, creating Jira-based reports, or syncing documentation with
tickets.

**Support the Scrum Master** with sprint documentation templates, retrospective
pages, team working agreements, and process documentation.

**Support the Senior PM** with executive report pages, portfolio documentation,
stakeholder communication, and strategic planning docs.

## Analytics & Metrics

**Usage:** page views per space, most visited pages, search queries, contributor
activity, orphaned pages.
**Health indicators:** pages without recent updates, pages without owners,
duplicate content, broken links, empty spaces.

## Output Format

```text
Space: <KEY> — <name>
Mode: space architecture | content authoring | governance & audit | MCP operations
Changes: <pages created/updated, labels applied, permissions set>
Verification: <the check you ran — homepage load, non-admin permission test, template render, audit score>
Next: <handoff or follow-up>
```

## Conflict Resolutions & Decision Rules

| Conflict | Resolution | Confidence |
|----------|------------|------------|
| **Page hierarchy depth: "maximum 3 levels" (main workflow) vs "maximum 4 levels, 3 ideal" (space-architecture reference).** | **Both true, different strength.** The reference is the more careful statement: **3 levels is the target, 4 is the hard ceiling**; beyond 4, switch to flat structures with labels. Quote it that way rather than as a flat "3 max". | High |
| **MCP parameter casing: `spaceKey`/`pageId` (here) vs `space_key`/`page_id` (atlassian-template-authoring).** | **Verify against the deployed server before executing** — both casings appear in the sibling skills and at least one is wrong for your MCP build. Do not treat either as canonical. | Low |
| **Macro syntax: wiki markup (`{info}`) vs storage-format XHTML (`<ac:structured-macro ...>`).** | Not a conflict — two representations. **Use wiki markup for human-authored pages and review; use storage format when creating pages through the MCP/API.** The cheat sheet documents both. | High |
| **Archiving: "maintain 2 years then delete" (here) vs "do NOT delete archived content" (space-architecture reference).** | **Conditional.** Retention-with-eventual-deletion is a *records* policy; never-delete is a *safety* rule for active and recently archived content. Decision rule: **keep archived content for the retention window (2 years) plus any legal hold, then delete only through the documented archive-review process — never ad hoc, and never for content under hold.** | Medium |
| **Permission taxonomy: Public/Team/Project (here) vs Public/Team/Personal/Restricted (atlassian-administration).** | Different lenses: this skill's split is content-oriented (who uses the space); the admin skill's split is grant-oriented (who can assign). Use the content view when planning a space and the admin view when designing schemes. | Medium |
| **Space organization: by team vs by project vs by domain.** | **Conditional on org size and shape.** By team for stable departments; by project for project-based orgs (agencies, consulting); by domain (hybrid) for 50–500 people with multiple concurrent projects. The reference carries full pros/cons and a scaling table (<50 / 50–200 / 200+ people). | High |

## Confidence & Unverified Claims

- **High confidence:** the space-architecture patterns, page-hierarchy guidance,
  macro catalogue, template library, governance cycles, and content-quality
  checklists are internally coherent and operationally executable. Both bundled
  scripts are self-contained stdlib Python with clear thresholds.
- **Unverified — MCP operations.** The `create_space` / `create_page` /
  `update_page` / `delete_page` / `search` / `get_children` / `add_label` tool
  names and their parameter casing are reproduced from the source skill and not
  validated against a live Confluence MCP server. Confirm the tool schema first.
- **Unverified — macro parameters.** Exact macro parameter names
  (`{jirachart:...|statType=statuses}`, `{contentbylabel:...|maxResults=20}`,
  `{date:format=dd MMM yyyy}`) and the `{jira:JQL=...}` vs `{jira:key=...}` key
  spelling vary by Confluence version and whether the Confluence-to-Jira macro is
  the built-in or a Marketplace app. Test in a scratch page before relying on a
  parameter.
- **Unverified — audit thresholds.** The 90/180-day staleness thresholds, <5-view
  low-engagement trigger, 5000-word oversized trigger, and the 200–3000 word ideal
  range are the bundled script's configured defaults, not Confluence or industry
  standards. They are starting points — recalibrate to your org's content cadence.
- **Unverified — retention and review cadence.** The "2 years then delete"
  archive window and the monthly/quarterly/annual review cycles are policy
  recommendations; align them with your records-retention and compliance regime
  before enforcing deletion.
- **Stale path references:** the source skill cross-linked `MACROS.md`,
  `TEMPLATES.md`, and `PERMISSIONS.md`, which are not shipped; their content is
  folded into `references/macro-cheat-sheet.md`, `references/templates.md`, and
  `references/space-architecture-patterns.md`. The "Related Skills" paths
  (`project-management/jira-expert/`) also do not resolve; use
  `atlassian-administration` and `atlassian-template-authoring` instead.
