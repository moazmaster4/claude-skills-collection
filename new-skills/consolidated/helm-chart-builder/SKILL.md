---
name: helm-chart-builder
description: "Production-grade Helm chart development — chart scaffolding, values.yaml design, template helpers, subchart dependency management, security hardening (RBAC, NetworkPolicy, pod security), and chart testing/lint. Use when: the user wants to create, generate, or scaffold a Helm chart; design or review values.yaml; write _helpers.tpl and template patterns; add a subchart dependency; audit chart security; run helm lint / helm template / helm test; convert Kubernetes manifests into a chart; or asks about Helm best practices for Deployments, StatefulSets, Workers, or library charts."
license: MIT
version: 2.1.2
metadata:
  category: engineering
  author: Alireza Rezvani
  source: consolidated from /root/.claude/skills/helm-chart-builder (single-member family)
  updated: 2026-09-18
---

# Helm Chart Builder

> Production-grade Helm charts. Sensible defaults. Secure by design. No cargo-culting.

Opinionated Helm workflow that turns ad-hoc Kubernetes manifests into maintainable, testable,
reusable charts. Covers chart structure, values design, template patterns, dependency management,
and security hardening.

Not a Helm tutorial — a set of concrete decisions about how to build charts that operators trust
and developers don't fight.

**Bundled assets (in this skill directory):**

| Path | Purpose |
|------|---------|
| `scripts/chart_analyzer.py` | Static analysis of a chart directory — structure, anti-patterns, labels, security baseline |
| `scripts/values_validator.py` | `values.yaml` best-practice validator — docs coverage, naming, defaults, secrets, depth |
| `references/chart-patterns.md` | Copy-paste templates: helpers, Deployment/StatefulSet/Worker, Ingress, HPA, PDB, NetworkPolicy, RBAC, Secret, test pod, NOTES.txt |
| `references/values-design.md` | Values design principles, standard layout, anti-patterns, override hierarchy, values.schema.json |

Paths below are relative to this skill's own directory. When invoking a script from a project,
use the absolute path, e.g. `python3 /root/skills_merged/helm-chart-builder/scripts/chart_analyzer.py mychart/`.

---

## When To Use

Recognize these patterns from the user:

- "Create a Helm chart for this service"
- "Review my Helm chart"
- "Is this chart secure?"
- "Design a values.yaml"
- "Add a subchart dependency"
- "Set up helm tests"
- "Helm best practices for [workload type]"
- Any request involving: Helm chart, values.yaml, Chart.yaml, templates, helpers, `_helpers.tpl`,
  subcharts, Chart.lock, `helm lint`, `helm template`, `helm test`, `helm dependency update`

If the user has a Helm chart, wants to package Kubernetes resources, or is writing Helm template
syntax — this skill applies.

---

## Modes

Three operating modes. Each maps to one of the original slash commands. Pick the mode from the
user's phrasing; all three can run in sequence on the same chart (`/helm:create` → `/helm:review`
→ `/helm:security`).

### MODE: SCAFFOLD (was `/helm:create`)

Build a production-ready chart from scratch.

### MODE: REVIEW (was `/helm:review`)

Static analysis of an existing chart for structure, template, and values quality.

### MODE: SECURITY (was `/helm:security`)

Security audit: pod security context, RBAC, network policy, secrets handling, host namespace
access.

---

## MODE: SCAFFOLD — Chart Creation Procedure

1. **Identify workload type**

   | Type | Resources |
   |------|-----------|
   | Web service | Deployment + Service (+ Ingress, HPA, PDB, NetworkPolicy) |
   | Worker | Deployment, no Service, no probes |
   | CronJob | CronJob + ServiceAccount |
   | Stateful service | StatefulSet + volumeClaimTemplates + headless Service |
   | Library chart | `type: library`, helper files only — **no resource manifests** |

2. **Scaffold chart structure**

   ```
   mychart/
   ├── Chart.yaml              # Chart metadata and dependencies
   ├── values.yaml             # Default configuration
   ├── values.schema.json      # Optional: JSON Schema for values validation
   ├── .helmignore             # Files to exclude from packaging
   ├── templates/
   │   ├── _helpers.tpl        # Named templates and helper functions
   │   ├── deployment.yaml     # Workload resource
   │   ├── service.yaml        # Service exposure
   │   ├── ingress.yaml        # Ingress (if applicable)
   │   ├── serviceaccount.yaml # ServiceAccount
   │   ├── rbac.yaml           # Role + RoleBinding (only if K8s API access needed)
   │   ├── hpa.yaml            # HorizontalPodAutoscaler
   │   ├── pdb.yaml            # PodDisruptionBudget
   │   ├── networkpolicy.yaml  # NetworkPolicy (default-deny)
   │   ├── configmap.yaml      # ConfigMap (if needed)
   │   ├── secret.yaml         # Secret placeholder (if needed)
   │   ├── NOTES.txt           # Post-install usage instructions
   │   └── tests/
   │       └── test-connection.yaml
   └── charts/                 # Subcharts (dependencies) — generated, do not commit
   ```

3. **Apply Chart.yaml best practices**

   ```
   METADATA
   ├── apiVersion: v2 (Helm 3 only — never v1)
   ├── name: matches directory name exactly
   ├── version: semver MAJOR.MINOR.PATCH (chart version, not app version)
   ├── appVersion: application version string
   ├── description: one-line summary of what the chart deploys
   └── type: application (or library for shared helpers)

   DEPENDENCIES
   ├── Pin dependency versions with ~X.Y.Z (patch-level float)
   ├── Use condition field to make subcharts optional
   ├── Use alias for multiple instances of same subchart
   ├── Commit Chart.lock; do not commit charts/
   └── Run helm dependency update after changes
   ```

   **Version constraint notation** — the difference between `~15.5.0` and `~15.x.x` is real:

   | Notation | Range | Use when |
   |----------|-------|----------|
   | `~15.5.0` | `>=15.5.0, <15.6.0` — patch float | **Default.** Bug fixes only, no breaking changes |
   | `~15.5`, `~15.x.x` | `>=15.5.0, <16.0.0` — minor float | Rare; trusted stable upstream |
   | `15.5.3` | exact pin | Supply-chain lock-down; pair with committed Chart.lock |
   | `>=15.0.0`, `15.x.x` | unbounded | Never in production |

4. **Generate values.yaml with documentation**
   - Every value documented with a `# --` inline comment (purpose, type, constraints)
   - Sensible defaults that work for development with zero overrides
   - Override-friendly structure (flat where possible, nested only when logical)
   - No hardcoded cluster-specific values (image registry, domain, storage class)
   - No secret material in defaults — empty string or `null`, with a comment pointing to
     External Secrets Operator / Sealed Secrets

5. **Validate**

   ```bash
   python3 scripts/chart_analyzer.py mychart/
   python3 scripts/values_validator.py mychart/values.yaml
   helm dependency update mychart/
   helm lint mychart/
   helm template myrelease mychart/ --debug
   ```

   > Release name is a required positional argument in Helm 3. `helm template mychart/` fails —
   > use `helm template <release> <chart>`.

Full patterns for every resource above: `references/chart-patterns.md`.
Full values layout and anti-patterns: `references/values-design.md`.

---

## MODE: REVIEW — Chart Analysis Procedure

1. **Run the analyzers**

   ```bash
   python3 scripts/chart_analyzer.py mychart/
   python3 scripts/values_validator.py mychart/values.yaml --strict
   helm lint mychart/
   helm template myrelease mychart/ --debug
   ```

2. **Check chart structure**

   | Check | Severity | Fix |
   |-------|----------|-----|
   | Missing Chart.yaml | Critical | Not a valid Helm chart without it |
   | Missing values.yaml | High | Chart has no configurable defaults |
   | Missing _helpers.tpl | High | Create helpers for common labels and selectors |
   | No NOTES.txt | Medium | Add post-install instructions |
   | No .helmignore | Low | Create one to exclude .git, CI files, tests |
   | Missing Chart.yaml fields | Medium | Add description, appVersion, maintainers |
   | Hardcoded values in templates | High | Extract to values.yaml with defaults |
   | apiVersion: v1 | Medium | Helm 2 format — use v2 for Helm 3 |
   | Non-semver version | High | Use MAJOR.MINOR.PATCH |

3. **Check template quality**

   | Check | Severity | Fix |
   |-------|----------|-----|
   | Missing standard labels | High | Use `app.kubernetes.io/*` labels via _helpers.tpl |
   | No resource requests/limits | Critical | Add resources section with defaults in values.yaml |
   | Hardcoded image tag | High | Use `{{ .Values.image.repository }}:{{ .Values.image.tag }}` |
   | No imagePullPolicy | Medium | Default to `IfNotPresent`, overridable |
   | Missing liveness/readiness probes | High | Add probes with configurable paths and ports |
   | No pod anti-affinity | Medium | Add preferred anti-affinity for HA |
   | Duplicate template code | Medium | Extract into named templates in _helpers.tpl |
   | Mutable selector labels | High | selectorLabels must never change between chart versions |
   | Missing ingressClassName | Medium | Required for `networking.k8s.io/v1` Ingress |

4. **Check values.yaml quality**

   | Check | Severity | Fix |
   |-------|----------|-----|
   | Documentation coverage <50% | High | Document every key |
   | Documentation coverage <80% | Medium | Aim for 80%+ |
   | snake_case / kebab-case keys | Medium | Rename to camelCase |
   | `tag: latest` default | High | Use specific tag or reference .Chart.AppVersion |
   | `pullPolicy: Always` default | Low | `IfNotPresent` for production |
   | `resources: {}` default | Medium | Provide default requests |
   | Secrets in defaults | Critical | Empty/null + external secret reference |
   | Nesting deeper than 4 levels | Medium | Flatten — target 3, ceiling 4 |

5. **Generate review report**

   ```
   HELM CHART REVIEW — [chart name]
   Date: [timestamp]

   CRITICAL: [count]
   HIGH:     [count]
   MEDIUM:   [count]
   LOW:      [count]

   [Detailed findings with fix recommendations]
   ```

---

## MODE: SECURITY — Security Audit Procedure

1. **Pod security audit**

   | Check | Severity | Fix |
   |-------|----------|-----|
   | No securityContext | Critical | Add runAsNonRoot, readOnlyRootFilesystem |
   | Running as root | Critical | Set `runAsNonRoot: true`, `runAsUser: 1000` |
   | Writable root filesystem | High | Set `readOnlyRootFilesystem: true` + emptyDir for tmp |
   | All capabilities retained | High | Drop ALL, add only specific needed caps |
   | Privileged container | Critical | Set `privileged: false`, use specific capabilities |
   | No seccomp profile | Medium | Set `seccompProfile.type: RuntimeDefault` |
   | allowPrivilegeEscalation true | High | Set `allowPrivilegeEscalation: false` |

2. **RBAC audit**

   | Check | Severity | Fix |
   |-------|----------|-----|
   | No ServiceAccount | Medium | Create dedicated SA, don't use default |
   | automountServiceAccountToken true | Medium | Set to false unless pod needs K8s API access |
   | ClusterRole instead of Role | Medium | Use namespace-scoped Role unless cluster-wide needed |
   | Wildcard permissions | Critical | Use specific resource names and verbs |
   | No RBAC at all | Low | Acceptable if pod doesn't need K8s API access |

3. **Network and secrets audit**

   | Check | Severity | Fix |
   |-------|----------|-----|
   | No NetworkPolicy | Medium | Add default-deny ingress + explicit allow rules |
   | Secrets in values.yaml | Critical | Use external secrets operator or sealed-secrets |
   | No PodDisruptionBudget | Medium | Add PDB with minAvailable for HA workloads |
   | hostNetwork: true | High | Remove unless absolutely required (e.g., CNI plugin) |
   | hostPID or hostIPC | Critical | Never use in application charts |

4. **Generate security report**

   ```
   SECURITY AUDIT — [chart name]
   Date: [timestamp]

   CRITICAL: [count]
   HIGH:     [count]
   MEDIUM:   [count]
   LOW:      [count]

   [Detailed findings with remediation steps]
   ```

---

## Conflict Resolutions — Decision Rules

The source material contained internal contradictions. Each is resolved here with an explicit
rule so the guidance never forks again.

### CR-1: Values nesting depth — 3 levels or 4?

- **Claim A (docs):** "Max 3 levels of nesting. If you need more, redesign."
- **Claim B (`values_validator.py`):** flags only `depth > 4`, and its fix text says "max 3-4
  levels".
- **Resolution:** both are true at different thresholds. **Target 3, hard ceiling 4.** Design to
  3; treat 4 as the warning zone; anything deeper is a finding. **Subchart overrides are exempt** —
  keys set under a dependency's name follow that chart's schema, not yours.

### CR-2: Dependency version pinning — `~15.5.0` or `~15.x.x`?

- **Claim A:** "Pin dependency versions with `~X.Y.Z` (patch-level float)".
- **Claim B:** "Pin versions: `version: ~15.x.x` (patch float)".
- **Resolution:** Claim A is correct; Claim B's notation is wrong — `~15.x.x` is a *minor*-level
  float (`>=15.0.0, <16.0.0`), not a patch float. **Rule: use `~X.Y.Z` for patch-level floats.**
  Exact pins (`15.5.3`) only for supply-chain lock-down, paired with a committed Chart.lock.

### CR-3: `helm template` invocation

- **Claim A:** `helm template mychart/ --debug` (no release name).
- **Claim B:** `helm template myrelease mychart/ --debug`.
- **Resolution:** Claim A is a bug — in Helm 3 the first positional argument is the release name,
  so `mychart/` is read as the release name and the command fails. **Always pass both:
  `helm template <release> <chart>`.**

### CR-4: Library charts and the templates directory

- **Claim A:** "Library chart (no templates, only helpers)".
- **Claim B:** "type: library in Chart.yaml — no templates directory".
- **Resolution:** both are wrong. A library chart **does** have a `templates/` directory —
  `helm create --type library` generates one containing `_helpers.tpl`. What it must not contain
  is *resource manifests*; Helm discards those silently. **Rule: library chart `templates/` holds
  helper files only.**

### CR-5: Ingress template and `ingressClassName`

- **Claim A (SKILL.md Pattern 2):** omits `ingressClassName`.
- **Claim B (references):** includes it.
- **Resolution:** Claim B wins. `ingressClassName` is effectively required in
  `networking.k8s.io/v1` — without it the Ingress falls back to the cluster default class.
  **Always emit `ingressClassName` from `ingress.className`.**

### CR-6: Secret placeholders — is `changeme` acceptable?

- **Claim A (docs):** use empty string or null; `changeme` appears in the scripts' allow-list.
- **Resolution:** conditionally true. `changeme` passes the validators, but it still lands in the
  rendered release and in git history. **Rule: prefer `""` or `null`. Accept `changeme` only as a
  transitional marker in an internal chart, with a comment naming the external secret mechanism.**

### CR-7: `helm lint --set replicaCount=0` "should fail schema"

- **Resolution:** only true when `values.schema.json` exists and declares `minimum: 1`. Without a
  schema, lint passes and the bad value surfaces at deploy time. **Rule: if you ship a schema,
  test the negative case in CI; if you don't, don't claim the check works.**

### CR-8: Test pod image

- **Claim A:** test-connection.yaml uses bare `image: busybox`.
- **Resolution:** this contradicts the skill's own no-floating-tag rule. **Rule: pin the test
  image (`busybox:1.36` default, overridable via `tests.image`) and add
  `helm.sh/hook-delete-policy: before-hook-creation,hook-succeeded`.** Some minimal busybox
  builds lack `wget` — switch to a curl-based image if `helm test` reports command not found.

### CR-9: Version number — SKILL.md `1.0.0` vs plugin.json `2.1.2`

- **Resolution:** the plugin manifest (`2.1.2`) is the distributed artifact version and is the
  newer of the two; the skill's `metadata.version` was never bumped. **Canonical version: 2.1.2.**

---

## Template Patterns

Authoritative, complete copies live in `references/chart-patterns.md`. Index:

1. **_helpers.tpl** — name, fullname, chart, labels, selectorLabels, serviceAccountName
2. **Standard web Deployment** — full hardening (SA, automount, securityContext, probes, resources)
3. **Worker** — Deployment without ports/probes/Service
4. **StatefulSet + headless Service** — volumeClaimTemplates, optional storageClass
5. **Optional Ingress** — className, TLS, path rules
6. **Optional HPA** — autoscaling/v2, CPU + memory metrics
7. **PodDisruptionBudget** — policy/v1, minAvailable or maxUnavailable
8. **NetworkPolicy** — default-deny ingress, optional egress, kube-dns allow
9. **RBAC Role + RoleBinding** — namespace-scoped, explicit verbs, never wildcards
10. **Secret placeholder / external secret reference**
11. **Test connection pod** — pinned image, hook-delete-policy
12. **NOTES.txt** — Ingress / NodePort / LoadBalancer / ClusterIP branches

### Security-Hardened Pod Spec (minimum viable)

```yaml
spec:
  serviceAccountName: {{ include "mychart.serviceAccountName" . }}
  automountServiceAccountToken: {{ .Values.serviceAccount.automount }}
  securityContext:
    runAsNonRoot: true
    runAsUser: 1000
    fsGroup: 1000
    seccompProfile:
      type: RuntimeDefault
  containers:
    - name: {{ .Chart.Name }}
      securityContext:
        allowPrivilegeEscalation: false
        readOnlyRootFilesystem: true
        capabilities:
          drop:
            - ALL
      image: "{{ .Values.image.repository }}:{{ .Values.image.tag | default .Chart.AppVersion }}"
      imagePullPolicy: {{ .Values.image.pullPolicy }}
      resources:
        {{- toYaml .Values.resources | nindent 8 }}
      volumeMounts:
        - name: tmp
          mountPath: /tmp
  volumes:
    - name: tmp
      emptyDir: {}
```

The `tmp` emptyDir is load-bearing: `readOnlyRootFilesystem: true` breaks any image that writes
to `/tmp`, and the emptyDir is the fix. Mount a writable path for every directory the image
writes to.

---

## Values Design Principles

```
STRUCTURE
├── Flat over nested (image.tag > container.spec.image.tag)
├── Group by resource (service.*, ingress.*, resources.*)
├── Use enabled: true/false for optional resources
├── Document every key with `# --` comments
└── Provide sensible development defaults

NAMING
├── camelCase for keys (replicaCount, not replica_count)
├── Boolean keys: use adjectives (enabled, required) not verbs
├── Nested keys: target 3 levels, ceiling 4 (see CR-1)
└── Match upstream conventions (image.repository, image.tag, image.pullPolicy)

ANTI-PATTERNS
├── Hardcoded cluster URLs or domains
├── Secrets as default values
├── Empty strings where null is correct
├── Deeply nested structures (beyond 4)
├── Undocumented values
├── Floating image tags (latest)
└── values.yaml that doesn't work without overrides
```

Override priority (lowest to highest): chart `values.yaml` → parent chart values → `-f` files
(left to right, last wins) → `--set`.

---

## Dependency Management

```
SUBCHARTS
├── Declare in Chart.yaml dependencies (requirements.yaml is Helm 2, dead)
├── Pin versions: version: ~X.Y.Z (patch float — see CR-2)
├── Use condition: to make optional: condition: postgresql.enabled
├── Use alias: for multiple instances of the same chart
├── Override subchart values under the dependency name key in values.yaml
├── Commit Chart.lock; do not commit charts/
└── Run helm dependency update before packaging, helm dependency build in CI

LIBRARY CHARTS
├── type: library in Chart.yaml
├── templates/ holds helper files ONLY — no resource manifests (see CR-4)
├── Export named templates only — no rendered resources
├── Use for shared labels, annotations, security contexts
└── Version independently from application charts
```

---

## Proactive Triggers

Flag these without being asked:

- **No _helpers.tpl** → Create one. Every chart needs standard labels and fullname helpers.
- **Hardcoded image tag in template** → Extract to values.yaml. Tags must be overridable.
- **No resource requests/limits** → Add them. Pods without limits can starve the node.
- **Running as root** → Add securityContext. No exceptions for production charts.
- **No NOTES.txt** → Create one. Users need post-install instructions.
- **Secrets in values.yaml defaults** → Remove them. Use placeholders pointing at external secrets.
- **No liveness/readiness probes** → Add them. Kubernetes needs to know if the pod is healthy.
- **Missing app.kubernetes.io labels** → Add via _helpers.tpl. Required for resource tracking.
- **Floating test-image tag** → Pin it, even in `templates/tests/`.
- **RBAC with wildcard verbs/resources** → Enumerate exactly what the workload needs.
- **NetworkPolicy that selects nothing** → Verify the podSelector matches the workload pods.

---

## Tooling

### `scripts/chart_analyzer.py`

Static analysis of Helm chart directories — stdlib only, no dependencies.

**Features:** structure validation, template anti-pattern detection (hardcoded values, missing
labels, no resource limits), Chart.yaml metadata checks, standard label verification, security
baseline, JSON and text output, severity-scored report.

```bash
python3 scripts/chart_analyzer.py mychart/                 # analyze
python3 scripts/chart_analyzer.py mychart/ --output json   # machine-readable
python3 scripts/chart_analyzer.py mychart/ --security      # security findings only
python3 scripts/chart_analyzer.py                          # demo chart (no args)
```

Known limitations (do not treat a clean report as proof of correctness):
- The anti-pattern regexes scan raw text and skip lines containing `{{`. Complex multi-line
  constructs and non-`yaml`/`tpl` files are not parsed.
- `parse_yaml_simple` is a flat key-value reader — it does not handle block sequences or
  multi-line scalars. Chart.yaml parsing is best-effort.
- No `helm template` execution: template logic errors, bad `include` references, and invalid
  rendered manifests are invisible to it. Always pair with `helm lint` + `helm template`.

### `scripts/values_validator.py**

Validates values.yaml against best practices.

**Features:** documentation coverage, type consistency, hardcoded secret detection, default value
quality, nesting depth analysis, naming convention validation, JSON and text output, `--strict`
mode that elevates medium→high and low→medium.

```bash
python3 scripts/values_validator.py values.yaml            # validate
python3 scripts/values_validator.py values.yaml --output json
python3 scripts/values_validator.py values.yaml --strict   # warnings become findings
python3 scripts/values_validator.py                        # demo values (no args)
```

Known limitations: a hand-rolled indentation-tracking parser, not a real YAML loader. Anchors,
block scalars, and multi-document files are unsupported. For anything unusual, confirm with a
real YAML parser before trusting the report.

---

## Related Skills

- **senior-devops** — Broader DevOps scope (CI/CD, IaC, monitoring). This skill handles
  chart-specific work; senior-devops handles pipelines and infrastructure.
- **docker-development** — Container building. docker-development builds the images;
  helm-chart-builder deploys them to Kubernetes.
- **ci-cd-pipeline-builder** — Pipeline construction. This skill defines the deployment artifact;
  ci-cd-pipeline-builder automates its delivery.
- **senior-security** — Application security. This skill covers Kubernetes-level hardening
  (RBAC, pod security, network policy); senior-security covers application-level threats.

---

## Confidence & Unverified Claims

**High confidence** (standard Helm 3 behavior, internally consistent, cross-checked):

- All CR-1 through CR-9 resolutions as stated.
- `apiVersion: v2`, `networking.k8s.io/v1` Ingress requiring `ingressClassName`,
  `autoscaling/v2`, `policy/v1` PDB, `rbac.authorization.k8s.io/v1` — current stable API versions.
- The `_helpers.tpl` named templates, `trunc 63 | trimSuffix "-"` name handling, and the
  selector-label immutability rule.
- Override priority order and `helm dependency update` vs `build` semantics.

**Medium confidence:**

- `~X.Y.Z` = patch float and `~15.x.x` = minor float: this is standard semver `~` semantics and
  matches Helm's Masterminds/semver constraint handling. The exact parse of `~15.x.x` by Helm's
  constraint solver was not verified against source this session — the safe rule (use `~X.Y.Z`)
  holds regardless of how the exotic form is interpreted.
- `busybox:1.36` ships `wget`: true for the mainstream `busybox` images, but stripped variants
  exist. The skill now says "switch to curl if not found" rather than asserting it universally.

**Low confidence / unverified:**

- The newly added templates in `references/chart-patterns.md` (StatefulSet + headless Service,
  NetworkPolicy, RBAC Role/RoleBinding, Secret placeholder, pinned test pod) were **not
  render-tested** — no `helm` binary was available in the build environment. They follow the same
  conventions as the verified patterns, but run `helm template <release> <chart> --debug` before
  shipping them.
- The version `2.1.2` is taken from the bundled `plugin.json`; whether that matches the upstream
  repository's current release was not verified (no network access this session).
- The external repository URL and install commands from the original skill (`github.com/
  alirezarezvani/claude-skills`, OpenClaw `clawhub install cs-helm-chart-builder`,
  `scripts/convert.sh`) are **not** reproduced here — that `convert.sh` does not exist in this
  skill's directory, so those instructions would be dead. Use the skill in place instead.
- Severity levels in the audit tables are the original author's judgment calls, not the output of
  a formal threat model. Treat them as defaults to adjust per organization, especially "No RBAC
  at all = Low" — in a regulated environment that may be a higher bar.
