---
name: cloud-arch-iaas
description: "Design cloud architectures and generate infrastructure-as-code on AWS, Azure, or GCP. Use when asked to design cloud infrastructure, pick a cloud pattern, generate CloudFormation/SAM or CDK (AWS), Bicep/ARM (Azure), or Terraform/gcloud (GCP), optimize cloud costs, right-size resources, set up deploy pipelines, migrate to a cloud, or review cloud security posture. Triggers on: AWS/Azure/GCP architecture, serverless, Lambda/Functions/Cloud Run, ECS/AKS/GKE, DynamoDB/Cosmos/Firestore, CloudFormation, Bicep, Terraform, cost optimization, reserved instances, committed use discounts, multi-region HA."
version: 3.0.0
metadata:
  category: engineering
  merged_from:
    - aws-solution-architect
    - azure-cloud-architect
    - gcp-cloud-architect
---

# Cloud Architect — AWS / Azure / GCP

Design scalable, cost-effective cloud architectures with infrastructure-as-code, across
all three major public clouds. One workflow, three service vocabularies.

**What this skill is:** a requirements → pattern → IaC → cost → deploy → secure pipeline,
plus per-cloud pattern libraries, service-selection matrices, and cost optimizers.

**What it is not:** a billing dashboard, a migration assessment for legacy mainframes, or
a substitute for the official pricing calculators. Every dollar figure produced here is an
order-of-magnitude estimate (see Confidence section).

---

## When to use

- Greenfield: "Design a backend for an app with N users" on any of the three clouds.
- Pattern selection: "Serverless vs containers vs three-tier for this workload?"
- IaC generation: CloudFormation/SAM or CDK (AWS), Bicep (Azure), Terraform/gcloud (GCP).
- Cost optimization: "Reduce my cloud spend by X%" from an existing resource inventory.
- Migration target: "Should this go on AWS, Azure, or GCP?"
- Security review of an existing cloud deployment.

**Pick the cloud by constraint, not by familiarity.** If the user has not named a cloud,
ask — the dominant inputs are existing skill set, compliance/data-residency requirements,
and existing commitments. Do not silently default to one cloud.

---

## Modes / clouds

Three parallel modes, one per cloud. Each is a complete pattern library plus tooling,
credited to its source member.

| Mode | Pattern catalog | IaC tooling | Scripts |
|------|-----------------|-------------|---------|
| **AWS** (from `aws-solution-architect`) | Serverless Web, Event-Driven Microservices, Modern Three-Tier, Real-Time Data Processing, GraphQL Backend (AppSync), Multi-Region HA | CloudFormation/SAM, CDK, Terraform | `scripts/run_aws.py` → `scripts/aws/` |
| **Azure** (from `azure-cloud-architect`) | App Service Web, Microservices on AKS, Serverless Event-Driven, Data Pipeline (Synapse), Multi-Region | Bicep (recommended), ARM JSON, Terraform | `scripts/azure/` |
| **GCP** (from `gcp-cloud-architect`) | Serverless Web (Cloud Run), Microservices on GKE, Serverless Data Pipeline, ML Platform (Vertex AI), Multi-Region | Terraform HCL, gcloud CLI, Cloud Build | `scripts/gcp/` |

The differing pattern sets are an asset, not duplication: AWS alone has a GraphQL
pattern (AppSync); GCP alone has an ML-platform pattern; Azure alone has a Synapse-based
data-pipeline pattern. Per-cloud deep references are in `references/<cloud>/`:

- `architecture_patterns.md` — full service stacks, ASCII diagrams, cost breakdowns per pattern
- `service_selection.md` — decision matrices for compute / database / storage / messaging / networking
- `best_practices.md` — naming, tagging/labels, IAM, network security, monitoring, DR

---

## Conflict resolutions (decision rules)

Three members, three genuinely different recommendations. Each resolution below is a rule,
not a suggestion.

### Rule 1 — Where does cost analysis go in the workflow?

The members contradict each other on step order:

- **AWS / Azure:** requirements → design → **generate IaC** → **review costs** → deploy
- **GCP:** requirements → design → **estimate cost** → **generate IaC** → CI/CD → security

**Resolution: do cost twice, at two different resolutions — both members are right about
different activities.**

1. **Design-time estimate (coarse, GCP's order):** the pattern recommendation itself returns
   `estimated_monthly_cost_usd`. Use it as a gate *before* writing templates — do not
   generate 400 lines of Bicep for a pattern that blows the budget. (Azure's own Step 2
   output includes this field, so Azure already does this implicitly.)
2. **Post-deploy optimization (detailed, AWS's/Azure's order):** all three `cost_optimizer`
   tools take a *real resource inventory* (`--resources`/`--config`), so they can only run
   meaningfully against provisioned resources. Run this after deploy, then monthly.

**Why not pick one:** the coarse gate prevents wasted IaC work; the detailed pass is where
actual savings come from. Skipping either one loses something the members explicitly offer.

### Rule 2 — Is a security review a required step?

- **Azure and GCP:** yes — explicit "Security Review" final step with checklists.
- **AWS:** no security step; its final step is "Validate and Handle Failures."

**Resolution: security review is REQUIRED in the merged workflow (2 of 3 members, and it is
the only defensible default for production). AWS's unique content is retained separately as
the deployment-failure recovery procedure** — which is the most detailed of the three
(delete-and-redeploy for CloudFormation stacks, `describe-stack-events` triage,
`validate-template` preflight) and is kept verbatim in the AWS mode. Azure and GCP have
shorter failure-handling notes folded into their security step.

### Rule 3 — Which IaC language?

Per-cloud defaults from the members:

| Cloud | Recommended (member's words) | Also supported |
|-------|------------------------------|----------------|
| AWS | CloudFormation YAML (SAM) | CDK TypeScript, Terraform HCL |
| Azure | **Bicep** — "Prefer Bicep over ARM JSON" | ARM JSON (compiled from Bicep), Terraform |
| GCP | Terraform HCL | gcloud CLI |

**Resolution — decision rule:**

- **Single cloud, no portability requirement** → use that cloud's native IaC (CFN/SAM for
  AWS, Bicep for Azure, Terraform *or* gcloud for GCP). Maximum first-party support and
  access to cloud-specific features.
- **Multi-cloud, or portability/avoiding lock-in is a stated requirement** → **Terraform
  across all three.** It is the only tool all three members list as supported. GCP already
  defaults to it; AWS and Azure list it as an option.
- **Never** hand-write ARM JSON for a new Azure project (member's explicit anti-pattern:
  verbose, no modules) — compile it from Bicep if JSON is needed.

---

## Step-by-step procedure

### Step 1 — Gather requirements

Collect, asking directly when unknown:

```
- Application type (web app, mobile backend, data pipeline, SaaS, microservices)
- Expected users and requests per second
- Budget constraints (monthly spend limit)
- Team size and cloud experience level
- Compliance requirements (GDPR, HIPAA, SOC 2, ISO 27001)
- Availability requirements (SLA, RPO/RTO)
- Region preferences (data residency, latency)
```

Canonical JSON input (works for all three clouds; swap the experience key):

```json
{
  "application_type": "saas_platform",
  "expected_users": 10000,
  "requests_per_second": 100,
  "budget_monthly_usd": 500,
  "team_size": 3,
  "aws_experience": "intermediate",
  "gcp_experience": "intermediate",
  "azure_experience": "intermediate",
  "compliance": ["SOC2"],
  "availability_sla": "99.9%"
}
```

### Step 2 — Design architecture (pattern recommendation)

```bash
# AWS (via shim — see Fix below)
python scripts/run_aws.py design --input requirements.json --output design.json

# Azure (native CLI)
python scripts/azure/architecture_designer.py \
  --app-type web_app --users 10000 \
  --requirements '{"budget_monthly_usd": 500, "compliance": ["SOC2"]}' --json

# GCP (native CLI)
python scripts/gcp/architecture_designer.py --input requirements.json --output design.json
```

Output shape is the same across clouds: `recommended_pattern`, `service_stack` / services,
`estimated_monthly_cost_usd`, `pros`, `cons`.

A worked example for the AWS path is checked in at `assets/aws/sample_input.json` (a 50k-user
SaaS platform, $1500/mo budget) with the expected recommendation in `assets/aws/expected_output.json`
("Modern Three-Tier Application") — use it to confirm the shim is wired up, or as a template
for your own requirements file.

**Validation checkpoint (all three members):** confirm the recommended pattern matches the
team's operational maturity and compliance requirements before generating IaC. A
Kubernetes pattern handed to a team with no Kubernetes experience is a failure mode, not
a success.

**Cost gate here:** if `estimated_monthly_cost_usd` exceeds the budget, change the pattern
now — do not proceed to Step 3.

### Step 3 — Generate IaC

```bash
# AWS — SAM, CDK, or Terraform from one command
python scripts/run_aws.py stack --app-name my-app --region us-east-1 --format sam      # → template.yaml
python scripts/run_aws.py stack --app-name my-app --format cdk
python scripts/run_aws.py stack --app-name my-app --format terraform

# Azure — Bicep (recommended)
python scripts/azure/bicep_generator.py --arch-type web-app --output main.bicep
python scripts/azure/bicep_generator.py --arch-type microservices --output main.bicep

# GCP — gcloud script, Terraform, or both
python scripts/gcp/deployment_manager.py --app-name my-app --pattern serverless_web \
  --region us-central1 --format both
```

Example Bicep output shape (Azure web app):

```bicep
param environment string = 'dev'
param location string = resourceGroup().location
param appName string = 'myapp'

resource appServicePlan 'Microsoft.Web/serverfarms@2023-01-01' = {
  name: '${environment}-${appName}-plan'
  location: location
  sku: { name: 'P1v3', tier: 'PremiumV3', capacity: 1 }
  properties: { reserved: true }
}

resource appService 'Microsoft.Web/sites@2023-01-01' = {
  name: '${environment}-${appName}-web'
  location: location
  properties: {
    serverFarmId: appServicePlan.id
    httpsOnly: true
    siteConfig: { linuxFxVersion: 'NODE|20-lts', minTlsVersion: '1.2', ftpsState: 'Disabled', alwaysOn: true }
  }
  identity: { type: 'SystemAssigned' }
}
```

Example Terraform output shape (GCP Cloud Run + Firestore):

```hcl
resource "google_cloud_run_v2_service" "api" {
  name     = "${var.environment}-${var.app_name}-api"
  location = var.region
  template {
    containers {
      image = "gcr.io/${var.project_id}/${var.app_name}:latest"
      resources { limits = { cpu = "1000m", memory = "512Mi" } }
    }
    scaling { min_instance_count = 0, max_instance_count = 10 }
  }
}
```

Example SAM output shape (AWS serverless):

```yaml
ApiFunction:
  Type: AWS::Serverless::Function
  Properties:
    Handler: index.handler
    Runtime: nodejs20.x
    MemorySize: 512
    Events:
      ApiEvent:
        Type: Api
        Properties: { Path: /{proxy+}, Method: ANY }
DataTable:
  Type: AWS::DynamoDB::Table
  Properties:
    BillingMode: PAY_PER_REQUEST
    KeySchema:
      - { AttributeName: pk, KeyType: HASH }
      - { AttributeName: sk, KeyType: RANGE }
```

### Step 4 — Deploy

```bash
# AWS
aws cloudformation create-stack --stack-name my-app-stack \
  --template-body file://template.yaml --capabilities CAPABILITY_IAM
cdk deploy            # or Terraform: terraform init && terraform apply

# Azure
az deployment group create --resource-group rg-myapp-dev \
  --template-file infra/main.bicep --parameters environment=dev
az bicep build --file main.bicep          # preflight: compiles to ARM JSON
az deployment group validate --resource-group rg-myapp-dev --template-file main.bicep

# GCP
gcloud run deploy my-app-api --image gcr.io/$PROJECT_ID/my-app:latest \
  --region us-central1 --platform managed --min-instances 0 --max-instances 10
```

### Step 5 — Detailed cost optimization (post-deploy, then monthly)

```bash
# AWS
python scripts/run_aws.py cost --resources inventory.json --monthly-spend 2000

# Azure
python scripts/azure/cost_optimizer.py --config resources.json --json

# GCP
python scripts/gcp/cost_optimizer.py --resources inventory.json --monthly-spend 2000 --json
```

Output shape (all three): current monthly spend, prioritized recommendations
(high/medium/low) covering idle resource removal, right-sizing, reserved/committed
purchases, and storage tiering, plus total potential savings.

**For detailed quotes use the official calculators** — the AWS Pricing Calculator, the
Azure Pricing Calculator, and the [GCP Pricing Calculator](https://cloud.google.com/products/calculator).
This skill's estimates are for pattern comparison, not procurement.

### Step 6 — CI/CD

```yaml
# GitHub Actions deploying Bicep to Azure (oidc auth, no long-lived secrets)
permissions: { id-token: write, contents: read }
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: azure/login@v2
        with:
          client-id: ${{ secrets.AZURE_CLIENT_ID }}
          tenant-id: ${{ secrets.AZURE_TENANT_ID }}
          subscription-id: ${{ secrets.AZURE_SUBSCRIPTION_ID }}
      - uses: azure/arm-deploy@v2
        with: { resourceGroupName: rg-myapp-dev, template: ./infra/main.bicep, parameters: environment=dev }
```

GCP equivalent: `cloudbuild.yaml` with the `docker`, `push`, and `gcloud run deploy` steps,
wired via `gcloud builds triggers create github`. AWS: CodePipeline, or the same GitHub
Actions pattern with `aws-actions/amazon-aws-deploy-stack`.

### Step 7 — Security review (required) and deployment-failure recovery

Security checklist, per cloud:

| Concern | AWS | Azure | GCP |
|--------|-----|-------|-----|
| Identity | IAM least privilege + Cognito | Entra ID + RBAC + Managed Identity | IAM predefined roles + Workload Identity |
| Secrets | Secrets Manager / Parameter Store | Key Vault references in App Settings | Secret Manager |
| Network | private subnets, VPC endpoints, WAF | NSGs, Private Endpoints, App Gateway WAF | VPC Service Controls, org policies |
| Encryption | TLS 1.2+ in transit, KMS at rest | TLS 1.2+, platform or customer-managed keys | TLS, Cloud KMS customer-managed keys |
| Audit | CloudTrail | Defender for Cloud, Azure Policy | Cloud Audit Logs |

**Deployment failure recovery (from the AWS member — the most complete of the three):**

1. Get the failure reason (don't guess):
   ```bash
   aws cloudformation describe-stack-events --stack-name my-app-stack \
     --query 'StackEvents[?ResourceStatus==`CREATE_FAILED`]'
   ```
2. Read the service logs (CloudWatch Logs for Lambda/ECS; Azure Activity Log;
   `gcloud logging read "resource.type=cloud_run_revision"` for Cloud Run).
3. Fix the template or resource config.
4. **Delete the failed stack before retrying** — CloudFormation stacks in a failed state
   block redeploy:
   ```bash
   aws cloudformation delete-stack --stack-name my-app-stack
   aws cloudformation wait stack-delete-complete --stack-name my-app-stack
   aws cloudformation create-stack ...
   ```

**Common failure causes by cloud:** IAM/RBAC permission errors (all three); quota
exceeded (Service Quotas / Azure Usage+quotas / GCP IAM & Admin > Quotas); resource
provider not registered on Azure (`az provider register --namespace Microsoft.Web`);
globally-unique name collisions (Azure storage/web apps); region/API not enabled on GCP
(`gcloud services enable`); container startup failure on Cloud Run (check health checks).

---

## Cross-cloud anti-patterns

Semantically equivalent traps across clouds (merged from the Azure and GCP tables; the
AWS member had none — its guidance is covered by `references/aws/best_practices.md`):

| Anti-pattern | Why it fails | Do this instead |
|---|---|---|
| Hand-writing ARM JSON for new Azure projects | Verbose, no modules, error-prone | Bicep — compiles to ARM |
| Secrets in App Settings / env vars | Visible in portal and logs, no rotation | Key Vault / Secrets Manager / Secret Manager references |
| One large AKS/GKE node pool | Cannot tune per workload | Multiple node pools: system, app, jobs |
| Public endpoints on PaaS | Exposed attack surface | Private Endpoints / VPC endpoints / Private Service Connect |
| Over-provisioning "just in case" | Wasted spend from month one | Start small, autoscale, right-size monthly |
| Single shared resource group / default VPC for prod | Blast radius, no isolation | One RG per environment per workload; custom VPC with private subnets |
| No tagging/labels | Cannot track cost or ownership | Tag: environment, owner, cost-center, app-name |
| Single-region for a SaaS SLA | One region outage = full downtime | Multi-region with global load balancing / Front Door / Cloud Load Balancing |
| Cloud Functions for long tasks | Cold starts; 1st-gen timeout was 9 min, 2nd gen raised it to 60 min — the ceiling is generation-dependent | Cloud Run for long-lived or always-warm tasks; confirm the function's generation before assuming any specific timeout |
| BigQuery on-demand at heavy consistent volume | Unpredictable cost at scale | BigQuery slots (flat-rate) for consistent workloads |

---

## Output formats

- **Architecture design:** pattern recommendation with rationale, service stack (ASCII
  diagram), order-of-magnitude monthly cost estimate, pros/cons.
- **IaC:** one file per cloud-native format, params/variables for environment + app name.
- **Cost analysis:** current spend breakdown, prioritized action list (high/medium/low)
  with estimated savings per action, implementation checklist.

---

## Fix applied: AWS scripts were not runnable as documented

The bundled AWS modules (`architecture_designer.py`, `serverless_stack.py`,
`cost_optimizer.py`) are **importable classes with no `__main__` entry point and no
argparse**. The AWS member's documented invocations
(`python scripts/architecture_designer.py --input requirements.json`,
`python scripts/serverless_stack.py --app-name my-app --region us-east-1`) therefore
**silently produce no output** — verified by execution. The Azure and GCP scripts are
genuine CLIs and run as documented (also verified).

Rather than drop the (otherwise correct and detailed) AWS tooling, the merged skill ships
**`scripts/run_aws.py`**, a thin CLI shim that imports the AWS classes and exposes the
documented flags:

```bash
python scripts/run_aws.py design --input requirements.json
python scripts/run_aws.py stack  --app-name my-app --format sam|cdk|terraform
python scripts/run_aws.py cost   --resources inventory.json --monthly-spend 2000
```

All three subcommands were executed successfully here (design returned "Modern Three-Tier
Application" for the sample requirements; stack produced valid SAM and Terraform; cost
produced a recommendation list).

---

## Confidence & unverified claims

| Claim | Status | Note |
|-------|--------|------|
| Azure and GCP scripts run exactly as their members document | **High — independently re-verified** | Azure `architecture_designer.py` (`--app-type web_app --users 5000 --json`) returned `app_service_web` with a full service stack; GCP `architecture_designer.py` returned `Microservices on GKE` with a $324.40/mo estimate including the $74.40 GKE management fee. Both ran as documented. |
| AWS scripts were broken as documented; the shim fixes them | **High — independently re-verified** | Confirmed `python3 scripts/aws/architecture_designer.py --input req.json` prints nothing and exits 0 (no `__main__`, no argparse). The shim's `design`, `stack --format sam`, and `cost` subcommands all produced valid output when re-run here. |
| GCP "Cloud Functions 9-minute timeout" anti-pattern | **Corrected — was outdated** | The 9-minute ceiling was the **1st-generation** Cloud Functions limit. **2nd generation raised the max timeout to 60 minutes.** The source skill stated the limit flatly, which would mislead a user on 2nd-gen functions. Corrected in the anti-patterns table to be generation-dependent; the *recommendation* (prefer Cloud Run for long tasks) still stands on cold-start and always-warm grounds. |
| Step-ordering conflict resolved as "cost twice" | **High** | Resolution is derived from the members' own artifacts: Azure's design JSON returns `estimated_monthly_cost_usd` at Step 2, while all three cost optimizers require a real resource inventory — so the two cost activities are demonstrably distinct. |
| Security-review-is-required resolution | **High** | 2 of 3 members; and it is the only defensible production default. AWS's differing final step is retained as failure-recovery content, not discarded. |
| IaC-language decision rule (native per cloud, Terraform for multi-cloud) | **High** | Terraform is the only tool all three members list. |
| All monthly cost figures (e.g. "$20-50/mo serverless MVP", "$40-80/mo Azure web app", "$15-40/mo Cloud Run") | **Unverified — illustrative only** | Cloud list prices change and depend on region, reservation status, and traffic. Never quote these as commitments; re-run the official calculator. |
| GCP "Ignoring sustained use discounts → missing 20-30% automatic savings" | **Unverified, possibly outdated** | SUDs existed as automatic tiered discounts for sustained VM use, but GCP discount programs change frequently and a web check returned no current confirmation. Verify against the current [GCP SUD documentation](https://cloud.google.com/compute/docs/sustained-use-discounts) and [CUD documentation](https://cloud.google.com/compute/docs/committed-use-discounts) before relying on the 20-30% figure. |
| Resource API versions in generated templates (e.g. `Microsoft.Web/sites@2023-01-01`, `Microsoft.Sql/servers@2023-05-01-preview`) | **Medium** | Valid at authoring time of the source skills; Azure/AWS API versions are continuously retired — re-validate against the current provider docs before production deploy. Using a preview API (`05-01-preview`) in production is itself worth avoiding. |
| Lambda runtime `nodejs20.x`, Aurora Postgres `VER_15_2`, Bicep `NODE|20-lts` | **Medium** | All real, but dated; newer runtimes/versions exist by 2026. Upgrade path, not a correctness issue. |
| Pattern catalogs per cloud | **High** | Taken directly from each member's reference docs; the differing sets are a feature. |

**Overall confidence: high.** The three members were structurally near-identical
(same 6-step workflow, same requirements JSON, same script names), which made the conflicts
legible rather than subtle. The main risk is staleness of cloud-specific API versions,
SKUs, and prices — flagged above and unavoidable in any cloud skill that is not
continuously refreshed.

---

## Related skills

- `terraform-patterns` — Terraform module design (use for the multi-cloud path in Rule 3)
- `ci-cd-pipeline-builder` — pipeline construction for Cloud Build / Azure DevOps / GitHub Actions
- `docker-containerization` — container images that ECS/AKS/Cloud Run/GKE will run
- `security-review` / `compliance-audit` — deeper compliance work than Step 7's checklist
