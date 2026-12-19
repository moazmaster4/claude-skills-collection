---
name: system-migration-planning
description: Plan and execute zero-downtime system migrations — databases (schema evolution, expand-contract, CDC), services (strangler fig, parallel run, blue-green, canary), and infrastructure (lift-and-shift, hybrid cloud). Use when migrating a database or schema, replacing or modernizing a legacy service, moving workloads between clouds or on-prem to cloud, generating a phased migration plan with validation gates and rollback runbooks, or checking backward compatibility between two schema or API versions.
version: 2.0.0
metadata:
  family: system-migration-planning
  domain: engineering
  source_members:
    - migration-architect
  tier: powerful
  category: engineering/migration-strategy
  bundled_scripts:
    - scripts/migration_planner.py
    - scripts/compatibility_checker.py
    - scripts/rollback_generator.py
---

# System Migration Planning

Purpose: zero-downtime migration planning, compatibility validation, and rollback strategy
generation for databases, services, and infrastructure — with minimal business impact and
technical risk.

This skill consolidates the **migration-architect** methodology: a pattern catalog, three
executable planning tools, and runbook/checklist templates. Everything needed is bundled in
this directory; it does not depend on any other skill location.

## When to use

Invoke this skill when the task is any of:

- Migrating a database or evolving a schema (new columns, type changes, constraint additions,
  engine or version upgrades, on-prem to cloud DB moves).
- Replacing or modernizing a legacy service (monolith to microservices, language/framework
  rewrite, API version bump v1 to v2).
- Moving infrastructure between environments (on-prem to cloud, cloud to cloud, lift-and-shift
  vs re-architecture).
- Assessing backward compatibility between two schema versions or two API contract versions.
- Producing artifacts a migration needs: phased plan, risk matrix, rollback runbook,
  reconciliation queries, stakeholder communication templates, pre/post-migration checklists.

Do NOT use for: greenfield system design with no existing system to migrate (use ordinary
architecture skills), single-deploy feature releases with no data movement, or one-off SQL
ALTER statements on a system that can take a maintenance window — the heavyweight phased
machinery here is overkill for those.

## Modes / frameworks

Each mode is a named approach inherited from the source member (migration-architect). Modes
are complementary, not competing — pick by migration type and downtime tolerance using the
selection rule below.

### Mode A — Database migration patterns

1. **Expand-Contract** (zero-downtime schema evolution). Expand: add new columns/tables
   alongside the old. Dual-write or backfill. Validate. Contract: drop the old after all
   readers move. Best when: schema change, zero downtime, low-to-medium complexity.
2. **Parallel Schema** — run new schema side-by-side, route traffic with feature flags,
   validate consistency, cutover when confidence is high. Best when: schema change, zero
   downtime, high complexity.
3. **Event Sourcing migration** — capture all changes as events during the migration window,
   replay onto the new schema; replay capability doubles as rollback. Best when: bulk data
   migration, some downtime tolerance acceptable, high complexity.

Data movement strategies within any database mode: snapshot full copy during a maintenance
window, incremental sync with change tracking, or CDC (change data capture) streaming for
zero-downtime large datasets. Dual-write with compensation patterns (or distributed
transactions where consistency is critical) covers writes during the transition.

### Mode B — Service migration patterns

1. **Strangler Fig** — intercept requests at a gateway, implement new functionality
   incrementally, retire legacy components as the new ones prove stable.
2. **Parallel Run** — dual execution with shadow traffic to both systems, compare outputs,
   gradual cutover by traffic percentage. Strongest correctness validation of the three.
3. **Blue-Green** — keep the previous version fully running, switch traffic, switch back on
   failure. Requires double infrastructure for the window.
4. **Canary** — limited percentage rollout, watch latency/errors/business KPIs, increase as
   confidence grows.

Traffic-management safety net for any service mode: **feature flags** with progressive
rollout plus a **circuit breaker** that falls back to the legacy system when the new one is
degraded (illustrative implementations in the reference docs).

### Mode C — Infrastructure migration patterns

1. **Lift and Shift** — minimal changes, optimize later. Low risk, low benefit.
2. **Re-architecture** — redesign cloud-native (containers, serverless, microservices).
   High benefit, high risk and cost.
3. **Hybrid** — keep sensitive data on-prem, move compute to cloud, secure connectivity
   between environments. The usual compromise for regulated workloads.

Infrastructure mode sequencing regardless of pattern: assessment (inventory + dependency map)
to pilot (non-critical workloads first, validate performance and cost models) to production
(IaC for consistency, cross-cloud networking during transition, DR maintained throughout).

### Pattern selection matrix

| Migration type | Complexity | Downtime tolerance | Recommended pattern |
|---|---|---|---|
| Schema change | Low | Zero | Expand-Contract |
| Schema change | High | Zero | Parallel Schema |
| Service replace | Medium | Zero | Strangler Fig |
| Service update | Low | Zero | Blue-Green |
| Data migration | High | Some | Event Sourcing |
| Infrastructure | Low | Some | Lift and Shift |
| Infrastructure | High | Zero | Hybrid Cloud |

Deep-dive reference material for every mode lives in:
`references/migration_patterns_catalog.md`, `references/zero_downtime_techniques.md`,
`references/data_reconciliation_strategies.md`.

## Conflict resolutions (decision rules)

These are contradictions found inside the source member, resolved explicitly:

1. **Documented pattern names vs patterns the planner actually implements.**
   The reference docs describe many patterns; `scripts/migration_planner.py` only has phase
   templates for six `type`/`pattern` pairs:
   `database:schema_change`, `database:data_migration`, `service:strangler_fig`,
   `service:parallel_run`, `infrastructure:cloud_migration`, `infrastructure:on_prem_to_cloud`.
   **Rule:** use only these six values in the `pattern` field of a planner input spec.
   Everything else in the catalog (Blue-Green, Event Sourcing, Lift and Shift, Hybrid,
   Multi-Cloud) is *methodology only* — apply it by hand when designing the migration, and
   express it via the closest implemented pair (e.g. a blue-green service update goes in as
   `service:parallel_run`).

2. **Unknown pattern names fail silently.**
   The planner does not error on an unrecognized `pattern`; it falls back to generic phases
   and a default 48-hour base duration. **Rule:** after generating any plan, verify the
   emitted `phases[].name` list matches the intended pattern's phase sequence before sharing
   the plan. If it looks generic, the pattern name was not recognized.

3. **CLI flag contradiction.**
   An older example showed `migration_planner.py --config=...`. That flag does not exist.
   **Rule:** the planner takes `--input`/`-i` for the spec file, plus `--output`/`-o`,
   `--format`/`-f` (`json`/`text`/`both`, default `both`), and `--validate` (spec-only
   validation). The compatibility checker takes `--before`, `--after`, `--type`
   (`database`|`api`), `--output`, `--format`. The rollback generator takes `--input`,
   `--output`, `--format`.

4. **Compatibility checker exit codes are load-bearing, not errors.**
   `0` = no issues, `1` = potentially breaking changes found, `2` = breaking changes found.
   **Rule:** in CI pipelines, treat exit `2` as a hard failure and exit `1` as a warning that
   must be acknowledged; do not let the wrapper treat `1` as a crash.

5. **Non-deterministic feature-flag hashing.**
   The catalog's illustrative flag code used Python `hash()`, which is randomized per process
   (PYTHONHASHSEED) — the same user would flip between old and new systems across restarts.
   **Rule:** any real flag implementation must hash with a stable digest
   (`zlib.crc32`, `hashlib.md5`) salted with the flag name, not `hash()`.

6. **Unimplemented "advanced features".**
   The source README advertised machine-learning anomaly detection, predictive success
   probability, and automated GDPR/SOX/HIPAA compliance tracking. None of that exists in the
   bundled tooling. **Rule:** treat those as manual responsibilities — reconciliation and
   monitoring are rule-based and statistical only, and compliance evidence must be produced
   by the organization's own audit tooling. No claim of ML or automated compliance tracking
   is made by this skill.

## Step-by-step procedure

### 1. Characterize the migration

Determine: type (`database` / `service` / `infrastructure`), source and target systems,
hard constraints (max downtime minutes, data volume, dependencies, compliance regimes,
special requirements such as zero data loss or API backward compatibility), and the
business continuity window (critical hours and preferred migration window).

### 2. Select the pattern

Use the selection matrix. For zero-downtime work, prefer an incremental pattern
(expand-contract, strangler fig, parallel run) over any big-bang cutover — big-bang and
no-rollback-plan are documented anti-patterns in the catalog.

### 3. Write the input specification

JSON spec consumed by the planner. Minimal shape:

```json
{
  "type": "database",
  "pattern": "schema_change",
  "source": "PostgreSQL 13 Production Database",
  "target": "PostgreSQL 15 Cloud Database",
  "description": "Migrate user management system to cloud with schema updates",
  "constraints": {
    "max_downtime_minutes": 30,
    "data_volume_gb": 2500,
    "dependencies": ["user_service_api", "authentication_service"],
    "compliance_requirements": ["GDPR", "SOX"],
    "special_requirements": ["zero_data_loss", "referential_integrity"]
  }
}
```

Service migrations add `service_details` (legacy/new endpoints, current load, target
performance, infrastructure), optional `migration_phases` overrides, `feature_flags` with
rollout schedules, `monitoring.critical_metrics` + `alert_thresholds`, and explicit
`rollback_triggers` (metric, threshold, duration, action). Full worked examples:
`assets/sample_database_migration.json`, `assets/sample_service_migration.json`.

### 4. Generate the migration plan

```bash
python3 scripts/migration_planner.py \
  --input assets/sample_database_migration.json \
  --output migration_plan.json \
  --format both
```

Verify the phase names match the intended pattern (conflict rule 2). `--validate` alone
checks the spec without producing a plan — use it in CI.

### 5. Check compatibility (database or API schemas)

```bash
python3 scripts/compatibility_checker.py \
  --before assets/database_schema_before.json \
  --after  assets/database_schema_after.json \
  --type database \
  --output compatibility_report.json \
  --format both
```

For services, use `--type api` with OpenAPI-style documents (`paths` + `components.schemas`);
removed endpoints, changed request/response models, and required-field additions are
classified as breaking vs potentially breaking vs additive, each with a suggested migration
script and a rollback script.

Sample inputs: `assets/database_schema_before.json`, `assets/database_schema_after.json`.
Worked outputs: `expected_outputs/` in the source skill — reproduce locally rather than
trusting them verbatim.

### 6. Generate the rollback runbook

```bash
python3 scripts/rollback_generator.py \
  --input migration_plan.json \
  --output rollback_runbook.json \
  --format both
```

Every phase must leave the skill with a tested rollback path: schema rollback (versioned
schema, backward-compatible migrations where possible, per-step rollback scripts), data
rollback (point-in-time recovery, transaction-log replay, snapshots at checkpoints),
service rollback (blue-green switch-back or gradual traffic shift with automated triggers),
infrastructure rollback (versioned IaC, tested in staging).

### 7. Run the reconciliation design

Plan validation up front: row-count validation (accounting for soft deletes), checksum
hashing of critical subsets with sampling for large datasets, business-logic validation
(run critical queries on both systems, compare aggregates), and delta detection for
missing/extra records. A reusable delta query shape:

```sql
SELECT 'missing_in_target' AS issue_type, s.id AS record_id
FROM source_table s
WHERE NOT EXISTS (SELECT 1 FROM target_table t WHERE t.id = s.id)
UNION ALL
SELECT 'extra_in_target' AS issue_type, t.id AS record_id
FROM target_table t
WHERE NOT EXISTS (SELECT 1 FROM source_table s WHERE s.id = t.id);
```

Correction work must be idempotent, non-destructive, and audit-logged. Full treatment in
`references/data_reconciliation_strategies.md`.

### 8. Execute against the checklists

- **Pre-migration:** plan approved; rollback procedures tested; monitoring and alerting
  configured; roles defined; stakeholder comms plan active; backup/recovery verified; test
  environment validated; performance baselines recorded; security review done; compliance
  requirements verified.
- **During:** phases in planned order; KPIs monitored continuously; data consistency
  validated at each checkpoint; progress communicated; deviations documented; rollback
  executed if success criteria are missed; dependent teams coordinated; execution logs kept.
- **Post-migration:** success criteria verified; full system health checks; reconciliation
  executed; performance watched for 72 hours; docs and runbooks updated; legacy systems
  decommissioned only after validation; retrospective held; artifacts archived; DR
  procedures updated.

Rollback triggers should be numeric and pre-declared (example from the service sample:
error rate above 0.10 for 5 minutes triggers automatic rollback; p95 above 500 ms for 10
minutes alerts the team).

## Output format

Deliverables, in order:

1. **Migration plan** (`migration_plan.{json,txt}`) — keys: `migration_id`, `source_system`,
   `target_system`, `migration_type`, `complexity`, `estimated_duration_hours`, `phases[]`
   (each with `name`, `description`, `duration_hours`, `dependencies`,
   `validation_criteria`, `rollback_triggers`, `tasks`, `risk_level`,
   `resources_required`), `risks[]`, `success_criteria`, `rollback_plan`, `stakeholders`,
   `created_at`.
2. **Compatibility report** (`compatibility_report.{json,txt}`) — keys:
   `overall_compatibility` (`fully_compatible` / `backward_compatible` /
   `potentially_incompatible` / `breaking_changes`), change counts by severity, `issues[]`,
   `migration_scripts[]` (each with paired `script_content` and `rollback_script`),
   `risk_assessment`, `recommendations`.
3. **Rollback runbook** (`rollback_runbook.{json,txt}`) — keys: `runbook_id`,
   `migration_id`, `rollback_phases[]` (each with ordered steps: script content, estimated
   duration, dependencies, validation commands, success criteria, failure escalation),
   `trigger_conditions`, `data_recovery_plan`, `communication_templates`,
   `escalation_matrix`, `validation_checklist`, `post_rollback_procedures`,
   `emergency_contacts`.
4. **Stakeholder updates** using the templates below.

Executive summary template:

```
Migration Status: [IN_PROGRESS | COMPLETED | ROLLED_BACK]
Start Time: [YYYY-MM-DD HH:MM UTC]
Current Phase: [X of Y]
Overall Progress: [X%]

Key Metrics:
- System Availability: [X.XX%]
- Data Migration Progress: [X.XX%]
- Performance Impact: [+/-X%]
- Issues Encountered: [X]

Next Steps:
1. [Action item 1]
2. [Action item 2]

Risk Assessment: [LOW | MEDIUM | HIGH]
Rollback Status: [AVAILABLE | NOT_AVAILABLE]
```

Technical team update template:

```
Phase: [Phase Name] - [Status]
Duration: [Started] - [Expected End]

Completed Tasks:
- [Task 1]
- [Task 2]

In Progress:
- [Task 3] - [X% complete]

Upcoming:
- [Task 4] - [Expected start time]

Issues:
- [Issue description] - [Severity] - [ETA resolution]

Metrics:
- Migration Rate: [X records/minute]
- Error Rate: [X.XX%]
- System Load: [CPU/Memory/Disk]
```

## Success metrics

Report these to close out the migration.

- **Technical:** migration completion rate; downtime duration; data consistency score
  (share of validation checks passing); performance delta vs baseline; error rate.
- **Business:** customer impact score; revenue protection; time to value; stakeholder
  satisfaction.
- **Operational:** plan adherence; issue resolution time; team efficiency; knowledge
  transfer score.

## CI/CD integration

Wire the tools in as gates so migration specs and schemas cannot drift unnoticed:

```yaml
migration_validation:
  stage: test
  script:
    - python3 scripts/compatibility_checker.py --before=old_schema.json --after=new_schema.json
    - python3 scripts/migration_planner.py --input=migration_spec.json --validate
  artifacts:
    reports:
      - compatibility_report.json
      - migration_plan.json
```

Infrastructure for blue-green style cutovers should be expressed as versioned IaC whose
resource counts key off the migration phase, so the standby environment exists before the
cutover and is torn down only after post-migration observation.

## Risk assessment framework

Assess before planning, not after: **technical** risks (data loss/corruption, downtime or
degraded performance, integration failures with dependent systems, scalability under
production load), **business** risks (revenue impact, customer experience degradation,
compliance/regulatory exposure, brand reputation), **operational** risks (team knowledge
gaps, insufficient test coverage, inadequate monitoring/alerting, communication breakdowns).
Each risk gets severity, probability, detectability, a named mitigation, and an owner.
Mitigations are the ones this skill actually delivers: comprehensive testing (unit,
integration, load, chaos), gradual rollout with automated rollback triggers, data
validation and reconciliation, monitoring and alerting, stakeholder communication plans,
business continuity procedures, runbooks created and rehearsed, on-call rotation, and a
post-migration review.

## Confidence & unverified claims

- **High confidence:** the pattern catalog (expand-contract, parallel schema, strangler fig,
  parallel run, blue-green, canary, lift-and-shift, re-architecture, hybrid, CDC/dual-write,
  event sourcing) — these are standard, widely documented industry practice, and the
  reference docs elaborate each with concrete gateway/routing/IaC configs.
- **High confidence:** the three bundled scripts — smoke-tested end to end against the
  bundled sample assets (planner exit 0, compatibility checker exit 1 as documented for
  potentially-breaking changes, rollback generator exit 0), and their option sets and output
  key sets were verified against the code rather than assumed from the README.
- **Medium confidence:** duration estimates and complexity multipliers produced by the
  planner. They are rule-of-thumb heuristics (base duration per pattern times a complexity
  multiplier). Treat them as order-of-magnitude starting points and calibrate against the
  organization's own historical migration data. Do not present them as commitments.
- **Low confidence / dropped:** the source README's "advanced features" claims — ML anomaly
  detection, predictive migration-success probability, automated GDPR/SOX/HIPAA compliance
  tracking. No such code exists in the tooling. These were removed from this skill's claims
  (conflict rule 6) rather than carried forward.
- **Low confidence:** the worked examples in the source skill's `expected_outputs/` were not
  byte-for-byte reproduced here; they are illustrative. Regenerate locally and compare.
- **Correctness caveat:** the embedded Python snippets (feature flag, circuit breaker) are
  illustrative patterns, not production code — the flag snippet's `hash()` flaw is called
  out in conflict rule 5 and must be replaced with a stable digest in any real
  implementation.
