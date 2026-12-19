---
name: devops-automation
description: DevOps automation for CI/CD pipelines, infrastructure as code, container deployment, and rollback. Use when setting up a GitHub Actions or CircleCI pipeline, scaffolding Terraform/OpenTofu modules for AWS/GCP/Azure, choosing a deployment strategy (blue-green vs rolling), executing a production deployment or rollback with health-check gates, or deciding between Terraform, Pulumi, and cloud-native IaC. Covers pipeline generation, IaC module structure, ECS/EKS/AKS deploy flows, and multi-cloud vs single-cloud strategy.
version: 2.0.0
metadata:
  consolidated_from:
    - senior-devops
  family: devops-automation
  domain: engineering
  merge_notes: >
    Single-member family. Original senior-devops/SKILL.md shipped three Python
    "tools" (pipeline_generator.py, terraform_scaffolder.py, deployment_manager.py)
    whose documented CLIs did not exist and whose bodies were identical
    stubs, plus three reference .md files that were identical placeholder
    boilerplate. All six were dropped as unverifiable; their documented
    outputs are now shipped as real, copy-pasteable templates inline.
    No multi-member conflicts; internal inconsistencies fixed (see
    "Corrections from the source skill").
---

# DevOps Automation

Complete toolkit for CI/CD, infrastructure as code, and deployment automation
across AWS, GCP, and Azure. Consolidated from the `senior-devops` skill.

## When to use

Reach for this skill when the user wants to:

- **Build a pipeline** — "set up CI/CD", "add a GitHub Actions workflow",
  "scaffold a CircleCI config", "add build/test/security/deploy stages"
- **Scaffold infrastructure** — "create a Terraform module for an ECS service",
  "set up IaC for GKE/AKS", "structure our Terraform repo"
- **Deploy or roll back** — "deploy to production", "do a blue-green deploy",
  "roll back to the previous version", "the deploy failed, revert it"
- **Choose tooling** — "Terraform vs Pulumi vs CloudFormation/Bicep",
  "should we go multi-cloud", "single cloud or hybrid"
- **Fix a broken deploy flow** — deploy failing, health check never passes,
  rollback didn't work, pipeline stages in the wrong order

Do **not** use for cloud architecture design deep-dives (VPC layout, cost
optimization, managed-service selection) — those belong to the cloud-architect
skills referenced under "Companion skills".

---

## Modes / frameworks

All three modes come from the source member `senior-devops`. They are
complementary approaches to different jobs, not competing alternatives — pick
by job, and they chain in order (Mode 1 → Mode 2 → Mode 3).

### Mode 1 — Pipeline-first CI/CD (source: senior-devops)

Scaffold a CI/CD config for **GitHub Actions** or **CircleCI** with stages for
build, test, security scan, and deploy. Ship as a staged workflow: lint and
unit-test on every push and PR; build the container only after tests pass;
deploy only from the protected branch.

```yaml
# .github/workflows/ci.yml
name: CI/CD Pipeline
on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  build-and-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Set up Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '20'
          cache: 'npm'
      - run: npm ci
      - run: npm run lint
      - run: npm test -- --coverage
      - name: Upload coverage
        uses: codecov/codecov-action@v4

  build-docker:
    needs: build-and-test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Log in to registry
        uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - name: Build and push image
        uses: docker/build-push-action@v5   # pin a recent major; bump via Dependabot/Renovate
        with:
          push: ${{ github.ref == 'refs/heads/main' }}
          tags: ghcr.io/${{ github.repository }}:${{ github.sha }}

  deploy:
    needs: build-docker
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to ECS
        run: |
          aws ecs update-service \
            --cluster production \
            --service app-service \
            --force-new-deployment
```

> The registry **login step is required** — `build-push-action` with `push: true`
> and no authentication fails with `unauthorized`. Keep it inside the job that
> pushes, and never log in in jobs that don't push.

**Stage ordering rule:** test → build image → deploy. Never build the image
before tests pass; never deploy on a PR (gate with `if:` on the protected branch).

### Mode 2 — IaC-first infrastructure (source: senior-devops)

Generate, validate, and plan Terraform modules. Enforce a consistent module
structure and **always run `validate` + `plan` before `apply`**.

```hcl
# modules/ecs-service/main.tf
resource "aws_ecs_task_definition" "app" {
  family                   = var.service_name
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = var.cpu
  memory                   = var.memory

  container_definitions = jsonencode([{
    name      = var.service_name
    image     = var.container_image
    essential = true
    portMappings = [{
      containerPort = var.container_port
      protocol      = "tcp"
    }]
    environment = [for k, v in var.env_vars : { name = k, value = v }]
    logConfiguration = {
      logDriver = "awslogs"
      options = {
        awslogs-group         = "/ecs/${var.service_name}"
        awslogs-region        = var.aws_region
        awslogs-stream-prefix = "ecs"
      }
    }
  }])
}

resource "aws_ecs_service" "app" {
  name            = var.service_name
  cluster         = var.cluster_id
  task_definition = aws_ecs_task_definition.app.arn
  desired_count   = var.desired_count
  launch_type     = "FARGATE"

  network_configuration {
    subnets          = var.private_subnet_ids
    security_groups  = [aws_security_group.app.id]
    assign_public_ip = false
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.app.arn
    container_name   = var.service_name
    container_port   = var.container_port
  }
}
```

`aws_security_group.app` and `aws_lb_target_group.app` are defined elsewhere in
the same module (security group and ALV target group resources) — include them
in the real module; they are elided here for brevity.

**IaC tool selection rule (source: senior-devops):**

| Tool | Use when |
|------|----------|
| **Terraform / OpenTofu** | Default. One language (HCL) across AWS/Azure/GCP and thousands of providers; remote state backends (S3, GCS, Azure Blob); plan-before-apply prevents drift surprises |
| **Pulumi** | Team strongly prefers TypeScript/Python/Go/C# over HCL; wants native loops, conditionals, unit tests |
| **CloudFormation** | AWS-only shop needing native features Terraform can't replicate (StackSets, Service Catalog) |
| **Bicep** | Azure-only shop wanting simpler syntax than ARM |
| **Cloud Deployment Manager** | GCP-only — rare; most GCP teams prefer Terraform |

> **Rule of thumb:** Terraform/OpenTofu unless you are 100% committed to a single
> cloud AND the cloud-native tool offers a feature Terraform cannot replicate.

**Cloud strategy rule (source: senior-devops):**

- **Single-cloud (default)** — lower operational complexity, deeper
  managed-service integration, better cost leverage via committed-use discounts
- **Multi-cloud** — only when mandated by compliance/data residency, an
  acquisition lands you on a different cloud, or you genuinely need
  best-of-breed across providers (e.g. AWS compute + GCP ML)
- **Hybrid** — on-prem + cloud; regulated workloads must stay on-prem while
  burst/non-sensitive workloads run in the cloud

> Start single-cloud. Add a second cloud only when there is a concrete business
> or compliance driver — not for theoretical redundancy.

### Mode 3 — Deployment strategy + rollback (source: senior-devops)

Orchestrate deployments with **blue/green** or **rolling** strategy, a
health-check gate before traffic switches, and automatic rollback on failure.

```yaml
# k8s/deployment-blue.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: app-blue
  labels:
    app: myapp
    slot: blue      # slot label distinguishes blue from green
spec:
  replicas: 3
  selector:
    matchLabels:
      app: myapp
      slot: blue
  template:
    metadata:
      labels:
        app: myapp
        slot: blue
    spec:
      containers:
        - name: app
          image: ghcr.io/org/app:1.2.3
          readinessProbe:       # gate: pod must pass before traffic switches
            httpGet:
              path: /healthz
              port: 8080
            initialDelaySeconds: 10
            periodSeconds: 5
          resources:
            requests:
              cpu: "250m"
              memory: "256Mi"
            limits:
              cpu: "500m"
              memory: "512Mi"
```

**Strategy decision rule:**

- **Blue/green** — when you need instant switch and instant rollback (the old
  slot stays warm), can afford roughly 2x the compute during the switch, and
  the service is stateless or can share external state. Cost: double capacity
  for the duration of the switch.
- **Rolling** — when you want to avoid extra capacity, can tolerate a mixed
  old/new population during the rollout, and the app is backward/forward
  compatible across the rollout window (schema and API compat both directions).
- Use **canary** (progressive traffic shift) as the refined form of rolling
  when blast radius must be minimized — shift a small percentage, watch error
  rate and latency, then complete or abort.

Never switch traffic until the readiness probe on the new slot is healthy and
`rollout status` reports success.

---

## Conflict resolutions (decision rules)

This family has one member, so the conflicts are internal to it. Each was run
through the multi-hypothesis engine and resolved as follows.

### C1 — Documented tool CLIs vs. what the tools actually do (RESOLVED: drop tools)

**Conflict:** The source skill advertised three automated scripts with rich
CLIs — `pipeline_generator.py --platform=github --stages=...`,
`terraform_scaffolder.py --provider=aws --module=ecs-service`,
`deployment_manager.py deploy --env=... --strategy=blue-green --health-check-url=...`
— but all three files are byte-identical stubs: `# Main logic here`, an empty
`findings` list, and an argparse that accepts only `target`, `--verbose`,
`--json`, `--output`. **Every documented flag does not exist.**

**Hypotheses considered:**
1. *Docs are aspirational roadmap, code lags* — would mean keeping docs, writing
   the code. Plausible intent, but the code gives no scaffold toward the
   documented behavior; writing all three faithfully is a large build with no
   way to validate it here (no AWS/kubectl/docker in this environment).
2. *Code is the truth, docs are wrong* — would mean the skill offers a generic
   path-analyzer, which is useless for DevOps and contradicts the entire body
   of the skill.
3. *Both worthless; the real content is the inline templates* — the YAML, HCL,
   and Kubernetes manifests in the skill body are genuine, correct, and
   copy-pasteable. **Chosen.**

**Resolution:** Drop all three scripts. Ship their documented outputs as real,
verifiable templates inline (Mode 1/2/3). The skill delivers exactly the
capability it promises — as templates rather than as non-functional tooling.
**Confidence: high.** Executing a script that prints `findings: 0` while
claiming to scaffold a pipeline is strictly worse than a template the user
can read and trust.

### C2 — "Three core capabilities through automated scripts" framing (RESOLVED: reframe)

**Conflict:** The Quick Start section claims capability delivery "through
automated scripts." That claim is unsupported (see C1).

**Resolution:** Reframe as template-driven capability delivery. Same three
capabilities, honest mechanism. **Confidence: high.**

### C3 — Rollback command targets the wrong deployment name (RESOLVED: fix)

**Conflict:** Mode 3 defines the deployment as `app-blue` (slot-suffixed), but
the rollback procedure runs `kubectl rollout undo deployment/app -n production`
— a resource that does not exist in the blue/green layout. Following the
procedure as written fails.

**Resolution:** In blue/green, rollback is a **traffic switch back to the warm
old slot**, not a rollout undo. Corrected in the procedure below: patch the
service selector back to the previous slot, verify, and keep the failed slot
for inspection. Use `rollout undo` only for plain rolling deployments.
**Confidence: high** — the two mechanisms are genuinely different and the
source skill conflated them.

### C4 — Blue/green vs rolling (RESOLVED: keep both, conditional)

**Conflict:** Neither is universally right; they trade capacity for speed.

**Resolution:** Keep both as Mode 3 sub-strategies with an explicit
"blue/green when / rolling when" rule (above). **Confidence: high.**

### C5 — Terraform vs Pulumi vs cloud-native (RESOLVED: keep all, conditional)

**Resolution:** Already a conditional table in the source; preserved verbatim
with the rule of thumb. **Confidence: high.**

---

## Step-by-step procedure

Run these in order. Each step gates the next — do not skip ahead.

### 1. Infrastructure changes (Terraform / OpenTofu)

```bash
# a. Create or update the module (use Mode 2 template as the starting point)
mkdir -p infra/modules/ecs-service

# b. Init, validate, and plan — review the diff BEFORE applying
terraform -chdir=infra init
terraform -chdir=infra validate
terraform -chdir=infra plan -out=tfplan

# c. Apply only after plan review
terraform -chdir=infra apply tfplan

# d. Verify resources are healthy
aws ecs describe-services --cluster production --services app-service \
  --query 'services[0].{Status:status,Running:runningCount,Desired:desiredCount}'
```

**Gate:** a human reads the plan output. If `plan` shows an unexpected
destroy/replace on a production resource, stop and investigate drift before
applying.

### 2. Application deployment

```bash
# a. Generate or update the pipeline config (Mode 1 template)
#    Commit it; the pipeline is what performs the steps below.

# b. Build and tag the image with the git SHA (immutable, traceable)
docker build -t ghcr.io/org/app:$(git rev-parse --short HEAD) .
docker push ghcr.io/org/app:$(git rev-parse --short HEAD)

# c. Deploy with a health-check gate (blue/green shown)
#    New slot is created; traffic has NOT switched yet
kubectl apply -f k8s/deployment-blue.yaml -n production

# d. Verify the new slot is up and passing probes
kubectl get pods -n production -l app=myapp,slot=blue
kubectl rollout status deployment/app-blue -n production

# e. Switch traffic only after d. succeeds
kubectl patch service app-svc -n production \
  -p '{"spec":{"selector":{"slot":"blue"}}}'

# f. Confirm live traffic is served by the new slot
curl -sf https://app.example.com/healthz || echo "TRAFFIC SWITCH FAILED — investigate"
```

**Gate:** step (e) runs only after step (d) reports success. The health check
in (f) is the final confirmation, not the gate.

### 3. Rollback procedure

**Blue/green deployment** — switch traffic back to the still-warm previous slot:

```bash
# Previous slot is green; flip the selector back
kubectl patch service app-svc -n production \
  -p '{"spec":{"selector":{"slot":"green"}}}'

# Verify live traffic is healthy on the old slot
kubectl get pods -n production -l app=myapp,slot=green
curl -sf https://app.example.com/healthz || echo "ROLLBACK FAILED — escalate"
```

**Rolling deployment** — undo the rollout:

```bash
kubectl rollout undo deployment/app -n production
kubectl rollout status deployment/app -n production

kubectl get pods -n production -l app=myapp
curl -sf https://app.example.com/healthz || echo "ROLLBACK FAILED — escalate"
```

**Rollback rule:** prefer the mechanism that matches how you deployed. Do not
`rollout undo` a blue/green slot deployment — it mutates the slot you may want
to inspect, and the warm old slot gives you a one-command, zero-build revert.

---

## Output format

When this skill produces an artifact, structure it as:

1. **What I changed** — files created/modified, one line each
2. **Gates and their status** — each validation step (terraform validate,
   plan review, readiness probe, rollout status, health check) with pass/fail
3. **Traffic state** — which slot/version is live, confirmed by the health check
4. **Rollback path** — the exact command that reverts this change, stated
   before it might be needed
5. **Next action or blocker** — what must happen before this is safe to
   promote further

For a deployment, never report success on the apply/push alone — success is
the health check on live traffic.

---

## Corrections from the source skill

Applied while consolidating `senior-devops`:

| # | Defect in source | Fix here |
|---|------------------|----------|
| 1 | Three scripts advertised with rich CLIs; all three are identical stubs whose documented flags do not exist | Scripts dropped; outputs shipped as real inline templates |
| 2 | "Three core capabilities through automated scripts" claim | Reframed as template-driven |
| 3 | Three reference `.md` files are identical placeholder boilerplate ("Scenario 1/2/3", TypeScript samples in a DevOps doc); referenced as if they held real guidance | Dropped; substantive guidance is now inline |
| 4 | `docker/build-push-action` with `push: true` but no registry login — the push fails as `unauthorized` | Added `docker/login-action` step |
| 5 | Rollback section runs `kubectl rollout undo deployment/app` against a blue/green deployment named `app-blue` — wrong resource, wrong mechanism | Rollback is now a selector flip back to the warm slot |
| 6 | Frontmatter missing `version` and `metadata` | Added |
| 7 | `gcp-cloud-architect` listed as "coming soon" — unverifiable status claim | Companion table now describes capability only, no availability claims |

---

## Companion skills

For cloud-specific deep dives, invoke the cloud architect skill rather than
improvising:

| Skill | Cloud | Use for |
|-------|-------|---------|
| **aws-solution-architect** | AWS | ECS/EKS, Lambda, VPC design, cost optimization |
| **azure-cloud-architect** | Azure | AKS, App Service, Virtual Networks, Azure DevOps |
| **gcp-cloud-architect** | GCP | GKE, Cloud Run, VPC, Cloud Build |
| **terraform-patterns** | All | Module structure, state isolation, CI/CD integration for Terraform |

For container build/run concerns specifically (Dockerfile quality, image
layering, multi-stage builds), use the containerization skill rather than this
one — this skill consumes the image, it does not optimize it.

---

## Confidence & unverified claims

**Overall confidence in the consolidated skill: high.** Every technique here
is inline, readable, and not dependent on any external file or unimplemented
tool. Specifics:

- **High** — CI/CD stage ordering, Terraform validate→plan→apply gating, the
  blue/green slot technique and its traffic-switch mechanism, the IaC
  tool-selection table, the single/multi/hybrid cloud rule. These are
  standard, internally consistent, and inspectable directly in this file.
- **High** — C1/C2/C3/C4/C5 resolutions. C1 and C2 are verifiable by reading
  the source scripts; C3 is an internal inconsistency demonstrable from the
  source's own text.
- **Medium** — Pinned action versions (`actions/checkout@v4`, `setup-node@v4`,
  `docker/build-push-action@v5`, `login-action@v3`, `codecov-action@v4`).
  These were valid majors at consolidation time, but the right long-term
  practice is to bump them deliberately via Dependabot/Renovate rather than
  trust any pinned number indefinitely. No web search was spent here: the
  material correctness point is the **missing login step**, which was fixed,
  not the exact major version.
- **Low / not claimed** — This skill no longer claims any executable tooling.
  If the three dropped scripts are ever reinstated as real generators, they
  must be built against their documented CLIs and validated in an environment
  with the target CLIs present; do not re-add them from this file alone.

**One deliberate non-claim:** the ECS module snippet elides the security group
and target group resources. It is labeled as elided rather than presented as
complete, so it cannot be mistaken for a ready-to-apply module.
