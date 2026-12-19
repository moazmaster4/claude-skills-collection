"""
PowerShell script generator for Microsoft 365 administration tasks.

Consolidated from ms365-tenant-manager with fixes applied:
  - Inactive-user detection uses the SignInActivity selected property instead of
    a per-user Get-MgAuditLogSignIn loop (which throttles on real tenants and
    targets a deprecated endpoint). See SKILL.md CR-4.
  - MFA detection filters by authentication method type instead of a raw count,
    and separates "any MFA" from "strong/phishing-resistant MFA". See CR-5.
  - Conditional Access scripts resolve role template IDs via RoleTemplateId and
    always start in report-only mode. See CR-6 / CR-9.
"""

from typing import Dict, Any


class PowerShellScriptGenerator:
    """Generate PowerShell scripts for common Microsoft 365 admin tasks."""

    def __init__(self, tenant_domain: str):
        self.tenant_domain = tenant_domain

    # ------------------------------------------------------------------
    def generate_conditional_access_policy_script(self, policy_config: Dict[str, Any]) -> str:
        """
        Generate a Conditional Access policy script, report-only by default.

        Defaults to admin-scoped, matching the default policy name. Set
        ``include_all_users=True`` to broaden to every user.
        """
        policy_name = policy_config.get("name", "Require MFA for Administrators")
        require_mfa = policy_config.get("require_mfa", True)
        include_all_users = policy_config.get("include_all_users", False)
        exclude_users = policy_config.get("exclude_users", [])

        users_block = (
            '        IncludeRoles = (Get-MgDirectoryRole -All | '
            'Where-Object { $_.DisplayName -match "Admin" }).RoleTemplateId\n'
        )
        if include_all_users:
            users_block = '        IncludeUsers = @("All")\n'

        exclude_block = ""
        if exclude_users:
            exclude_block = '        ExcludeUsers = @("' + '", "'.join(exclude_users) + '")\n'

        grant = '    BuiltInControls = @("mfa")\n    Operator = "OR"\n' if require_mfa else ""

        return f"""<#
.SYNOPSIS
    Create Conditional Access Policy: {policy_name}

.DESCRIPTION
    Creates a Conditional Access policy. Created in REPORT-ONLY mode for safe
    testing -- review sign-in logs for 48h before enforcing. See SKILL.md CR-9.
#>

#Requires -Modules Microsoft.Graph

Connect-MgGraph -Scopes "Policy.ReadWrite.ConditionalAccess", "Directory.Read.All"

$policyName = "{policy_name}"

$conditions = @{{
    Users = @{{
{users_block}{exclude_block}    }}
    Applications = @{{
        IncludeApplications = @("All")
    }}
    ClientAppTypes = @("browser", "mobileAppsAndDesktopClients")
}}

$grantControls = @{{
{grant}}}

$policy = @{{
    DisplayName   = $policyName
    State         = "enabledForReportingButNotEnforced"
    Conditions    = $conditions
    GrantControls = $grantControls
}}

try {{
    $newPolicy = New-MgIdentityConditionalAccessPolicy -BodyParameter $policy
    Write-Host "Policy created: $($newPolicy.DisplayName)" -ForegroundColor Green
    Write-Host "  ID: $($newPolicy.Id)" -ForegroundColor Cyan
    Write-Host "  State: report-only" -ForegroundColor Yellow
    Write-Host "Next steps:" -ForegroundColor Cyan
    Write-Host "  1. Review in Entra ID > Security > Conditional Access"
    Write-Host "  2. Monitor sign-in logs for 48h"
    Write-Host "  3. Enforce by changing State to 'enabled'"
}} catch {{
    Write-Host "Error creating policy: $_" -ForegroundColor Red
}}

Disconnect-MgGraph
"""

    # ------------------------------------------------------------------
    def generate_security_audit_script(self) -> str:
        """
        Generate the 7-check security audit script.

        MFA detection is type-based (not a raw count) and inactive users are
        found via the SignInActivity property -- see SKILL.md CR-4 / CR-5.
        """
        return """<#
.SYNOPSIS
    Microsoft 365 Security Audit Report

.DESCRIPTION
    7-check audit: MFA status (any + strong), admin role assignments, inactive
    users, guest users, license usage, mailbox delegations, Conditional Access.
    Writes CSV reports to SecurityAudit_<timestamp>/.

.NOTES
    Per-user Get-MgUserAuthenticationMethod calls are practical to roughly 2k
    users; above that, scope with a filter or export from the admin center.
#>

#Requires -Modules Microsoft.Graph, ExchangeOnlineManagement

param(
    [int]$InactiveDays = 90,
    [string]$OutputPath = "."
)

Connect-MgGraph -Scopes "Directory.Read.All", "User.Read.All", "AuditLog.Read.All"
Connect-ExchangeOnline

$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$reportPath = Join-Path $OutputPath "SecurityAudit_$timestamp"
New-Item -ItemType Directory -Path $reportPath -Force | Out-Null

Write-Host "Starting Security Audit..." -ForegroundColor Cyan

# 1. MFA status -- type-based detection (CR-5)
Write-Host "[1/7] Checking MFA status..." -ForegroundColor Yellow

$users = Get-MgUser -All -Property Id,DisplayName,UserPrincipalName,AccountEnabled
$mfaReport = foreach ($user in $users) {
    $authMethods = Get-MgUserAuthenticationMethod -UserId $user.Id -ErrorAction SilentlyContinue

    $nonPassword = $authMethods | Where-Object {
        $_.AdditionalProperties.'@odata.type' -ne '#microsoft.graph.passwordAuthenticationMethod'
    }
    $strong = $authMethods | Where-Object {
        $_.AdditionalProperties.'@odata.type' -match 'fido2|windowsHelloForBusiness|microsoftAuthenticator|softwareOath|hardwareOath'
    }

    [PSCustomObject]@{
        UserPrincipalName     = $user.UserPrincipalName
        DisplayName           = $user.DisplayName
        AccountEnabled        = $user.AccountEnabled
        IsMfaRegistered       = ($nonPassword.Count -gt 0)
        IsStrongMfaRegistered = ($strong.Count -gt 0)
        AuthMethodsCount      = $authMethods.Count
    }
}

$mfaReport | Export-Csv -Path "$reportPath/MFA_Status.csv" -NoTypeInformation
$usersWithoutMFA = ($mfaReport | Where-Object { -not $_.IsMfaRegistered -and $_.AccountEnabled }).Count
Write-Host "  Users without MFA: $usersWithoutMFA" -ForegroundColor $(if($usersWithoutMFA -gt 0){'Red'}else{'Green'})

# 2. Admin role assignments
Write-Host "[2/7] Auditing admin roles..." -ForegroundColor Yellow

$adminRoles = Get-MgDirectoryRole -All
$adminReport = foreach ($role in $adminRoles) {
    $members = Get-MgDirectoryRoleMember -DirectoryRoleId $role.Id -All
    foreach ($member in $members) {
        $memberUser = Get-MgUser -UserId $member.Id -ErrorAction SilentlyContinue
        if ($memberUser) {
            [PSCustomObject]@{
                UserPrincipalName = $memberUser.UserPrincipalName
                DisplayName       = $memberUser.DisplayName
                Role              = $role.DisplayName
                AccountEnabled    = $memberUser.AccountEnabled
            }
        }
    }
}

$adminReport | Export-Csv -Path "$reportPath/Admin_Roles.csv" -NoTypeInformation
Write-Host "  Admin assignments: $($adminReport.Count)" -ForegroundColor Cyan

# 3. Inactive users -- via SignInActivity property, never a per-user sign-in-log loop (CR-4)
Write-Host "[3/7] Finding inactive users ($InactiveDays+ days)..." -ForegroundColor Yellow

$inactiveDate = (Get-Date).AddDays(-$InactiveDays)
$inactiveUsers = Get-MgUser -All -Property Id,DisplayName,UserPrincipalName,SignInActivity,AccountEnabled |
    Where-Object {
        $_.AccountEnabled -and
        $_.SignInActivity.LastSignInDateTime -and
        $_.SignInActivity.LastSignInDateTime -lt $inactiveDate
    } |
    Select-Object UserPrincipalName, DisplayName,
        @{N='LastSignIn';E={$_.SignInActivity.LastSignInDateTime}},
        @{N='DaysSinceSignIn';E={((Get-Date) - $_.SignInActivity.LastSignInDateTime).Days}}

$inactiveUsers | Export-Csv -Path "$reportPath/Inactive_Users.csv" -NoTypeInformation
Write-Host "  Inactive users: $($inactiveUsers.Count)" -ForegroundColor $(if($inactiveUsers.Count -gt 0){'Yellow'}else{'Green'})

# 4. Guest users
Write-Host "[4/7] Reviewing guest access..." -ForegroundColor Yellow

$guestUsers = Get-MgUser -Filter "userType eq 'Guest'" -All -Property UserPrincipalName,DisplayName,AccountEnabled,CreatedDateTime
$guestUsers | Select-Object UserPrincipalName, DisplayName, AccountEnabled, CreatedDateTime |
    Export-Csv -Path "$reportPath/Guest_Users.csv" -NoTypeInformation
Write-Host "  Guest users: $($guestUsers.Count)" -ForegroundColor Cyan

# 5. License usage
Write-Host "[5/7] Analyzing licenses..." -ForegroundColor Yellow

$licenses = Get-MgSubscribedSku -All
$licenseReport = foreach ($lic in $licenses) {
    [math]::Round(($lic.ConsumedUnits / [math]::Max($lic.PrepaidUnits.Enabled, 1)) * 100, 1) |
        ForEach-Object { $util = $_ }
    [PSCustomObject]@{
        ProductName       = $lic.SkuPartNumber
        TotalLicenses     = $lic.PrepaidUnits.Enabled
        AssignedLicenses  = $lic.ConsumedUnits
        AvailableLicenses = $lic.PrepaidUnits.Enabled - $lic.ConsumedUnits
        Utilization       = "$util%"
        Status            = if ($util -gt 90) { "Critical" }
                            elseif ($util -gt 75) { "Warning" }
                            elseif ($util -lt 50) { "Underutilized" }
                            else { "Healthy" }
    }
}

$licenseReport | Export-Csv -Path "$reportPath/License_Usage.csv" -NoTypeInformation
Write-Host "  License SKUs: $($licenses.Count)" -ForegroundColor Cyan

# 6. Mailbox delegations
Write-Host "[6/7] Auditing mailbox delegations..." -ForegroundColor Yellow

$mailboxes = Get-Mailbox -ResultSize Unlimited
$delegationReport = foreach ($mailbox in $mailboxes) {
    $permissions = Get-MailboxPermission -Identity $mailbox.Identity |
        Where-Object { $_.User -ne "NT AUTHORITY\\SELF" -and -not $_.IsInherited }
    foreach ($perm in $permissions) {
        [PSCustomObject]@{
            Mailbox      = $mailbox.UserPrincipalName
            DelegatedTo  = $perm.User
            AccessRights = $perm.AccessRights -join ", "
        }
    }
}

$delegationReport | Export-Csv -Path "$reportPath/Mailbox_Delegations.csv" -NoTypeInformation
Write-Host "  Delegated mailboxes: $($delegationReport.Count)" -ForegroundColor Cyan

# 7. Conditional Access inventory
Write-Host "[7/7] Reviewing Conditional Access policies..." -ForegroundColor Yellow

$caPolicies = Get-MgIdentityConditionalAccessPolicy
$caReport = $caPolicies | Select-Object DisplayName, State,
    @{N='IncludeUsers';E={$_.Conditions.Users.IncludeUsers -join '; '}},
    @{N='RequiresMFA';E={$_.GrantControls.BuiltInControls -contains 'mfa'}}

$caReport | Export-Csv -Path "$reportPath/ConditionalAccess_Policies.csv" -NoTypeInformation
Write-Host "  Conditional Access policies: $($caPolicies.Count)" -ForegroundColor Cyan

# Summary
Write-Host "`n=== Security Audit Summary ===" -ForegroundColor Green
Write-Host "Total Users: $($users.Count)"
Write-Host "Users without MFA: $usersWithoutMFA $(if($usersWithoutMFA -gt 0){'[ACTION REQUIRED]'})"
Write-Host "Inactive Users: $($inactiveUsers.Count)"
Write-Host "Guest Users: $($guestUsers.Count)"
Write-Host "Admin Assignments: $($adminReport.Count)"
Write-Host "Reports saved to: $reportPath" -ForegroundColor Green

Disconnect-MgGraph
Disconnect-ExchangeOnline -Confirm:$false
"""

    # ------------------------------------------------------------------
    def generate_bulk_license_assignment_script(self, users_csv_path: str, license_sku: str) -> str:
        """Generate a bulk license assignment script from CSV."""
        return f"""<#
.SYNOPSIS
    Bulk License Assignment from CSV

.DESCRIPTION
    Assigns {license_sku} to users listed in a CSV with a UserPrincipalName column.
    Idempotent: users who already hold the SKU are skipped.
#>

#Requires -Modules Microsoft.Graph

param(
    [string]$CsvPath = "{users_csv_path}"
)

Connect-MgGraph -Scopes "User.ReadWrite.All", "Directory.Read.All"

$targetSku = "{license_sku}"
$licenseSkuId = (Get-MgSubscribedSku -All | Where-Object {{$_.SkuPartNumber -eq $targetSku}}).SkuId

if (-not $licenseSkuId) {{
    Write-Host "License SKU not found: $targetSku" -ForegroundColor Red
    Write-Host "Available SKUs:"
    Get-MgSubscribedSku -All | ForEach-Object {{ Write-Host "  $($_.SkuPartNumber)" }}
    exit 1
}}

$users = Import-Csv -Path $CsvPath
if (-not $users) {{
    Write-Host "No users found in CSV file: $CsvPath" -ForegroundColor Red
    exit 1
}}

Write-Host "Found $($users.Count) users in CSV" -ForegroundColor Cyan

$successCount = 0
$skipCount = 0
$errorCount = 0
$results = @()

foreach ($user in $users) {{
    $userEmail = $user.UserPrincipalName

    try {{
        $mgUser = Get-MgUser -UserId $userEmail -ErrorAction Stop

        $currentLicenses = Get-MgUserLicenseDetail -UserId $mgUser.Id
        if ($currentLicenses.SkuId -contains $licenseSkuId) {{
            Write-Host "  Skipped $userEmail - already licensed" -ForegroundColor Yellow
            $skipCount++
            $results += [PSCustomObject]@{{ UserPrincipalName = $userEmail; Status = "Skipped"; Message = "Already licensed" }}
            continue
        }}

        # UsageLocation must be set before license assignment (CR-1)
        if (-not $mgUser.UsageLocation) {{
            Write-Host "  Warning: $userEmail has no UsageLocation -- assignment may fail" -ForegroundColor Yellow
        }}

        Set-MgUserLicense -UserId $mgUser.Id -BodyParameter @{{
            AddLicenses    = @(@{{ SkuId = $licenseSkuId }})
            RemoveLicenses = @()
        }}
        Write-Host "  Licensed $userEmail" -ForegroundColor Green
        $successCount++
        $results += [PSCustomObject]@{{ UserPrincipalName = $userEmail; Status = "Success"; Message = "License assigned" }}

    }} catch {{
        Write-Host "  Failed $userEmail : $_" -ForegroundColor Red
        $errorCount++
        $results += [PSCustomObject]@{{ UserPrincipalName = $userEmail; Status = "Failed"; Message = $_.Exception.Message }}
    }}
}}

$resultsPath = "LicenseAssignment_Results_$(Get-Date -Format 'yyyyMMdd_HHmmss').csv"
$results | Export-Csv -Path $resultsPath -NoTypeInformation

Write-Host "`n=== Summary ===" -ForegroundColor Cyan
Write-Host "Assigned: $successCount  Skipped: $skipCount  Errors: $errorCount"
Write-Host "Results saved to: $resultsPath" -ForegroundColor Green

Disconnect-MgGraph
"""
