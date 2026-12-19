---
name: cloud-security-audit
description: "Use when auditing cloud infrastructure for security misconfigurations: IAM privilege escalation paths, public S3/storage exposure, open security group rules, missing encryption, or IaC security gaps. Triggers: 'check this IAM policy for privilege escalation', 'is this S3 bucket public', 'audit our security groups', 'review this Terraform plan before apply', 'cloud posture assessment', 'CSPM'. Covers AWS with MITRE ATT&CK mapping; Azure/GCP as a manual review matrix."
version: 2.0.0
metadata:
  source_skill: cloud-security
  domain: engineering
  languages: [bash, python3, json, hcl]
  output_format: json | text report
---

# Cloud Security Audit

Cloud security posture management (CSPM): systematically checking cloud
configurations for misconfigurations that create exploitable attack surface —
IAM privilege escalation paths, storage public exposure, network
over-permissioning, and infrastructure-as-code defects.

This is **not** incident response for an active compromise (see
`incident-response`) and **not** application vulnerability scanning (see
`security-pen-testing`). This skill prevents exploitation; those skills react
to it.

---

## When to use

- A policy, bucket configuration, or security group JSON needs a misconfiguration review.
- Before deploying infrastructure: validating a Terraform/CloudFormation plan or template.
- A periodic posture sweep of production identities, storage, and network rules.
- Triaging "is this resource actually public?" before escalating to incident response.
- Building a CI/CD security gate that blocks misconfigured resources from reaching production.

**When not to use:** active compromise triage (`incident-response`), hunting
attacker behaviour in logs (`threat-detection`), offensive exploitation
(`security-pen-testing`, `red-team`).

### Prerequisites

Read access to IAM policy documents, bucket configurations, and security group
rules as JSON. Exported snapshots are sufficient — the tool does not call cloud
APIs. For continuous monitoring, wire the same check logic into AWS Config,
Azure Policy, or GCP Security Command Center.

---

## Modes / Frameworks

All modes and matrices originate from the `cloud-security` skill
(`scripts/cloud_posture_check.py` + `references/cspm-checks.md`), reconciled and
repaired as listed under **Conflict Resolutions**.

| Mode (`--check`) | Purpose | Provider |
|---|---|---|
| `privilege-escalation` (alias `iam`) | IAM privilege escalation paths, wildcards, dangerous action combos | AWS |
| `data-exfil` | Data exfiltration and log-tampering actions; severity rises on wildcard resources | AWS |
| `public-exposure` | `Principal: "*"` in Allow statements | AWS |
| `s3` | Bucket ACL, public access block, bucket policy principal, encryption, versioning, access logging | AWS |
| `sg` | Inbound rules exposing admin/db ports or all traffic to `0.0.0.0/0` / `::/0` | AWS |
| `all` | Runs every mode above against the input | AWS |

A JSON **array** on input is analysed element-wise — this is what
`terraform show -json <plan> | jq '[.resource_changes[].change.after]'`
produces, so plan-level review works directly.

**Manual Review mode (Azure / GCP):** the tool has no Azure or GCP support. Use
the Azure and GCP matrices in `references/cspm-checks.md` as a review checklist
against exported RBAC assignments, storage container properties, NSG rules, IAM
bindings, and firewall rules. Passing Azure/GCP JSON to the tool produces no
S3/SG findings.

### Severity modifiers

- `--severity-modifier internet-facing` — use when the resource is directly internet-reachable (load balancer, API gateway, public EC2, DMZ).
- `--severity-modifier regulated-data` — use when the resource holds PCI, HIPAA, or GDPR-regulated data.

Each bumps every finding one severity band, capped at Critical. Both have
identical effect; they exist to record *why* a finding was escalated.

---

## Conflict Resolutions

Contradictions found inside the source skill, and how each was settled. These
are the decision rules the tool now implements.

1. **`--check iam` did not exist.** The SKILL.md documented `--check iam`
   everywhere, but the tool's only valid value was `privilege-escalation`, so
   every documented IAM command failed.
   *Resolution:* `iam` is now an accepted **alias** of `privilege-escalation*;
   the canonical name is `privilege-escalation`. *(High confidence — verified
   against argparse choices and by execution.)*

2. **Public access block severity: docs said High, code said Critical.**
   *Resolution — both are conditionally true:* an explicitly disabled flag
   (`false`) is an active decision to weaken the preventive control →
   **Critical**; a merely absent flag is an unknown posture → **High**. This
   matches `references/cspm-checks.md`, which splits the same way.

3. **`--check all` produced false Critical findings on IAM policies.** The S3/SG
   modules flagged every absent hardening key regardless of input type, so a
   clean least-privilege IAM policy exited 2 with a spurious "public access
   block not fully enabled". *Resolution:* both modules are now gated on input
   shape — S3 findings require bucket-config keys or a bucket policy (has
   `Principal` + S3 actions/resources), SG findings require `IpPermissions` /
   `ingress`. *(High confidence — reproduced before, verified fixed after.)*

4. **Workflow 3 crashed on Terraform plan input.** `terraform show -json | jq
   '[...]'` yields a JSON array; the tool called `.get()` on a list and raised
   `AttributeError`. *Resolution:* arrays are analysed element-wise; non-dict
   elements are skipped with a `skipped` note instead of crashing.
   *(High confidence — reproduced and verified fixed.)*

5. **Access logging: unimplemented and mis-severed.** The S3 module's docstring
   claimed an access-logging check at High severity; no such code existed, and
   `references/cspm-checks.md` rated it Low. *Resolution:* implemented at
   **Low** per the reference matrix — the missing audit trail matters for
   incident reconstruction but does not itself create exposure.

6. **Bucket ACL was documented but never checked.** Both docs rated
   `public-read-write` Critical and `public-read`/`authenticated-read` High; the
   tool never inspected the ACL field. *Resolution:* ACL check implemented with
   exactly those severities. *(High confidence.)*

7. **IAM severity table was wrong about wildcards.** It rated individual
   privilege-escalation actions on a wildcard resource as High; the code rates
   them **Critical** there. *Resolution:* Critical on wildcard resource, High
   otherwise — the effective grant is unrestricted either way.

8. **MITRE mappings diverged between code and docs.** *Resolutions:*
   - Escalation combos: `T1548` → **T1078.004** (Valid Accounts: Cloud Accounts), matching both docs. T1548 is an OS elevation-control family and does not describe cloud IAM escalation.
   - SSH/RDP exposure: `T1133` → **T1110** (Brute Force), matching the reference — exposed SSH/RDP are attacked by credential brute force. T1133 (External Remote Services) remains valid when describing the *exposure vector* rather than the attack; report whichever lens the audience needs.
   - Missing at-rest encryption: `T1022` → **T1530**. T1022 ("Data Encrypted") describes encrypting exfiltrated data, not missing encryption; T1530 (Data from Cloud Storage) is consistent with the rest of the S3 module.

9. **Azure/GCP "Partial" coverage implied tooling that does not exist.**
   *Resolution:* the coverage matrix now states tooling is AWS-only and
   Azure/GCP are a manual matrix. *(High confidence — the tool gates S3/SG to
   `--provider aws` and its IAM analysis parses AWS `Action:` fields.)*

10. **Piping via `-` was documented but unimplemented.** Every CLI-pipe example
    passed `-` as the input file; the tool tried to `open("-")` and failed.
    *Resolution:* `-` now reads JSON from stdin. *(High confidence — reproduced
    and verified fixed.)*

---

## Step-by-Step Procedure

### 1. Scope and export

Decide what is in scope (identity, storage, network, IaC) and export the
configuration as JSON. Exported snapshots, `aws` CLI output, or Terraform plan
JSON all work.

```bash
# IAM policy document
aws iam get-policy-version --policy-arn arn:aws:iam::123456789012:policy/MyPolicy \
  --version-id v1 | jq '.PolicyVersion.Document' > policy.json

# S3 bucket configuration
aws s3api get-bucket-acl --bucket my-bucket > bucket.json
aws s3api get-public-access-block --bucket my-bucket >> bucket.json

# Security group
aws ec2 describe-security-groups --group-ids sg-123456 | \
  jq '.SecurityGroups[0]' > sg.json

# Terraform plan (produces the JSON array the tool analyses element-wise)
terraform show -json tfplan | \
  jq '[.resource_changes[].change.after | select(. != null)]' > resources.json
```

### 2. Run the check

```bash
python3 scripts/cloud_posture_check.py policy.json --check iam --json
python3 scripts/cloud_posture_check.py bucket.json --check s3 \
  --severity-modifier regulated-data --json
python3 scripts/cloud_posture_check.py sg.json --check sg \
  --severity-modifier internet-facing --json
python3 scripts/cloud_posture_check.py resources.json --check all --json
```

Pipe from the CLI instead of writing a file:

```bash
aws iam get-policy-version --policy-arn ARN --version-id v1 | \
  jq '.PolicyVersion.Document' | \
  python3 scripts/cloud_posture_check.py - --check iam --json
```

### 3. Read the exit code

| Code | Meaning | Required action |
|---|---|---|
| 0 | No high/critical findings | No action required |
| 1 | High findings present | Remediate within 24 hours |
| 2 | Critical findings present | Remediate now; escalate to `incident-response` if exploitation is active |

### 4. Triage findings, then remediate the root cause

For every Critical/High finding, capture **why the permission or rule was
granted** before changing it. Removing a permission without documenting its
business justification leads to silent re-addition. The tool's
`recommendation` field gives the least-privilege fix; the matrices below give
the rationale.

### 5. Re-verify

Re-run the check after remediation to confirm exit 0 or a reduced finding count.

---

## Check Matrices

### IAM privilege escalation (mode: `privilege-escalation`)

| Pattern | Severity | MITRE | Tool-detected |
|---|---|---|---|
| Full admin wildcard (`Action: *` + `Resource: *`) | Critical | T1078.004 | yes |
| Service wildcard (`iam:*`, `s3:*`, `ec2:*`) | Critical | T1078.004 | yes |
| `iam:PassRole` + `lambda:CreateFunction` | Critical | T1078.004 | yes |
| `iam:PassRole` + `lambda:InvokeFunction` | Critical | T1078.004 | yes |
| `iam:PassRole` + `ec2:RunInstances` | Critical | T1078.004 | yes |
| `iam:PassRole` + `cloudformation:CreateStack` | Critical | T1078.004 | yes |
| `iam:PassRole` + `glue:CreateDevEndpoint` | Critical | T1078.004 | yes |
| `iam:CreatePolicyVersion` + `iam:SetDefaultPolicyVersion` | Critical | T1078.004 | yes |
| Individual priv-esc action on `Resource: *` | Critical | T1098 | yes |
| Individual priv-esc action on scoped resource | High | T1098 | yes |
| `iam:AttachUserPolicy` (can attach AdministratorAccess) | High | T1098 | yes |
| `iam:PutUserPolicy` (can inject wildcard inline policy) | High | T1098 | yes |
| `ssm:StartSession` (interactive instance access) | High | T1098 | yes |
| `Principal: "*"` in Allow statement | Critical | T1190 | yes (mode `public-exposure`) |

Known escalation paths that need **manual** review (they span statements or
depend on effective-permission scope, which a per-statement linter cannot
evaluate): self-attach (`iam:AttachUserPolicy` + `sts:GetCallerIdentity`,
T1484.001), inline self-escalation (`iam:PutUserPolicy` +
`sts:GetCallerIdentity`, T1484.001), policy version backdoor
(`iam:CreatePolicyVersion` + `iam:ListPolicies`, T1484.001), credential
harvesting (`iam:CreateAccessKey` + `iam:ListUsers`, T1098.001), group
membership escalation (`iam:AddUserToGroup` + `iam:ListGroups`, T1098),
password reset (`iam:UpdateLoginProfile` + `iam:ListUsers`, T1098).

### S3 (mode: `s3`)

| Check | Condition | Severity |
|---|---|---|
| Bucket ACL | `public-read-write` | Critical |
| Bucket ACL | `public-read` / `authenticated-read` | High |
| Bucket policy | `Principal: "*"` with Allow | Critical |
| Public access block | any of the four flags explicitly `false` | Critical |
| Public access block | any of the four flags absent | High |
| Encryption | no SSE configuration | High |
| Encryption | algorithm outside {AES256, aws:kms, aws:kms:dsse} | Medium |
| Versioning | disabled / absent | Medium |
| Access logging | absent | Low |

All four Block Public Access settings (BlockPublicAcls, IgnorePublicAcls,
BlockPublicPolicy, RestrictPublicBuckets) must be enabled at **both** bucket and
account level — bucket-level settings override account-level ones.

Baseline hardening:

```json
{
  "PublicAccessBlockConfiguration": {
    "BlockPublicAcls": true,
    "IgnorePublicAcls": true,
    "BlockPublicPolicy": true,
    "RestrictPublicBuckets": true
  },
  "ServerSideEncryptionConfiguration": {
    "Rules": [{
      "ApplyServerSideEncryptionByDefault": { "SSEAlgorithm": "aws:kms" },
      "BucketKeyEnabled": true
    }]
  },
  "ACL": "private"
}
```

### Security groups (mode: `sg`)

| Port | Service | Severity | Remediation |
|---|---|---|---|
| 22 | SSH | Critical | Restrict to VPN CIDR or use Systems Manager Session Manager |
| 3389 | RDP | Critical | Restrict to VPN CIDR or use AWS Fleet Manager |
| 0–65535 (protocol -1) | All traffic | Critical | Remove rule; allow only required ports |
| 1433 / 3306 / 5432 / 27017 / 6379 / 9200 | MSSQL / MySQL / PostgreSQL / MongoDB / Redis / Elasticsearch | High | Move to private subnet; allow from app-tier SG only |
| any other port open to internet | — | High | Restrict to the CIDRs that need it |

### IaC

Run `--check all` on `terraform show -json <plan>` output (element-wise) as a PR
gate. Resource-level review also applies to CloudFormation templates,
Kubernetes manifests, and Helm charts via the matrices in
`references/cspm-checks.md`.

```hcl
# BAD: generates Critical findings
resource "aws_iam_policy" "bad_policy" {
  policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = "*", Resource = "*" }]
  })
}

# GOOD: least privilege
resource "aws_iam_policy" "good_policy" {
  policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["s3:GetObject", "s3:PutObject"]
      Resource = "arn:aws:s3:::my-specific-bucket/*"
    }]
  })
}
```

---

## Output Format

With `--json` (or `-o file`), the tool emits one object per run:

```json
{
  "source": "policy.json",
  "check_mode": "privilege-escalation",
  "provider": "aws",
  "severity_modifier": "none",
  "timestamp_utc": "2026-09-17T00:00:00Z",
  "summary": {
    "total_statements": 1, "total_findings": 2,
    "critical": 1, "high": 1, "medium": 0, "low": 0,
    "checks_run": ["privilege-escalation", "data-exfil", "public-exposure", "s3", "sg"]
  },
  "findings": [
    {
      "finding_id": "POLICY_JSON-S01-COMBO-001",
      "category": "privilege-escalation",
      "severity": "critical",
      "title": "Escalation Combo: PassRole + Lambda CreateFunction",
      "description": "Attacker can create a Lambda function that assumes a privileged role",
      "affected_actions": ["iam:PassRole", "lambda:CreateFunction"],
      "affected_resource": "*",
      "recommendation": "Remove or scope one of the combo actions...",
      "mitre_technique": "T1078.004"
    }
  ]
}
```

Without `--json`, a text report prints to stdout with the same fields. When a
module is skipped because the input is not the right shape, `summary.skipped`
records why and no findings are emitted for it.

---

## Anti-Patterns

1. **Analysing actions in isolation.** `iam:PassRole` alone is not critical;
   `iam:PassRole` + `lambda:CreateFunction` is a confirmed escalation path. Read
   the whole statement, and the whole policy.
2. **Enabling only bucket-level public access block.** Bucket-level settings
   override account-level ones; both layers must be configured.
3. **Skipping `--severity-modifier internet-facing` on public resources.** A
   High finding on an internet-facing load balancer is operationally Critical.
4. **Checking only administrator policies.** Escalation paths usually come from
   non-admin policies combining innocuous permissions. Check every policy
   attached to a production identity.
5. **Remediating without root-cause analysis.** Undocumented business
   justification gets the permission silently re-added.
6. **Ignoring service accounts.** They are over-provisioned in development and
   rarely trimmed; audit them against IAM Access Analyzer or equivalent.
7. **Skipping modifiers on regulated workloads.** The same finding means
   something different in a bucket holding PHI or cardholder data.
8. **Treating Azure/GCP as tool-covered.** The tool parses AWS resource shapes.
   For Azure/GCP, work the manual matrices in `references/cspm-checks.md`.

---

## Cross-References

| Skill | Relationship |
|---|---|
| `incident-response` | Critical findings (public bucket, confirmed active escalation) may trigger incident classification |
| `threat-detection` | Posture findings create hunting targets — over-permissioned roles are lateral-movement destinations |
| `red-team` | Red team exercises test the exploitability of the misconfigurations found here |
| `security-pen-testing` | Posture findings feed the infrastructure section of a pen test |

---

## Confidence & Unverified Claims

**High confidence (verified by execution against test fixtures):**
- All confirmed defects (invalid `--check iam`, `--check all` false positives on
  IAM policies, array-input crash, unimplemented stdin `-`, missing ACL check,
  missing logging check) are fixed and regression-tested.
- Every check listed as "Tool-detected" above was exercised with a matching
  fixture and produced the documented severity.
- Cross-referenced skills (`incident-response`, `threat-detection`, `red-team`,
  `security-pen-testing`) exist as installed skills.

**Medium confidence:**
- MITRE technique assignments are advisory metadata, not executable behaviour.
  T1078.004 / T1098 / T1190 / T1110 / T1530 / T1485 are the mappings used; the
  T1133 alternative for exposed admin ports is a matter of analytical lens, not
  correctness.
- The "absent flags = High, explicit false = Critical" split follows
  `references/cspm-checks.md`; an environment with account-level Block Public
  Access enforced organisation-wide may legitimately downgrade the absent case.

**Low / unverified:**
- No claim is made about Azure or GCP tool coverage. Their matrices are manual
  review checklists; the tool has never executed against Azure or GCP resources.
- The manual-review escalation paths (self-attach, policy version backdoor,
  credential harvesting, group membership, password reset) are documented
  techniques that this tool does **not** detect per-statement; do not report
  them as tool findings.
- Severity bands and remediation SLAs are this skill's conventions, not
  regulatory or vendor requirements.
