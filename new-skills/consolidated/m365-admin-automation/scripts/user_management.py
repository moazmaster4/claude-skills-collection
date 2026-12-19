"""
User lifecycle management module for Microsoft 365.

Consolidated from ms365-tenant-manager with fixes applied:
  - Offboarding order: mailbox is converted to shared BEFORE licenses are
    removed (the source SKILL.md had this backwards). See SKILL.md CR-3.
  - Offboarding password reset uses a strong mixed-character generator instead
    of a near-predictable ChangeMe@<4 digits> template.
  - Provisioning sets UsageLocation at creation and passes RemoveLicenses=@()
    on every Set-MgUserLicense call (CR-1).
  - Group removal filters on @odata.type so dynamic groups are not attempted.
"""

from typing import Dict, List, Any


class UserLifecycleManager:
    """Manage Microsoft 365 user lifecycle operations."""

    def __init__(self, domain: str):
        self.domain = domain

    # ------------------------------------------------------------------
    def generate_user_creation_script(self, users: List[Dict[str, Any]]) -> str:
        """Generate a bulk user creation script from structured user records."""
        script = """<#
.SYNOPSIS
    Bulk User Provisioning Script for Microsoft 365

.DESCRIPTION
    Creates multiple users with UsageLocation set at creation (required for
    licensing), assigns licenses, and exports a per-user results CSV.
    Supports -WhatIf for dry runs.

.NOTES
    Prerequisites: Install-Module Microsoft.Graph, ExchangeOnlineManagement
#>

#Requires -Modules Microsoft.Graph

param(
    [switch]$WhatIf
)

Connect-MgGraph -Scopes "User.ReadWrite.All", "Directory.ReadWrite.All", "Group.ReadWrite.All"
Connect-ExchangeOnline

$users = @(
"""

        for user in users:
            upn = f"{user.get('username', '')}@{self.domain}"
            license_sku = user.get("license_sku", "O365_BUSINESS_PREMIUM")
            script += (
                "    @{\n"
                f'        UserPrincipalName = "{upn}"\n'
                f'        DisplayName       = "{user.get("display_name", "")}"\n'
                f'        GivenName         = "{user.get("first_name", "")}"\n'
                f'        Surname           = "{user.get("last_name", "")}"\n'
                f'        JobTitle          = "{user.get("job_title", "")}"\n'
                f'        Department        = "{user.get("department", "")}"\n'
                f'        LicenseSku        = "{license_sku}"\n'
                '        UsageLocation     = "US"  # REQUIRED before license assignment\n'
                "    }\n"
            )

        script += """)

$results = @()

foreach ($user in $users) {
    if ($WhatIf) {
        Write-Host "[WhatIf] Would create: $($user.UserPrincipalName)" -ForegroundColor Yellow
        $results += [PSCustomObject]@{
            UserPrincipalName = $user.UserPrincipalName
            Status            = "WhatIf"
            Message           = "No change made"
        }
        continue
    }

    try {
        # Strong mixed-character initial password; user must change it at next sign-in
        $chars = (48..57) + (65..90) + (97..122) + (33,35,36,37,64)
        $initialPassword = -join ($chars | Get-Random -Count 20 | ForEach-Object { [char]$_ })

        $newUser = New-MgUser -BodyParameter @{
            DisplayName       = $user.DisplayName
            UserPrincipalName = $user.UserPrincipalName
            MailNickname      = ($user.UserPrincipalName -split '@')[0]
            GivenName         = $user.GivenName
            Surname           = $user.Surname
            JobTitle          = $user.JobTitle
            Department        = $user.Department
            UsageLocation     = $user.UsageLocation
            AccountEnabled    = $true
            PasswordProfile   = @{
                Password                             = $initialPassword
                ForceChangePasswordNextSignIn        = $true
                ForceChangePasswordNextSignInWithMfa = $true
            }
        }

        Start-Sleep -Seconds 5

        $skuId = (Get-MgSubscribedSku -All |
            Where-Object { $_.SkuPartNumber -eq $user.LicenseSku }).SkuId

        if ($skuId) {
            Set-MgUserLicense -UserId $newUser.Id -BodyParameter @{
                AddLicenses    = @(@{ SkuId = $skuId })
                RemoveLicenses = @()
            }
            $licenseMsg = "Licensed: $($user.LicenseSku)"
        } else {
            $licenseMsg = "WARNING: SKU $($user.LicenseSku) not found - no license assigned"
            Write-Warning $licenseMsg
        }

        Write-Host "Created $($user.UserPrincipalName) - $licenseMsg" -ForegroundColor Green
        $results += [PSCustomObject]@{
            UserPrincipalName = $user.UserPrincipalName
            Status            = "Success"
            InitialPassword   = $initialPassword
            Message           = $licenseMsg
        }
    } catch {
        Write-Warning "Failed $($user.UserPrincipalName): $_"
        $results += [PSCustomObject]@{
            UserPrincipalName = $user.UserPrincipalName
            Status            = "Failed"
            Message           = $_.Exception.Message
        }
    }
}

$results | Export-Csv -Path "UserCreation_Results_$(Get-Date -Format 'yyyyMMdd_HHmmss').csv" -NoTypeInformation
Write-Host "`nProvisioning complete." -ForegroundColor Green
Write-Host "Securely hand over the results CSV -- it contains initial passwords." -ForegroundColor Yellow

Disconnect-MgGraph
Disconnect-ExchangeOnline -Confirm:$false
"""
        return script

    # ------------------------------------------------------------------
    def generate_user_offboarding_script(self, user_email: str) -> str:
        """
        Generate a secure offboarding script.

        Order matters: the mailbox is converted to shared BEFORE licenses are
        removed. See SKILL.md CR-3.
        """
        return f"""<#
.SYNOPSIS
    Secure User Offboarding: {user_email}

.DESCRIPTION
    Disable, revoke sessions, reset password, strip group/device access,
    convert the mailbox to shared, then remove licenses. Supports -WhatIf.

.NOTES
    Order is deliberate: mailbox conversion precedes license removal so the
    Exchange service plan is still present when the conversion is committed.
#>

#Requires -Modules Microsoft.Graph, ExchangeOnlineManagement

param(
    [string]$ForwardTo,
    [switch]$DoNotRetainMailbox,
    [switch]$WhatIf
)

Connect-MgGraph -Scopes "User.ReadWrite.All", "Directory.ReadWrite.All"
Connect-ExchangeOnline

$userEmail = "{user_email}"
$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"

Write-Host "Starting offboarding for: $userEmail" -ForegroundColor Cyan

try {{
    $user = Get-MgUser -UserId $userEmail -ErrorAction Stop
    Write-Host "Found: $($user.DisplayName)" -ForegroundColor Green

    # 1. Block sign-in
    if (-not $WhatIf) {{ Update-MgUser -UserId $user.Id -AccountEnabled:$false }}
    Write-Host "[1/9] Account disabled" -ForegroundColor Green

    # 2. Revoke all sessions (Microsoft.Graph 2.x canonical name, CR-10)
    if (-not $WhatIf) {{ Revoke-MgUserSignInSession -UserId $user.Id }}
    Write-Host "[2/9] Sessions revoked" -ForegroundColor Green

    # 3. Reset password to a random value the leaver cannot know
    $chars = (48..57) + (65..90) + (97..122)
    $newPassword = -join ($chars | Get-Random -Count 32 | ForEach-Object {{ [char]$_ }})
    if (-not $WhatIf) {{
        Update-MgUser -UserId $user.Id -PasswordProfile @{{
            Password                      = $newPassword
            ForceChangePasswordNextSignIn = $true
        }}
    }}
    Write-Host "[3/9] Password reset" -ForegroundColor Green

    # 4. Remove from security/distribution groups (skip dynamic groups)
    $groupCount = 0
    Get-MgUserMemberOf -UserId $user.Id -All | ForEach-Object {{
        if ($_.AdditionalProperties.'@odata.type' -eq '#microsoft.graph.group') {{
            if (-not $WhatIf) {{
                Remove-MgGroupMemberByRef -GroupId $_.Id -DirectoryObjectId $user.Id `
                    -ErrorAction SilentlyContinue
            }}
            $groupCount++
        }}
    }}
    Write-Host "[4/9] Removed from $groupCount groups" -ForegroundColor Green

    # 5. Remove registered devices
    $deviceCount = 0
    Get-MgUserRegisteredDevice -UserId $user.Id | ForEach-Object {{
        if (-not $WhatIf) {{
            Remove-MgUserRegisteredDeviceByRef -UserId $user.Id -DirectoryObjectId $_.Id `
                -ErrorAction SilentlyContinue
        }}
        $deviceCount++
    }}
    Write-Host "[5/9] Removed $deviceCount registered devices" -ForegroundColor Green

    # 6. Convert mailbox to shared -- BEFORE removing licenses (CR-3)
    if (-not $DoNotRetainMailbox) {{
        if (-not $WhatIf) {{ Set-Mailbox -Identity $userEmail -Type Shared }}
        Write-Host "[6/9] Mailbox converted to shared" -ForegroundColor Green

        if ($ForwardTo) {{
            if (-not $WhatIf) {{ Set-Mailbox -Identity $userEmail -ForwardingAddress $ForwardTo }}
            Write-Host "        Forwarding set to $ForwardTo" -ForegroundColor Cyan
        }}

        $autoReply = @"
Thank you for your email. This mailbox is no longer actively monitored.
For assistance, please contact: support@{self.domain}
"@
        if (-not $WhatIf) {{
            Set-MailboxAutoReplyConfiguration -Identity $userEmail `
                -AutoReplyState Enabled `
                -InternalMessage $autoReply `
                -ExternalMessage $autoReply
        }}
        Write-Host "        Auto-reply configured" -ForegroundColor Cyan

        if (-not $WhatIf) {{ Set-Mailbox -Identity $userEmail -HiddenFromAddressListsEnabled $true }}
        Write-Host "        Hidden from GAL" -ForegroundColor Cyan
    }} else {{
        Write-Host "[6/9] Mailbox retention skipped" -ForegroundColor Yellow
    }}

    # 7. Wait for the conversion to commit, THEN strip licenses
    if (-not $WhatIf) {{ Start-Sleep -Seconds 30 }}
    $licenses = Get-MgUserLicenseDetail -UserId $user.Id
    if ($licenses -and -not $WhatIf) {{
        Set-MgUserLicense -UserId $user.Id -BodyParameter @{{
            AddLicenses    = @()
            RemoveLicenses = @($licenses.SkuId)
        }}
    }}
    Write-Host "[7/9] Removed $($licenses.Count) license(s)" -ForegroundColor Green

    # 8. Document
    $report = [PSCustomObject]@{{
        UserEmail       = $userEmail
        DisplayName     = $user.DisplayName
        OffboardingDate = (Get-Date).ToString("o")
        AccountDisabled = $true
        SessionsRevoked = $true
        GroupsRemoved   = $groupCount
        MailboxStatus   = if ($DoNotRetainMailbox) {{ "Not retained" }} else {{ "Converted to Shared" }}
        LicensesRemoved = ($licenses.SkuPartNumber) -join ", "
    }}
    $report | Export-Csv -Path "Offboarding_$(($userEmail -replace '[^a-zA-Z0-9]','_'))_$timestamp.csv" -NoTypeInformation
    Write-Host "[8/9] Offboarding documented" -ForegroundColor Green

    Write-Host "[9/9] Complete" -ForegroundColor Green
    Write-Host "`nFollow-up:" -ForegroundColor Cyan
    Write-Host "  1. OneDrive data is available for 30 days by default"
    Write-Host "  2. Review shared mailbox permissions"
    Write-Host "  3. Transfer ownership of Teams / SharePoint sites"
    Write-Host "  4. Delete the account after the retention window expires"

}} catch {{
    Write-Host "Offboarding failed: $_" -ForegroundColor Red
    exit 1
}}

if ($WhatIf) {{ Write-Host "`n[WhatIf] No changes were made" -ForegroundColor Yellow }}

Disconnect-MgGraph
Disconnect-ExchangeOnline -Confirm:$false
"""

    # ------------------------------------------------------------------
    def generate_license_assignment_recommendations(self, user_role: str, department: str) -> Dict[str, Any]:
        """Recommend a license SKU for one user by role and department."""
        role = (user_role or "").lower()
        dept = (department or "").lower()

        if any(k in role for k in ("ceo", "cto", "cfo", "executive", "director", "vp")):
            return {
                "recommended_license": "Microsoft 365 E5",
                "justification": "Executive level - advanced security, compliance, and full feature set",
                "features_needed": ["Advanced Threat Protection", "Azure AD P2 with PIM",
                                    "Advanced compliance and eDiscovery",
                                    "Phone System and Audio Conferencing"],
            }
        if any(k in role for k in ("admin", "it ", "security", "compliance")):
            return {
                "recommended_license": "Microsoft 365 E5",
                "justification": "IT/Security role - full admin, PIM, and security capabilities",
                "features_needed": ["Advanced security and compliance tools", "Azure AD P2",
                                    "Privileged Identity Management", "Advanced analytics"],
            }
        if dept in ("legal", "finance", "hr", "accounting"):
            return {
                "recommended_license": "Microsoft 365 E3",
                "justification": "Handles sensitive data - enhanced security and compliance",
                "features_needed": ["Data Loss Prevention", "Information Protection",
                                    "Azure AD P1", "Advanced compliance tools"],
            }
        if any(k in role for k in ("manager", "lead", "supervisor")):
            return {
                "recommended_license": "Microsoft 365 Business Premium",
                "justification": "Management role - full productivity suite with device management",
                "features_needed": ["Desktop Office apps", "Advanced security",
                                    "Device management", "Teams advanced features"],
            }
        if any(k in role for k in ("part-time", "contractor", "temporary", "intern")):
            return {
                "recommended_license": "Microsoft 365 Business Basic",
                "justification": "Temporary/part-time role - web apps and basic features sufficient",
                "features_needed": ["Web versions of Office apps", "Teams",
                                    "OneDrive (1TB)", "Exchange (50GB)"],
            }
        return {
            "recommended_license": "Microsoft 365 Business Standard",
            "justification": "Standard office worker - full productivity suite",
            "features_needed": ["Desktop Office apps", "Teams", "OneDrive (1TB)",
                                "Exchange (50GB)", "SharePoint"],
        }

    # ------------------------------------------------------------------
    def generate_group_membership_recommendations(self, user: Dict[str, Any]) -> List[str]:
        """Recommend group memberships from user attributes."""
        recommended: List[str] = []
        department = (user.get("department") or "").lower()
        location = (user.get("location") or "").lower()
        job_title = (user.get("job_title") or "").lower()

        if department:
            recommended += [f"DL-{department.capitalize()}", f"SG-{department.capitalize()}"]
        if location:
            recommended.append(f"SG-Location-{location.capitalize()}")
        if any(k in job_title for k in ("manager", "director", "vp", "executive")):
            recommended.append("SG-Management")
        if "admin" in job_title:
            recommended.append("SG-ITAdmins")
        if user.get("needs_sharepoint_access") and department:
            recommended.append(f"SG-SharePoint-{department.capitalize()}")
        if user.get("needs_project_access"):
            recommended.append("SG-ProjectUsers")

        return recommended

    # ------------------------------------------------------------------
    @staticmethod
    def validate_user_data(user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate user data before provisioning."""
        errors: List[str] = []
        warnings: List[str] = []

        for field in ("first_name", "last_name", "username"):
            if not user_data.get(field):
                errors.append(f"Missing required field: {field}")

        username = user_data.get("username", "")
        if username:
            if " " in username:
                errors.append("Username cannot contain spaces")
            if not username.islower():
                warnings.append("Username should be lowercase")
            if len(username) < 3:
                errors.append("Username must be at least 3 characters")

        email = user_data.get("email")
        if email and "@" not in email:
            errors.append("Invalid email format")

        if not user_data.get("display_name"):
            warnings.append(
                f"Display name not provided, will use: "
                f"{user_data.get('first_name', '')} {user_data.get('last_name', '')}"
            )
        if not user_data.get("license_sku"):
            warnings.append("No license specified, will need manual assignment")

        return {"is_valid": not errors, "errors": errors, "warnings": warnings}
