---
name: skill-bundle-index
description: "Index and routing layer for the six business/engineering skill bundles: product-team (16 product, UX and SaaS skills), project-management (8 delivery and Atlassian skills), ra-qm-team (13 regulatory, QMS and security-compliance skills), engineering (48 advanced engineering skills), engineering-team (58 core engineering, cloud, AI/ML, security and web-3D skills), and business-growth (4 customer success, sales, and revenue operations skills). Use when you need to find the right skill for a task, when a bundle's documented skill count seems wrong, when two skills look like duplicates, or when you want to know what capability exists before building something new."
license: MIT
metadata:
  version: 3.0.0
  author: consolidated from skills by Alireza Rezvani
  category: skill-index
  domain: skill-discovery
  updated: 2026-09-17
  bundles_indexed: 6
  skills_indexed: 147
  scripts_indexed: 286
  consolidated_from:
    - product-team
    - project-management
    - ra-qm-team
    - engineering
    - engineering-team
    - business-growth
---

# Skill Bundle Index

A verified index of the six skill bundles, plus the routing logic to find the right skill for a task.

**This skill exists because the six bundles' own catalogues are stale.** Every one of them
under-reports what it actually contains, one of them contradicts itself across three different
documents, and the two engineering bundles divide work along a line nobody documented. The tables
below are the verified ground truth as of the date in the frontmatter.

---

## When to use

**Use this skill when:**

- You need to **find the right skill** for a task and do not want to grep the tree.
- A bundle's README, `SKILL.md`, or `CLAUDE.md` **disagrees about how many skills it has**. It
  probably does — see CR-1.
- **Two skills look like functional duplicates** and you need the tie-break rule (CR-3).
- You are about to **build a new skill** and want to know whether the capability already exists.
- You need to know **which of the two engineering bundles** to look in (CR-2).

**Do NOT use this skill when:**

- You already know which skill you want. Load that skill directly; this index only routes.
- You want the *content* of a capability. This index holds names and purposes, not frameworks. Load
  the target skill's `SKILL.md` for the framework.

---

## Verified inventory — corrected counts

Counts verified by walking each bundle directory. Compare against what the bundles claim.

| Bundle | Skills (verified) | Scripts (verified) | Bundle `SKILL.md` claims | Bundle `CLAUDE.md` claims |
|---|---|---|---|---|
| `product-team` | **16** | 19 | "8 production-ready product skills" | "16 production-ready" |
| `project-management` | **8** | 12 | "6 production-ready" skills | (not counted) |
| `ra-qm-team` | **13** | 25 | "12 production-ready" skills | (not counted) |
| `engineering` | **48** | 85 | "25 advanced engineering skills" | (not counted) |
| `engineering-team` | **58** | 136 | "23 production-ready" skills | "36 production-ready", "39+ tools" |
| `business-growth` | **4** | 9 | "4 production-ready" skills | "3 production-ready" skills |
| **Total** | **147** | **286** | — | — |

Note: `engineering-team` contains 59 sub-skill directories but one (`self-improving-agent`) has no
top-level `SKILL.md` — it exposes its capability through 5 nested sub-skills instead. The verified
count of 58 is "skills with a `SKILL.md`".

---

## Modes / Frameworks

### Mode 1 — Route by intent

The bundles are organised by *who hired the team*, not by *what the user wants to do*. Route by
intent instead.

#### Product, discovery and design → `product-team` (16 skills)

| Intent | Skill |
|--------|-------|
| Prioritise a backlog (RICE), run customer interviews, write PRDs | `product-manager-toolkit` |
| Write user stories, acceptance criteria, plan sprints, groom backlog | `agile-product-owner` |
| OKR cascades, quarterly planning, competitive landscape, product vision | `product-strategist` |
| Personas, journey maps, usability testing, research synthesis | `ux-researcher-designer` |
| Design tokens, component documentation, responsive calculations | `ui-design-system` |
| Apple Human Interface Guidelines compliance (iOS / macOS / visionOS) | `apple-hig-expert` |
| Competitor product and company teardown | `competitive-teardown` |
| KPI design, cohort / retention / funnel analysis | `product-analytics` |
| A/B and experiment design, sample size, test prioritisation | `experiment-designer` |
| Opportunity validation, assumption mapping, discovery sprints | `product-discovery` |
| Roadmap narratives, release notes, changelogs, stakeholder updates | `roadmap-communicator` |
| Reverse-engineer an existing codebase into a PRD | `code-to-prd` |
| Summarise papers, articles, reports, documentation | `research-summarizer` |
| Generate conversion-optimised landing pages (Next.js/React + Tailwind) | `landing-page-generator` |
| Scaffold a production SaaS boilerplate (auth, billing, DB, API) | `saas-scaffolder` |
| Turn a spec document into a scaffolded repository | `spec-to-repo` |

#### Delivery, agile and Atlassian → `project-management` (8 skills)

| Intent | Skill |
|--------|-------|
| Portfolio management, risk analysis, resource planning | `senior-pm` |
| Velocity forecasting, sprint health, retrospectives | `scrum-master` |
| JQL queries, workflows, custom fields, Jira automation, dashboards | `jira-expert` |
| Confluence spaces, knowledge bases, page layouts, macros | `confluence-expert` |
| Jira/Confluence/Bitbucket/Trello users, permissions, integrations | `atlassian-admin` |
| Jira and Confluence blueprints, templates, reusable content | `atlassian-templates` |
| Analyse meeting transcripts for communication anti-patterns and coaching | `meeting-analyzer` |
| 3P updates (Progress/Plans/Problems), newsletters, incident comms | `team-communications` |

#### Regulatory, quality and compliance → `ra-qm-team` (13 skills)

Four of these are consolidated into the separate `medical-device-regulatory` family; the other nine
live here. See CR-4 for the cross-family boundary.

| Intent | Skill |
|--------|-------|
| FDA/MDR strategy and submission packages | `regulatory-affairs-head` *(also family: medical-device-regulatory)* |
| EU MDR 2017/745 classification, CE marking, technical documentation | `mdr-745-specialist` *(also family: medical-device-regulatory)* |
| 510(k)/PMA/De Novo pathways, QSR 21 CFR 820 | `fda-consultant-specialist` *(also family: medical-device-regulatory)* |
| ISO 14971 risk management, FMEA, risk files | `risk-management-specialist` *(also family: medical-device-regulatory)* |
| QMS governance, management review, quality system policy | `quality-manager-qmr` |
| ISO 13485 QMS implementation and document control | `quality-manager-qms-iso13485` |
| CAPA: root cause analysis, corrective action, effectiveness verification | `capa-officer` |
| Document numbering, version control, change control, 21 CFR Part 11 | `quality-documentation-manager` |
| ISO 13485 internal audit: planning, execution, nonconformity classification | `qms-audit-expert` |
| ISO 27001 ISMS implementation and cybersecurity governance | `information-security-manager-iso27001` |
| ISO 27001 ISMS audit and control assessment | `isms-audit-expert` |
| GDPR / German DSGVO: privacy scanning, DPIA, data subject rights | `gdpr-dsgvo-expert` |
| SOC 2: Trust Service Criteria mapping, control matrices, audit evidence | `soc2-compliance` |

#### Advanced engineering → `engineering` (48 skills)

| Intent group | Skills |
|---|---|
| **Agents, LLM and prompt ops** (13) | `agent-designer`, `agent-workflow-designer`, `agenthub`, `mcp-server-builder`, `rag-architect`, `prompt-governance`, `autoresearch-agent`, `self-eval`, `skill-tester`, `skill-security-auditor`, `karpathy-coder`, `llm-cost-optimizer`, `llm-wiki` |
| **Code quality, review and knowledge** (8) | `pr-review-expert`, `code-tour`, `codebase-onboarding`, `tech-debt-tracker`, `dependency-auditor`, `spec-driven-workflow`, `focused-fix`, `tc-tracker` |
| **API and data** (7) | `api-design-reviewer`, `api-test-suite-builder`, `database-designer`, `database-schema-designer`, `sql-database-assistant`, `data-quality-auditor`, `statistical-analyst` |
| **DevOps and platform** (14) | `ci-cd-pipeline-builder`, `docker-development`, `helm-chart-builder`, `terraform-patterns`, `env-secrets-manager`, `secrets-vault-manager`, `git-worktree-manager`, `monorepo-navigator`, `migration-architect`, `changelog-generator`, `release-manager`, `runbook-generator`, `observability-designer`, `performance-profiler` |
| **Utility and tooling** (6) | `interview-system-designer`, `demo-video`, `full-page-screenshot`, `browser-automation`, `command-guide`, `behuman` |

#### Core engineering, cloud, security and web 3D → `engineering-team` (58 skills)

| Intent group | Skills |
|---|---|
| **Core engineering** (12) | `senior-architect`, `senior-frontend`, `senior-backend`, `senior-fullstack`, `senior-qa`, `senior-devops`, `senior-secops`, `senior-security`, `code-reviewer`, `tdd-guide`, `tech-stack-evaluator`, `a11y-audit` |
| **Cloud and SaaS admin** (6) | `aws-solution-architect`, `azure-cloud-architect`, `gcp-cloud-architect`, `ms365-tenant-manager`, `google-workspace-cli`, `snowflake-development` |
| **AI / ML / data** (5) | `senior-data-scientist`, `senior-data-engineer`, `senior-ml-engineer`, `senior-prompt-engineer`, `senior-computer-vision` |
| **Security and offensive ops** (7) | `adversarial-reviewer`, `threat-detection`, `incident-response`, `cloud-security`, `red-team`, `ai-security`, `security-pen-testing` |
| **Specialised tooling** (7) | `playwright-pro`, `stripe-integration-expert`, `incident-commander`, `email-template-builder`, `self-improving-agent` (5 nested sub-skills, no top-level `SKILL.md`), `skill-creator`, `epic-design` |
| **Web 3D and animation** (22) | `threejs-webgl`, `react-three-fiber`, `aframe-webxr`, `babylonjs-engine`, `playcanvas-engine`, `pixijs-2d`, `gsap-scrolltrigger`, `animejs`, `motion-framer`, `react-spring-physics`, `lottie-animations`, `rive-interactive`, `spline-interactive`, `barba-js`, `locomotive-scroll`, `scroll-reveal-libraries`, `lightweight-3d-effects`, `animated-component-libraries`, `blender-web-pipeline`, `substance-3d-texturing`, `modern-web-design`, `web3d-integration-patterns` |

#### Customer success, sales and revenue → `business-growth` (4 skills)

| Intent | Skill |
|--------|-------|
| Customer health scoring, churn risk, expansion opportunities | `customer-success-manager` *(also family: churn-retention)* |
| Pipeline health, forecast accuracy, GTM efficiency metrics | `revenue-operations` *(also family: revops-analysis)* |
| RFP/RFI gap analysis, competitive matrices, POC planning | `sales-engineer` |
| Proposal generation and contract templates | `contract-and-proposal-writer` |

### Mode 2 — Verify before trusting a bundle's own numbers

When any bundle document states a count, treat it as unverified until checked. The reliable method:

```bash
# Count skills in a bundle (SKILL.md at depth 2)
find <bundle> -mindepth 2 -maxdepth 2 -name SKILL.md | wc -l

# Count scripts
find <bundle> -mindepth 3 -maxdepth 3 -path "*/scripts/*.py" | wc -l
```

Do not propagate a count into output without running this. This is the single most common factual
error in the source material.

---

## Conflict Resolutions — Explicit Decision Rules

### CR-1 — Every bundle under-reports its own size

Six bundles, six under-reports. `product-team`'s frontmatter says 10, its body says 8, its
`CLAUDE.md` says 16, and the verified count is 16. `engineering-team` says 23 in its body, 36 in its
`CLAUDE.md`, and actually has 58.

**Resolution: trust the directory walk, never the prose.** Confidence: **high** (verified directly).

**Decision rule:** whenever a bundle's count matters — in a report, a comparison, or a claim that a
capability is missing — run the Mode 2 commands. The prose numbers are stale because the bundles grew
by accretion (cloud architects, the entire web-3D/animation collection, the security collection) and
the catalogue tables were never regenerated.

The most consequential omission: **`engineering-team`'s tables list none of its 22 web 3D/animation
skills.** A user reading that bundle's `SKILL.md` would conclude no animation capability exists.

### CR-2 — Which engineering bundle: `engineering` vs `engineering-team`

The two bundles share no skill directories (verified: zero directory-name overlap), but they are
functionally close and the split line is undocumented.

**Resolution: `engineering-team` = people/roles and platform skills; `engineering` = practices and
advanced/automation skills.** Confidence: **medium**.

**Decision rule — route by what you are doing, not by seniority:**

| If the task is… | Use |
|---|---|
| Build or scaffold something in a stack | `engineering-team` (`senior-fullstack`, `senior-frontend`, `senior-backend`, `senior-architect`) |
| Evaluate, review, or track existing code | `engineering` (`pr-review-expert`, `tech-debt-tracker`, `dependency-auditor`, `code-tour`) |
| Design cloud infrastructure | `engineering-team` (`aws-`/`azure-`/`gcp-cloud-architect`, `snowflake-development`) |
| Automate delivery or platform plumbing | `engineering` (`ci-cd-pipeline-builder`, `helm-chart-builder`, `terraform-patterns`, `runbook-generator`, `observability-designer`) |
| Data, ML, prompt engineering | `engineering-team` for role-level depth (`senior-data-*`, `senior-ml-engineer`, `senior-prompt-engineer`); `engineering` for technique tooling (`rag-architect`, `prompt-governance`, `statistical-analyst`, `data-quality-auditor`) |
| Security testing or incident response | `engineering-team` (`red-team`, `security-pen-testing`, `incident-response`, `threat-detection`, `cloud-security`, `ai-security`) |
| Agents, MCP servers, skill tooling | `engineering` (`agent-designer`, `mcp-server-builder`, `skill-tester`, `skill-security-auditor`, `agenthub`) |
| Web animation or 3D | `engineering-team` (only place these 22 skills live) |

**Vulnerability check on this resolution:** the "people vs practices" framing is this synthesis's
construction — nothing in either bundle states it. It fits the evidence (role-named skills
`senior-*` all sit in `engineering-team`; practice-named skills like `tech-debt-tracker` all sit in
`engineering`) but it is an interpretation, not a documented rule. If a skill seems misplaced by it,
load that skill directly rather than reasoning about which bundle "should" own it.

### CR-3 — Functional duplicates across bundles

Zero directory names overlap, but several pairs solve the same job. Tie-break rules:

| Pair | Rule |
|---|---|
| `engineering/pr-review-expert` vs `engineering-team/code-reviewer` | Both review PRs. Use **`pr-review-expert`** for a single PR with security focus and an explicit change diff; use **`code-reviewer`** for cross-language quality analysis on a broader changeset (TypeScript, JavaScript, Python, Go, Swift, Kotlin). They are complementary depth-vs-breadth, not redundant. |
| `engineering/database-designer` vs `engineering/database-schema-designer` | Use **`database-designer`** for whole-schema design, SQL/NoSQL selection, migrations and query optimisation; use **`database-schema-designer`** for ERD diagrams, normalisation and table relationships. Design = decisions; schema-designer = modelling artefacts. |
| `engineering/mcp-server-builder` + `rag-architect` vs `engineering-team/senior-prompt-engineer` | Use **`senior-prompt-engineer`** for prompt and agentic-system design; **`rag-architect`** for retrieval architecture; **`mcp-server-builder`** only when exposing tools via MCP. |
| `engineering/agent-designer` vs `engineering/agent-workflow-designer` vs `engineering/agenthub` | `agent-designer` = architecture and communication patterns; `agent-workflow-designer` = orchestration sequences; `agenthub` = run N parallel subagents competing in isolated git worktrees. |
| `engineering/env-secrets-manager` vs `engineering/secrets-vault-manager` | `env-secrets-manager` = local `.env` files and rotation; `secrets-vault-manager` = HashiCorp Vault and cloud secret stores. |
| `engineering/release-manager` + `changelog-generator` vs `product-team/roadmap-communicator` | `release-manager` = release branches and deployment coordination; `changelog-generator` = the changelog artefact; `roadmap-communicator` = the stakeholder narrative around a roadmap. |
| `engineering-team/incident-commander` vs `engineering-team/incident-response` | `incident-commander` = the response workflow and command structure; `incident-response` = SEV classification, triage, escalation and NIST SP 800-61 forensics. |
| `engineering/statistical-analyst` vs `product-team/experiment-designer` vs `engineering-team/senior-data-scientist` | `experiment-designer` = design the test and pick sample size before shipping; `statistical-analyst` = analyse the result and interpret significance; `senior-data-scientist` = build the underlying statistical model. |
| `product-team/landing-page-generator` vs `engineering-team/epic-design` | `landing-page-generator` = a working Next.js/React page; `epic-design` = cinematic scroll-storytelling 2.5D experience. Different output ambitions. |

### CR-4 — Cross-family overlap: this index does not own four consolidated capabilities

Four `ra-qm-team` skills (`regulatory-affairs-head`, `mdr-745-specialist`,
`fda-consultant-specialist`, `risk-management-specialist`) are consolidated into the
`medical-device-regulatory` family. Two `business-growth` skills (`customer-success-manager`,
`revenue-operations`) are consolidated into `churn-retention` and `revops-analysis` respectively.
`product-team/competitive-teardown` is consolidated into `competitive-intelligence`.

**Resolution: keep the skills in place; route by depth of need.** Confidence: **high**.

**Decision rule:** for those six topics, the merged family skill is the better entry point for
frameworks and cross-source conflict resolution; the individual skill remains the better entry point
for its specific scripts and reference docs. Use the family for "how should I think about this", the
skill for "run this specific tool". This index lists both and labels the overlap so the user is never
looking at two sources wondering which is authoritative.

### CR-5 — Broken frontmatter in indexed skills

Four skills have a malformed or empty `description` in their frontmatter, which weakens or breaks
automatic invocation:

- `product-team/code-to-prd/SKILL.md` — description is literally `|`
- `engineering/command-guide/SKILL.md` — description is `>`
- `engineering/skill-security-auditor/SKILL.md` — description is `>`
- `engineering-team/epic-design/SKILL.md` — description is `>`

**Resolution:** these four cannot be reliably invoked by trigger phrase. Confidence: **high**
(verified by inspection).

**Decision rule:** when a task matches one of these four, **name the skill explicitly** rather than
relying on trigger matching. This index supplies their real purpose for exactly this reason. Do not
attempt to fix them from this skill — they live outside this skill's directory and are owned
elsewhere.

---

## Step-by-Step Procedure

1. **State the intent in one sentence.** "I need to…" — not "I need the senior-pm skill". Naming a
   skill first is the most common routing failure, because the familiar name is often the wrong one.
2. **Match the intent group** in Mode 1 above. Six top-level domains, then a sub-group.
3. **If two candidates match, apply the CR-3 tie-break.** If neither CR-3 rule fits, prefer the skill
   whose name is a *practice* over one whose name is a *role* — practices describe what will happen.
4. **Verify the skill exists before claiming it.** `ls <bundle>/<skill>/SKILL.md`. Counts and names
   drift; a `find` is cheaper than a wrong assertion.
5. **Load only that skill's `SKILL.md`.** Both engineering bundles state this rule explicitly and it
   is correct: do not bulk-load 23 or 48 skills into context. Load one, run its script if it has one,
   and load another only if the first genuinely lacks the capability.
6. **If no skill matches, say so plainly** rather than stretching a near-match. Then the honest
   options are: build a new skill (see `engineering-team/skill-creator`), or do the task directly.

---

## Output Format

Routing answers are short and specific:

```
**Skill:** <bundle>/<skill>
**Why:** <one sentence — what this skill does that the alternatives do not>
**Load:** /read <bundle>/<skill>/SKILL.md
**Tool:** python3 <bundle>/<skill>/scripts/<tool>.py   (if the skill has one)
```

If more than one skill is genuinely needed, list them in execution order, one block each, and say
why the sequence is ordered.

If no skill matches:

```
**No matching skill.** Closest is <bundle>/<skill>, but it does not cover <gap>.
```

Never invent a skill name. Every name in this index was verified to exist; if a name is not in this
index, assume it does not exist until verified with `find`.

---

## What was deliberately dropped, and why

- **The six bundles' own catalogue tables.** They are factually wrong (CR-1) and duplicative of the
  corrected inventory above. Keeping them alongside the corrected tables would preserve the exact
  inconsistency this skill exists to fix.
- **Installation and packaging instructions** (`npx agent-skills-cli add ...`, `/read` commands,
  Codex/Cursor/OpenClaw agent lists, `.claude-plugin/plugin.json`). Distribution mechanics, not
  capability. Note that the `/read <bundle>/<skill>/SKILL.md` paths in the source assume the bundle
  root is a skills root; they will not resolve as written from this skill's location.
- **The `README.md`, `IMPLEMENTATION_SUMMARY.md`, `INSTALLATION_GUIDE.txt`,
  `REAL_WORLD_SCENARIO.md`, `START_HERE.md`, `TEAM_STRUCTURE_GUIDE.md` and per-bundle `CLAUDE.md`
  documents.** Several carry the stale counts; the rest are installation and team-structure
  narrative. `engineering-team/TEAM_STRUCTURE_GUIDE.md` is the one substantive loss — it documents
  how the engineering org is organised — but it is an org document, not a capability index.
- **Claimed tool counts in prose** ("9 scripts", "17 scripts", "30+ scripts", "39+ tools"). Replaced
  with the verified 286 total. The per-bundle figures in the sources do not reconcile with the
  directories in any bundle.
- **The five "agents" and eight "slash commands" claimed for `product-team`** (`cs-product-manager`,
  `/rice`, `/okr`, etc.). These are declared in `CLAUDE.md` but are not present as skills or command
  files in the bundle, and several duplicate skills that do exist. Declaring commands that cannot be
  invoked is worse than not listing them.

---

## Confidence & unverified claims

**High confidence** (verified by direct filesystem inspection, not inferred):

- All six verified skill counts and script counts in the inventory table.
- The 147-skill and 286-script totals.
- Zero directory-name overlap between `engineering` and `engineering-team`.
- The four broken frontmatter descriptions in CR-5.
- The omission of all 22 web-3D/animation skills from `engineering-team`'s own tables.

**Medium confidence:**

- **CR-2**, the `engineering-team` = roles/platform vs `engineering` = practices/automation split.
  The pattern fits the evidence cleanly, but it is this synthesis's inference — neither bundle
  documents a dividing principle. Use it as a search hint, not as an authority.
- **CR-3** tie-break rules for the duplicate pairs. The distinctions drawn (depth vs breadth,
  decisions vs artefacts, design vs analysis) are defensible readings of each pair's stated purpose,
  but this skill has not executed every script to confirm the functional boundaries. Where the
  distinction matters, read both `SKILL.md` files before choosing.
- The intent grouping of 147 skills into categories. Grouping is a judgement call; a practitioner in
  a different sub-field might sort several skills differently. The skill *names* and *bundles* are
  facts; the categories are conveniences.

**Low confidence / explicitly unverified:**

- **Every skill's one-line purpose** comes from its own frontmatter `description`, truncated. Four
  of those descriptions are broken (CR-5) and their purposes here come from their `CLAUDE.md`
  entries instead. Descriptions are self-reported and this index does not validate that each skill
  does what it claims.
- **Whether each script actually runs.** 286 scripts are counted, not executed. Sources claim
  "stdlib-only" and "no pip install needed" throughout; this skill has not verified either property
  for any of them. Before relying on a script, run it with `--help` and confirm it works in the
  target environment.
- **Recency of the underlying skills.** Several reference outdated technology windows by their own
  admission (for example `modern-web-design` describes "2024-2025" trends, and `apple-hig-expert`
  references "2026 Liquid Glass"). Verify any technology-specific guidance against current
  documentation before acting on it.
- **The "production-ready" label** used throughout all six bundles. This is marketing language in
  the source material, not a tested claim. No skill in any bundle has evidence of production
  validation in this index.
