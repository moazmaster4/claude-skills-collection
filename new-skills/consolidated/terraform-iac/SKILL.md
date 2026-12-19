---
name: terraform-iac
description: "Terraform & OpenTofu infrastructure-as-code: module design patterns, remote state and backends, provider configuration, security hardening, import of existing infrastructure, drift detection, and CI/CD plan/apply workflows. Ships two executable scanners (module analyzer + security scanner). Use when: user wants to design or refactor Terraform modules, configure S3/GCS/Azure/Terraform-Cloud state backends, review or audit .tf files for security issues, set up multi-region or multi-account providers, import existing cloud resources, detect drift, or build a Terraform CI/CD pipeline. Triggers on: .tf files, HCL, Terraform modules, tfstate, Terragrunt, OpenTofu, 'terraform plan/apply/import', 'review this Terraform code', 'Terraform state is...', 'module structure best practices'."
version: 2.1.2
license: MIT
metadata:
  category: engineering
  merged_from: terraform-patterns (single-member family)
  source_author: Alireza Rezvani
  source_repo: https://github.com/alirezarezvani/claude-skills
  merged: 2026-09-18
---

# Terraform IaC

> Predictable infrastructure. Secure state. Modules that compose. No drift.

Opinionated Terraform/OpenTofu workflow that turns sprawling HCL into well-structured, secure,
production-grade infrastructure code. Covers module design, state management, provider patterns,
security hardening, import of existing infrastructure, drift detection, and CI/CD integration.

Not a Terraform tutorial — a set of concrete decisions about how to write infrastructure code
that doesn't break at 3 AM. Every rule below is executable and backed by a shipped script or an
HCL template in this directory.

## Scope and boundaries

**In scope:** HCL authoring, module structure, backend/state, provider config, IaC-level security
(misconfigurations visible in `.tf` source), import, drift, CI/CD wiring for plan/apply.

**Out of scope (use a sibling skill instead):**
- **Cloud architecture design decisions** (which service, which topology) → `aws-solution-architect` / `azure-cloud-architect` / `gcp-cloud-architect`.
- **Cloud security posture of *deployed* resources and privilege-escalation path analysis** → `cloud-security`. That skill parses `terraform show -json plan.json` output (post-plan semantic analysis); this skill parses `.tf` source (pre-plan static analysis). See *Conflict resolution C4* for which to run when.
- **Application-level threats and secrets-management rollout process** → `application-security` / `env-secrets-manager`.
- **Broad CI/CD pipeline and container platform work** → `ci-cd-pipeline-builder`.

**Explicitly not covered:** policy-as-code engines (HashiCorp Sentinel, Open Policy Agent). The
upstream skill's description advertised Sentinel/OPA coverage that its content never delivered —
that claim was dropped here rather than carried forward. If you need a policy gate before apply,
the closest available mechanism is `cloud-security`'s posture check on plan JSON (see C4).

---

## When to use

Recognize these patterns from the user, or proactively when you see the artifacts:

- "Review this Terraform code" / "audit this IaC"
- "Design a Terraform module for…" / "refactor this module"
- "My Terraform state is…" / "set up remote state backend" / "migrate state"
- "Multi-region / multi-account Terraform deployment"
- "Terraform security review" / "are there hardcoded secrets in my .tf?"
- "Module structure best practices"
- "Terraform CI/CD pipeline" / "drift detection"
- "Import existing infrastructure into Terraform"
- "Should we use Terragrunt / workspaces / OpenTofu?"
- Any file matching `*.tf`, `*.tfvars`, `terragrunt.hcl`, `backend.tf`, or a `tfstate` file
- A directory that contains `.tf` files, or a request to provision infrastructure with Terraform

**Proactive triggers** — flag these without being asked, they are the highest-value catches:

| Smell | Flag as | Fix direction |
|---|---|---|
| No remote backend configured | High | Migrate to S3/GCS/Azure Blob with locking + encryption |
| Provider without version constraint | Medium | Add `version = "~> X.0"` to prevent breaking upgrades |
| Hardcoded secrets in `.tf` | Critical | Variable with `sensitive = true`, or Vault/SSM/Secrets Manager |
| IAM policy with `"Action": "*"` | Critical | Scope to specific actions and resources |
| Security group open to `0.0.0.0/0` on SSH/RDP | Critical | Restrict to bastion CIDR or use SSM Session Manager |
| No state locking | High | DynamoDB table for S3 backend, or TF Cloud |
| Resources without tags | Medium | `default_tags` in the provider block — mandatory for cost tracking |
| Missing `prevent_destroy` on databases/storage | Medium | Add lifecycle block to prevent accidental deletion |

---

## Modes

The upstream skill presented these as slash commands (`/terraform:review`, `/terraform:module`,
`/terraform:security`). **No command files ship with the skill**, so those are not registered
slash commands in Claude Code — treat the names below as *invocation modes* and run the steps
manually. The names are preserved because the workflow content behind them is sound.

| Mode | Job | Tooling |
|---|---|---|
| **M1 Code Review** | Structure, naming, variables/outputs, provider hygiene | `scripts/tf_module_analyzer.py` |
| **M2 Module Design** | Design or refactor a module with proper inputs/outputs/composition | Checklists + scaffold templates in `references/module-patterns.md` |
| **M3 Security Audit** | Secrets exposure, IAM misconfig, open SGs, missing encryption, state security | `scripts/tf_security_scanner.py` |
| **M4 State Management** | Choose/configure/migrate backends, environment isolation, locking, drift | Decision trees below + `references/state-management.md` |
| **M5 Import Existing Infra** | Bring manually-created resources under Terraform management | `terraform import` / `import {}` blocks |
| **M6 Cost Review** | Estimate cloud cost from Terraform code before provisioning | Infracost (external binary, not shipped) |

---

## M1 — Code Review

1. **Analyze current state**
   - Read all `.tf` files in the target directory.
   - Identify module structure (flat vs nested), count resources, data sources, variables, outputs, module calls.
   - Check naming conventions.

2. **Run the analyzer** (shipped, executable):
   ```bash
   python3 scripts/tf_module_analyzer.py ./terraform
   python3 scripts/tf_module_analyzer.py ./terraform --output json
   python3 scripts/tf_module_analyzer.py ./modules/vpc     # one module at a time
   ```

3. **Apply the review checklist** (the analyzer automates most of this):

   ```
   MODULE STRUCTURE
   ├── Variables have descriptions and type constraints
   ├── Outputs expose only what consumers need
   ├── Resource names are purpose-based, lowercase + underscores
   ├── Locals used for computed values and DRY expressions
   └── No hardcoded values — everything parameterized or in locals

   STATE & BACKEND
   ├── Remote backend configured (S3, GCS, Azure Blob, Terraform Cloud)
   ├── State locking enabled (DynamoDB for S3, native for others)
   ├── State encryption at rest enabled
   ├── No secrets stored in state (or state access is restricted)
   └── Workspaces or directory isolation for environments

   PROVIDERS
   ├── Version constraints use pessimistic operator: ~> 5.0
   ├── required_providers block inside the terraform {} block
   ├── Provider aliases for multi-region or multi-account
   └── No provider configuration in child modules

   SECURITY  (hand off to M3 for the full scan)
   ├── No hardcoded secrets, keys, or passwords
   ├── IAM follows least-privilege
   ├── Encryption enabled for storage, databases, secrets
   ├── Security groups not overly permissive
   └── Sensitive variables marked with sensitive = true
   ```

4. **Report** — present the analyzer output (score + severity counts + findings), then add the
   findings the script *cannot* catch: circular module dependencies, god modules, hidden data
   source lookups inside child modules, and cross-module coupling that only a human read reveals.

### Analyzer limitations you must compensate for

- **Non-recursive.** It reads one directory with `os.listdir`. For a nested-module layout you
  must invoke it once per directory (`modules/vpc`, `modules/compute`, `environments/dev`, …).
  A single run on the repo root will silently miss every child module.
- **"No remote backend configured" is a false positive on child modules** — children should
  *not* contain a backend block. Ignore that finding when the directory is not a root module.
- **Regex-based HCL parsing.** Multi-line strings, heredocs, `jsonencode({})` blocks with nested
  braces, and `dynamic` blocks can defeat the block-matching regexes. Treat counts as approximate
  and verify anything load-bearing by reading the file.
- **No resource-graph awareness.** It cannot detect dependency cycles or invalid cross-references.
- **Naming check semantics:** it flags a resource name that repeats the provider prefix
  (`aws_s3_bucket.aws_logs`) as redundant. The intended convention is that the *name* is
  purpose-based (`logs`, `web_server`) and never repeats the type prefix.

---

## M2 — Module Design

1. **Identify module scope** — single responsibility: one module = one logical grouping. Decide
   inputs, outputs, resource boundaries, and flat vs nested.

2. **Apply the design checklist:**

   ```
   STRUCTURE
   ├── main.tf        — Primary resources
   ├── variables.tf   — All input variables with descriptions and types
   ├── outputs.tf     — All outputs with descriptions
   ├── versions.tf    — terraform {} block with required_providers
   ├── locals.tf      — Computed values and naming conventions
   ├── data.tf        — Data sources (if any)
   └── README.md      — Usage examples and variable documentation

   VARIABLES
   ├── Every variable has: description, type, validation (where applicable)
   ├── Sensitive values marked: sensitive = true
   ├── Defaults provided for optional settings — but never a default for a secret
   ├── Use object types for related settings: variable "config" { type = object({...}) }
   └── Validate with: validation { condition = ...  error_message = ... }

   OUTPUTS
   ├── Output IDs, ARNs, endpoints — things consumers need
   ├── Include description on every output
   ├── Mark sensitive outputs: sensitive = true
   └── Don't output entire resources — only specific attributes

   COMPOSITION
   ├── Root module calls child modules
   ├── Child modules never call other child modules
   ├── Pass values explicitly — no hidden data source lookups in child modules
   ├── Provider configuration only in root module
   └── Use module "name" { source = "./modules/name" }
   ```

3. **Generate the scaffold** with the boilerplate above; include variable validation blocks and
   `lifecycle` rules where appropriate. Full worked examples (flat VPC+EC2, nested composition,
   registry module, workspaces, `for_each` vs `count`, object variables, anti-patterns table) are
   in `references/module-patterns.md` — copy from there rather than inventing.

### Module layout patterns (choose by scale)

| Pattern | Best for |
|---|---|
| **Flat module** — one directory, `main/variables/outputs/versions/backend.tf` | Single application, < 20 resources, one team owns everything |
| **Nested modules** — `environments/{dev,staging,prod}/` + `modules/` | Multiple environments, shared patterns, team collaboration |
| **Registry module** — `terraform-<PROVIDER>-<NAME>` with `examples/`, semver git tags | Reusable modules shared across teams/orgs |
| **Mono-repo + workspaces** — one dir, `terraform.workspace` selects env config | Teams that accept weaker isolation for less duplication |
| **Mono-repo + Terragrunt** — `terragrunt.hcl` per env/module | 3+ environments with identical module structure, DRY config, cross-module dependencies |

Decision rule: start flat; move to nested modules the moment a second environment or a second team
appears; reach for Terragrunt only when directory-per-env duplication becomes the actual pain.

### `for_each` vs `count`

- `count` for **identical** resources where order doesn't matter.
- `for_each` for **distinct** resources — `count` uses an index, so removing item 0 shifts every
  other resource and triggers destroy/recreate; `for_each` keys make removal affect only that key.

---

## M3 — Security Audit

1. **Run the scanner** (shipped, executable):
   ```bash
   python3 scripts/tf_security_scanner.py ./terraform
   python3 scripts/tf_security_scanner.py ./terraform --output json
   python3 scripts/tf_security_scanner.py ./terraform --strict    # elevate medium->high, low->medium
   ```

2. **Code-level severity table** (what the scanner enforces):

   | Check | Severity | Fix |
   |---|---|---|
   | Hardcoded secrets in `.tf` files | Critical | Variable with `sensitive = true` or vault |
   | Secret-named variable with a hardcoded `default` | Critical | Remove the default — require it at runtime |
   | IAM policy with `*` actions | Critical | Scope to specific actions and resources |
   | Security group `0.0.0.0/0` on port 22/3389 | Critical | Restrict CIDR or use SSM/bastion |
   | S3 bucket without encryption | High | `aws_s3_bucket_server_side_encryption_configuration` |
   | S3 bucket with public ACL/access | High | `aws_s3_bucket_public_access_block` |
   | RDS without encryption | High | `storage_encrypted = true` |
   | RDS publicly accessible | High | `publicly_accessible = false` |
   | EBS volume without encryption | Medium | `encrypted = true` or account-level default encryption |
   | Secret-named variable not marked `sensitive` | Medium | `sensitive = true` |
   | CloudTrail not enabled | Medium | Add `aws_cloudtrail` |
   | Missing `prevent_destroy` on stateful resources | Medium | `lifecycle { prevent_destroy = true }` |

3. **State security audit** (manual — the scanner does not inspect your backend):

   | Check | Severity | Fix |
   |---|---|---|
   | Local state file | Critical | Migrate to remote backend with encryption |
   | Remote state without encryption | High | SSE-S3 or KMS on the backend |
   | No state locking | High | DynamoDB for S3, native for TF Cloud |
   | State accessible to all team members | Medium | IAM policy scoping or TF Cloud teams |

4. **Report** — lead with criticals, give the exact `Match:` line and `Fix:` for each finding,
   then the state security table filled in from `backend.tf`.

### Scanner limitations you must compensate for

- **Non-recursive** — same as the analyzer; run per directory.
- **Port-range over-counting.** An ingress rule covering `0–65535` from `0.0.0.0/0` legitimately
  fires all three of SEC020 (SSH), SEC021 (RDP) and SEC022 (all ports). Read this as one bad rule,
  not three.
- **Severity is heuristic, not contextual.** It cannot see whether a resource is internet-facing,
  holds regulated data, or is in prod. For internet-facing or regulated workloads, escalate
  manually or use `--strict`. `cloud-security`'s `--severity-modifier internet-facing` does this
  properly on plan JSON.
- **`sensitive = true` is a display control, not a security control.** It redacts plan output but
  the value is still stored in state. Real protection is state encryption + IAM restriction.
- **Regex parsing** — a secret split across lines, built via `join()`, or read from a file will
  not be caught. Absence of findings is not proof of cleanliness.

---

## M4 — State Management

### Backend decision tree

```
Single developer, small/throwaway project?
├── Yes → local state is tolerable *temporarily* (see conflict C2 — migrate before real resources exist)
└── No
    ├── Terraform Cloud/Enterprise?  → TF Cloud native backend (locking, encryption, RBAC built in)
    └── Self-managed
        ├── AWS    → S3 + DynamoDB (encrypt=true, versioning, kms_key_id)
        ├── GCP    → GCS bucket (native locking, encryption at rest by default)
        ├── Azure  → Blob Storage (native lease locking, RBAC)
        └── Other  → Consul or PostgreSQL backend
```

S3 backend bootstrap resources (state bucket, versioning, KMS encryption, public access block,
DynamoDB lock table) must be created **outside** the config that uses them — either manually or in
a separate bootstrap config. Full copy-pasteable HCL is in `references/state-management.md`.

### Environment isolation

```
Separate state file per environment  ← recommended
├── Option A: separate directories (dev/, staging/, prod/) — strongest isolation
├── Option B: Terraform workspaces — simpler, weaker isolation
└── Single state file for all environments  ← never
```

**Workspaces caveat:** all environments share one code path, so one bug hits every environment at
once; you cannot pin different provider or module versions per workspace; and `terraform workspace
select prod` in the wrong terminal is a classic incident. Prefer separate directories for
production; accept workspaces only for genuinely simple setups.

### Migration patterns

```bash
# Local -> remote, or remote -> remote
terraform state pull > terraform.tfstate.backup     # always back up first
terraform init -migrate-state                       # answers "copy existing state?" with yes
terraform plan                                      # must show no changes

# Refactor without destroy/recreate
terraform state mv aws_instance.old aws_instance.new
terraform state mv aws_instance.web module.compute.aws_instance.web
terraform state mv -state-out=other.tfstate aws_instance.web aws_instance.web
terraform state rm aws_instance.web                 # drop from state without destroying
```

### Locking

Without locking, two concurrent applies corrupt state. S3 needs the DynamoDB table; GCS/Azure/TF
Cloud lock natively. `terraform force-unlock LOCK_ID` is **emergency-only** — only when you have
confirmed no other run is in flight; the lock ID appears in the "Error acquiring the state lock"
message.

### Drift detection and reconciliation

```bash
terraform plan -detailed-exitcode      # 0 = no change, 1 = error, 2 = drift detected
terraform apply -refresh-only          # accept reality into state
```

Reconciliation options, in order of preference: (1) `apply` to restore the desired state if the
console change was wrong; (2) `apply -refresh-only` if the out-of-band change is now desired;
(3) `lifecycle { ignore_changes = [...] }` for attributes owned by another tool (ASG instance
count, tags mutated by Ansible, deregistered AMIs); (4) `terraform import` the manually-created
resource.

Common drift sources: console edits (prevent with SCPs), auto-scaling (manage the ASG, not
instances), external tools (agree ownership boundaries), AMI deregistration (use data sources).

Troubleshooting lookup table (lock errors, backend reconfiguration, "resource already exists",
state bloat, slow plan/apply, inconsistent provider results, workspace confusion) is in
`references/state-management.md`.

---

## M5 — Import Existing Infrastructure

Two distinct flows — pick by Terraform version and volume.

**Classic flow (single resource, any version):**
```bash
# 1. Write the resource block first (empty body is fine):
#    resource "aws_s3_bucket" "legacy" {}
# 2. Import into state
terraform import aws_s3_bucket.legacy my-existing-bucket-name
# 3. Plan to see the attribute diff
terraform plan
# 4. Fill in the resource block until plan shows no changes
```

**Config-generation flow (Terraform 1.5+ / OpenTofu, bulk):**
```hcl
import {
  to = aws_instance.web
  id = "i-1234567890abcdef0"
}
```
```bash
terraform plan -generate-config-out=generated.tf     # writes HCL for the imported resources
# Review generated.tf, then move blocks into the proper files
```
Note the order: you write `import {}` blocks *first*, then `-generate-config-out` produces the
config. This is the flow to reach for when bringing a whole workload under management.

**Pitfalls:** imported resources carry attributes Terraform does not manage — run `plan`
immediately and resolve every diff; imported resources may expose secrets into state, so restrict
state access and enable encryption; for `for_each` resources the address includes the key
(`terraform import 'aws_subnet.public["us-east-1a"]' subnet-0123…`).

---

## Provider configuration

```hcl
terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"    # allow 5.x, block 6.0
    }
  }
}
```

- **Multi-region** — `alias` a second provider and select it per resource with `provider = aws.west`.
- **Multi-account** — `assume_role { role_arn = ... }` inside an aliased provider.
- **Multi-cloud** — declare each provider in `required_providers` and configure each in the root
  module only.

### When multi-cloud is justified

- **Yes:** regulation mandates data residency across providers, or the org already has real
  workloads on multiple clouds.
- **No:** "avoiding vendor lock-in" alone. Multi-cloud roughly doubles operational complexity
  (two IAM models, two networking models, two cost models) for a hypothetical benefit. Prefer
  single-cloud unless there is a concrete business requirement.

---

## CI/CD integration

### Plan-on-PR / Apply-on-merge

```yaml
# .github/workflows/terraform.yml
name: Terraform
on:
  pull_request:
    paths: ['terraform/**']
  push:
    branches: [main]
    paths: ['terraform/**']

jobs:
  plan:
    runs-on: ubuntu-latest
    if: github.event_name == 'pull_request'
    steps:
      - uses: actions/checkout@v4
      - uses: hashicorp/setup-terraform@v3
      - run: terraform init
      - run: terraform validate
      - run: terraform plan -out=tfplan
      - run: terraform show -json tfplan > plan.json
      # Post plan.json as a PR comment
  apply:
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main' && github.event_name == 'push'
    environment: production
    steps:
      - uses: actions/checkout@v4
      - uses: hashicorp/setup-terraform@v3
      - run: terraform init
      - run: terraform apply -auto-approve
```

**Hardening note (correction to the upstream template):** as written, `apply` re-runs `plan`
itself with `-auto-approve`, so the artifact reviewed on the PR is not the artifact applied, and
there is no approval gate between plan and apply beyond the environment check. For anything
production-meaningful, upload `tfplan` as a workflow artifact in the `plan` job and apply that
exact artifact (`terraform apply tfplan`), so what was reviewed is what runs. The simplified form
above is acceptable only for non-production environments.

### Drift detection on a schedule

```bash
# CORRECTED — upstream read $? after a pipe, which returns tee's status (0),
# so drift would never be detected.
set -o pipefail
terraform plan -detailed-exitcode -out=drift.tfplan 2>&1 | tee drift.log
EXIT_CODE=${PIPESTATUS[0]}
if [ "$EXIT_CODE" -eq 2 ]; then
  echo "DRIFT DETECTED — review drift.log"
  # Send alert (Slack, PagerDuty, etc.)
fi
```
`set -o pipefail` + `${PIPESTATUS[0]}` are both needed because `-detailed-exitcode` returns 2 for
"changes detected" and that value must come from `terraform`, not from `tee`.

### Cost review (M6, Infracost — external binary, not shipped)

```bash
infracost breakdown --path .
infracost diff --path . --compare-to infracost-base.json
```
PR comment posting via `infracost/actions/setup` + `infracost comment github … --behavior update`
is a standard pattern. Budget-threshold *policy* gating (fail the PR above a monthly cost or cost
increase) is a real Infracost capability, but **the exact policy-file schema shown by the upstream
skill could not be verified** — see the Confidence section. Confirm the schema against your
installed Infracost version before committing a policy file; do not copy it verbatim from memory.

---

## Terragrunt

Thin Terraform wrapper for DRY multi-environment configuration.

```hcl
# Root terragrunt.hcl — shared backend, state key derived from directory
remote_state {
  backend = "s3"
  generate = { path = "backend.tf", if_exists = "overwrite_terragrunt" }
  config = {
    bucket         = "my-org-terraform-state"
    key            = "${path_relative_to_include()}/terraform.tfstate"
    region         = "us-east-1"
    encrypt        = true
    dynamodb_table = "terraform-locks"
  }
}

# prod/vpc/terragrunt.hcl
include "root" { path = find_in_parent_folders() }
terraform { source = "../../modules/vpc" }
inputs = { environment = "prod", cidr_block = "10.0.0.0/16" }

# prod/eks/terragrunt.hcl — cross-module dependency
dependency "vpc" { config_path = "../vpc" }
inputs = { vpc_id = dependency.vpc.outputs.vpc_id }
```

**When Terragrunt adds value:** 3+ environments with identical module structure, shared backend
config, or cross-module dependencies — it gives maximum DRY, automatic state-key generation, and
`run-all` for applying multiple modules at once.
**When it does not:** single environment, small team, or when directory-based isolation already
works. It adds a second binary, a learning curve, and generated files that complicate debugging.

---

## OpenTofu

OpenTofu is the Linux Foundation MPL-2.0 fork of Terraform. State files are compatible and the
HCL syntax and provider ecosystem are identical, so most code and all patterns above apply
unchanged.

| | Terraform (1.6+) | OpenTofu |
|---|---|---|
| License | BSL 1.1 (source-available) | MPL 2.0 (open-source) |
| Commercial use | Restricted for competing products | Unrestricted |
| Governance | HashiCorp | Linux Foundation |

```bash
brew install opentofu          # macOS
snap install --classic tofu    # Linux
tofu init && tofu plan && tofu apply     # drop-in replacement
```

**Choose OpenTofu when** you need a fully open-source license for your supply chain. **Otherwise
either works.** The upstream skill credited OpenTofu with client-side state encryption, early
variable/locals evaluation, and provider-defined functions — these features exist in the OpenTofu
line but the exact CLI invocation given (`tofu init -encryption`) could not be verified against a
source during this merge; check `tofu init -help` and the OpenTofu docs for the current
state-encryption syntax before relying on it.

---

## Conflict resolutions

**C1 — Slash commands vs. invocation modes (internal inconsistency, resolved).**
The upstream skill advertised `/terraform:review`, `/terraform:module`, `/terraform:security` as
commands, but ships no command files. *Resolution:* reframed as named modes M1–M3, run as manual
step sequences. *Confidence: high* — verified by directory inspection (no `commands/` directory
exists).

**C2 — Is local state acceptable? (internal contradiction).**
The state decision tree says "local state for a single developer, small project", while the
security scanner and state-security table flag a local state file as **Critical**.
*Multi-hypothesis analysis:* (a) the tree describes a starting point for greenfield tinkering;
(b) the table describes a production target state; (c) both are about the same repo at different
maturities. Hypothesis (c) survives stress-testing, (a) and (b) alone each make the skill
self-contradictory.
*Resolution — explicit rule:* **local state is acceptable only for throwaway sandboxes where no
real resource exists yet.** The moment the infrastructure is expected to outlive the session, or
a second person touches it, local state is the Critical finding the scanner reports it as. When
you see this finding, ask what the environment is before escalating or dismissing it.
*Confidence: high.*

**C3 — Should `apply -auto-approve` run on push to main? (tension with review discipline).**
The CI template applies automatically on merge, and the same skill insists plan output be reviewed
before apply. *Resolution:* the template is a *minimum* baseline, not the target. Keep it only for
non-production; for production apply the reviewed plan artifact and put an approval gate in front
(`environment: production` at minimum). See the hardening note under CI/CD. *Confidence: high.*

**C4 — Static `.tf` scanning vs. post-plan posture checking (complementary, both kept).**
This skill scans HCL source; `cloud-security` runs `terraform show -json plan.json` through
`cloud_posture_check.py`. These are genuinely different methods, not duplicates: source scanning
needs no credentials and runs pre-plan, but cannot see computed values; plan-JSON analysis sees
resolved values and applies context modifiers (internet-facing, regulated-data) but requires a
successful `plan` and cloud credentials.
*Resolution — explicit rule:* **use M3 source scanning for fast PR gates and secret detection;
use cloud-security's plan-JSON check as the pre-apply gate where context (internet-facing,
regulated data) changes severity.** Run both in sequence for regulated or production workloads.
*Confidence: high.*

**C5 — `count` vs `for_each`.** Not a conflict — distinct tools. `count` for identical resources,
`for_each` for distinct ones, because index-based addressing makes removal destructive.
*Confidence: high.*

---

## Output format

Every mode ends with a report in this shape (both scripts emit it natively):

```
============================================================
  Terraform Module Analysis Report   /   Terraform Security Scan Report
============================================================
  Score: NN/100        (100 minus severity deductions: critical 25, high 15, medium 5, low 2)
  Files: <list>
  Providers: <list>
  Resources: N | Data Sources: N | Variables: N | Outputs: N | Modules: N
  Findings: N critical | N high | N medium | N low
------------------------------------------------------------
  [SEC0xx] !!! CRITICAL
  <message>
  Match: <the offending line>
  Fix:   <the remediation>
============================================================
```

JSON mode (`--output json`) returns `{score, findings[], finding_counts, ...}` for pipeline
consumption. Always state the **score is a hygiene heuristic, not a security measurement** — a
clean score means the regexes found nothing, not that the infrastructure is secure.

---

## Confidence and unverified claims

**High confidence** (verified by reading the member files and executing the shipped scripts
against a real directory): module/state/provider patterns, the two Python scripts and their
behavior, the checklists, the state decision tree, drift exit-code semantics, the `PIPESTATUS`
bug and its fix, the C1–C5 conflict resolutions.

**Medium confidence:** the CI/CD workflow shape (standard GitHub Actions idiom, but the
plan-artifact hand-off hardening is a correction, not a verified upstream practice); Terragrunt
patterns (idiomatic and consistent with current Terragrunt, but not executed here).

**Low / unverified — do not present as fact:**
1. **Infracost policy-file schema.** The `version: 0.1` / `policies:` / `max_monthly_cost` /
   `max_cost_increase` file shown upstream could not be confirmed against Infracost docs. Keep the
   *intent* (budget thresholds as a PR gate); verify the schema for your installed version.
2. **`tofu init -encryption` invocation.** OpenTofu does have client-side state encryption, but
   the exact CLI flag/config-block syntax is unverified here. Check `tofu init -help`.
3. **Version numbers in provider examples** (`aws ~> 5.0`, `azurerm ~> 3.0`, `google ~> 5.0`,
   `random ~> 3.5`) and `required_version = ">= 1.5.0"` reflect what the upstream skill pinned in
   March 2026. Verify current major versions before pinning in a new project — these are examples
   of the *pessimistic-constraint* technique, not current recommendations.
4. **Upstream repo URLs** (`github.com/alirezarezvani/claude-skills`, `clawhub install …`) are
   carried as provenance only. This merged skill is self-contained and does not depend on them;
   the upstream `Installation` section (git clone, `convert.sh`, OpenClaw) was dropped because
   those are distribution artifacts of the upstream plugin and `convert.sh` is not present here.

A web search was attempted to resolve items 1 and 2 but the search index returned no results for
any query, so both remain flagged rather than confirmed or invented.

---

## Related skills

- **aws-solution-architect / azure-cloud-architect / gcp-cloud-architect** — architecture design;
  this skill implements what those skills design.
- **cloud-security** — deployed-resource posture and privilege-escalation path analysis on plan
  JSON; complementary gate per conflict C4.
- **application-security** — application-level threats; this skill covers infrastructure posture.
- **ci-cd-pipeline-builder** — broader pipeline construction; this skill covers the IaC-specific
  plan/apply stages.
- **env-secrets-manager** — the runtime secrets backends (Vault/SSM/Secrets Manager) that this
  skill's `sensitive = true` findings point toward.
