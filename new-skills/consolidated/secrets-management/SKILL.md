---
name: secrets-management
description: "Use when managing secrets anywhere in the stack: standing up or operating HashiCorp Vault and cloud secret stores (AWS Secrets Manager, Azure Key Vault, GCP Secret Manager), authoring Vault policies/auth methods/secret engines, planning or running secret rotation, auditing who accessed which secret, responding to a leaked API key, password, token, or certificate, scrubbing committed secrets from git history, auditing .env files for leaks, adding pre-commit or CI secret scanning, or validating required environment variables."
version: 1.0.0
metadata:
  category: engineering
  domain: security / infrastructure / devops / configuration management
  tier: powerful
  merged_from:
    - secrets-vault-manager
    - env-secrets-manager
---

# Secrets Management

Comprehensive secret lifecycle skill covering **both layers** of the problem:

- the **infrastructure layer** — Vault clusters, cloud secret stores, auth methods, secret engines, rotation automation, audit pipelines, and emergency containment; and
- the **application/repo layer** — `.env` hygiene, secret leak detection in working trees and git history, pre-commit/CI scanning gates, and environment-variable validation.

The two source skills divided this along a clean seam: `secrets-vault-manager` owned the infrastructure, `env-secrets-manager` owned local dev and repo hygiene. They overlapped deliberately in three places (cloud provider selection, rotation workflow, audit logging) — those overlaps are resolved in [Conflict resolutions](#conflict-resolutions) and preserved as distinct [Modes](#modes).

---

## When to use

Reach for this skill when the user needs to:

- Stand up, migrate, or operate a secret store (Vault cluster, AWS Secrets Manager, Azure Key Vault, GCP Secret Manager).
- Author Vault policies, auth methods (AppRole / Kubernetes / OIDC), or configure secret engines (KV v2, database, PKI, transit, SSH).
- Choose between secret stores for a greenfield project or a migration.
- Plan or execute secret rotation — scheduled or emergency.
- Audit secret access for compliance (SOC 2, ISO 27001, HIPAA, PCI DSS) or for anomaly detection.
- Respond to a leaked credential: revoke, contain, assess blast radius, scrub history, notify.
- Check a repository for leaked secrets before pushing, or scrub them from history after the fact.
- Add pre-commit hooks or CI secret-scanning gates (gitleaks, detect-secrets).
- Validate that required environment variables are present and well-formed at startup/deploy.
- Wire secrets into Kubernetes workloads or CI/CD pipelines without baking them into images.

**When not to use:** general application secrets *generation* (e.g. "generate me a strong password") needs no skill; day-to-day Kubernetes operations belong elsewhere; a full incident-response process (forensics, legal, customer comms) is broader than this skill — use it for the secret-specific containment steps and hand off the rest.

---

## Modes

Each mode is a named approach inherited from a source member. Pick by situation; they are complementary, not competing.

### Mode 1 — Vault Infrastructure
*Source: `secrets-vault-manager` (SKILL.md, `references/vault_patterns.md`)*

For operating HashiCorp Vault itself: HA Raft deployment (3 nodes production / 5 for critical), auto-unseal via cloud KMS, namespaces or path-based isolation, policy hierarchy (global deny → environment base → service-specific → MFA-gated admin override), secret engine configuration, performance replication, response wrapping, batch tokens, snapshot backup/restore, and seal/unseal procedures.

Key defaults: integrated Raft storage; dual audit devices (file + syslog) because Vault fails requests if *all* audit devices fail; explicit `deny` on `sys/*` in every service policy; policy naming `{service}-{access-level}`.

### Mode 2 — Cloud Secret Store
*Source: both members (`secrets-vault-manager` `references/cloud_secret_stores.md`; `env-secrets-manager` provider comparison + access patterns)*

For selecting and integrating a managed secret store. Selection rule (both members agree):

- **Single cloud** → the cloud-native store (tightest IAM integration, least operational overhead).
- **Multi-cloud / hybrid, or dynamic secrets / PKI / transit / SSH CA needed** → HashiCorp Vault.
- **Kubernetes-heavy** → any backend + External Secrets Operator, or Vault Agent Injector.

Application access patterns (from `env-secrets-manager`): SDK/API pull, sidecar injection, init container, or Secrets Store CSI Driver. Cross-cloud migration uses a dual-write → dual-read → cut-over → cleanup sequence.

### Mode 3 — Rotation Program
*Source: both members*

For keeping credential lifetime bounded. Two sub-styles, kept side by side:

- **Planned rotation** (`env-secrets-manager` phases): detect → generate → deploy to all consumers → verify each authenticates → revoke old only after all consumers healthy → update metadata. Zero downtime by design.
- **Type-specific technique** (`secrets-vault-manager`): dual-account A/B swap for database passwords, overlap window for API keys, ACME/Vault PKI for certificates, CA-signed short-lived certificates for SSH, dynamic generation for service tokens, key versioning/rewrap for encryption keys.

Run `scripts/rotation_planner.py` to turn a JSON inventory into an urgency-ranked schedule.

### Mode 4 — Repo & Env Hygiene
*Source: `env-secrets-manager` (SKILL.md, `references/secret-patterns.md`, `references/validation-detection-rotation.md`)*

For keeping secrets out of version control and keeping required config honest: `.env`/`.env.example` lifecycle, working-tree and git-history scanning, pre-commit/CI gates, and startup validation of required environment variables.

Tools: `scripts/env_auditor.py` (full-tree scan, severity-ranked, JSON output for CI), `scripts/scan_secrets.sh` (staged-diff pre-commit guard), `scripts/scan_history.sh` (post-incident history scan), `scripts/validate_env.sh` (required-var validation), plus `gitleaks` / `detect-secrets` integrations.

### Mode 5 — Audit Analytics
*Source: both members*

For visibility and compliance. `secrets-vault-manager` contributes the *what to log* matrix (event → priority → retention) and compliance reporting (access inventory, rotation compliance, policy drift, orphaned secrets). `env-secrets-manager` contributes the *cloud-native audit trail* map (CloudTrail / Azure Activity+Diagnostic Logs / Cloud Audit Logs / Vault audit backend) and the alerting strategy (unknown IPs, bulk reads, access outside deployment windows, SIEM correlation, quarterly recertification).

Tool: `scripts/audit_log_analyzer.py` — flags volume spikes, multi-IP access, repeated failures, off-hours access, and broad path access from JSON-lines audit logs.

### Mode 6 — Incident Response
*Source: both members; severity grading from `secrets-vault-manager` `references/emergency_procedures.md`*

For a confirmed or suspected leak. Severity-graded (P0–P3) with containment targets, a phased procedure (contain → assess → recover → post-mortem), a communication template, Vault seal/unseal criteria, and a mass-rotation order. See [Step-by-step: leaked secret](#step-by-step-leaked-secret) below.

---

## Conflict resolutions

Where the two members gave divergent or apparently contradictory advice, the resolution is stated here as an explicit decision rule.

### CR1 — Revoke first, or rotate with overlap?
- `env-secrets-manager` planned workflow: **revoke the old credential last**, only after every consumer is confirmed healthy on the new one.
- `env-secrets-manager` emergency checklist (and `secrets-vault-manager` leak response): **revoke immediately**, then generate a replacement.

**Resolution — both are correct, for different situations. Rule:**
> **Confirmed or plausible leak → revoke FIRST.** The exposure window, not deployment smoothness, is the objective. Accept downtime; a live leaked credential is worse than a brief outage.
> **Scheduled/hygiene rotation → revoke LAST.** Use the overlap window (or dual-account swap) so rotation is zero-downtime and rollback is trivial.

The deciding factor is whether an adversary plausibly holds the value, not the credential type.

### CR2 — Are secrets-in-environment-variables an anti-pattern?
- `secrets-vault-manager` anti-pattern table: "Secrets in environment variables on CI — visible in build logs, process table."
- `env-secrets-manager` access patterns: sidecar may "inject them as environment variables."

**Resolution — these are different operations. Rule:**
> **Banned:** static secrets written into Docker images, CI YAML, `.env` files, or committed config — those values are recoverable from artifacts and logs.
> **Allowed, with a preference order:** runtime injection *into a process's environment*, where the value is fetched from a secret store at start and never persisted to disk or an image.
> **Preferred:** filesystem injection (sidecar-rendered file or Secrets Store CSI driver), because env vars are readable from `/proc/<pid>/environ` by any process on the host and leak into core dumps and crash reports.

### CR3 — Where do the two severities meet?
- `env-secrets-manager` grades **findings** critical/high/medium/low.
- `secrets-vault-manager` grades **incidents** P0–P3.

**Resolution — different axes; map between them:**

| Finding severity | Meaning | Incident grade | Response target |
|---|---|---|---|
| critical | Live credential pattern (e.g. `sk-`, `ghp_`, `AKIA`) | P0 if public, P1 if internal | immediate, ≤15 min containment for P0 |
| high | Likely credential (Slack token, PEM block, hardcoded secret/token/password assignment) | P1–P2 | 1–4 hours |
| medium | Possible exposure (plaintext JWT, suspicious doc value) | P2–P3 | verify context, then sanitize |
| low | — | P3 (expired/limited-scope credential) | 24 hours |

### CR4 — Which rotation cadence is authoritative?
Both members agree on the substance; the tables agree on database (30d), API keys (90d), SSH keys (90d), encryption keys (90d). One source row was imprecise: "TLS certificates — 60 days" was stated under a *frequency* heading but 60 days is the **renewal lead time**, not a cadence.

**Resolution:** certificates are renewed on a **lead time** (issue a new one 30–60 days before expiry; `rotation_planner.py` uses 60d as the interval default, which achieves the same effect). Cadence is a function of risk and certificate lifetime, not a fixed number — use the planner's per-type defaults as a floor, and shorten under active threat.

### CR5 — Is `.env` acceptable in production?
- `env-secrets-manager` best practice: "Use a secret manager as the production source of truth" and keep dev env files local and gitignored.
- The same skill's `.env`-focused tooling can read as though `.env` is fine generally.

**Resolution:** `.env` is a **local-development convenience only**. Production reads from a secret store (Mode 2). `scripts/validate_env.sh` still applies in production — it validates the *populated* environment, wherever the values came from.

### CR6 — Provider selection: cost-driven or capability-driven?
- `env-secrets-manager` leans on cost/overhead ("costs less than self-hosting" for single-cloud).
- `secrets-vault-manager` leans on capability (dynamic secrets, PKI, transit, multi-cloud).

**Resolution — capability first, cost as tiebreaker.** If you need dynamic secrets, short-lived cloud IAM generation, transit encryption, an SSH CA, or a uniform cross-cloud API, Vault wins regardless of cost. If you only need static secret storage in one cloud, the native store wins on both cost and operational overhead. Never let price talk you out of dynamic credentials if secret-lifetime reduction is a stated security control.

---

## Step-by-step procedure

Choose the track matching the request.

### Track A — "Set up secret management" (greenfield)

1. **Scope it.** Single cloud or multi-cloud? Kubernetes? Does the workload need dynamic credentials, certificates, or encryption-as-a-service? Record the answers.
2. **Select the store** using the CR6 rule. Default: cloud-native for single-cloud; Vault for multi-cloud or when dynamic secrets/PKI/transit are needed.
3. **If Vault:** apply Mode 1 defaults — 3-node Raft HA, auto-unseal via cloud KMS, dual audit devices, path-based or namespace isolation per environment.
4. **Define identities per service** — never shared service accounts. Each service gets its own auth identity and policy.
5. **Generate policy + auth config:** `scripts/vault_config_generator.py --app-name <svc> --auth-method <approle|kubernetes|oidc> --secrets "db-creds,api-key,..."`. Review the emitted HCL before applying.
6. **Prefer dynamic secrets** over static wherever the engine supports it (database, cloud IAM, SSH certificates).
7. **Wire consumption** — sidecar / init container / CSI driver / SDK pull (Mode 2), never baked into images.
8. **Turn on audit logging and alerting** (Mode 5) on day one, not after launch.
9. **Set rotation policy** and seed the inventory; run `scripts/rotation_planner.py --policy 90d` to produce the first schedule.
10. **Add repo-side gates** (Mode 4): `.gitignore` for env/key material, pre-commit gitleaks hook, CI secret scan, `.env.example` as the only committed env file.

### Track B — "Audit what we have"

1. **Repo layer:** `scripts/env_auditor.py /path/to/repo` (add `--json` for CI). Triage critical and high first.
2. **Validate config:** run or adapt `scripts/validate_env.sh` against the project's own required-variable list.
3. **Inventory the store:** list secrets, owners, environments, and last-rotation dates.
4. **Rotation pressure test:** `scripts/rotation_planner.py --inventory secrets.json --policy <30d|60d|90d>`. Treat CRITICAL (overdue) as immediate work.
5. **Access audit:** export audit logs and run `scripts/audit_log_analyzer.py --log-file <file> --threshold 3`. Lower the threshold to increase sensitivity.
6. **Compliance report** — access inventory, rotation compliance, policy drift, orphaned secrets (>90 days no access).
7. **Report findings** using the [output format](#output-format).

### Track C — "Rotate this secret" (planned)

Follow Mode 3 planned rotation: generate → deploy to all consumers → verify each authenticates → revoke old → update metadata. For database passwords use the dual-account A/B swap. For API keys use the overlap window with a monitoring check that the old key has zero usage before revocation.

### Step-by-step: leaked secret

Graded by CR3. For P0/P1:

**Phase 1 — Contain (0–15 minutes)**
1. Identify what leaked, where, when first exposed, and whether exposure is still active.
2. **Revoke at the source immediately** (CR1). Provider console/API, `vault token revoke`, `aws iam delete-access-key`, `ALTER ROLE ... PASSWORD`, certificate revocation via CA.
3. Remove the exposure: delete the file/artifact/log, force-push history scrub, request cache purge, contact vendor for log purge.
4. Deploy the rotated credential, restart affected services, verify health.

**Phase 2 — Assess (15–60 minutes)**
5. Audit blast radius: query audit logs for use of the credential inside the exposure window; look for unknown IPs and privilege escalation (could this credential reach *other* secrets?).
6. Notify: security team always; service owners; compliance if regulated data; legal if customer data; executives for P0.

**Phase 3 — Recover (1–24 hours)**
7. Rotate adjacent credentials anything the leaked one could reach.
8. Harden: pre-commit hooks, CI secret masking, access review on the leak's source.

**Phase 4 — Post-mortem (24–72 hours)**
9. Timeline, root cause, impact, remediation, preventive controls. Use the incident comms template in `references/emergency_procedures.md`.

**Do NOT seal Vault for a suspected secret leak** — revoke the secret instead. Reserve sealing for confirmed Vault-infrastructure compromise (see the seal/unseal criteria in `references/emergency_procedures.md`).

---

## Tools

All scripts are in `scripts/` and are self-contained.

**Fixes applied during merge** (the originals under `/root/.claude/skills` are untouched):
- `scan_secrets.sh` — patterns beginning with `-----BEGIN ...` were swallowed by grep as command-line options, so private-key and certificate blocks were *never detected*. Fixed with `grep -E -e "$pattern"`.
- `scan_secrets.sh` — the Redis connection pattern used `\|` inside an ERE, matching a literal pipe instead of alternating `redis`/`rediss`. Fixed.
- `references/cloud_secret_stores.md` — Azure Key Vault was described as "HSM-backed (FIPS 140-2 L2)" across the board; that holds only for the Premium / Managed HSM SKUs. Corrected, and the pricing row is now marked indicative-only.

---

## Tools

All scripts are in `scripts/` and are self-contained.

| Script | Purpose | Source |
|---|---|---|
| `scripts/env_auditor.py <path> [--json]` | Scan repo working tree for likely secrets; severity-ranked | env-secrets-manager |
| `scripts/scan_secrets.sh` | Pre-commit guard over staged changes | env-secrets-manager |
| `scripts/scan_history.sh` | Post-incident scan of full git history | env-secrets-manager |
| `scripts/validate_env.sh` | Fail deploy if required env vars missing/malformed | env-secrets-manager |
| `scripts/vault_config_generator.py --app-name X --auth-method Y --secrets Z` | Emit Vault policy HCL + auth setup commands | secrets-vault-manager |
| `scripts/rotation_planner.py --inventory f.json --policy 90d` | Urgency-ranked rotation schedule from inventory | secrets-vault-manager |
| `scripts/audit_log_analyzer.py --log-file f --threshold 3` | Anomaly detection over JSON-lines audit logs | secrets-vault-manager |

Deep reference material (provider matrices, Vault config, emergency playbooks, secret patterns, env validation in Node.js) is in `references/`.

---

## Output format

When this skill produces a deliverable, use this shape.

**Audit / findings report**
```
Secrets Audit — <scope>
Generated: <ISO timestamp>    Store/Vault: <name or "repo working tree">

Summary:  <N> findings — critical: <c>  high: <h>  medium: <m>
Rotation: <overdue> overdue, <n> due within 7 days (policy: <30d|60d|90d>)
Access:   <identities> identities, <paths> paths, <failures> failed requests,
          <anomalies> anomalies

Findings (severity order):
[CRITICAL] <file/secret>:<line or path> (<pattern>)
  <redacted snippet — first chars only, never the full value>
...

Recommended actions (ordered):
1. <immediate containment step>
2. <rotation step>
3. <control/hardening step>
```

**Rotation plan / config generation** — the scripts' own human-readable and `--json` output is the canonical format; do not reformat it by hand.

**Never print full secret values, tokens, or keys in output.** Snippets for triage should show the pattern prefix only (`AKIA...****`, `sk-live-...****`). The auditor scripts already truncate to 180 chars — shorten further when relaying to humans.

---

## Anti-patterns

Carried forward from both members:

| Anti-pattern | Risk | Correct approach |
|---|---|---|
| Hardcoded secrets in source | Leak via repo, logs, error output | Fetch from a secret store at runtime |
| Long-lived static tokens (>30 days) | Stale credentials, no accountability | Dynamic secrets or short TTL + rotation |
| Shared service accounts | No per-consumer audit trail | Per-service identity with unique credentials |
| No rotation policy | Compromised creds persist indefinitely | Automated rotation on schedule |
| Static secrets in images / CI config | Recoverable from artifacts and logs | Runtime injection or OIDC federation |
| Single unseal key holder | Bus factor of 1; recovery blocked | Shamir split (3-of-5) or auto-unseal |
| No audit device configured | Zero access visibility | Dual audit devices (file + syslog) |
| Wildcard policies (`path "*"`) | Violates least privilege | Explicit path-based policies per service |
| Committing real values in `.env.example` | Direct leak | Placeholder values only |
| Rotating one system, missing downstream consumers | Silent breakage | Verify every consumer authenticates before revoking |
| Logging secrets during debugging/IR | Re-leaks under stress | Mask/omit; redact from snippets |
| Treating suspected leaks as low urgency without validation | Unbounded exposure | Validate, then grade by CR3 |

---

## Confidence & unverified claims

Labeling per the discipline's confidence scale.

**High confidence**
- Vault architecture defaults (Raft HA, auto-unseal, dual audit devices, `sys/*` deny, policy naming) — standard, internally consistent, and cross-confirmed across the two members' Vault material.
- The two-layer model (infrastructure vs repo/env) and the six modes — the source skills already described themselves this way; the seam is real, not invented.
- Rotation techniques (dual-account swap, overlap window) — standard practice, and the scripts implement them consistently.
- CR1 and CR2 resolutions — the apparent contradictions dissolve once "leak vs scheduled" and "baked vs runtime-injected" are distinguished. Both members' advice survives.
- Script behavior — verified by reading the code; the four Python scripts are straightforward and degrade gracefully on missing fields.

**Medium confidence**
- Rotation cadences (database 30d, API key 90d, encryption key 90d) — defensible industry-typical values, but they are policy choices, not laws. CR4 frames them as floors, which is the operationally safe reading.
- The CR3 severity-to-incident mapping — constructed for this merge; it is consistent with both members' tables but is a synthesis, not something either source asserted verbatim. Treat as a starting table and adjust to the org's incident policy.
- Access-pattern preference order in CR2 (filesystem over env) — directionally sound and widely recommended; the `/proc/<pid>/environ` and core-dump reasoning is the standard argument, but the relative weighting depends on the runtime's isolation guarantees.

**Low confidence / unverified — do not quote as fact**
- **Cloud pricing figures.** The source reference listed per-secret and per-operation dollar amounts ($0.40/secret/mo etc.). Cloud pricing changes frequently and was not verified; the merged `references/cloud_secret_stores.md` now marks the cost row as "indicative only — verify current pricing." Use the comparison *axes* (which are stable), not the numbers.
- **Azure Key Vault encryption characterization.** The original table asserted "HSM-backed (FIPS 140-2 L2)" for Key Vault generally. That is only true for the Premium / Managed HSM SKUs; standard tiers are software-protected. Corrected in the merged reference.
- **Specific vendor feature claims** (e.g. GCP "6 active versions free", Azure geo-redundancy by SKU, exact max secret sizes) — plausible and stable-ish, but not independently verified in this pass. Verify against current docs before making an architecture decision that depends on them.
- **Provider availability in a given environment.** Which stores are reachable depends on the deployment; the skill assumes public cloud endpoints. Confirm connectivity before generating config that calls them.

No web search was performed: every contested item above was resolvable from the member files or was a volatility/precision issue best handled by flagging rather than by freezing today's price list into a prompt file.

---

## Cross-references

Related skills for adjacent work (referenced by name; this skill does not depend on them):

- `senior-secops` — security operations, incident response, threat modeling
- `ci-cd-pipeline-builder` — pipeline design where secrets are consumed
- `docker-development` — container secret injection patterns
- `helm-chart-builder` — Kubernetes secret management in Helm charts
- `infrastructure-as-code` — Terraform/Pulumi secret backend configuration
- `container-orchestration` — Kubernetes secret mounting, sealed secrets
