---
name: data-engineering
description: Production data engineering — design and build scalable ETL/ELT pipelines, streaming systems, and data infrastructure. Use when designing a data pipeline or data architecture, building ETL/ELT, ingesting from a source, choosing batch vs streaming, comparing Lambda vs Kappa, designing a lakehouse (Bronze/Silver/Gold), dimensional modeling (star schema, snowflake, OBT), slowly changing dimensions (SCD 0-6), Data Vault, writing dbt models, adding data quality checks / data contracts / Great Expectations, optimizing Spark jobs, tuning Airflow DAGs, Kafka consumer lag, exactly-once semantics, dead letter queues, CDC, pipeline observability and lineage, or troubleshooting data issues. Ships three working CLI tools (pipeline orchestrator generator, data quality validator, ETL performance optimizer) plus reference docs for pipeline architecture, data modeling patterns, DataOps, workflows, and troubleshooting.
version: 2.0.0
metadata:
  family: data-engineering
  domain: engineering
  consolidated_from:
    - senior-data-engineer
  source_skill_dir: /root/.claude/skills/senior-data-engineer
  bundled_scripts:
    - scripts/pipeline_orchestrator.py
    - scripts/data_quality_validator.py
    - scripts/etl_performance_optimizer.py
  bundled_references:
    - references/data_pipeline_architecture.md
    - references/data_modeling_patterns.md
    - references/dataops_best_practices.md
    - references/workflows.md
    - references/troubleshooting.md
---

# Data Engineering

Production-grade data engineering: scalable, reliable, observable data systems.
Consolidated from the `senior-data-engineer` skill (single-member family), with its
documentation defects fixed and its CLI verified by execution — see
[Confidence & unverified claims](#confidence--unverified-claims).

## Table of contents

1. [When to use](#when-to-use)
2. [Bundled tools (verified CLI)](#bundled-tools-verified-cli)
3. [Architecture decision framework](#architecture-decision-framework)
4. [Modes / frameworks](#modes--frameworks)
5. [Conflict resolutions (decision rules)](#conflict-resolutions--decision-rules)
6. [Step-by-step procedure](#step-by-step-procedure)
7. [Output format](#output-format)
8. [Tech stack](#tech-stack)
9. [Troubleshooting](#troubleshooting)
10. [Confidence & unverified claims](#confidence--unverified-claims)

---

## When to use

Activate this skill on any of these triggers.

**Pipeline design** — "design a data pipeline for…", "build an ETL/ELT process…",
"how should I ingest data from…", "set up data extraction from…", "generate an
Airflow/Prefect/Dagster DAG".

**Architecture** — "should I use batch or streaming?", "Lambda vs Kappa", "how to
handle late-arriving data", "design a data lakehouse", "warehouse vs lakehouse",
"medallion architecture".

**Data modeling** — "create a dimensional model…", "star schema vs snowflake",
"one big table vs star schema", "implement slowly changing dimensions", "design a
Data Vault", "dbt project structure".

**Data quality** — "add data validation to…", "set up data quality checks",
"monitor data freshness", "implement data contracts", "Great Expectations suite".

**Performance & cost** — "optimize this Spark job", "query is running slow",
"reduce pipeline execution time", "tune Airflow DAG", "Kafka consumer lag",
"reduce warehouse spend".

**Operations** — "CI/CD for dbt", "data lineage", "pipeline incident runbook",
"schema drift", "duplicate records appearing", "stale data in tables".

**Do not use** for: ML model development (use an ML skill), pure BI/dashboard
authoring, or application-backend engineering. This skill covers *plumbing data
reliably between systems*, not analyzing it.

---

## Bundled tools (verified CLI)

All three scripts were executed end-to-end during consolidation and the commands
below are the **verified-working forms**. The original skill documented several
commands that do not exist and would fail — see
[Conflict resolutions](#conflict-resolutions--decision-rules) CR-1…CR-3.

### `scripts/pipeline_orchestrator.py` — generate / validate pipeline code

```bash
# Generate an Airflow DAG from source → destination
python scripts/pipeline_orchestrator.py generate \
  --type airflow \
  --source postgres \
  --destination snowflake \
  --tables orders,customers \
  --mode incremental \
  --schedule "0 5 * * *" \
  --output dags/daily_etl.py

# --type choices: airflow | prefect | dagster
# --mode choices:  incremental | full

# Validate a generated DAG
python scripts/pipeline_orchestrator.py validate \
  --dag dags/daily_etl.py --type airflow

# Generate from an ETL pattern template
python scripts/pipeline_orchestrator.py template \
  --pattern extract-load --type airflow \
  --source postgres --destination snowflake --tables orders \
  --output dags/extract_load.py
# --pattern choices: extract-load | transform | cdc
```

### `scripts/data_quality_validator.py` — profile, validate, contracts

```bash
# The input is a DATA FILE (positional), not a warehouse table
python scripts/data_quality_validator.py validate sales.csv \
  --schema schemas/sales.json \
  --detect-anomalies \
  --output reports/quality_report.json

python scripts/data_quality_validator.py profile sales.csv -o reports/profile.json
python scripts/data_quality_validator.py generate-suite sales.csv -o suites/orders.json
python scripts/data_quality_validator.py schema sales.csv -o schemas/sales.json
python scripts/data_quality_validator.py contract sales.csv \
  --contract contracts/orders.yaml -o reports/contract.json
# subcommands: validate | profile | generate-suite | contract | schema
```

### `scripts/etl_performance_optimizer.py` — SQL / Spark analysis

```bash
# Analyze a SQL query (NOT 'analyze' — that subcommand does not exist)
python scripts/etl_performance_optimizer.py analyze-sql queries/daily_agg.sql \
  --warehouse snowflake --json

# --warehouse choices: bigquery | snowflake | redshift | databricks
# NOTE: 'spark' is NOT a warehouse choice. Spark jobs use the separate subcommand:
python scripts/etl_performance_optimizer.py analyze-spark metrics.json --json

# Recommend partition/clustering strategy from data statistics
python scripts/etl_performance_optimizer.py template data_stats -o stats.json
python scripts/etl_performance_optimizer.py optimize-partition stats.json --json

# Cost estimate
python scripts/etl_performance_optimizer.py estimate-cost queries/q.sql \
  --warehouse bigquery --stats stats.json --json

python scripts/etl_performance_optimizer.py template spark_metrics -o metrics.json
```

All tools emit JSON when passed `--json` / `-o`, and human-readable reports otherwise.

---

## Architecture decision framework

### Batch vs streaming

| Criteria | Batch | Streaming |
|----------|-------|-----------|
| Latency requirement | Hours to days | Seconds to minutes |
| Data volume | Large historical datasets | Continuous event streams |
| Processing complexity | Complex transformations, ML | Simple aggregations, filtering |
| Cost sensitivity | More cost-effective | Higher infrastructure cost |
| Error handling | Easier to reprocess | Requires careful design |

**Decision tree** (from `senior-data-engineer`):

```
Is real-time insight required?
├── Yes → streaming
│   └── exactly-once semantics needed?
│       ├── Yes → Kafka + Flink/Spark Structured Streaming
│       └── No  → Kafka + consumer groups
└── No → batch
    └── data volume > 1TB daily?
        ├── Yes → Spark/Databricks
        └── No  → dbt + warehouse compute
```

### Lambda vs Kappa

| Aspect | Lambda | Kappa |
|--------|--------|-------|
| Complexity | Two codebases (batch + stream) | Single codebase |
| Maintenance | Higher (sync batch/stream logic) | Lower |
| Reprocessing | Native batch layer | Replay from immutable log |
| Use case | ML training + real-time serving | Pure event-driven |

- **Choose Lambda** when: training ML models on history, batch transforms not
  feasible in streaming, or existing batch infrastructure.
- **Choose Kappa** when: event-sourced architecture, all processing expressible as
  stream operations, greenfield with no legacy.

### Warehouse vs lakehouse

| Feature | Warehouse (Snowflake/BigQuery) | Lakehouse (Delta/Iceberg) |
|---------|-------------------------------|---------------------------|
| Best for | BI, SQL analytics | ML, unstructured data |
| Storage cost | Higher (proprietary format) | Lower (open formats) |
| Flexibility | Schema-on-write | Schema-on-read |
| Performance | Excellent for SQL | Good, improving |

For a lakehouse, use the **Medallion** layering: Bronze (raw, append-only, schema
evolution) → Silver (validated, deduplicated, standardized) → Gold (aggregated,
business-ready, star schema).

---

## Modes / frameworks

Each mode is a distinct method for the same job, credited to the `senior-data-engineer`
reference doc it came from. Modes are complementary — pick by job, do not blend them.

### MODE A — Batch ETL (source: `references/workflows.md`, Workflow 1)

Postgres → dbt → warehouse. Six steps: define source schema via `information_schema`
→ generate extraction config with `pipeline_orchestrator.py generate` → write
staging/marts dbt models with `incremental` materialization and `unique_key` → add
dbt tests in `schema.yml` → wire an Airflow DAG (`extract >> transform >> test >>
notify`) → validate locally with `dbt run`/`dbt test` + `data_quality_validator.py`.

Use for: scheduled reporting, historical loads, anything tolerating hours of latency.

### MODE B — Real-time streaming (source: `references/workflows.md`, Workflow 2)

Kafka topic → Spark Structured Streaming → Delta lake. Steps: define a JSON event
schema → create the topic with explicit partition/retention config → implement the
`readStream`/`writeStream` job with `withWatermark` for late data → add a dead letter
queue via `foreachBatch` (invalid rows to a DLQ path with `error_timestamp` /
`error_reason`) → emit Prometheus metrics (`stream_records_processed_total`,
`stream_processing_lag_seconds`).

Use for: event streams, freshness-critical serving, sessionization.

### MODE C — Medallion lakehouse (source: `references/data_pipeline_architecture.md`)

Bronze: `mergeSchema` append with `_ingested_at` / `_source_file` metadata.
Silver: filter + dedup + `DeltaTable.merge` upsert on the business key.
Gold: `groupBy` aggregations written `partitionBy(event_date)`.

Use for: lakehouse consolidation where raw must be retained and replayable.

### MODE D — Data modeling (source: `references/data_modeling_patterns.md`)

- **Star schema**: fact + conformed dimensions; fastest BI queries.
- **Snowflake**: normalized dimensions; less storage, more joins.
- **OBT (One Big Table)**: fully denormalized; fast analytics on columnar storage,
  but stale-data and update-anomaly risk.
- **SCD Type 0/1/2/3/4/6**: 0 = never change; 1 = overwrite; 2 = new row +
  `effective_start/end_date` + `is_current` + `row_hash`; 3 = previous-value column;
  4 = mini-dimension for fast-changing attributes; 6 = hybrid 1+2+3.
- **Data Vault**: hubs (business keys), satellites (attributes + history via
  `hash_diff`), links (relationships). Full historization, parallel loading.

dbt project layout: `staging/` (1:1 with sources, `view`) → `intermediate/`
(`ephemeral`) → `marts/` (`table`/`incremental`), with `_schema.yml` per folder.

### MODE E — Data quality & contracts (source: `references/workflows.md` Workflow 3
+ `references/dataops_best_practices.md`)

Three enforcement layers, ordered by strength:
1. **dbt tests** in `schema.yml` — `unique`, `not_null`, `relationships`,
   `dbt_utils.accepted_range` / `recency`, `dbt_expectations` regex/range.
2. **Great Expectations** suites + checkpoints for warehouse-wide validation,
   including distribution (`expect_column_mean_to_be_between`) and cross-column checks.
3. **Data contracts** (YAML) — schema, quality SLAs (freshness / completeness /
   uniqueness / validity / volume), semantic-versioning rules for breaking vs
   non-breaking changes, named consumers with `required_fields`, and a change process
   with notification lead time.

### MODE F — DataOps & observability (source: `references/dataops_best_practices.md`)

CI/CD via GitHub Actions: sqlfluff lint → `dbt run/test --target ci --select
state:modified+` (slim CI against the production `manifest.json`) → contract tests →
GX checkpoint → staged deploy → production deploy with Slack notification.
Observability: OpenLineage events (START/COMPLETE/FAIL with schema + SQL facets),
Prometheus metrics (`pipeline_runs_total`, `pipeline_duration_seconds`,
`data_freshness_hours`, `data_quality_score`) and alerting rules. Incident response:
P1–P4 severity by data age and business impact, runbook with assess → root-cause →
restart/backfill/rollback → postmortem. Cost optimization: query/storage/compute
analysis with a `CostRecommendation` report.

---

## Conflict resolutions (decision rules)

Conflicts found inside the single member (its SKILL.md docs vs the scripts it ships,
and internal inconsistencies across its reference docs). Each was resolved by
execution or by an explicit use-A-when/use-B-when rule.

### CR-1 — `data_quality_validator.py` CLI was documented wrong [HIGH]

The SKILL.md quick start and `workflows.md` step 6 invoked a nonexistent `--input`
flag, a nonexistent `--checks` flag, and a nonexistent `--table` flag. The script
takes the data file as a **positional** argument; subcommands are
`validate | profile | generate-suite | contract | schema`, with `--schema`,
`--output`, `--json`, `--detect-anomalies`.

**Resolution:** verified by running the tool end-to-end on a fixture CSV + JSON
schema. Corrected forms are documented in [Bundled tools](#bundled-tools-verified-cli)
and patched into the bundled `references/workflows.md`. This is the most important
fix in the consolidation — the skill's headline example was a command that could
never run.

### CR-2 — `etl_performance_optimizer.py` CLI was documented wrong [HIGH]

The SKILL.md quick start used an `analyze` subcommand with `--query` / `--engine` /
`--recommend` flags. None exist. Real subcommands: `analyze-sql`, `analyze-spark`,
`optimize-partition`, `estimate-cost`, `template`. Additionally `--warehouse` accepts
only `bigquery | snowflake | redshift | databricks` — **`spark` is not valid**;
Spark analysis goes through the separate `analyze-spark` subcommand.

**Resolution:** verified by execution. **Decision rule:** use `analyze-sql <file>
--warehouse <choice>` for warehouse SQL, `analyze-spark <metrics.json>` for Spark.
Generate inputs with the `template` subcommand (`data_stats`, `spark_metrics`).

### CR-3 — `pipeline_orchestrator.py --watermark` does not exist [HIGH]

`workflows.md` step 2 passed `--watermark updated_at`. The generator has no such
flag (flags: `--type --source --destination --tables --config --output --name
--schedule --mode`). The watermark column is expressed inside the generated
incremental extraction logic, not on the CLI.

**Resolution:** flag removed from the bundled `workflows.md` with an explanatory
note. The `generate` command itself was verified working — it produces a valid DAG
that passes the bundled `validate` subcommand.

### CR-4 — Airflow `catchup=True` vs `catchup=False` [MEDIUM, conditional]

`data_pipeline_architecture.md` examples use `catchup=True` (idempotent and
backfill examples), while `workflows.md` and the dynamic-DAG factory use
`catchup=False`. Not a contradiction — different intents.

**Decision rule:**
- **`catchup=True`** when the DAG has a well-defined `start_date` and you *want*
  historical runs filled on deploy (and `max_active_runs` is capped to bound the
  backfill storm).
- **`catchup=False`** when you only want going-forward runs, or when the DAG was
  started late and replaying history would be wrong or overwhelming.

### CR-5 — Freshness thresholds disagree: 60 min contract vs 24h dashboard [MEDIUM]

`dataops_best_practices.md` contract SLA says `max_delay_minutes: 60`; the
`workflows.md` quality dashboard hard-fails only when data is older than **24
hours**; the Prometheus alert fires at `data_freshness_hours > 24`; the incident
runbook declares **P1 at >24h, P2 at >4h**. Taken together a table could be 23h
stale and still "pass" the dashboard while blowing a 60-minute contract.

**Resolution:** these are *different tiers*, and the dashboard threshold is the
defect. **Decision rule:** the alerting/failure threshold must be derived from the
**contract SLA (60 min)**, not a hardcoded 24h. The 24h figure belongs only to the
incident-runbook **escalation severity** (P1), not to the check that detects the
problem. Treat the 24h dashboard constant in `workflows.md` as an illustrative
placeholder, not a recommended setting.

### CR-6 — Great Expectations CLI entrypoint [MEDIUM]

`workflows.md` Workflow 3 used `great_expectations init` / `great_expectations
datasource new`. GX 1.x renamed the CLI to `gx`, flattened the config directory to
`gx/` and the config file to `gx/gx.yml`; the 0.x `great_expectations` entrypoint is
legacy.

**Resolution:** the bundled `workflows.md` now shows `gx init` with the 0.x form
kept as a comment, and advises running `gx --help` against the installed version.
Marked MEDIUM rather than HIGH because a web search returned no citable sources —
see [Confidence & unverified claims](#confidence--unverified-claims).

### CR-7 — `failOnDataLoss=false` in the streaming example [LOW]

The streaming job sets `failOnDataLoss=false`, which silently swallows data loss.
**Decision rule:** default to `true` in production (fail loudly on data loss);
`false` is acceptable only for best-effort telemetry where gaps are tolerable. Kept
as-is in the reference because it illustrates the option, but flagged here.

---

## Step-by-step procedure

A generic procedure for any data-engineering request. Steps 1–4 are planning;
5+ depend on the chosen mode.

1. **Clarify the job.** Establish: sources, destinations, latency requirement
   (seconds/minutes vs hours/days), daily volume, and who consumes the output.
   Without a latency requirement you cannot pick batch vs streaming.
2. **Pick the architecture** with the decision framework above
   (batch/streaming → Lambda/Kappa → warehouse/lakehouse).
3. **Pick the mode** (A–F) that matches the job. State the mode explicitly so the
   user can veto the approach before code is written.
4. **Model the data** before writing pipelines. Choose star/snowflake/OBT/Data
   Vault, decide SCD type per dimension, and draft the dbt layer layout
   (staging/intermediate/marts).
5. **Write the contract first** (MODE E) for any business-facing dataset: schema,
   quality SLAs, consumers, versioning rules. The contract is the spec the pipeline
   must satisfy.
6. **Scaffold orchestration** with `pipeline_orchestrator.py generate`, then
   `validate` the output. Prefer idempotent tasks (delete-then-insert or MERGE on
   the logical-date partition) and backfillable tasks parameterized by date.
7. **Implement transformations** in the chosen engine (dbt for warehouse SQL;
   Spark for >1TB or complex transforms; Flink/Spark SS for streaming).
8. **Add quality checks** at every layer boundary: dbt tests in CI, GX checkpoints
   against the contract, and the bundled `data_quality_validator.py` for file-level
   validation before load.
9. **Handle failure explicitly**: dead letter queue for bad records, retry vs
   DLQ decision by error class (validation errors are non-retryable; transient
   errors retry then DLQ), circuit breaker around external calls.
10. **Wire observability**: lineage events, Prometheus metrics, and alerts whose
    thresholds come from the contract SLA (CR-5).
11. **Optimize last, not first.** Run `etl_performance_optimizer.py analyze-sql` /
    `analyze-spark` / `optimize-partition` on real telemetry, then partition,
    cluster/broadcast-join, or convert to incremental.
12. **Document the runbook** (severity levels, restart/backfill/rollback commands)
    before the first incident, not after.

---

## Output format

When producing deliverables, use these formats.

**Design proposals / decisions** — a short document with: chosen mode, the decision
tree path taken (with the criteria values that selected it), the alternatives
rejected and why, and the contract SLA that will prove it works.

**Generated pipeline code** — real files (`dags/*.py`, `models/**/*.sql`,
`models/**/_schema.yml`, `contracts/*.yaml`) written to the user's repo, never
printed as an unactionable block. Generated DAGs must be verifiable with
`pipeline_orchestrator.py validate`.

**Quality / analysis reports** — JSON with a consistent envelope:

```json
{
  "report_type": "data_quality_validation | etl_performance_optimization | contract_validation",
  "generated_at": "ISO-8601",
  "target": "table, file, or query under inspection",
  "overall_status": "pass | fail",
  "findings": [
    {"severity": "critical | warning | info", "check": "name",
     "actual": "observed value", "threshold": "expected", "message": "human text"}
  ]
}
```

The bundled scripts already emit this shape when given `--json`; prefer them over
ad-hoc reporting code.

**Incident responses** — severity (P1–P4) up front, then impact (tables +
downstream consumers), root cause, remediation taken, and follow-up action items.

---

## Tech stack

| Category | Technologies |
|----------|--------------|
| Languages | Python, SQL, Scala |
| Orchestration | Airflow, Prefect, Dagster |
| Transformation | dbt, Spark, Flink |
| Streaming | Kafka, Kinesis, Pub/Sub |
| Storage | S3, GCS, Delta Lake, Iceberg |
| Warehouses | Snowflake, BigQuery, Redshift, Databricks |
| Quality | Great Expectations, dbt tests, Monte Carlo |
| Monitoring | Prometheus, Grafana, Datadog, OpenLineage |

---

## Troubleshooting

Common failure modes and first moves. Full symptom/cause/fix catalog in
`references/troubleshooting.md`.

| Symptom | Likely cause | First fix |
|---------|--------------|-----------|
| Airflow task timeout | slow query / full load | profile, then go incremental (`WHERE updated_at > '{{ prev_ds }}'`) |
| Spark OOM | data spike, skewed partitions | raise `spark.executor.memory`, raise `spark.sql.shuffle.partitions`, enable disk spill |
| Kafka consumer lag growing | under-parallelized consumers | add partitions, scale the consumer group |
| Duplicate records | upstream bug / non-idempotent load | dedup with `ROW_NUMBER()` window + `unique_key` merge |
| Stale data | upstream pipeline stalled | check upstream, add `dbt freshness` (`warn_after`/`error_after`) |
| Schema drift | producer changed schema | update the contract, `on_schema_change='sync_all_columns'`, notify producers |
| dbt model slow | full refresh every run | convert to `incremental` + `cluster_by`, reduce upstream deps |
| Query full scan | missing partition pruning | partition by date, cluster by filter columns, add `WHERE` on the partition key |

---

## Confidence & unverified claims

Labeling per the consolidation protocol; LOW means unverified.

**HIGH — verified by execution during consolidation:**
- All three bundled scripts parse, import, and run. Every command in
  [Bundled tools](#bundled-tools-verified-cli) was executed against fixtures and
  produced output.
- CR-1, CR-2, CR-3: the original documented commands *fail* (argparse rejects them)
  and the corrected forms *work*. This was observed directly, not inferred.
- `pipeline_orchestrator.py generate` output passes the bundled `validate` check.

**MEDIUM — internally coherent and consistent with standard practice, but not
executed here:**
- CR-4 (`catchup` decision rule) and CR-5 (freshness SLA tiering): these are
  reasoning-level resolutions of documentation inconsistencies, not code behavior.
- All code in the reference docs (Spark jobs, dbt models, Airflow DAGs, GX suites,
  OpenLineage emitters, circuit breaker, cost optimizer) is illustrative template
  code. It is syntactically plausible and idiomatic, but was not compiled or run —
  treat it as a starting point to adapt, not a tested artifact.
- CR-6 (GX 1.x `gx` CLI): consistent with the GX 1.0 release, **but the web search
  performed for this claim returned no citable URLs**, so it is not sourced here.
  Confirm against the installed version with `gx --help` before relying on it.
- Tuning heuristics (Spark memory/partition tables, Kafka partition counts,
  BigQuery `CLUSTER BY` ≤4 columns, partition-size targets) are practitioner
  guidance, not universal optima. They are starting points to be validated against
  actual workload profiles.

**LOW — unverified, flagged for the user:**
- The pricing constants in the reference docs ($5/TB BigQuery, $0.023/GB/month S3)
  and the BigQuery `total_bytes_processed / 1e12 * 5` cost formula are illustrative
  estimates and will drift from real billing.
- The `dataops_best_practices.md` cost-optimizer queries reference
  `table_metadata`, `warehouse_metering_history`, and `query_history` views whose
  exact names/schema vary by platform — validate against your catalog before use.
- No claim in this skill was checked against a specific customer environment;
  security, compliance (PII handling, `retention_days`), and access-control
  requirements are environment-specific and out of scope here.
