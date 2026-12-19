---
name: m365-admin-automation
description: Microsoft 365 tenant administration and automation for Global Administrators. Automate M365 tenant setup, Office 365 admin tasks, Entra ID (Azure AD) user lifecycle, Exchange Online configuration, Teams administration, Conditional Access and security policies, license management, DNS/domain setup, and compliance reporting. Generates PowerShell (Microsoft Graph) scripts for bulk user provisioning, secure offboarding, security audits, and license optimization. Use when the user says M365 tenant manager, Office 365 admin, Microsoft 365 administration, Entra ID or Azure AD users, Global Administrator, tenant configuration, Conditional Access, MFA rollout, bulk user provisioning, user offboarding, license management, M365 security audit, DNS records for M365, or Microsoft 365 automation.
version: 2.0.0
metadata:
  family: m365-admin-automation
  consolidated_from:
    - ms365-tenant-manager
  domain: tooling / admin
  privileged: true
  requires: Microsoft.Graph, ExchangeOnlineManagement, MicrosoftTeams PowerShell modules
---

# Microsoft 365 Admin Automation

Expert guidance and automation for Microsoft 365 Global Administrators: tenant setup, user
lifecycle, security posture, licensing, and operational troubleshooting.

This skill consolidates `ms365-tenant-manager`. It is self-contained — all templates, scripts,
and reference material it needs live in this directory.

---

## When to use

Use this skill for any of these jobs:

- **New tenant setup** — greenfield M365 tenant: org profile, custom domain, DNS records, security
  baseline, first wave of users, license allocation plan.
- **Bulk user provisioning / deprovisioning** — create, license, group-assign, or offboard users
  from CSV or a structured list.
- **Security hardening and audit** — Conditional Access rollout, MFA enforcement, legacy auth
  block, Secure Score review, audit reporting to CSV.
- **License management** — utilization analysis, reclaiming licenses from inactive users,
  right-sizing the license mix.
- **User offboarding** — secure deprovisioning with mailbox retention.
- **M365 troubleshooting** — auth errors, module conflicts, license assignment failures, DNS/domain
  problems, Conditional Access lockouts, mailbox issues.

**Do not use this skill for:** Microsoft 365 *development* (Graph app registration patterns beyond
admin automation), on-premises Active Directory/AD Connect hybrid sync engineering (only the
implication is covered), or Google Workspace administration (different skill).

### Privilege and safety gates

Every destructive or tenant-wide operation in this skill requires you to confirm scope first.

- Default stance: **generate and review, then execute**. Prefer `-WhatIf` / report-only mode.
- Required privilege is **Global Administrator** for full tenant setup; lesser roles cover subsets
  (see the role table under "Output format").
- Never hardcode credentials in generated scripts. Use `Get-Credential`, a certificate-based
  service principal, or a secrets vault.

---

## Modes

The member skill solved the same job three genuinely different ways. Keep all three; pick by context.

### MODE A — Interactive Runbook (run snippets live)

Use when: you are pair-driving with an admin who has an open PowerShell session, the change is
small and reversible, and you want immediate feedback.

Method: emit short, copy-pasteable Microsoft Graph snippets (Quick Start section), run them in the
admin's session, read back the output, and proceed step by step. Each snippet is idempotent and
safe to re-run.

### MODE B — Script Generation (produce .ps1 artifacts)

Use when: the org has change management (scripts must be reviewed, versioned, and run by a human
in a controlled window), the operation is bulk/destructive, or the same task will recur.

Method: generate a complete, parameterized `.ps1` with a comment-based help block, `#Requires`
guards, `try/catch` per item, a `-WhatIf` path, and a results CSV. Hand the file over; do not run
it yourself unless explicitly asked. Use `scripts/powershell_generator.py`,
`scripts/user_management.py`, and `scripts/tenant_setup.py` to produce these.

### MODE C — Plan-Only Advisory (no tenant writes)

Use when: the user is planning or budgeting and has not granted tenant access, or a change board
needs the artifact before approving.

Method: produce checklists, DNS record tables, license recommendation matrices, and security
baseline guidance as documents. Nothing touches the tenant. Use `scripts/tenant_setup.py`
(`generate_setup_checklist`, `generate_dns_records`, `get_license_recommendations`) and
`references/security-policies.md`.

### MODE D — Incident / Troubleshooting

Use when: something is already broken or someone is locked out.

Method: go straight to `references/troubleshooting.md`. If a Conditional Access policy has locked
out all admins, run the **break-glass** procedure before anything else (emergency access account →
set all policies to report-only → diagnose → re-enable gradually).

---

## Conflict resolutions (decision rules)

The source files contradicted each other in eleven places. Each resolution below is the rule to
follow; the reasoning is in "Confidence & unverified claims".

### CR-1 UsageLocation is mandatory before any license assignment
Every user-creation path **must** set `UsageLocation` (e.g. `-UsageLocation "US"`) at creation.
Without it, `Set-MgUserLicense` fails with *"Usage location must be specified"* — the exact error
`references/troubleshooting.md` documents.

```powershell
$newUser = New-MgUser -BodyParameter @{
    DisplayName       = $user.DisplayName
    UserPrincipalName = $upn
    MailNickname      = $upn.Split("@")[0]
    AccountEnabled    = $true
    UsageLocation     = "US"   # REQUIRED — license assignment fails without it
    PasswordProfile   = @{ Password = $pw; ForceChangePasswordNextSignIn = $true }
}
Set-MgUserLicense -UserId $newUser.Id -BodyParameter @{
    AddLicenses    = @(@{ SkuId = $license.SkuId })
    RemoveLicenses = @()
}
```

The source's Quick Start and Workflow 1 snippets omitted `UsageLocation`; the template script set
it. The template is right. **Templates win over quick-start snippets whenever they disagree.**

### CR-2 Security Defaults and Conditional Access are mutually exclusive — pick one
Use **Security Defaults** when: fewer than ~50 users, no Azure AD P1/P2 licensing (Business
Basic/Standard only), and no need for named locations, session controls, or granular exclusions.

Use **Conditional Access** when: you have P1/P2 (via E3, E5, Business Premium, or a la carte), you
need named locations, sign-in frequency control, or per-group rollout.

Never enable both. Enabling a Conditional Access policy requires Security Defaults to be off. For
the small-tenant path:

```powershell
Update-MgPolicyIdentitySecurityDefaultEnforcementPolicy -IsEnabled $true
```

### CR-3 Offboarding order: convert mailbox to shared BEFORE removing licenses
Correct sequence: block sign-in → revoke sessions → reset password → remove from groups → remove
devices → **convert mailbox to shared** → set forwarding/auto-reply → hide from GAL → **wait** →
remove licenses → document.

Removing the Exchange service plan before the mailbox conversion can fail the conversion or leave
the mailbox disconnected. Insert a wait after conversion (`Start-Sleep -Seconds 30` minimum; in the
portal, allow up to 1 hour) before stripping licenses. The source SKILL.md had this backwards;
both generated scripts had it right.

### CR-4 Detect inactive users via `SignInActivity`, never a per-user sign-in-log loop
The 7-check audit script built inactive-user detection by calling
`Get-MgAuditLogSignIn -Filter "userId eq '...'"` once per user. That is an N-call loop that
throttles on any real tenant, and the underlying endpoint is on Microsoft's deprecation path.
Use the selected property instead:

```powershell
$inactiveDate = (Get-Date).AddDays(-90)
Get-MgUser -All -Property Id,DisplayName,UserPrincipalName,SignInActivity,AccountEnabled |
    Where-Object {
        $_.AccountEnabled -and
        $_.SignInActivity.LastSignInDateTime -and
        $_.SignInActivity.LastSignInDateTime -lt $inactiveDate
    }
```

### CR-5 MFA detection: filter by authentication method type, not by count
`$authMethods.Count -gt 1` is a broken heuristic — it counts `emailAuthenticationMethod` (rated
*Low* strength in `references/security-policies.md`) and pending registrations as MFA. Use two
tiers aligned to the strength ranking:

```powershell
$authMethods = Get-MgUserAuthenticationMethod -UserId $user.Id -ErrorAction SilentlyContinue

$nonPassword = $authMethods | Where-Object {
    $_.AdditionalProperties.'@odata.type' -ne '#microsoft.graph.passwordAuthenticationMethod'
}
$strong = $authMethods | Where-Object {
    $_.AdditionalProperties.'@odata.type' -match 'fido2|windowsHelloForBusiness|microsoftAuthenticator|softwareOath|hardwareOath'
}

[PSCustomObject]@{
    UserPrincipalName     = $user.UserPrincipalName
    IsMfaRegistered       = ($nonPassword.Count -gt 0)
    IsStrongMfaRegistered = ($strong.Count -gt 0)
}
```

Report on `IsMfaRegistered`; escalate on `IsStrongMfaRegistered = $false` for admin accounts.

### CR-6 Conditional Access `IncludeRoles` wants role **template** IDs
Resolve role IDs dynamically and use `RoleTemplateId`, not the directory role object `Id`:

```powershell
$adminRoles = (Get-MgDirectoryRole -All |
    Where-Object { $_.DisplayName -match "Admin" }).RoleTemplateId
```

For built-in roles the two IDs coincide, so the source's `(Get-MgDirectoryRole ...).Id` happens to
work — but `RoleTemplateId` is correct for custom roles and localized tenants too. If you need
stable literals, these are the well-known built-in role template IDs:

| Role | Template ID |
|------|-------------|
| Global Administrator | `62e90394-69f5-4237-9190-012177145e10` |
| Security Administrator | `194ae4cb-b126-40b2-bd5b-6091b380977d` |
| SharePoint Administrator | `f28a1f50-f6e7-4571-818b-6a12f2af6b6c` |
| Exchange Administrator | `29232cdf-9323-42fd-ade2-1d097af3e4de` |
| User Administrator | `fe930be7-5e62-47db-91af-98c3a49a38b1` |

### CR-7 DNS record set: include DMARC; DKIM CNAMEs need the tenant prefix
The Python generator emitted DKIM targets of `selector1-{domain-dashed}._domainkey.onmicrosoft.com`
— missing the tenant name. The PowerShell template had the correct
`selector1-{domain-dashed}._domainkey.{tenant}.onmicrosoft.com`. The generator also omitted DMARC
while `references/security-policies.md` treats email authentication as a baseline control. Use the
full set in the procedure below, with DMARC included.

`msoid` CNAME is required for modern auth from Office 2013–2019 thick clients — keep it.

### CR-8 MFA policy client-app scope depends on whether legacy auth is separately blocked
- If a separate **Block Legacy Authentication** policy exists (recommended), scope MFA policies to
  `ClientAppTypes = @("browser","mobileAppsAndDesktopClients")` so the two policies do not overlap.
- If no legacy-auth block exists, scope MFA policies to all client app types.

The Block Legacy Authentication policy itself uses `ClientAppTypes = @("exchangeActiveSync","other")`.

### CR-9 Every Conditional Access policy starts in report-only mode
`State = "enabledForReportingButNotEnforced"`. Review sign-in logs for 48 h (or per the
report-only → pilot → gradual → enforce cadence in `references/security-policies.md`) before
flipping to `"enabled"`. No exceptions for the "Require MFA for All Users" policy — an
over-broad enforced MFA policy is the single most common cause of a tenant-wide lockout.

### CR-10 Revoke sessions with `Revoke-MgUserSignInSession`
The source SKILL.md used `Invoke-MgInvalidateAllUserRefreshToken`; the generated scripts used
`Revoke-MgUserSignInSession`. Prefer the latter (the Microsoft.Graph 2.x canonical name). They map
to the same underlying endpoint.

### CR-11 License prices are placeholders, not quotes
The bundled heuristics carry per-user figures (Business Basic $6, Business Standard $12.50,
Business Premium $22, E3 $36, E5 $57 USD/user/month, annual commitment). These match the 2022-era
US list price and **have not been verified against any current price list**. Regional pricing, EA
negotiated rates, and the 2025 European/UK adjustments all move them. Always present cost outputs
as *illustrative* and tell the user to verify against their actual billing or a current quote.
`scripts/tenant_setup.py` exposes the price table as a constant you can override.

### CR-12 `[switch]` parameters cannot meaningfully default to `$true`
The offboarding template declared `param([switch]$RetainMailbox = $true)`. A switch defaults to
`$false`; this form is confusing to call. Use an opt-out switch instead:

```powershell
param(
    [Parameter(Mandatory)] [string]$UserPrincipalName,
    [switch]$DoNotRetainMailbox,
    [switch]$WhatIf
)
```

---

## Procedure

### Step 0 — Establish prerequisites

```powershell
# Modules (Microsoft.Graph is the required base; MSOnline/AzureAD are legacy — do not use them)
Install-Module Microsoft.Graph           -Scope CurrentUser -Force
Install-Module ExchangeOnlineManagement  -Scope CurrentUser -Force
Install-Module MicrosoftTeams            -Scope CurrentUser -Force
Get-InstalledModule Microsoft.Graph, ExchangeOnlineManagement, MicrosoftTeams
```

Required Graph scopes by task:

| Task | Scopes |
|------|--------|
| Security audit (read) | `Directory.Read.All`, `User.Read.All`, `AuditLog.Read.All` |
| User provisioning | `User.ReadWrite.All`, `Directory.ReadWrite.All` |
| Conditional Access | `Policy.ReadWrite.ConditionalAccess`, `Directory.Read.All` |
| Licensing | `User.ReadWrite.All`, `Directory.Read.All` |
| Mailbox operations | ExchangeOnlineManagement (Exchange Admin role) |

Role required: **Global Administrator** (full setup), **User Administrator** (user management),
**Security Administrator** (security policies), **Exchange Administrator** (mailboxes).

### Step 1 — Classify the request and pick a mode

| Request shape | Mode |
|---------------|------|
| "set up a new tenant" / "greenfield" | C then A or B |
| "create these 50 users" / "bulk provision from CSV" | B |
| "offboard this person" | B (single user) |
| "are we secure?" / "audit our tenant" | A or B |
| "how much will this cost" / "what licenses do we need" | C |
| "locked out" / "MFA loop" / "license assignment failing" | D |

### Step 2 — Workflow 1: New tenant setup

1. **Confirm prerequisites.** Global Admin account created and MFA-secured; custom domain
   purchasable with DNS edit access; license SKUs confirmed (E3 vs E5 feature requirements noted).
2. **Generate the plan** (MODE C). Run `scripts/tenant_setup.py` →
   `TenantSetupManager(tenant_config).generate_setup_checklist()` to produce the 5-phase checklist
   (initial config → custom domain → security baseline → service configuration → compliance).
3. **Configure and verify DNS** before any bulk user creation.

```powershell
$domain = "company.com"
Resolve-DnsName -Name "_msdcs.$domain" -Type NS -ErrorAction SilentlyContinue
# From any shell: nslookup -type=MX company.com ; nslookup -type=TXT company.com
```

   Wait for propagation (up to 48 h) before bulk user creation.

4. **Full DNS record set** (substitute `{tenant}` with the onmicrosoft.com prefix):

| Type | Host | Value | Purpose |
|------|------|-------|---------|
| MX | `@` | `{domain}.mail.protection.outlook.com` (pri 0) | Inbound mail to Exchange Online |
| TXT | `@` | `v=spf1 include:spf.protection.outlook.com -all` | SPF — exactly one SPF record allowed |
| TXT | `@` | `MS=msXXXXXXXX` | Domain ownership verification |
| TXT | `_dmarc` | `v=DMARC1; p=quarantine; rua=mailto:dmarc@{domain}` | DMARC policy (recommended, not required for service) |
| CNAME | `autodiscover` | `autodiscover.outlook.com` | Outlook autodiscover |
| CNAME | `selector1._domainkey` | `selector1-{dashed}._domainkey.{tenant}.onmicrosoft.com` | DKIM signing |
| CNAME | `selector2._domainkey` | `selector2-{dashed}._domainkey.{tenant}.onmicrosoft.com` | DKIM rotation |
| CNAME | `msoid` | `clientconfig.microsoftonline-p.net` | Azure AD auth for Office thick clients |
| CNAME | `enterpriseregistration` | `enterpriseregistration.windows.net` | Azure AD device join |
| CNAME | `enterpriseenrollment` | `enterpriseenrollment.manage.microsoft.com` | Intune MDM enrollment |
| CNAME | `sip` | `sipdir.online.lync.com` | Teams/SfB |
| CNAME | `lyncdiscover` | `webdir.online.lync.com` | Teams/SfB |
| SRV | `_sip._tls` | `sipdir.online.lync.com:443` | Teams/SfB federation |
| SRV | `_sipfederationtls._tcp` | `sipfed.online.lync.com:5061` | Teams external federation |

   SPF rules: only one SPF TXT record; never drop `-all`; max 10 DNS lookups.

5. **Apply the security baseline.** Decide Security Defaults vs Conditional Access (CR-2). For the
   CA path, apply in this order: block legacy auth → MFA for admins (report-only) → MFA for all
   users (report-only) → named locations → device compliance → untrusted-location block for Azure
   Management/Graph. Enable the unified audit log:

```powershell
Set-AdminAuditLogConfig -UnifiedAuditLogIngestionEnabled $true
```

6. **Provision users** with `UsageLocation` set (CR-1), from CSV.
7. **Validate.** Spot-check 3–5 accounts in the M365 admin portal; confirm licenses show "Active"
   and mailboxes provision (allow 5–10 min after licensing; if missing, reassign the license and
   wait 60 s).

### Step 3 — Workflow 2: Security hardening

1. **Run the audit** (MODE A/B). Use the 7-check audit in
   `references/powershell-templates.md`: MFA status (CR-5 detection), admin role assignments,
   inactive users (CR-4 detection), guest users, license usage, mailbox delegations, Conditional
   Access inventory. Outputs land in `SecurityAudit_<timestamp>/` as CSVs.
2. **Create the MFA policy in report-only mode** (CR-6, CR-9):

```powershell
$adminRoles = (Get-MgDirectoryRole -All | Where-Object { $_.DisplayName -match "Admin" }).RoleTemplateId
New-MgIdentityConditionalAccessPolicy -BodyParameter @{
    DisplayName   = "Require MFA for Admins"
    State         = "enabledForReportingButNotEnforced"
    Conditions    = @{
        Users          = @{ IncludeRoles = $adminRoles; ExcludeUsers = @("GuestsOrExternalUsers") }
        Applications   = @{ IncludeApplications = @("All") }
        ClientAppTypes = @("browser", "mobileAppsAndDesktopClients")
    }
    GrantControls = @{ Operator = "OR"; BuiltInControls = @("mfa") }
}
```

3. **Block legacy authentication** — this one can go straight to `State = "enabled"` since it only
   affects legacy protocols:

```powershell
New-MgIdentityConditionalAccessPolicy -BodyParameter @{
    DisplayName   = "Block Legacy Authentication"
    State         = "enabled"
    Conditions    = @{
        Users          = @{ IncludeUsers = @("All") }
        Applications   = @{ IncludeApplications = @("All") }
        ClientAppTypes = @("exchangeActiveSync", "other")
    }
    GrantControls = @{ Operator = "OR"; BuiltInControls = @("block") }
}
```

4. **Review sign-in logs for 48 h**, then flip report-only policies to `"enabled"`.
5. **Review Secure Score** and work the identity actions first (MFA, CA, PIM, block legacy auth,
   SSPR, banned password lists).

```powershell
# Requires the Microsoft.Graph.Security module
Get-MgSecuritySecureScore -Top 1 | Select-Object CurrentScore, MaxScore, ActiveUserCount
```

6. **Set up privileged access hygiene:** PIM with approval + 8 h max activation + MFA at activation
   + justification; Global Admin and Security Admin *eligible only*; **two cloud-only emergency
   access accounts** excluded from every Conditional Access policy, no MFA, passwords in a vault,
   tested quarterly, named `emergency-access-01@tenant.onmicrosoft.com`.

### Step 4 — Workflow 3: Bulk user provisioning

1. Validate the input (`scripts/user_management.py` → `validate_user_data`): required fields
   `first_name`/`last_name`/`username`; username lowercase, no spaces, ≥3 chars.
2. Generate the script (MODE B) or run interactively (MODE A). CSV columns:
   `DisplayName,UserPrincipalName,Department,JobTitle`.
3. Set `UsageLocation` at creation (CR-1), assign the license, log success/failure per row.
4. Recommend group memberships from the same script: `DL-<Dept>`, `SG-<Dept>`,
   `SG-Location-<Site>`, `SG-Management`, `SG-ITAdmins`, `SG-SharePoint-<Dept>`, `SG-ProjectUsers`.
5. Export a results CSV — the caller needs the per-user outcome, including generated initial
   passwords, for secure handover.
6. Rate limits: batch, add retry honoring `Retry-After` on 429, and use delta queries for
   incremental syncs. Per-user `Get-MgUserAuthenticationMethod` loops are fine up to ~2k users;
   above that, scope with a filter or export from the admin center.

### Step 5 — Workflow 4: Secure user offboarding

Follow CR-3 ordering exactly. Generate with
`scripts/user_management.py` → `generate_user_offboarding_script`, or run the template in
`references/powershell-templates.md`. Both include a `-WhatIf` path — use it first.

```powershell
# 1. Block sign-in + 2. revoke sessions + 3. reset password
Update-MgUser -UserId $user.Id -AccountEnabled:$false
Revoke-MgUserSignInSession -UserId $user.Id
Update-MgUser -UserId $user.Id -PasswordProfile @{
    Password = (-join ((48..57) + (65..90) + (97..122) | Get-Random -Count 32 | ForEach-Object { [char]$_ }))
    ForceChangePasswordNextSignIn = $true
}

# 4. Remove from groups (skip inherited/_dynamic by checking @odata.type)
Get-MgUserMemberOf -UserId $user.Id -All | ForEach-Object {
    if ($_.AdditionalProperties.'@odata.type' -eq '#microsoft.graph.group') {
        Remove-MgGroupMemberByRef -GroupId $_.Id -DirectoryObjectId $user.Id -ErrorAction SilentlyContinue
    }
}

# 5. Remove registered devices
Get-MgUserRegisteredDevice -UserId $user.Id | ForEach-Object {
    Remove-MgUserRegisteredDeviceByRef -UserId $user.Id -DirectoryObjectId $_.Id -ErrorAction SilentlyContinue
}

# 6. Convert mailbox to shared — BEFORE removing licenses
Set-Mailbox -Identity $UserPrincipalName -Type Shared

# 7. Forwarding + auto-reply + hide from GAL
# Set-Mailbox -Identity $UserPrincipalName -ForwardingAddress "manager@company.com"
Set-MailboxAutoReplyConfiguration -Identity $UserPrincipalName -AutoReplyState Enabled `
    -InternalMessage $msg -ExternalMessage $msg
Set-Mailbox -Identity $UserPrincipalName -HiddenFromAddressListsEnabled $true

# 8. Wait for the conversion to commit, THEN strip licenses
Start-Sleep -Seconds 30
$licenses = Get-MgUserLicenseDetail -UserId $user.Id
Set-MgUserLicense -UserId $user.Id -BodyParameter @{ AddLicenses = @(); RemoveLicenses = $licenses.SkuId }
```

Hand over the follow-up list: OneDrive is available 30 days by default; transfer owned Teams and
SharePoint sites; review shared mailbox permissions; delete the account after retention expires.

### Step 6 — Workflow 5: License management

1. Pull utilization (`Get-MgSubscribedSku`): enabled vs consumed vs available, utilization %.
2. Flag thresholds: >90% Critical, >75% Warning, <50% Underutilized.
3. Find inactive licensed users (90+ days, CR-4 detection) as the reclamation pool.
4. Right-size with the role matrix from `scripts/user_management.py` →
   `generate_license_assignment_recommendations`:

| Profile | Recommended SKU |
|---------|-----------------|
| Executives (C-suite, Director, VP) | E5 |
| IT / Security / Compliance admins | E5 |
| Legal, Finance, HR, Accounting | E3 |
| Managers, Leads, Supervisors | Business Premium |
| Part-time, Contractor, Intern | Business Basic |
| Everyone else | Business Standard |

5. Present cost as **illustrative** (CR-11) and separate Copilot add-ons, which are not included.
6. Common license failures and fixes are in `references/troubleshooting.md`: set `UsageLocation`
   first; free a seat from an inactive user on quota exceeded; remove a conflicting SKU before
   adding a new one.

### Step 7 — Output and handover

Produce the deliverable for the mode (see "Output format"), then stop. Do not chain into a second
workflow without asking.

---

## Output format

### MODE A — Interactive Runbook
Inline PowerShell snippets plus a one-line note of what to check in the returned output.

### MODE B — Script Generation
One `.ps1` file per task, containing: comment-based `.SYNOPSIS`/`.DESCRIPTION`/`.PARAMETER`
block; `#Requires -Modules` guard; `param()` block with `-WhatIf`; `try/catch` per item;
`Write-Host`/`Write-Warning` progress logging; a timestamped results CSV; explicit
`Disconnect-MgGraph` / `Disconnect-ExchangeOnline -Confirm:$false` at the end.

### MODE C — Plan-Only Advisory
A structured plan document:

```json
{
  "setup_checklist": {
    "total_phases": 5,
    "estimated_time": "<sum of phase times — computed, never hardcoded>",
    "phases": [
      { "phase": 1, "name": "Initial Tenant Configuration", "priority": "critical",
        "task_count": 3, "estimated_time": "30 minutes" }
    ]
  },
  "dns_records": { "mx_records": 1, "txt_records": 3, "cname_records": 8, "srv_records": 2 },
  "powershell_scripts_generated": ["Initial_Tenant_Setup.ps1", "Configure_DNS_Records.txt", "Enable_Security_Baseline.ps1"],
  "license_recommendations": {
    "E5":                 { "count": 5,  "users": "Executives and IT admins" },
    "E3":                 { "count": 15, "users": "Finance, Legal, HR departments" },
    "Business_Standard":  { "count": 50, "users": "Standard office workers" },
    "Business_Basic":     { "count": 5,  "users": "Part-time staff" }
  },
  "next_steps": ["Review and verify DNS records", "Test MFA enrollment process",
                 "Create security groups for departments", "Begin user provisioning",
                 "Schedule security review meeting"]
}
```

The source's sample output hardcoded `estimated_time: "3.5 hours"` while its own phase times sum
to 4.5 hours (30+45+60+90+45 min). **Always compute the total from the phase times.**

Audit runs (MODE A/B) produce a directory of CSVs: `MFA_Status.csv`, `Admin_Roles.csv`,
`Inactive_Users.csv`, `Guest_Users.csv`, `License_Usage.csv`, `Mailbox_Delegations.csv`,
`ConditionalAccess_Policies.csv`, plus a printed summary with counts and recommended actions.

### MODE D — Incident
Root cause → immediate containment action → permanent fix, in that order. For a Conditional
Access lockout the containment step is the break-glass procedure, always.

---

## Bundled assets

| File | Contents |
|------|----------|
| `references/powershell-templates.md` | Ready-to-run scripts: 7-check security audit, Conditional Access policy with admin role template IDs, bulk user provisioning with `UsageLocation`, secure offboarding with `-WhatIf`, license analysis, DNS record generator |
| `references/security-policies.md` | Conditional Access policy architecture and the 5 recommended policies, MFA method strength ranking, MFA registration campaign, DLP policy templates, security baselines, PIM configuration, emergency access accounts, guest access controls |
| `references/troubleshooting.md` | Auth errors (AADSTS50076/65001/700016), PowerShell module conflicts, permission problems, license assignment failures, DNS/domain issues, Conditional Access lockouts and break-glass, mailbox issues |
| `scripts/tenant_setup.py` | `TenantSetupManager`: 5-phase setup checklist, DNS record generation, PowerShell setup-script generation, license recommendation heuristic (price table overridable) |
| `scripts/user_management.py` | `UserLifecycleManager`: bulk creation script generation, offboarding script generation, per-user license recommendation matrix, group membership recommendations, user data validation |
| `scripts/powershell_generator.py` | `PowerShellScriptGenerator`: Conditional Access policy script, security audit script, bulk license assignment script |
| `sample_input.json` | Example MODE C input (tenant config, licenses, admin details) |

---

## Best practices (non-negotiable)

1. Prefer **Microsoft Graph** (`Microsoft.Graph`) over legacy MSOnline/AzureAD modules.
2. Every Conditional Access policy starts in **report-only mode**; review sign-in logs 48 h before
   enforcing (CR-9).
3. **`UsageLocation` before licensing**, always (CR-1).
4. Convert mailbox to shared **before** removing licenses on offboarding (CR-3).
5. Never hardcode credentials — use `Get-Credential`, a certificate service principal, or a vault.
6. `try/catch` per item in every bulk loop; `Write-Host`/`Write-Warning` logging for audit trails.
7. `-WhatIf` or dry-run output before any bulk destructive operation.
8. Enable unified audit logging.
9. Test in a non-production tenant first.
10. Separate admin accounts with PIM; keep two emergency access accounts outside all policies.

---

## Limitations

| Constraint | Impact |
|------------|--------|
| Global Admin required | Full tenant setup needs the highest privilege |
| API rate limits | Bulk operations throttle on 429; batch and honor `Retry-After` |
| License dependencies | E3/E5 required for advanced CA, DLP, and compliance features |
| Hybrid scenarios | On-premises AD needs AD Connect configuration beyond this skill's scope |
| PowerShell prerequisites | `Microsoft.Graph` module required; `Microsoft.Graph.Security` for Secure Score |
| Per-user auth-method calls | Audit MFA detection is practical to ~2k users; scope or export above that |

---

## Confidence & unverified claims

**High confidence** (internally verifiable from the source files, or standard Microsoft Graph behavior):

- CR-1, CR-3, CR-4, CR-5, CR-7, CR-12 are straight internal inconsistencies in the source; the
  resolution kept the version that the source's own templates or troubleshooting guide endorsed.
- CR-2 (Security Defaults and Conditional Access are mutually exclusive) is documented Microsoft
  behavior.
- CR-6 role template IDs are the well-known stable Entra ID built-in role template IDs.
- The `estimated_time` arithmetic error in the sample output is arithmetic — 30+45+60+90+45 = 270
  min = 4.5 h, not 3.5 h.

**Medium confidence**:

- **CR-10** — `Revoke-MgUserSignInSession` is the Microsoft.Graph 2.x canonical cmdlet name and
  `Invoke-MgInvalidateAllUserRefreshToken` is the older alias for the same
  `invalidateAllRefreshTokens` endpoint. Not verified against a live module version; if the alias
  is unavailable in the installed version, either name resolves to the same operation.
- **`Get-MgReportAuthenticationMethodUserRegistrationDetail`** (used in the source's Workflow 2)
  is on Microsoft's deprecation path for the authentication-methods registration report. This
  skill uses per-user `Get-MgUserAuthenticationMethod` instead (CR-5). If you rely on the
  tenant-wide report, confirm it is still available in your tenant.
- **`Get-MgSecuritySecureScore`** requires the `Microsoft.Graph.Security` module and the Graph
  `security/secureScores` endpoint; endpoint availability across API versions was not verified.
- **CR-11 license prices** — the figures match 2022-era US annual-commitment list prices
  (Business Basic $6, Business Standard $12.50, Business Premium $22, E3 $36, E5 $57). Microsoft
  raised list prices in 2022 and made regional adjustments from 2025; current 2026 pricing was
  **not verifiable** in this session (web search returned no sources). Treat every cost figure this
  skill emits as illustrative and confirm against Microsoft's pricing page, Partner Center CSP
  price list, or the tenant's actual billing before any procurement decision. Copilot add-ons are
  priced separately and are excluded.
- **Distribution heuristic** — the 5%/20%/70%/5% license mix in `tenant_setup.py` is a starting
  shape, not a recommendation. Its output is also not idempotent: for a 75-user GDPR tenant it
  yields E5=3, E3=41, Business Standard=26, Business Basic=3 (73 total, not 75), which does not
  match the sample output's 5/15/50/5. Treat it as a draft to tune, and reconcile the total.
- **M365 service-specific configuration** (anti-spam policy parameters, Teams messaging policy,
  SharePoint sharing settings) in the generated setup script is illustrative boilerplate, not a
  validated baseline. The defensible baseline references are the Secure Score actions and the
  security-policies reference file.

**Low confidence / explicitly unverified**:

- Any statement about current Microsoft pricing, current module availability in a specific tenant,
  or the exact retirement dates of deprecated endpoints. Verify against the tenant before acting.
- The DKIM `{tenant}` placeholder must be replaced with the real `*.onmicrosoft.com` prefix; the
  skill cannot discover it — ask the user, or read it from `Get-MgDomain`.
