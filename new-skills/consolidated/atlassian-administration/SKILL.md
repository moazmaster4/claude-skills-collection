---
name: atlassian-administration
description: >-
  Atlassian administration for managing Jira, Confluence, Bitbucket, and Trello:
  users, groups, permissions, security, integrations, and org-wide governance. Use
  when: adding or deprovisioning users, changing Confluence or Jira permissions,
  configuring SSO/SAML or SCIM, installing marketplace apps, reviewing security
  policies, running permission audits, managing groups, or handling any org-wide
  Atlassian administration task. Includes a permission-scheme audit script and
  hardening/provisioning checklists.
version: 1.1.0
metadata:
  source: atlassian-admin
  domain: devtools
  updated: 2026-09-17
---

# Atlassian Administrator

Org-wide administration of Atlassian Cloud products (Jira, Confluence, Bitbucket,
Trello): user lifecycle, groups, permission schemes, SSO, marketplace apps,
security hardening, integrations, performance, governance, and disaster recovery.

## When to Use

- Add, modify, or deactivate a user; onboard or offboard someone.
- Change Jira permission schemes or Confluence space permissions.
- Configure or enforce SSO/SAML, SCIM, 2FA, session, or API-token policy.
- Install or review a Marketplace app.
- Run a permission or security audit.
- Manage groups and role-based access templates.
- Handle integrations (Slack, GitHub/Bitbucket, Teams, Zoom, Salesforce).
- Performance optimization, backup/DR, or incident response on Atlassian products.

**Scope boundary:** this skill is org-wide *administration*. For authoring or
restructuring Confluence *content* spaces, use the `confluence-docs` skill; for
building org-wide *templates*, use `atlassian-template-authoring`.

## Modes / Frameworks

| Mode | Purpose | Key artifact |
|------|---------|--------------|
| **User lifecycle** | Provision/deprovision with verification | [references/user-provisioning-checklist.md](references/user-provisioning-checklist.md) |
| **Permission governance** | Design, assign, and audit permission schemes | [assets/permission_scheme_template.json](assets/permission_scheme_template.json) + [scripts/permission_audit_tool.py](scripts/permission_audit_tool.py) |
| **Security hardening** | Checklist-driven hardening and audit logging | [references/security-hardening-guide.md](references/security-hardening-guide.md) |
| **Operations** | Performance, backup/DR, incident response, integrations | inline below |

## Procedure

### User provisioning

1. Create the account — `admin.atlassian.com > User management > Invite users`, or
   REST `POST /rest/api/3/user` with
   `{"emailAddress": "...", "displayName": "...", "products": [...]}`.
2. Add to appropriate groups — `User management > Groups > [group] > Add members`.
3. Assign product access — `admin.atlassian.com > Products > [product] > Access`.
4. Configure default permissions per group scheme.
5. Send the welcome email with onboarding info.
6. **NOTIFY** relevant team leads of the new member.
7. **VERIFY** the user appears active at `admin.atlassian.com/o/{orgId}/users` and
   can log in.

Prefer **SCIM** auto-provisioning over manual creation; see the
user-provisioning checklist for role-based access templates (Developer, Product
Manager, Designer, Engineering Manager, Executive, Contractor) and the standard
group naming scheme (`org-`, `dept-`, `team-`, `project-`, `role-`).

### User deprovisioning

1. **CRITICAL — audit owned content first:**
   - Jira: `GET /rest/api/3/search?jql=assignee={accountId}` for open issues.
   - Confluence: `GET /wiki/rest/api/user/{accountId}/property` for owned
     spaces/pages.
2. Reassign ownership — Jira project leads, Confluence space details, bulk issue
   reassignment, filters and dashboards via
   `User management > [user] > Managed content`.
3. Remove from all groups. Revoke product access.
4. Deactivate — `User management > [user] > Deactivate`, or REST
   `DELETE /rest/api/3/user?accountId={accountId}`.
5. **VERIFY** `GET /rest/api/3/user?accountId={accountId}` returns
   `"active": false`.
6. Document in the audit log. Revoke API tokens and OAuth grants (see checklist:
   day-of, 24-hour, and 7-day offboarding tasks).

> **Deactivate, do not delete.** Deactivation preserves the audit trail and
> retained content per data-retention policy.

### Group management

1. Create the group — `User management > Groups > Create group`, or REST
   `POST /rest/api/3/group` with `{"name": "..."}`.
2. Structure by Teams (engineering, product, sales), Roles (admins, users,
   viewers), or Projects (`project-alpha-team`).
3. Define purpose and membership criteria; document in Confluence.
4. Assign default permissions per group. Add users.
5. **VERIFY** membership via
   `GET /rest/api/3/group/member?groupName={name}`.
6. Quarterly review and cleanup.

### Permission scheme design

**Jira** (`Jira Settings > Issues > Permission Schemes`): Public Project (all view,
members edit), Team Project (team full, stakeholders view), Restricted Project
(named individuals), Admin Project (admins only).

**Confluence** (`Confluence Admin > Space permissions`): Public Space, Team Space,
Personal Space, Restricted Space.

Use the [permission scheme template](assets/permission_scheme_template.json) as a
starting point — it maps project roles (`projectAdmin`, `developer`, `user`,
`viewer`) to concrete Jira permissions (project, issues, comments, attachments,
worklogs) with typical group assignments.

**Then audit it** with the bundled tool:

```bash
python3 scripts/permission_audit_tool.py assets/permission_scheme_template.json
python3 scripts/permission_audit_tool.py permissions.json --format json
```

The tool checks for over-permissioned groups (3+ sensitive permissions, or any
`system_admin`/`administer_jira`), direct user permissions instead of group grants,
unrestricted deletes granted to broad groups, cross-scheme inconsistency
(symmetric difference > 5 permissions), and compliance gaps (single group holding
all sensitive permissions; more than 5 direct user grants). It returns a risk score,
a health grade, findings by severity, and remediation recommendations.

### SSO configuration

1. Choose an IdP (Okta, Azure AD, Google Workspace).
2. Configure SAML — `admin.atlassian.com > Security > SAML single sign-on > Add
   SAML configuration`; set Entity ID, ACS URL, X.509 certificate from the IdP.
3. Test with an admin account — **keep password login active during the test**.
4. Test with a regular user account.
5. Enable SSO for the organization; then enforce —
   `Security > Authentication policies > Enforce SSO`.
6. Configure SCIM for auto-provisioning —
   `User provisioning > [IdP] > Enable SCIM`.
7. **VERIFY** SSO succeeds and audit logs show `saml.login.success` events.
8. Monitor — `Security > Audit log > filter: SSO`.

Before enforcing SSO, configure **fallback access for emergency admin accounts**;
a misconfigured IdP can lock out every admin.

### Marketplace app management

1. Evaluate need and security — vendor security self-assessment on
   `marketplace.atlassian.com`, pen-test reports, SOC 2.
2. Test in a sandbox environment.
3. Purchase/trial — `admin.atlassian.com > Billing > Manage subscriptions`.
4. Install — `Products > [product] > Apps > Find new apps`; configure per vendor
   docs.
5. Train users.
6. **VERIFY** the app appears in `GET /rest/plugins/1.0/` and its health check
   passes.
7. Monitor usage; review annually. Remove unused apps (no usage in 90 days).

### Integration setup

Common: Slack (`Jira Settings > Apps > Slack`), GitHub/Bitbucket (`Apps > DVCS
accounts`), Microsoft Teams (`admin.atlassian.com > Apps`), Zoom and Salesforce via
Marketplace apps.

1. Review requirements and OAuth scopes.
2. Configure auth — **store tokens in a secure vault, never plain text**.
3. Map fields and data flows.
4. Test with sample data.
5. Document in a Confluence runbook.
6. Train users.
7. **VERIFY** webhook delivery via
   `Jira Settings > System > WebHooks > [webhook] > Test`.
8. Monitor health via app dashboards.

## Global Configuration

- **Jira** (`Jira Settings > Issues`): org-wide issue types and issue type schemes;
  workflow templates and workflow schemes; custom fields, field configurations and
  context; notification schemes and email templates.
- **Confluence** (`Confluence Admin`): global templates and blueprints
  (`Configuration > Global Templates and Blueprints`); themes and branding
  (`Configuration > Themes`); macro enablement and permissions
  (`Configuration > Macro usage`).
- **Security** (`admin.atlassian.com > Security`): password policies
  (`Authentication policies > Edit`), session duration, API token controls, data
  residency (`Data residency > Pin products`), audit log (`Security > Audit log`,
  exportable via `GET /admin/v1/orgs/{orgId}/audit-log`).

## Governance & Policies

- **Access review:** quarterly — `User management > Export users`; verify roles;
  remove inactive users; limit org admins to 2–3; require MFA for admins
  (`Authentication policies > Require 2FA`); audit admin actions monthly.
- **Naming conventions:** Jira project keys 3–4 uppercase letters (PROJ, WEB);
  issue types Title Case; custom fields prefixed (`CF: Story Points`). Confluence
  spaces prefixed (`TEAM: Engineering`); labels lowercase hyphen-separated.
- **Change management:** major changes announced 2 weeks ahead, sandbox-tested,
  with a rollback plan, executed off-peak, followed by a post-implementation
  review; minor changes announced 48 hours ahead and logged.

## Disaster Recovery

- **Backup:** daily automated backups, weekly manual verification, 30-day
  retention, offsite storage. Manual triggers: `Jira Settings > System > Backup
  system` / `Confluence Admin > Backup and Restore`.
- **Recovery testing:** quarterly drills; documented procedures; measure RTO/RPO.
- **Incident severity:** P1 system down (15 min), P2 major feature broken (1 hr),
  P3 minor issue (4 hr), P4 enhancement (24 hr). Response: acknowledge and log →
  assess impact and severity → communicate status → investigate root cause (check
  `Products > [product] > Health` and the Atlassian Status Page) → fix → **VERIFY**
  resolution with an affected-user test → post-mortem.

## Metrics & Reporting

System health (active users daily/weekly/monthly, storage utilization, API rate
limits, integration health, response times — export via
`GET /admin/v1/orgs/{orgId}/users` and product analytics); usage analytics (most
active projects/spaces, content trends, engagement, search patterns); compliance
metrics (access-review completion, audit findings, failed logins, token usage).

## Decision Framework & Handoff Protocols

- **Escalate to Atlassian Support:** system outage, org-wide performance
  degradation, data loss/corruption, license/billing issues, complex migrations.
- **Delegate to product experts:** Jira Expert (project-specific configuration),
  Confluence Expert (space-specific settings), Scrum Master (team workflow needs),
  Senior PM (strategic planning input).
- **Involve Security:** security incidents, unusual access patterns, compliance
  audit preparation, new integration security review.
- **Notify:** Jira Expert on new global workflows/custom fields/permission
  schemes/automation; Confluence Expert on new global templates/space permission
  schemes/blueprints/macros; Senior PM on usage analytics, capacity, cost, and
  compliance status; Scrum Master on team provisioning, board options, automation
  rules, and integrations.
- **Atlassian MCP:** Jira MCP and Confluence MCP support user/group management via
  API, bulk permission updates, configuration audits, usage reporting, system
  health monitoring, and automated compliance checks.

## Output Format

Close every workflow with an explicit **VERIFY** step and report the result:

```text
Task: <what was requested>
Mode: user lifecycle | permission governance | security hardening | operations
Changes: <bullet list of config/API changes made>
Verification: <the check you ran and its result>  ← required
Rollback: <how to undo this, if applicable>
```

For permission audits, report the tool's risk score, grade, and critical/high
findings with the recommended remediations.

## Conflict Resolutions & Decision Rules

| Conflict | Resolution | Confidence |
|----------|------------|------------|
| **Audit-log retention: 7 years vs 1 year.** The main workflows say "retain per policy (minimum 7 years for SOC 2/GDPR compliance)"; the security-hardening guide says "configure audit log retention (minimum 1 year)". | **Both are conditional — use by framework.** 1 year is the *technical floor* Atlassian's audit log can be configured to; 7 years is a *compliance-driven target* for regulated orgs (SOC 2 / GDPR / HIPAA). Decision rule: **use 1 year as the configuration minimum; extend to 7 years (via automated SIEM export) only when a specific compliance regime demands it.** Do not present 7 years as a product capability — it is an export-and-retain-externally pattern. | Medium |
| **Groups vs direct user permissions.** | **Always groups.** Both the main workflows and the audit tool flag direct user grants (`direct_user_permission`, `too_many_direct_users` after 5). Groups are auditable and survive reorganizations. | High |
| **Admin on deprovisioning: deactivate vs delete.** | **Deactivate.** Preserves the audit trail and retained content; deletion breaks referential integrity and GDPR data-retention obligations. | High |
| **Permission scheme scope: this skill vs `confluence-docs`.** | This skill owns *org-wide* scheme design and auditing; `confluence-docs` owns *space-level* permission application inside a specific space's settings. If the task is "design our standard scheme", it is here; if it is "apply the scheme to the ENG space", delegate. | High |
| **Confluence space taxonomy: Public/Team/Personal/Restricted (here) vs Public/Team/Project (confluence-docs).** | Different lenses on the same mechanism. This skill's four-way split is *admin-oriented* (who can grant); confluence-docs' split is *content-oriented* (who uses it). Keep both; cite the admin taxonomy when designing schemes and the content taxonomy when planning a space. | Medium |

## Confidence & Unverified Claims

- **High confidence:** the governance advice (least privilege, group-based
  permissions, quarterly reviews, deactivate-not-delete, SCIM preference, sandbox
  testing before enforcement) is standard and defensible. The bundled
  `permission_audit_tool.py` and the permission scheme template are self-contained
  and internally consistent.
- **Unverified — UI paths and REST endpoints:** every `admin.atlassian.com > ...`
  navigation path and every REST endpoint (`POST /rest/api/3/user`,
  `GET /rest/api/3/search?jql=...`, `GET /rest/plugins/1.0/`, the `/admin/v1/orgs/
  {orgId}/audit-log` export) is reproduced from the source skill and was not
  checked against live Atlassian documentation. Atlassian revises its admin UI and
  API versions frequently — confirm endpoints against the current Atlassian REST API
  reference before executing, and note Cloud vs Data Center differences.
- **Unverified — compliance specifics:** the "7-year" retention figure, the "8-hour
  inactivity / 24-hour absolute" session limits, the "90-day token rotation" and
  "90-day unused app" thresholds, the incident response SLAs (15 min / 1 hr / 4 hr /
  24 hr), and the backup retention figure (30 days) are policy *recommendations*
  from the source skill, not Atlassian product defaults or legal advice. Align them
  with your own compliance regime before asserting them.
- **Unverified — naming conventions and role templates** (the Developer / PM /
  Designer / EM / Executive / Contractor access matrices and the `org-`/`dept-`/
  `team-`/`project-`/`role-` group naming) are the source skill's proposal, not an
  Atlassian standard. Adopt them as a starting template and adapt to the org.
- **Ethical note:** deprovisioning and permission-restriction procedures affect
  people's livelihoods and access. Execute only against an approved ticket or an
  HR/IdP trigger, keep the audit trail intact, and never deactivate an account as
  an informal measure.
