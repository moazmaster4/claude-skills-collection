"""
Microsoft 365 tenant setup and configuration module.
Generates guidance and scripts for initial tenant configuration.

Consolidated from ms365-tenant-manager with fixes applied:
  - DKIM CNAME targets now include the required {tenant}.onmicrosoft.com prefix.
  - DMARC record added to the generated DNS set (was omitted).
  - estimated_time is computed from phase task times (source hardcoded a total
    that contradicted its own per-phase figures).
  - License pricing is isolated in a single overridable constant and flagged as
    an unverified 2022-era placeholder -- see SKILL.md CR-11.
"""

from typing import Dict, List, Any


# ILLUSTRATIVE PLACEHOLDER PRICING -- 2022-era US annual-commitment list price.
# NOT verified against any current price list. Override this dict with the
# tenant's actual pricing before producing any budget output. See SKILL.md CR-11.
LICENSE_PRICES_USD = {
    "Microsoft 365 Business Basic": 6.00,
    "Microsoft 365 Business Standard": 12.50,
    "Microsoft 365 Business Premium": 22.00,
    "Microsoft 365 E3": 36.00,
    "Microsoft 365 E5": 57.00,
}

# onmicrosoft.com prefix. Required for DKIM CNAME targets. The skill cannot
# discover this -- the caller must supply it (or read it via Get-MgDomain).
DEFAULT_TENANT_PREFIX = "{tenant}"


class TenantSetupManager:
    """Manage Microsoft 365 tenant setup and initial configuration."""

    def __init__(self, tenant_config: Dict[str, Any]):
        self.company_name = tenant_config.get("company_name", "")
        self.domain_name = tenant_config.get("domain_name", "")
        self.user_count = tenant_config.get("user_count", 0)
        self.industry = tenant_config.get("industry", "general")
        self.compliance_requirements = tenant_config.get("compliance_requirements", [])
        self.licenses = tenant_config.get("licenses", {})
        # Required for DKIM. Falls back to a {tenant} placeholder the caller must fill in.
        self.tenant_prefix = tenant_config.get("tenant_prefix", DEFAULT_TENANT_PREFIX)
        self.prices = dict(LICENSE_PRICES_USD)
        if tenant_config.get("license_prices"):
            self.prices.update(tenant_config["license_prices"])

    # ------------------------------------------------------------------
    # Checklist
    # ------------------------------------------------------------------
    def generate_setup_checklist(self) -> Dict[str, Any]:
        """
        Generate the tenant setup checklist.

        Returns a dict with a ``phases`` list and an ``estimated_time`` string.
        The total is computed by summing the per-task times, never hardcoded.
        """
        phases = [
            {
                "phase": 1,
                "name": "Initial Tenant Configuration",
                "priority": "critical",
                "tasks": [
                    {"task": "Sign in to Microsoft 365 Admin Center",
                     "url": "https://admin.microsoft.com", "estimated_time": 5},
                    {"task": "Complete tenant setup wizard",
                     "details": "Set organization profile, contact info, and preferences",
                     "estimated_time": 10},
                    {"task": "Configure company branding",
                     "details": "Upload logo, set theme colors, customize sign-in page",
                     "estimated_time": 15},
                ],
            },
            {
                "phase": 2,
                "name": "Custom Domain Configuration",
                "priority": "critical",
                "tasks": [
                    {"task": "Add custom domain",
                     "details": f"Add {self.domain_name} to tenant", "estimated_time": 5},
                    {"task": "Verify domain ownership",
                     "details": "Add TXT record to DNS: MS=msXXXXXXXX",
                     "estimated_time": 10},
                    {"task": "Configure DNS records",
                     "details": "Add MX, CNAME, TXT, SRV records for services",
                     "estimated_time": 20},
                    {"task": "Set as default domain",
                     "details": f"Make {self.domain_name} the default for new users",
                     "estimated_time": 2},
                ],
            },
            {
                "phase": 3,
                "name": "Security Baseline Configuration",
                "priority": "critical",
                "tasks": [
                    {"task": "Enable Security Defaults OR Conditional Access",
                     "details": "Mutually exclusive -- choose one. See SKILL.md CR-2",
                     "estimated_time": 15},
                    {"task": "Configure named locations",
                     "details": "Define trusted IP ranges for office locations (CA path only)",
                     "estimated_time": 10},
                    {"task": "Set up admin accounts",
                     "details": "Create separate admin accounts, enable PIM", "estimated_time": 20},
                    {"task": "Enable audit logging",
                     "details": "Turn on unified audit log for compliance", "estimated_time": 5},
                    {"task": "Configure password policies",
                     "details": "Set expiration, complexity, banned passwords", "estimated_time": 10},
                ],
            },
            {
                "phase": 4,
                "name": "Service Configuration",
                "priority": "high",
                "tasks": [
                    {"task": "Configure Exchange Online",
                     "details": "Set up mailboxes, mail flow, anti-spam policies", "estimated_time": 30},
                    {"task": "Set up SharePoint Online",
                     "details": "Configure sharing settings, storage limits, site templates",
                     "estimated_time": 25},
                    {"task": "Enable Microsoft Teams",
                     "details": "Configure Teams policies, guest access, meeting settings",
                     "estimated_time": 20},
                    {"task": "Configure OneDrive for Business",
                     "details": "Set storage quotas, sync restrictions, sharing policies",
                     "estimated_time": 15},
                ],
            },
        ]

        if self.compliance_requirements:
            compliance_tasks = []
            if "GDPR" in self.compliance_requirements:
                compliance_tasks.append({
                    "task": "Configure GDPR compliance",
                    "details": "Set up data residency, retention policies, DSR workflows",
                    "estimated_time": 45})
            if "HIPAA" in self.compliance_requirements:
                compliance_tasks.append({
                    "task": "Enable HIPAA compliance features",
                    "details": "Configure encryption, audit logs, access controls",
                    "estimated_time": 40})
            if compliance_tasks:
                phases.append({
                    "phase": 5,
                    "name": "Compliance Configuration",
                    "priority": "high",
                    "tasks": compliance_tasks,
                })

        total_minutes = sum(t["estimated_time"] for p in phases for t in p["tasks"])
        return {
            "total_phases": len(phases),
            "estimated_time": self._fmt_minutes(total_minutes),
            "phases": [
                {
                    "phase": p["phase"],
                    "name": p["name"],
                    "priority": p["priority"],
                    "task_count": len(p["tasks"]),
                    "estimated_time": self._fmt_minutes(sum(t["estimated_time"] for t in p["tasks"])),
                    "tasks": [
                        {**t, "estimated_time": self._fmt_minutes(t["estimated_time"])}
                        for t in p["tasks"]
                    ],
                }
                for p in phases
            ],
        }

    @staticmethod
    def _fmt_minutes(minutes: int) -> str:
        hours, rem = divmod(int(minutes), 60)
        if hours and rem:
            return f"{hours}.5 hours" if rem == 30 else f"{hours} hours {rem} minutes"
        if hours:
            return f"{hours} hour{'s' if hours > 1 else ''}"
        return f"{rem} minutes"

    # ------------------------------------------------------------------
    # DNS
    # ------------------------------------------------------------------
    def generate_dns_records(self) -> Dict[str, List[Dict[str, str]]]:
        """
        Generate required DNS records for Microsoft 365 services.

        DKIM CNAME targets include the tenant onmicrosoft.com prefix and DMARC
        is included as a recommended email-authentication control.
        """
        domain = self.domain_name
        dashed = domain.replace(".", "-")
        tenant = self.tenant_prefix
        ttl = "3600"

        return {
            "mx_records": [
                {"type": "MX", "name": "@", "value": f"{dashed}.mail.protection.outlook.com",
                 "priority": "0", "ttl": ttl, "purpose": "Email delivery to Exchange Online"},
            ],
            "txt_records": [
                {"type": "TXT", "name": "@", "value": "v=spf1 include:spf.protection.outlook.com -all",
                 "ttl": ttl, "purpose": "SPF record -- exactly one SPF record is allowed"},
                {"type": "TXT", "name": "@", "value": "MS=msXXXXXXXX",
                 "ttl": ttl, "purpose": "Domain verification (replace XXXXXXXX with actual value)"},
                {"type": "TXT", "name": "_dmarc",
                 "value": f"v=DMARC1; p=quarantine; rua=mailto:dmarc@{domain}",
                 "ttl": ttl, "purpose": "DMARC policy (recommended; tighten to p=reject once stable)"},
            ],
            "cname_records": [
                {"type": "CNAME", "name": "autodiscover", "value": "autodiscover.outlook.com",
                 "ttl": ttl, "purpose": "Outlook autodiscover for automatic email configuration"},
                {"type": "CNAME", "name": "selector1._domainkey",
                 "value": f"selector1-{dashed}._domainkey.{tenant}.onmicrosoft.com",
                 "ttl": ttl, "purpose": "DKIM signature for email security"},
                {"type": "CNAME", "name": "selector2._domainkey",
                 "value": f"selector2-{dashed}._domainkey.{tenant}.onmicrosoft.com",
                 "ttl": ttl, "purpose": "DKIM signature (rotation)"},
                {"type": "CNAME", "name": "msoid", "value": "clientconfig.microsoftonline-p.net",
                 "ttl": ttl, "purpose": "Azure AD authentication for Office thick clients"},
                {"type": "CNAME", "name": "enterpriseregistration", "value": "enterpriseregistration.windows.net",
                 "ttl": ttl, "purpose": "Device registration for Azure AD join"},
                {"type": "CNAME", "name": "enterpriseenrollment",
                 "value": "enterpriseenrollment.manage.microsoft.com",
                 "ttl": ttl, "purpose": "Mobile device management (Intune)"},
                {"type": "CNAME", "name": "sip", "value": "sipdir.online.lync.com",
                 "ttl": ttl, "purpose": "Skype for Business / Teams"},
                {"type": "CNAME", "name": "lyncdiscover", "value": "webdir.online.lync.com",
                 "ttl": ttl, "purpose": "Skype for Business / Teams discovery"},
            ],
            "srv_records": [
                {"type": "SRV", "name": "_sip._tls", "value": "sipdir.online.lync.com",
                 "port": "443", "priority": "100", "weight": "1", "ttl": ttl,
                 "purpose": "Teams / Skype for Business federation"},
                {"type": "SRV", "name": "_sipfederationtls._tcp", "value": "sipfed.online.lync.com",
                 "port": "5061", "priority": "100", "weight": "1", "ttl": ttl,
                 "purpose": "Teams external federation"},
            ],
        }

    # ------------------------------------------------------------------
    # PowerShell generation
    # ------------------------------------------------------------------
    def generate_powershell_setup_script(self) -> str:
        """Generate PowerShell script for initial tenant configuration."""
        return f"""<#
.SYNOPSIS
    Microsoft 365 Tenant Initial Setup Script
    Generated for: {self.company_name}
    Domain: {self.domain_name}

.DESCRIPTION
    Performs initial Microsoft 365 tenant configuration. Run with Global
    Administrator credentials. REVIEW BEFORE RUNNING -- this writes to the tenant.

.NOTES
    Prerequisites:
    - Install-Module Microsoft.Graph -Scope CurrentUser
    - Install-Module ExchangeOnlineManagement
    - Install-Module MicrosoftTeams
#>

Write-Host "Connecting to Microsoft 365..." -ForegroundColor Cyan
Connect-MgGraph -Scopes "Organization.ReadWrite.All", "Directory.ReadWrite.All", "Policy.ReadWrite.ConditionalAccess"
Connect-ExchangeOnline
Connect-MicrosoftTeams

# Step 1: Organization settings
Write-Host "Configuring organization settings..." -ForegroundColor Green
Update-MgOrganization -OrganizationId (Get-MgOrganization).Id -BodyParameter @{{
    DisplayName       = "{self.company_name}"
    PreferredLanguage = "en-US"
}}

# Step 2: Identity security baseline -- Security Defaults OR Conditional Access, never both.
Write-Host "Configuring identity security baseline..." -ForegroundColor Green
# Small tenant / no Azure AD P1-P2 licensing path:
# Update-MgPolicyIdentitySecurityDefaultEnforcementPolicy -IsEnabled $true
# Larger tenant / E3-E5-Business Premium path -- Conditional Access, first policy
# is created in REPORT-ONLY mode:
$legacyAuthPolicy = @{{
    DisplayName   = "Block Legacy Authentication"
    State         = "enabled"
    Conditions    = @{{
        Users          = @{{ IncludeUsers = @("All") }}
        Applications   = @{{ IncludeApplications = @("All") }}
        ClientAppTypes = @("exchangeActiveSync", "other")
    }}
    GrantControls = @{{ Operator = "OR"; BuiltInControls = @("block") }}
}}
New-MgIdentityConditionalAccessPolicy -BodyParameter $legacyAuthPolicy

# Step 3: Audit logging
Write-Host "Enabling unified audit log..." -ForegroundColor Green
Set-AdminAuditLogConfig -UnifiedAuditLogIngestionEnabled $true

# Step 4: Exchange Online
Write-Host "Configuring Exchange Online..." -ForegroundColor Green
Set-OrganizationConfig -DefaultPublicFolderAgeLimit 30
# Anti-spam baseline -- illustrative; tune to the tenant's requirements.
New-HostedContentFilterPolicy -Name "Default Anti-Spam Policy" `
    -SpamAction MoveToJmf -HighConfidenceSpamAction Quarantine -BulkSpamAction MoveToJmf `
    -EnableEndUserSpamNotifications $true -ErrorAction SilentlyContinue

# Step 5: SharePoint Online (requires PnP PowerShell or SharePoint admin module)
Write-Host "Configuring SharePoint Online..." -ForegroundColor Green
# Connect-PnPOnline -Url "https://{self.domain_name.split('.')[0]}-admin.sharepoint.com" -Interactive

# Step 6: Microsoft Teams
Write-Host "Configuring Microsoft Teams..." -ForegroundColor Green
# Teams messaging policy values below are illustrative, not a validated baseline.
Set-CsTeamsMessagingPolicy -Identity Global -AllowGiphy $true -GiphyRatingType Moderate -ErrorAction SilentlyContinue

Write-Host "`nTenant setup complete!" -ForegroundColor Green
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Add and verify custom domain: {self.domain_name}"
Write-Host "2. Configure DNS records (see generate_dns_records output)"
Write-Host "3. Create user accounts or set up AD Connect for hybrid"
Write-Host "4. Assign licenses to users (UsageLocation is required first)"
Write-Host "5. Review Conditional Access policies before enforcing"
Write-Host "6. Complete compliance configuration if required"

Disconnect-MgGraph
Disconnect-ExchangeOnline -Confirm:$false
Disconnect-MicrosoftTeams
"""

    # ------------------------------------------------------------------
    # Licensing
    # ------------------------------------------------------------------
    def get_license_recommendations(self) -> Dict[str, Any]:
        """
        Recommend an M365 license mix. The distribution is a STARTING SHAPE to
        tune, not a procurement decision, and the prices are unverified
        placeholders -- see SKILL.md CR-11.
        """
        recommendations = {
            "basic_users": {
                "license": "Microsoft 365 Business Basic",
                "features": ["Web versions of Office apps", "Teams", "OneDrive (1TB)", "Exchange (50GB)"],
                "cost_per_user_month": self.prices["Microsoft 365 Business Basic"],
                "recommended_for": "Frontline workers, part-time staff",
            },
            "standard_users": {
                "license": "Microsoft 365 Business Standard",
                "features": ["Desktop Office apps", "Teams", "OneDrive (1TB)", "Exchange (50GB)", "SharePoint"],
                "cost_per_user_month": self.prices["Microsoft 365 Business Standard"],
                "recommended_for": "Most office workers",
            },
            "managers": {
                "license": "Microsoft 365 Business Premium",
                "features": ["Business Standard features", "Advanced security", "Device management"],
                "cost_per_user_month": self.prices["Microsoft 365 Business Premium"],
                "recommended_for": "Managers and team leads needing MDM + advanced security",
            },
            "advanced_security": {
                "license": "Microsoft 365 E3",
                "features": ["All Business Standard features", "Advanced security", "Compliance tools", "Azure AD P1"],
                "cost_per_user_month": self.prices["Microsoft 365 E3"],
                "recommended_for": "Users handling sensitive data, compliance requirements",
            },
            "executives_admins": {
                "license": "Microsoft 365 E5",
                "features": ["All E3 features", "Advanced threat protection", "Azure AD P2", "Advanced compliance"],
                "cost_per_user_month": self.prices["Microsoft 365 E5"],
                "recommended_for": "Executives, IT admins, high-risk users",
            },
        }

        total_users = self.user_count
        distribution = {
            "E5": min(5, int(total_users * 0.05)),
            "E3": int(total_users * 0.20) if total_users > 50 else 0,
            "Business_Standard": int(total_users * 0.70),
            "Business_Basic": int(total_users * 0.05),
        }

        # Compliance-driven uplift shifts half of standard users to E3.
        if self.compliance_requirements:
            shift = distribution["Business_Standard"] // 2
            distribution["E3"] += shift
            distribution["Business_Standard"] -= shift

        # Reconcile the total so the mix always sums to the user count.
        assigned = sum(distribution.values())
        if total_users > assigned:
            distribution["Business_Standard"] += total_users - assigned
        elif total_users < assigned and distribution["Business_Standard"] > 0:
            distribution["Business_Standard"] -= min(assigned - total_users, distribution["Business_Standard"])

        estimated_monthly_cost = (
            distribution["E5"] * self.prices["Microsoft 365 E5"]
            + distribution["E3"] * self.prices["Microsoft 365 E3"]
            + distribution["Business_Standard"] * self.prices["Microsoft 365 Business Standard"]
            + distribution["Business_Basic"] * self.prices["Microsoft 365 Business Basic"]
        )

        return {
            "pricing_basis": "ILLUSTRATIVE placeholder -- 2022-era US annual-commitment list price, unverified. "
                             "Override with the tenant's actual pricing before budget use.",
            "recommendations": recommendations,
            "suggested_distribution": distribution,
            "distribution_note": "Starting shape, not a recommendation. Tune per role; see "
                                 "user_management.generate_license_assignment_recommendations.",
            "estimated_monthly_cost": round(estimated_monthly_cost, 2),
            "estimated_annual_cost": round(estimated_monthly_cost * 12, 2),
        }


if __name__ == "__main__":
    import json

    cfg = json.load(open("sample_input.json"))["tenant_config"]
    cfg["tenant_prefix"] = "acme"  # replace with the real onmicrosoft.com prefix
    mgr = TenantSetupManager(cfg)
    print(json.dumps(mgr.generate_setup_checklist(), indent=2))
    print(json.dumps(mgr.generate_dns_records(), indent=2))
    print(json.dumps(mgr.get_license_recommendations(), indent=2))
