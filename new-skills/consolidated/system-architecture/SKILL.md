---
name: system-architecture
description: "Use when the user asks to design system architecture, evaluate microservices vs monolith, create architecture diagrams, analyze dependencies, choose a database, plan for scalability, make technical decisions, review system design, write an ADR (architecture decision record), do capacity planning, evaluate a tech stack, or assess whether an existing codebase's architecture is sound. Covers architecture pattern selection, dependency/coupling analysis, architecture diagrams (Mermaid, PlantUML, ASCII), and technology selection matrices for databases, caches, queues, auth, frontend frameworks, cloud providers, and API styles."
version: 2.0.0
metadata:
  family: system-architecture
  domain: engineering
  source_members:
    - senior-architect
  merge_kind: single-member consolidation with verification
  provenance: |
    Consolidated from the single member skill `senior-architect` (which shipped three
    analysis scripts, three reference documents, and four decision workflows). Every
    script was executed against fixture projects to verify its documented behaviour;
    two bugs and three overstated claims were found and are documented in
    "Verified tool behaviour" below. The ES6 import bug was fixed in the copies
    shipped with this skill.
---

# System Architecture

Architecture design, analysis, and decision tooling. Three complementary ways to do
the job, plus decision frameworks that resolve the questions practitioners actually
argue about.

## When to use

Reach for this skill when the user wants to:

- **Design something new** — "how should I structure this system?", "design X from scratch",
  greenfield architecture, capacity planning, sizing infrastructure.
- **Understand something that exists** — "what architecture is this codebase?",
  "analyze dependencies", "is this coupled?", "generate an architecture diagram".
- **Make a technology decision** — "which database?", "Postgres or Mongo?",
  "monolith or microservices?", "which message queue?", "REST or GraphQL or gRPC?",
  "which cloud?", "how should we cache?".
- **Record or review a decision** — write an ADR, run a system design review,
  plan a migration, assess scalability headroom.

Do **not** use this for: single-file algorithm questions, UI/UX layout, or choosing a
library within one framework (that is a dependency-audit task, not an architecture one).

## Modes / frameworks

The member skill solved architecture work through three genuinely different methods.
All three are kept as named modes — they are complementary, not competing.

**Mode A — Static Codebase Analysis** (from the three shipped scripts).
Point a script at a real repository and get measured facts. Use when code already
exists and you need evidence rather than opinion. This is the only mode that produces
verifiable output about an actual project.

**Mode B — Decision Frameworks** (from the reference matrices).
Walk a decision table to converge on a technology or pattern. Use when the question is
a selection problem with well-understood axes (consistency, scale, team size, schema
stability). Fast, but only as good as the inputs — see the decision rules below.

**Mode C — Greenfield System Design** (from the six-step design workflows).
Requirements → scale estimate → high-level architecture → component deep dive →
bottlenecks. Use when designing from scratch or when the user needs to *explain* a
design (interview-style, also the right shape for a written design doc).

**Choosing a mode:** code exists → Mode A. Choosing between known options → Mode B.
Nothing exists yet → Mode C. Real work usually chains them: A to establish the current
state, B to pick the target, C to design the path.

## Tools (Mode A)

Three scripts, all verified against fixture projects. Run from this skill's `scripts/`
directory with `python3`.

### 1. `dependency_analyzer.py` — dependency, coupling, and circular-dependency analysis

```bash
python3 scripts/dependency_analyzer.py ./project            # human-readable report
python3 scripts/dependency_analyzer.py ./project --verbose  # + recommendations
python3 scripts/dependency_analyzer.py ./project --output json
python3 scripts/dependency_analyzer.py ./project --check circular
python3 scripts/dependency_analyzer.py ./project --check coupling
python3 scripts/dependency_analyzer.py ./project --save report.json
```

**Supported package managers** (verified): npm/yarn (`package.json`), pip
(`requirements.txt`), poetry (`pyproject.toml`), Go (`go.mod`), Rust (`Cargo.toml`).
Note: the script's own `--help` text omits Rust from its list, but Rust parsing is
implemented and works — trust this document and the code, not the help banner.

**Verified behaviour and limits:**

- A *module* is a **top-level directory** in the project (the code uses the first path
  component). Dependency edges are only drawn between top-level directories. Layouts
  that nest code under `src/` collapse into a single `src` module and yield little
  signal. For meaningful results, modules must sit at the repository root
  (e.g. `modules/users/`, `modules/orders/`, or peer directories like
  `auth/`, `user/`, `permissions/`).
- Coupling score is labelled by the code as: `<30` "low - good", `30–69` "moderate",
  `>=70` "high - consider refactoring". The >70 threshold is also what triggers the
  high-coupling recommendation.
- Circular dependency detection works and has been verified end to end on a fixture
  (`auth -> user -> permissions -> auth` was correctly reported).

> **Fix applied in this consolidation.** The original script's JS/TS import regex only
> matched side-effect imports (`import './x'`) and `require('x')`. Every standard
> ES6 form — `import {a} from './x'`, `import a from './x'`, `import type {T} from './x'`
> — was silently missed, so for TypeScript/JavaScript projects circular dependencies
> were never found and coupling scores read as 0. The regex was corrected in the copy
> shipped here and re-verified against fixtures. Python and Go extraction were already
> correct and are unchanged. `export {x} from './mod'` re-exports are intentionally
> not tracked.

### 2. `architecture_diagram_generator.py` — diagrams from project structure

```bash
python3 scripts/architecture_diagram_generator.py ./project --format mermaid   # default
python3 scripts/architecture_diagram_generator.py ./project --format plantuml
python3 scripts/architecture_diagram_generator.py ./project --format ascii
python3 scripts/architecture_diagram_generator.py ./project --type component    # default
python3 scripts/architecture_diagram_generator.py ./project --type layer
python3 scripts/architecture_diagram_generator.py ./project --type deployment
python3 scripts/architecture_diagram_generator.py ./project -o architecture.mmd
python3 scripts/architecture_diagram_generator.py ./project --json
```

**Verified behaviour and limits:**

- `component` lists top-level modules plus external dependencies declared in the
  manifest, and draws `uses` edges between modules. The same ES6 import bug originally
  suppressed these edges in JS/TS projects; it is fixed here and edges now render
  (verified: `auth --> user --> permissions --> auth`).
- `layer` classifies detected top-level directories into presentation / application /
  domain / infrastructure and renders a layered view.
- **`deployment` is a generic template, not a project-derived topology.** It emits a
  fixed boilerplate (Browser/Mobile -> Application Server -> Database, or the same via
  Kubernetes/Docker when those are detected) regardless of the actual project. Treat it
  as a skeleton to edit, never as an accurate deployment diagram. This is a genuine
  limit of the tool, not a bug in this document.
- Mermaid and PlantUML output is paste-ready; ASCII is terminal-friendly.

### 3. `project_architect.py` — pattern detection and architecture assessment

```bash
python3 scripts/project_architect.py ./project
python3 scripts/project_architect.py ./project --verbose
python3 scripts/project_architect.py ./project --output json
python3 scripts/project_architect.py ./project --check pattern
python3 scripts/project_architect.py ./project --check layers
python3 scripts/project_architect.py ./project --check code
python3 scripts/project_architect.py ./project --save report.json
```

**Verified behaviour — the strongest of the three tools:**

- Detects architectural pattern (Layered, MVC, Hexagonal, Clean, Microservices) with an
  explicit confidence percentage. Verified: a `controllers/services/repositories/models`
  layout reports "layered (confidence: 55%)".
- Assigns detected top-level directories to architectural layers, and flags missing
  layers (verified: "consider adding missing architectural layer(s): infrastructure").
- Flags large files at a **500-line threshold** (verified: a 1,901-line file was
  reported with a split suggestion) and reports layer violations.
- **Limit:** detection expects conventional top-level directory names. Code nested
  under `src/` (`src/controllers/...`) was reported as "Unstructured, confidence 0%"
  even though the layers were present one level down. Run against the layout where
  conventional directory names are at the top level, or accept a low-confidence result.

## Decision workflows (Mode B)

### Database selection

1. **Data characteristics** — structured data with relationships or ACID needs → SQL.
   Evolving/flexible schema, document-oriented, or time-series data → NoSQL (time-series
   → a specialized store).
2. **Scale** — under ~1M records, single region → PostgreSQL or MySQL. 1M–100M,
   read-heavy → PostgreSQL with read replicas. Over 100M with global distribution →
   CockroachDB, Spanner, or DynamoDB.
3. **Write throughput** — see the conflict resolution below (two-zone rule).
4. **Consistency** — strong → SQL or CockroachDB; eventual acceptable → DynamoDB,
   Cassandra, MongoDB.
5. **Write the decision up as an ADR** (context, options, decision, trade-offs accepted).

Quick defaults: PostgreSQL for most applications; MongoDB for flexible document
schemas; Redis for cache/sessions/real-time; DynamoDB for serverless AWS-native;
TimescaleDB for time-series with a SQL interface.

For the full matrices (relational/document/key-value/wide-column/time-series/search,
cache strategies and TTL guidance, queue comparison, auth methods and token lifetimes,
frontend frameworks, cloud providers, API styles and versioning) see
`references/tech_decision_guide.md`.

### Architecture pattern selection

Match the requirement, not the fashion:

| Requirement | Recommended pattern |
|-------------|---------------------|
| Rapid MVP development | Modular monolith |
| Independent team deployment | Microservices |
| Complex domain logic | Domain-Driven Design |
| Skewed read/write ratios | CQRS |
| Audit trail required | Event sourcing |
| Third-party integrations | Hexagonal / Ports & Adapters |
| Framework independence, long-lived app | Clean Architecture |
| Single entry point over many services | API Gateway |

Full trade-off tables and structure examples for all nine patterns are in
`references/architecture_patterns.md`.

### Monolith vs microservices

See the team-size conflict resolution below before quoting any headcount threshold.
Default recommendation for most teams: **start with a modular monolith** and extract a
service only when (1) a module has materially different scaling needs, (2) a team
genuinely needs independent deployment, or (3) a technology constraint forces separation.

## Conflict resolutions

The single member contradicted *itself* across its own files in four places. Each was
resolved by running the multi-hypothesis engine against the evidence.

### 1. Team-size thresholds for microservices — three different numbers

- `SKILL.md` pattern table: modular monolith at 1–3 devs, "consider microservices" at 10+.
- `SKILL.md` monolith checklist: microservices when "team is small (<10 developers)" is false.
- `architecture_patterns.md`: monolith 1–5, modular monolith 5–15, microservices 15+.

**Resolution — use the conservative thresholds, and treat headcount as a proxy, not the gate.**

| Team size | Starting point |
|-----------|----------------|
| 1–5 | Monolith (or modular monolith) |
| 5–15 | Modular monolith |
| 15+ | Microservices become worth their cost — *if* the other gates also pass |

The real gates are operational, not headcount: can teams deploy independently and
operate their own services end to end; is there platform/observability capacity to run
N deployables; are domain boundaries well understood. A 40-developer team with unclear
domain boundaries and no platform capacity is worse off with microservices than with a
modular monolith. **Rule: headcount opens the conversation; the operational gates close
it. Never recommend microservices on headcount alone.** *Confidence: medium-high* — the
numbers are harmonized from the more conservative of the member's own two sources, and
the gates framing is standard practitioner wisdom rather than something the member
measured.

### 2. Write-throughput threshold for wide-column stores — 10K/sec vs 50K/sec

`SKILL.md` says ">10K writes/sec → Cassandra or ScyllaDB"; `tech_decision_guide.md` says
">50K/sec". Five-fold gap.

**Resolution — keep both as a two-zone rule:**
- **Over ~10K sustained writes/sec** with simple key/access patterns: begin *evaluating*
  Cassandra/ScyllaDB alongside PostgreSQL; do not assume SQL is wrong yet.
- **Over ~50K writes/sec**, or write-heavy time-series at scale: wide-column is the clear
  default; SQL is now the special case that needs justification.

**Use the 10K figure when** scoping an evaluation; **use the 50K figure when** stating a
default. *Confidence: medium* — both numbers appear in the member's own documents with no
cited basis; the two-zone reading makes them mutually consistent rather than picking one
arbitrarily. Treat either as an order-of-magnitude trigger, and always validate against
the actual query patterns, since "write-heavy" is meaningless without the access model.

### 3. Coupling score labelling — example output contradicts the code

`SKILL.md`'s example output shows "Coupling score: 72/100 (moderate)". The code labels
`>=70` as "high - consider refactoring" and triggers the high-coupling recommendation at
the same threshold.

**Resolution — the code wins: 72 is "high", not "moderate".** *Confidence: high* — read
directly from the implementation, and verified by execution. Use the bands
`<30 low`, `30–69 moderate`, `>=70 high` when interpreting or quoting a score. The
example in the original document is simply wrong about its own tool.

### 4. "Outdated package" detection does not do what the document claims

`SKILL.md` lists "outdated packages" as a capability and shows example output
`OUTDATED: lodash 4.17.15 → 4.17.21 (security)`.

**Resolution — the claim is overstated; correct it.** The analyzer performs **no version
comparison and no CVE lookup**; it has no version database and is offline. What it
actually does is flag three hard-coded package names — `lodash`, `moment`, `request` —
with bundle/deprecation suggestions. *Confidence: high* — verified in source
(`_generate_recommendations`) and confirmed by execution. Never present output of the
form "`lib 1.2 → 1.3 (security)`" as coming from this tool; that format is not producible
by it. For real outdated/CVE analysis, use a dedicated audit tool.

## Step-by-step procedure

1. **Establish where you are.** If a codebase exists, run `project_architect.py --verbose`
   for pattern/layers/issues and `dependency_analyzer.py --verbose` for coupling and
   cycles. Layout caveat applies (top-level modules, not `src/`-nested). Generate a
   `component` diagram to anchor the conversation.
2. **Frame the decision.** Write one sentence per: the requirement, the constraint
   (budget, team, deadlines), and the success criterion. If you cannot, ask before
   continuing — architectural advice without constraints is fashion advice.
3. **Pick the mode.** Code exists → Mode A. Selection problem → Mode B. Greenfield → Mode C.
4. **Run the relevant framework.** Database → the five-step selection workflow. Pattern →
   the requirement table. Sizing → capacity planning in `references/system_design_workflows.md`.
5. **Stress the recommendation.** For each candidate, state its failure mode and the
   condition under which you would reverse the choice. If you cannot name the reversal
   condition, the choice is under-justified.
6. **Write the ADR.** Context, options considered, decision, rationale, trade-offs
   accepted, and reversal condition. Keep it short — one page.

## Output format

- **Analyses:** the scripts' own human or JSON output (`--output json` for CI; `--save`
  to capture to a file). Quote coupling bands and confidence percentages as reported.
- **Diagrams:** Mermaid by default (renders in Markdown/PRs); PlantUML where the team
  uses it; ASCII for terminal-only contexts. Never present `--type deployment` output as
  an accurate topology — label it a template.
- **Decisions:** an ADR with the six fields above.
- **Reports to a human:** lead with the decision and its reversal condition, then the
  evidence. Do not lead with tool output.

## Confidence & unverified claims

**High confidence (verified by reading source and executing the tool):**
- The four conflicts above and their resolutions as stated.
- The tool capabilities and limits listed under each script, including the module
  granularity, the 500-line large-file threshold, the coupling bands, the generic
  deployment diagram, and the absence of any version/CVE database.
- The ES6 import bug existed and is fixed (verified by a before/after fixture run).

**Medium confidence:**
- The harmonized team-size table and the operational-gates framing — practitioner
  consensus, not measured by the member.
- The two-zone write-throughput rule — constructed to reconcile two unsupported numbers.
- Capacity-planning heuristics in `references/system_design_workflows.md` (500
  requests/server, 70% CPU utilization target, 3x peak factor, 2x index overhead). They
  are internally consistent and conventional, but the member cites no basis for the
  specific constants. Treat as starting assumptions and label them as such when quoting.

**Low confidence / do not assert:**
- Any specific performance or throughput number for a named product (Cassandra at 50K
  writes/sec, Kafka at 100K messages/sec, RabbitMQ at 10K/sec). These appear in the
  reference tables as round figures with no source or benchmark. Use them only as
  coarse orientation; never present them as measured facts. If a number will drive a
  decision, benchmark it in the user's own environment.
- Cloud-provider characterizations ("GKE is the best managed Kubernetes") — reasonable
  generalizations, vendor-contested, and they age fast.

**Not claims, but notes:**
- All tech-selection content is advisory ordering, not truth. PostgreSQL-as-default is a
  defensible default, not a law.
- The reference files are unchanged copies of the member's originals and still contain
  the uncorrected versions of conflicts 1–4; where this document and a reference file
  disagree, **this document is authoritative**.

## Reference documentation

Load these for depth (unchanged from the member skill):

| File | Contains | Load when asked about |
|------|----------|-----------------------|
| `references/architecture_patterns.md` | 9 patterns with trade-offs, structure examples, when to use / not to use | "which pattern?", microservices vs monolith, event-driven, CQRS, event sourcing, hexagonal, clean, API gateway |
| `references/system_design_workflows.md` | 6 step-by-step workflows | "how to design?", capacity planning, API design, database schema design, scalability assessment, migration planning |
| `references/tech_decision_guide.md` | 7 decision matrices | "which database/cache/queue/auth/frontend framework/cloud/API style?" |

## Tech stack coverage

Languages: TypeScript, JavaScript, Python, Go, Rust, Swift, Kotlin.
Frontend: React, Next.js, Vue, Angular, Svelte, React Native, Flutter.
Backend: Node.js, Express, FastAPI, Go, GraphQL, REST.
Databases: PostgreSQL, MySQL, MongoDB, Redis, DynamoDB, Cassandra, TimescaleDB.
Infrastructure: Docker, Kubernetes, Terraform, AWS, GCP, Azure.
CI/CD: GitHub Actions, GitLab CI, CircleCI, Jenkins.

## Getting help

Run any script with `--help`; use `--verbose` for explanations and recommendations;
`--output json` for machine consumption.
