---
name: docker-containerization
description: "Docker and container development — Dockerfile optimization, docker-compose orchestration, multi-stage builds, and container security hardening. Use when: user wants to optimize a Dockerfile, create or improve docker-compose configurations, implement multi-stage builds, audit container security, reduce image size, containerize a project from scratch, speed up a slow Docker build, or follow container best practices. Covers build performance, layer caching, secret management, base image selection, and production-ready container patterns."
version: 2.2.0
license: MIT
metadata:
  category: engineering
  updated: 2026-09-17
  merged_from:
    - docker-development (v1.0.0 SKILL.md / v2.1.2 plugin.json, Alireza Rezvani — MIT)
  changes: "Single-member family consolidation. Verified coherence, fixed two analyzer bugs (base-image size lookup, AP013 false positive) and the layer-count inconsistency, resolved the Node multi-stage vs. devDependencies conflict, added explicit decision rules for Dockerfile-vs-Compose healthcheck, resource limits, and distroless debugging."
---

# Docker Containerization

> Smaller images. Faster builds. Secure containers. No guesswork.

Opinionated Docker workflow that turns bloated Dockerfiles into production-grade containers, and turns "containerize this project" into a repeatable procedure. Covers optimization, multi-stage builds, compose orchestration, and security hardening.

This is **not** a Docker tutorial. It is a set of concrete decisions about how to build containers that don't waste time, space, or attack surface — plus the decision rules for the cases where the right answer is conditional.

Provenance: the entire body of this skill comes from `docker-development` (Alireza Rezvani, MIT). This merged copy is self-contained and fixes the defects found during coherence review (see "Changelog / defect fixes" at the end).

---

## When To Use

Recognize these patterns in the request:

- "Optimize this Dockerfile"
- "My Docker build is slow"
- "Create a docker-compose for this project"
- "Is this Dockerfile secure?"
- "Reduce my Docker image size"
- "Set up multi-stage builds"
- "Containerize this project / put this in Docker"
- "Docker best practices for [language/framework]"
- Any request involving: Dockerfile, docker-compose, container, image size, build cache, Docker security, root user in container, distroless, alpine vs slim

If the user has a Dockerfile, a docker-compose file, or wants to containerize something → **this skill applies**.

## When NOT To Use

- Kubernetes manifests, Helm charts, or pod specs — that's orchestration, not containerization. The image itself is still in scope; the deployment object is not.
- CI/CD pipeline construction (build/test/deploy jobs) — use a CI/CD skill; this skill produces the artifacts those pipelines consume.
- Application-level security (auth, input validation, dependencies in code) — the security mode here covers **container** security only.
- Virtual machines, bare-metal provisioning, or non-OCI container runtimes.

---

## Modes

Four named entry points. Each is a self-contained procedure; pick by what the user asked for. Modes 1–3 correspond to the slash commands of the source skill; Mode 4 is the greenfield path that the trigger list implies but the source skill left implicit.

| Mode | Slash command (source) | Use when |
|------|------------------------|----------|
| **1. OPTIMIZE** | `/docker:optimize` | A Dockerfile exists and needs to be smaller / faster / better layered |
| **2. COMPOSE** | `/docker:compose` | A compose file needs creating or improving, or services need wiring together |
| **3. SECURITY** | `/docker:security` | Auditing a Dockerfile or running container for vulnerabilities and misconfig |
| **4. CONTAINERIZE** | *(implicit in source triggers)* | No Dockerfile yet — greenfield "put this app in Docker" |

---

## Mode 1 — OPTIMIZE (Dockerfile optimization)

**Step 1 — Analyze current state.** Read the Dockerfile. Identify base image and its approximate size. Count layers (each `RUN`/`COPY`/`ADD` = 1 layer — `FROM` does not add a layer). Note anti-patterns.

**Step 2 — Apply the optimization checklist.**

```
BASE IMAGE
├── Use specific tags, never :latest in production
├── Prefer slim/alpine variants (alpine or slim > full debian/ubuntu)
├── Pin digest for reproducibility in CI: image@sha256:...
└── Match base to runtime needs (don't use python:3.12 for a compiled binary)

LAYER OPTIMIZATION
├── Combine related RUN commands with && \
├── Order layers: least-changing first (deps before source code)
├── Clean package manager cache in the same RUN layer
├── Use .dockerignore to exclude unnecessary files
└── Separate build deps from runtime deps

BUILD CACHE
├── COPY dependency files before source code (package.json, requirements.txt, go.mod)
├── Install deps in a separate layer from code copy
├── Use BuildKit cache mounts: --mount=type=cache,target=/root/.cache
└── Avoid COPY . . before dependency installation

MULTI-STAGE BUILDS
├── Stage 1: build (full SDK, build tools, dev deps)
├── Stage 2: runtime (minimal base, only production artifacts)
├── COPY --from=builder only what is needed
└── Final image should have NO build tools, NO source code, NO dev deps
```

**Step 3 — Generate the optimized Dockerfile.** Apply all relevant optimizations, add inline comments explaining each decision, and report the estimated size reduction.

**Step 4 — Validate.**

```bash
python3 scripts/dockerfile_analyzer.py Dockerfile
python3 scripts/dockerfile_analyzer.py Dockerfile --output json   # machine-readable
python3 scripts/dockerfile_analyzer.py Dockerfile --security      # security subset only
```

Run from this skill's directory, or pass the absolute path to `scripts/dockerfile_analyzer.py`.

---

## Mode 2 — COMPOSE (docker-compose configuration)

**Step 1 — Identify services.** Application (web, API, worker) · Database (postgres, mysql, redis, mongo) · Cache (redis, memcached) · Queue (rabbitmq, kafka) · Reverse proxy (nginx, traefik, caddy).

**Step 2 — Apply compose best practices.**

```
SERVICES
├── Use depends_on with condition: service_healthy
├── Add healthchecks for every service
├── Set resource limits (mem_limit, cpus — see decision rule R4)
├── Use named volumes for persistent data
└── Pin image versions

NETWORKING
├── Create explicit networks (don't rely on default)
├── Separate frontend and backend networks
├── Only expose ports that need external access
└── Use internal: true for backend-only networks

ENVIRONMENT
├── Use env_file for secrets, not inline environment
├── Never commit .env files (add to .gitignore)
├── Use variable substitution: ${VAR:-default}
└── Document all required env vars in .env.example

DEVELOPMENT vs PRODUCTION
├── Use compose profiles or override files
├── Dev: bind mounts for hot reload, debug ports exposed
├── Prod: named volumes, no debug ports, restart: unless-stopped
└── docker-compose.override.yml for dev-only config
```

**Step 3 — Generate the compose file.** Output `docker-compose.yml` with healthchecks, networks, volumes; generate `.env.example` with all required variables documented; add dev/prod profile annotations.

**Step 4 — Validate.**

```bash
python3 scripts/compose_validator.py docker-compose.yml
python3 scripts/compose_validator.py docker-compose.yml --strict   # elevate warnings
python3 scripts/compose_validator.py docker-compose.yml --output json
```

**Ready-made patterns** are in `references/compose-patterns.md`: web+db+cache, dev override, network isolation, worker+queue, logging, env files, and a troubleshooting table. Use them as starting points rather than composing from memory.

---

## Mode 3 — SECURITY (container security audit)

**Step 1 — Dockerfile audit.**

| Check | Severity | Fix |
|-------|----------|-----|
| Running as root | Critical | Add `USER nonroot` after creating user |
| Using `:latest` tag | High | Pin to specific version |
| Secrets in ENV/ARG | Critical | Use BuildKit secrets: `--mount=type=secret` |
| `COPY` with broad glob | Medium | Use specific paths, add `.dockerignore` |
| Unnecessary EXPOSE | Low | Only expose ports the app uses |
| No HEALTHCHECK | Medium | Add HEALTHCHECK, or a compose healthcheck (rule R2) |
| Privileged instructions | High | Avoid `--privileged`, drop capabilities |
| Package manager cache retained | Low | Clean in same RUN layer |

**Step 2 — Runtime security checks.**

| Check | Severity | Fix |
|-------|----------|-----|
| Container running as root | Critical | Set user in Dockerfile or compose |
| Writable root filesystem | Medium | Use `read_only: true` in compose (+ `tmpfs` for /tmp, /var/run) |
| All capabilities retained | High | Drop all, add only needed: `cap_drop: [ALL]` |
| No resource limits | Medium | Set `mem_limit` and `cpus` |
| Host network mode | High | Use bridge or a custom network |
| Sensitive mounts | Critical | Never mount `/etc`, `/var/run/docker.sock` in prod |
| No log driver configured | Low | Set `logging:` with size limits |

**Step 3 — Emit the security report in this exact format** (it is what consumers of this skill parse):

```
SECURITY AUDIT — [Dockerfile/Image name]
Date: [timestamp]

CRITICAL: [count]
HIGH:     [count]
MEDIUM:   [count]
LOW:      [count]

[Detailed findings with fix recommendations]
```

---

## Mode 4 — CONTAINERIZE (greenfield)

1. **Read the project** — language, runtime version, dependency files, entrypoint, exposed port, persistent-storage needs.
2. **Pick the base image** using the decision tree below. Default to a multi-stage build for compiled languages, and to a slim single stage for interpreted ones.
3. **Write `.dockerignore` first** — before the Dockerfile. Minimum: `.git`, `node_modules`, `__pycache__`, `.env`, build output dirs.
4. **Write the Dockerfile** following the OPTIMIZE checklist from the start; order layers least-changing-first.
5. **Add a healthcheck** (rule R2 decides Dockerfile vs compose).
6. **Write `docker-compose.yml`** if more than one service is needed, or if the user will run it locally — the compose file is also the documentation of how the container is meant to run.
7. **Validate both artifacts** with the two scripts, and fix everything flagged critical/high.
8. **Report**: chosen base + rationale, image size estimate, layer count, and how to run it (`docker compose up` or `docker build` + `docker run`).

---

## Base Image Selection

### Decision tree

```
Is it a compiled binary (Go, Rust, C)?
├── Yes → distroless/static or scratch
└── No
    ├── Need a shell for debugging?
    │   ├── Yes → alpine variant (e.g., node:20-alpine)
    │   └── No → distroless variant
    ├── Need glibc (not musl)?
    │   ├── Yes → slim variant (e.g., python:3.12-slim)
    │   └── No → alpine variant
    └── Need specific OS packages?
        ├── Many → debian-slim
        └── Few → alpine + apk add
```

### Approximate sizes (compressed; verify with `docker images` for exact numbers)

| Base | Size | Use case |
|------|------|----------|
| `scratch` | 0MB | Static binaries (Go, Rust) |
| `distroless/static` | 2MB | Static binaries with CA certs |
| `alpine` | 7MB | Minimal Linux, shell access |
| `distroless/base` | 20MB | Dynamic binaries (C/C++) |
| `nginx:alpine` | 40MB | Reverse proxy |
| `python:3.12-alpine` | 50MB | Python on musl (watch C-extension deps) |
| `debian-slim` | 80MB | When you need glibc + apt |
| `ubuntu` | 78MB | Full Ubuntu ecosystem |
| `python:3.12-slim` | 130MB | Python apps (production) |
| `node:20-alpine` | 130MB | Node.js apps |
| `golang:1.22-alpine` | 250MB | Go build stage only |
| `rust:slim` | 750MB | Rust build stage only |
| `golang:1.22` | 800MB | Go build stage only |
| `python:3.12` | 900MB | Never use in production |
| `node:20` | 1000MB | Never use in production |
| `rust` | 1400MB | Build stage only |

### Alpine vs slim vs distroless

- **Alpine** — smallest with a shell. Use when musl works for your dependencies. Beware Python with C extensions (numpy, pandas, cryptography, psycopg2): many wheels are built against glibc and either fail or need source builds on musl.
- **Slim** (debian-based) — use when you need glibc compatibility, Python with compiled C extensions, or fewer musl compatibility surprises. Still far smaller than the full image.
- **Distroless** — maximum security: no shell, no package manager, minimal attack surface. Compiled/static binaries, production-only. Trade-off: you cannot `docker exec -it ... sh` into it, and it **cannot run a `HEALTHCHECK CMD`** — see rule R2.

---

## Multi-Stage Build Patterns

### Pattern A — Compiled language (Go, Rust, C++)

```dockerfile
# syntax=docker/dockerfile:1
# Build stage
FROM golang:1.22-alpine AS builder
WORKDIR /app
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 go build -ldflags="-s -w" -o /app/server ./cmd/server

# Runtime stage
FROM gcr.io/distroless/static-debian12
COPY --from=builder /app/server /server
USER nonroot:nonroot
ENTRYPOINT ["/server"]
```

`-ldflags="-s -w"` strips debug symbols and the DWARF table — typically a meaningful size cut on Go binaries.

### Pattern B — Node.js / TypeScript (corrected)

> **Conflict resolved here.** The source skill's Node pattern copied `node_modules` out of the stage that ran `npm ci --production=false`, which ships devDependencies (typescript, test runners, build tools) in the production image. That contradicted the skill's own rule AP011 and its own principle that the final image carries no dev deps. Resolution: **install production deps in their own stage.**

```dockerfile
# syntax=docker/dockerfile:1

# Production dependencies — devDependencies excluded
FROM node:20-alpine AS deps
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --omit=dev

# Build stage — devDependencies needed here only (tsc, bundlers)
FROM node:20-alpine AS builder
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --include=dev
COPY . .
RUN npm run build

# Runtime stage
FROM node:20-alpine
WORKDIR /app
RUN addgroup -g 1001 -S appgroup && adduser -S appuser -u 1001 -G appgroup
COPY --from=deps    /app/node_modules ./node_modules
COPY --from=builder /app/dist         ./dist
COPY package.json ./
USER appuser
EXPOSE 3000
CMD ["node", "dist/index.js"]
```

Note: `npm ci --omit=dev` and `--include=dev` are the current flags; older npm (<7) uses `--production` / `--production=false`. If the lockfile is missing, `npm ci` fails — that is the correct failure; do not fall back to `npm install` for reproducible builds.

### Pattern C — Python

```dockerfile
# syntax=docker/dockerfile:1
# Build stage
FROM python:3.12-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --no-cache-dir --prefix=/install -r requirements.txt

# Runtime stage
FROM python:3.12-slim
WORKDIR /app
RUN groupadd -r appgroup && useradd -r -g appgroup -s /sbin/nologin appuser
COPY --from=builder /install /usr/local
COPY --chown=appuser:appgroup . .
USER appuser
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

`COPY . .` here is the sanctioned exception to the broad-copy warning (rule R3): an interpreted language needs its source at runtime, and the dependency layer already sits above it in the cache.

### Multi-stage mechanics

- **Name every stage** (`AS builder`) and reference by name — positional `COPY --from=0` breaks when stages get reordered.
- **Copy selectively.** `COPY --from=builder /app/server /server`, not `COPY --from=builder /app/ /app/` — the latter drags source code into the final image.
- **Parallel stages build concurrently** under BuildKit when they don't depend on each other (a frontend stage and a backend stage, both consumed by the final stage).
- **Enable BuildKit**: `export DOCKER_BUILDKIT=1`, or set `{ "features": { "buildkit": true } }` in `daemon.json`.

---

## Decision Rules (conflict resolutions)

These are the cases where "the right answer" is conditional. Apply them explicitly rather than guessing.

**R1 — Secrets: never in a layer, no exceptions.** `ENV API_KEY=...` and `ARG API_KEY=...` are baked into image history and recoverable with `docker history`. Use BuildKit secret mounts:

```dockerfile
RUN --mount=type=secret,id=api_key \
    export API_KEY=$(cat /run/secrets/api_key) && \
    ./configure --api-key=$API_KEY
```
built with `docker build --secret id=api_key,src=./api_key.txt .`. At runtime, secrets come from `env_file`, never from the image.

**R2 — Healthcheck: define it exactly once, and distroless forces compose.** A compose `healthcheck` overrides the Dockerfile `HEALTHCHECK`, so defining both is duplicate work with a silent winner. Rule:
- Dockerfile `HEALTHCHECK` when the base image has a shell and the image may be run standalone (plain `docker run`).
- Compose `healthcheck` when the base is distroless/scratch (no shell, so no `curl`/`wget`/`nc` to invoke), or when the health endpoint is only meaningful in the full stack.
- `depends_on: condition: service_healthy` requires a healthcheck on the dependency — a `depends_on` without one is a race condition, not a guarantee.

Healthcheck recipes:

```dockerfile
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD wget --no-verbose --tries=1 --spider http://localhost:8000/health || exit 1

HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD nc -z localhost 8000 || exit 1
```
Postgres: `pg_isready -U postgres` · Redis: `redis-cli ping | grep PONG` — both at `interval: 10s`.

**R3 — `COPY . .` is allowed for interpreted languages, forbidden for compiled ones.** Python/Node/Ruby need source at runtime; Go/Rust/C++ must copy only the built binary. In the interpreted case it is still required that `.dockerignore` exists and that the dependency-install layer precedes the source copy.

**R4 — Resource limits: `mem_limit`/`cpus` for local Compose, `deploy.resources` for orchestrators.** The source skill's patterns use `mem_limit`, and its validator checks for it, so keep `mem_limit`/`cpus` as the default for `docker compose up` — that path applies them reliably. Use `deploy.resources.limits.memory/cpus` when the file targets Swarm, ECS, or a policy engine that reads the `deploy` stanza. If you write `deploy`, still set `mem_limit` alongside it so local `docker compose up` gets a limit. (Confidence on which stanzas Compose V2 honors outside Swarm: medium — see the confidence section.)

**R5 — Pin by tag for humans, by digest for CI/prod.** A version tag is readable but mutable (`python:3.12-slim` gets republished). In production or CI, pin `image@sha256:<digest>` for bit-for-bit reproducibility, and track digest bumps as a deliberate change.

**R6 — Distroless means losing the debug shell; make that a conscious choice.** You cannot `docker exec -it <c> sh` into a distroless image. Choose alpine when operators need a shell for incident response; choose distroless when the smaller attack surface and absent package manager matter more. Compromise pattern: distroless in prod, alpine image kept as a debug artifact tagged `:debug`.

**R7 — `version:` in compose files: omit it.** The `version` key is obsolete in Compose V2 — the validator flags it as a deprecation. Modern compose files start at `services:`.

**R8 — Dev/prod divergence goes in an override file or profiles, not in comments.** `docker-compose.override.yml` is auto-loaded by `docker compose up` and skipped by `docker compose -f docker-compose.yml up -d`. Bind mounts for hot reload, debug ports (`9229` for Node), and `restart: "no"` belong in the override; never in the base file.

---

## Security Hardening Details

### Run as non-root

```dockerfile
RUN groupadd -r appgroup && useradd -r -g appgroup -s /sbin/nologin appuser
COPY --chown=appuser:appgroup . .
USER appuser          # after all root-requiring operations
```
Alpine: `addgroup -g 1001 -S appgroup && adduser -S appuser -u 1001 -G appgroup`. Distroless ships a `nonroot` user (UID 65532) — `USER nonroot:nonroot` needs no user creation step.

### Read-only filesystem + minimal capabilities

```yaml
services:
  app:
    read_only: true
    tmpfs:
      - /tmp
      - /var/run
    cap_drop:
      - ALL
    cap_add:
      - NET_BIND_SERVICE   # only if binding ports < 1024
```

### Log limits (default Docker logging has no size cap)

```yaml
services:
  app:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
        tag: "{{.Name}}/{{.ID}}"
```

### Network isolation

Frontend network external, backend `internal: true` — databases and caches become unreachable from outside, and lateral movement is limited if one container is compromised. Full pattern in `references/compose-patterns.md`.

---

## Proactive Triggers

Flag these without being asked — they are defects even when the user didn't mention them:

- **Dockerfile uses `:latest`** → suggest pinning to a specific version tag.
- **No `.dockerignore`** → create one. Minimum: `.git`, `node_modules`, `__pycache__`, `.env`.
- **`COPY . .` before dependency install** → cache bust. Reorder to install deps first.
- **Running as root** → add `USER`. No exceptions for production.
- **Secrets in ENV or ARG** → BuildKit secret mounts. Never bake secrets into layers.
- **Image over 1GB** → multi-stage build required. No reason for a production image this large.
- **No healthcheck** → add one (rule R2 for where). Orchestrators need it for lifecycle management.
- **`apt-get` without cleanup in the same layer** → add `&& rm -rf /var/lib/apt/lists/*`.
- **Shell-form CMD/ENTRYPOINT** (`CMD python app.py`) → exec form (`CMD ["python", "app.py"]`) for correct signal handling and PID 1.
- **`version:` key present in compose** → remove it (rule R7).

---

## Tooling

Both scripts are stdlib-only Python 3 — no dependencies, no Docker daemon required. They live in this skill's `scripts/` directory.

### `scripts/dockerfile_analyzer.py`

Static analysis: layer count, base-image analysis with size estimate, 15 anti-pattern rules, security flagging, multi-stage detection. JSON and text output.

```bash
python3 scripts/dockerfile_analyzer.py Dockerfile
python3 scripts/dockerfile_analyzer.py Dockerfile --output json
python3 scripts/dockerfile_analyzer.py Dockerfile --security
python3 scripts/dockerfile_analyzer.py path/to/Dockerfile   # omit path to run the built-in demo
```

### `scripts/compose_validator.py`

Validates compose files: healthcheck presence, image tags, inline secrets, `depends_on` conditions, docker-socket mounts, restart policy, resource limits, port conflicts, network presence. Best-practice scoring with `--strict`.

```bash
python3 scripts/compose_validator.py docker-compose.yml
python3 scripts/compose_validator.py docker-compose.yml --output json
python3 scripts/compose_validator.py docker-compose.yml --strict
```

**Known limitation:** the compose validator uses a stdlib YAML parser, not a real YAML library. It handles the common compose subset (services with lists and one level of nesting, e.g. `healthcheck.test`, `depends_on` as list or short dict form). It will mis-parse deeply nested structures, `!ref`/`!reset` tags, YAML anchors, and long-form `depends_on` with multiple keys. When a finding looks wrong on a complex file, cross-check with `docker compose config` (which resolves and validates the file authoritatively) before acting on it.

---

## Step-By-Step Procedure (full flow)

1. Determine the mode from the request (OPTIMIZE / COMPOSE / SECURITY / CONTAINERIZE).
2. Read the relevant artifact(s); do not edit until the analysis is complete.
3. Run the matching validator script and record the score and findings.
4. Apply the checklists and decision rules above; resolve every critical and high finding.
5. Produce the changed file(s) with inline comments explaining non-obvious decisions.
6. Re-run the validator to confirm the score improved and no new findings appeared.
7. Report in the mode's output format (below), including: before/after score, base image + estimated size, layer count, and the specific rules applied.

---

## Output Format

Every mode ends with a report block. SECURITY uses the audit format from Mode 3. OPTIMIZE and CONTAINERIZE use:

```
DOCKERFILE ANALYSIS — [name]
Base image:  [image:tag] (~[size]MB)
Layers:      [n]   Stages: [n]   Multi-stage: [yes/no]
Score:       [before] → [after] / 100

CHANGES
1. [what changed] — [why, citing the rule: R#, AP###, or checklist section]
2. ...

ESTIMATED IMPACT
Image size:  [before] → [after] (approx.)
Build cache: [which layers now survive a source-only change]

TO RUN
$ [docker build / docker compose up command]
```

COMPOSE uses:

```
COMPOSE REVIEW — [file]
Services:    [n] — [names]
Score:       [before] → [after] / 100
Networks:    [names, which are internal]
Volumes:     [named volumes for persistent data]
Secrets:     [env_file references; confirm no inline secrets]
```

---

## Confidence And Unverified Claims

Labeling per claim, as required by the review protocol.

**High confidence** (standard Docker/Compose behavior, verifiable locally):
- Layer semantics (RUN/COPY/ADD create layers; FROM does not).
- Cache invalidation ordering, `.dockerignore` effect, multi-stage selective copy.
- Secrets recoverable from image history; BuildKit secret mounts keep them out of layers.
- `cap_drop: [ALL]` + `read_only: true` + `tmpfs` behavior; compose healthcheck overrides Dockerfile HEALTHCHECK.
- Compose `version:` key is obsolete in V2 (the validator treats it as a deprecation finding).
- Distroless has no shell and cannot run `HEALTHCHECK CMD`; it ships a `nonroot` user.
- `depends_on` without a condition does not wait for readiness.

**Medium confidence**:
- **Base-image size table** — values are approximate compressed sizes and drift as images are republished; use `docker images` for ground truth. The ordering (alpine < slim < full) is stable; the exact megabytes are not.
- **R4 resource-limit stanza handling** — `mem_limit`/`cpus` work with `docker compose up`; whether Compose V2 applies `deploy.resources.limits` outside Swarm has changed across releases, which is exactly why the rule recommends setting `mem_limit` alongside `deploy`.
- **`npm ci --omit=dev` / `--include=dev`** — current npm syntax (npm 9+); older npm uses `--production`. Confirm the project's npm version if the build fails on an unknown flag.
- **Alpine + Python C extensions** — historically the biggest source of musl pain (numpy, pandas, psycopg2, cryptography). Many projects now ship musl wheels, but the risk is real; verify with a build, don't assume.

**Low confidence / unverified**:
- The estimated size reduction reported in OPTIMIZE step 3 is an estimate from the size table, not a measurement. Always label it "approx." and prefer an actual `docker images` comparison when the image can be built.
- No claim in this skill has been validated against a specific Docker version in this environment. The decision rules are internally coherent and consistent with current Docker documentation, but version-specific behavior (especially Compose V2 `deploy` handling) should be confirmed against the installed version.

**Not claims, deliberately**: this skill does not assert CVE counts, vulnerability scores, or benchmark numbers. It does not endorse specific registries or base-image vendors beyond the examples used for illustration.

---

## Changelog / Defect Fixes

Defects found while consolidating this single-member family, fixed in the copies under `scripts/`:

1. **Base-image size lookup was wrong for tagged slim/alpine images** (factually incorrect output, high severity). `python:3.12-slim` was reported as ~900MB — the substring search `"python-slim" in "python-3.12-slim"` never matched, so it fell through to the untagged `python` key. Replaced with ordered resolution: distroless → variant-from-tag → bare name. Verified: `python:3.12-slim` now reports ~130MB, `node:20-alpine` ~130MB, `alpine:3.19` ~7MB.
2. **AP013 flagged downloads that were already cleaned up** (false positive, medium severity). The negative lookahead was anchored at end-of-line after a greedy `.*`, so `RUN curl ... && rm -f x.tar.gz` still matched. Replaced with a pair of lookaheads anchored after `RUN`. Verified: cleanups no longer flagged; genuine omissions still are.
3. **Layer count included `FROM`** (inconsistent with the skill's own golden rule). `FROM` references a base image and adds no layer; it is now counted as a stage only.
4. **Node multi-stage pattern shipped devDependencies into production** (internal contradiction with rule AP011 and the "no dev deps in final image" principle). Rewritten with a separate production-deps stage (Pattern B above).
5. **Version drift**: source `SKILL.md` metadata declared `1.0.0` while `plugin.json` declared `2.1.2`. Reconciled to `2.2.0` for this merged skill.
6. **Mode 4 (CONTAINERIZE) made explicit** — the trigger list covered greenfield requests but no procedure existed for them.
7. **Compose validator limitation documented** (see "Tooling") instead of silently trusted, with `docker compose config` named as the authoritative cross-check.

---

## Related Skills

- **senior-devops** — broader DevOps scope (CI/CD, IaC, monitoring). Complementary: this skill for container-specific work, senior-devops for pipeline and infrastructure.
- **senior-security** — application security. Complementary: this skill covers container security, senior-security covers application-level threats.
- **ci-cd-pipeline-builder** — pipeline construction. Complementary: this skill builds the containers, ci-cd-pipeline-builder deploys them.
- **autoresearch-agent** — can treat Docker build times or image sizes as measurable experiments.
