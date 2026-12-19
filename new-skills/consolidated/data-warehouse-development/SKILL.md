---
name: data-warehouse-development
description: "Snowflake data warehouse development — write and debug Snowflake SQL, build ELT/data pipelines with Dynamic Tables or Streams+Tasks or Snowpipe, use Cortex AI functions and Cortex Agents, write Snowpark Python, configure dbt on Snowflake, tune warehouse performance, and harden RBAC/masking security. Use when: writing Snowflake SQL or stored procedures; hitting 'invalid identifier' in a Snowflake procedure; building or debugging a Dynamic Table / Stream / Task / Snowpipe pipeline; choosing Dynamic Table vs Streams+Tasks vs Snowpipe; calling AI_COMPLETE/AI_CLASSIFY/AI_EXTRACT or building a Cortex Agent; writing Snowpark DataFrames or vectorized UDFs; setting up dbt dynamic_table/incremental models on Snowflake; sizing warehouses, clustering keys, or search optimization; writing RBAC grants, masking policies, or row access policies; or troubleshooting any Snowflake error."
version: 2.2.1
metadata:
  family: data-warehouse-development
  domain: engineering
  consolidated_from:
    - snowflake-development
  source_skill_dir: /root/.claude/skills/snowflake-development
  bundled_scripts:
    - scripts/snowflake_query_helper.py
  bundled_references:
    - references/snowflake_sql_and_pipelines.md
    - references/cortex_ai_and_agents.md
    - references/troubleshooting.md
  original_attribution: "Snowflake SQL, pipelines, Cortex AI, Snowpark, and dbt guidance originally contributed by James Cha-Earley and enhanced by the claude-skills team (snowflake-development v2.1.2)."
---

# Data Warehouse Development (Snowflake)

Snowflake SQL, data pipelines, Cortex AI, Snowpark Python, and dbt. Covers the
colon-prefix rule, semi-structured data, MERGE upserts, Dynamic Tables,
Streams+Tasks, Cortex AI functions and Agents, performance tuning, and security
hardening.

Consolidated from the single member `snowflake-development`. Its documentation
defects were fixed, its bundled CLI was verified by execution, and every
internal link was checked — see
[Confidence & unverified claims](#confidence--unverified-claims).

## Table of contents

1. [When to use](#when-to-use)
2. [Bundled tools (verified CLI)](#bundled-tools-verified-cli)
3. [Modes / frameworks](#modes--frameworks)
4. [Conflict resolutions (decision rules)](#conflict-resolutions-decision-rules)
5. [Step-by-step procedure](#step-by-step-procedure)
6. [SQL best practices](#sql-best-practices)
7. [Data pipelines](#data-pipelines)
8. [Cortex AI](#cortex-ai)
9. [Snowpark Python](#snowpark-python)
10. [dbt on Snowflake](#dbt-on-snowflake)
11. [Performance](#performance)
12. [Security](#security)
13. [Proactive triggers](#proactive-triggers)
14. [Common errors](#common-errors)
15. [Practical workflows](#practical-workflows)
16. [Anti-patterns](#anti-patterns)
17. [Output format](#output-format)
18. [Cross-references](#cross-references)
19. [Confidence & unverified claims](#confidence--unverified-claims)

---

## When to use

Reach for this skill whenever the work touches a Snowflake data warehouse.

**Use it for:**

- Writing or reviewing Snowflake SQL — queries, CTEs, MERGE upserts, window
  functions, Time Travel.
- Stored procedures in SQL — especially the colon-prefix rule for variables.
- Semi-structured data — VARIANT/JSON/Avro, `LATERAL FLATTEN`, `OBJECT_CONSTRUCT`.
- Building or debugging pipelines — Dynamic Tables, Streams+Tasks, Snowpipe.
- Cortex AI — `AI_COMPLETE`, `AI_CLASSIFY`, `AI_EXTRACT`, embeddings, Cortex
  Agents, Cortex Search.
- Snowpark Python — sessions, DataFrames, vectorized UDFs, Python stored
  procedures.
- dbt on Snowflake — `dynamic_table` / `incremental` materializations,
  Snowflake configs.
- Performance — warehouse sizing, cluster keys, search optimization, cost.
- Security — RBAC grants, masking policies, row access policies, network
  policies.
- Troubleshooting — any Snowflake error message, failed refresh, stalled task.

**Do NOT use it for:**

- Non-Snowflake databases — use `sql-database-assistant` for general SQL
  patterns.
- Logical/physical schema design and data modeling before implementation — use
  `database-designer`. This skill implements a model; it does not design one.
- Broader data engineering (Spark, Airflow, cross-platform orchestration) — use
  `senior-data-engineer`. Snowflake is one platform in that larger picture.

---

## Bundled tools (verified CLI)

`scripts/snowflake_query_helper.py` generates ready-to-use Snowflake SQL for the
three most-repeated patterns. Every command below was executed during
consolidation and produces the documented output.

```bash
# Generate a MERGE upsert template
python scripts/snowflake_query_helper.py merge --target customers --source staging_customers --key customer_id --columns name,email,updated_at

# Generate a Dynamic Table template
python scripts/snowflake_query_helper.py dynamic-table --name cleaned_events --warehouse transform_wh --lag "5 minutes"

# Generate RBAC grant statements
python scripts/snowflake_query_helper.py grant --role analyst_role --database analytics --schemas public,staging --privileges SELECT,USAGE

# Emit JSON instead of raw SQL (for programmatic consumption)
python scripts/snowflake_query_helper.py merge --target t --source s --key id --columns a,b --json
```

**Behavior worth knowing:** `merge` always emits `updated_at` as the final column
stamped with `CURRENT_TIMESTAMP()`. If you pass `updated_at` in `--columns` it is
dropped from its original position so it is not duplicated. If your target has no
`updated_at` column, remove that clause from the generated SQL.

**`--json` works in either position** — before or after the subcommand
(see [CR-8](#cr-8-json-flag-documented-form-did-not-work)).

**Reference docs (all self-contained in this skill):**

| Document | Contents |
|----------|----------|
| `references/snowflake_sql_and_pipelines.md` | SQL patterns, MERGE templates, Dynamic Table deep dive, Streams+Tasks, Snowpipe, anti-patterns |
| `references/cortex_ai_and_agents.md` | Cortex AI functions, agent spec structure, Cortex Search, Snowpark |
| `references/troubleshooting.md` | Error reference, debugging queries, performance diagnostics |

---

## Modes / frameworks

This skill ships several distinct approaches to the same job. They are
complementary, not competing — pick by mode.

### Pipeline modes (the central decision)

| Mode | Mechanism | Use when |
|------|-----------|----------|
| **Dynamic Table mode** | Declarative: define the query, Snowflake manages refresh and incremental logic | The **default choice**. Declarative transformations, incremental marts, anything expressible as SELECT/JOIN/WHERE/GROUP BY/UNION ALL over change-tracked sources |
| **Streams + Tasks mode** | Imperative CDC: a stream captures changes, a scheduled task processes them | Procedural logic, stored-procedure calls, complex branching, multi-step task trees, when you need per-event control flow |
| **Snowpipe mode** | Continuous file loading from cloud storage (S3/GCS/Azure) | The ingestion edge — landing files from a bucket into a raw table. Not a transformation layer |

These are an **asset, not a redundancy**: DT mode trades control for simplicity;
Streams+Tasks trades simplicity for control. See
[CR-1](#cr-1-dynamic-table-vs-streams-and-tasks-vs-snowpipe) for the decision
rule. A mature warehouse uses all three: Snowpipe lands files, a Dynamic Table
chain transforms them, Streams+Tasks handle the odd procedural corner case.

### Compute modes

| Mode | Use when |
|------|----------|
| **Warehouse-backed** | Regular transforms — a named warehouse runs the DT refresh or task |
| **Serverless tasks** | Lightweight, infrequent work (audit heartbeats, small inserts). `USER_TASK_MANAGED_INITIAL_WAREHOUSE_SIZE = 'XSMALL'`, no warehouse to size or suspend |

### Interface modes

| Mode | Use when |
|------|----------|
| **SQL** | Declarative transforms, DTs, views, grants — the default |
| **Snowpark Python** | Imperative logic that is awkward in SQL, ML feature engineering, reusable UDFs, anything needing a real language |

### AI modes

| Mode | Use when |
|------|----------|
| **Purpose-built Cortex functions** (`AI_CLASSIFY`, `AI_EXTRACT`, `AI_SENTIMENT`, `AI_FILTER`, `AI_REDACT`) | Whenever a specialized function exists — cheaper and structured |
| **`AI_COMPLETE`** | Free-form generation, reasoning, summarization not covered by a purpose-built function |
| **Cortex Agent** | Conversational, tool-using assistant over warehouse data (Cortex Analyst + Cortex Search tools) |

---

## Conflict resolutions (decision rules)

The source skill contradicted itself in several places. Each resolution below is
a decision rule, with rationale and confidence.

### CR-1: Dynamic Table vs Streams and Tasks vs Snowpipe

**The conflict:** the source described all three as pipeline options without a
clear tie-breaker, so an implementer cannot choose.

**Resolution (HIGH):** they are not alternatives at the same layer — decide by
job, not by preference:

1. **Am I loading files from cloud storage?** → Snowpipe. Always. It is the only
   one of the three that does this.
2. **Is my transform a pure declarative query?** → Dynamic Table. Default.
3. **Do I need procedural logic, sproc calls, branching, or a multi-step
   dependency tree?** → Streams + Tasks.
4. **Do I need near-real-time marts with declarative semantics?** → Dynamic
   Table with a tight `TARGET_LAG` (or dbt `dynamic_table` materialization).

**Why:** DTs let Snowflake own incremental logic and DAG scheduling — less code
to break. Streams+Tasks hand you the incremental logic, which buys control and
costs you correctness burden (stale streams, unconsumed change data, forgotten
`RESUME`). Prefer the declarative option until it demonstrably cannot express
the requirement.

### CR-2: STRIP_NULL_VALUE vs STRIP_NULL_VALUES

**The conflict:** the source SKILL.md said to set `STRIP_NULL_VALUE = TRUE` on
load; its own Snowpipe example used `STRIP_NULL_VALUES = TRUE`. Only one can be
a real Snowflake option.

**Resolution (HIGH: use `STRIP_NULL_VALUES`, plural).** The singular form is not
a valid Snowflake copy option and would fail at load time. The member's own
reference doc agrees with the plural form, and it matches Snowflake's documented
JSON file-format option.

**Mechanism:** a JSON `null` in a VARIANT is a distinct null-ish value that casts
to the *string* `'null'`, so `IS NULL` checks behave unexpectedly.
`STRIP_NULL_VALUES = TRUE` drops those values during load instead.

### CR-3: Filtering on window-function output, HAVING vs QUALIFY

**The conflict:** the source's "detect gaps in sequences" recipe used
`HAVING gap > 1` where `gap` is a window-function alias. That statement does not
compile — `HAVING` applies to aggregates and cannot reference a window alias,
and there is no `GROUP BY`.

**Resolution (HIGH: use `QUALIFY`).** It is the Snowflake construct for filtering
on window-function output:

```sql
SELECT id, seq_num,
    seq_num - LAG(seq_num) OVER (ORDER BY seq_num) AS gap
FROM records
QUALIFY gap > 1;
```

Equivalents in other engines (`SELECT * FROM (...) WHERE`) work too, but
`QUALIFY` is the idiomatic single-statement Snowflake form. Fixed in
`references/snowflake_sql_and_pipelines.md`.

### CR-4: Deprecated Cortex function mapping was partly wrong

**The conflict:** the source's anti-pattern table told you to replace the
deprecated `SUMMARIZE` with `AI_COMPLETE`. Its own reference table correctly
maps `SUMMARIZE` → `AI_SUMMARIZE`. Replacing a summarizer with a generic
completion call loses the purpose-built function's cost and output guarantees.

**Resolution (HIGH: use the one-to-one mapping, not a detour through
`AI_COMPLETE`):**

| Old name (do NOT use) | Replace with |
|-----------------------|--------------|
| `COMPLETE` | `AI_COMPLETE` |
| `CLASSIFY_TEXT` | `AI_CLASSIFY` |
| `EXTRACT_ANSWER` | `AI_EXTRACT` |
| `SUMMARIZE` | `AI_SUMMARIZE` |
| `TRANSLATE` | `AI_TRANSLATE` |
| `SENTIMENT` | `AI_SENTIMENT` |
| `EMBED_TEXT_768` | `AI_EMBED` |
| `PARSE_DOCUMENT` | `AI_PARSE_DOCUMENT` |

Only reach for `AI_COMPLETE` when no purpose-built function covers the task.

### CR-5: SELECT star guidance vs SELECT star in the examples

**The conflict:** the source's central SQL rule is "never `SELECT *` in
production," yet its flagship CTE example opened with
`SELECT * FROM raw_events` and closed with `SELECT * FROM enriched`. That is
not merely cosmetic — `SELECT *` inside a Dynamic Table or view breaks silently
when upstream schema changes, which is exactly the failure the rule exists to
prevent.

**Resolution (HIGH: the examples were wrong, not the rule).** The bundled
`references/snowflake_sql_and_pipelines.md` CTE example now carries explicit
column lists through every CTE and the final SELECT.

**Remaining exception (intentional, keep both):** `SELECT *` is acceptable in
*ad-hoc exploration queries* run by a human in a worksheet — never in DTs,
views, secure views, stored procedures, or any persisted object. Use
`SELECT *` when exploring; never when persisting.

### CR-6: Generated MERGE indentation

**The defect:** the bundled helper built the `UPDATE SET` block by interpolating
a multi-line string into a `textwrap.dedent` template. `dedent` strips the
common leading whitespace, and the substituted block's continuation lines had
exactly that much indentation — so they collapsed to column 0 while the first
line stayed indented. The generated SQL was valid (whitespace is insignificant)
but visibly broken:

```sql
    UPDATE SET
        t.name = s.name,
t.email = s.email,          -- flush left
t.updated_at = CURRENT_TIMESTAMP()
```

**Resolution (HIGH):** the generators now assemble output from explicit line
lists instead of dedenting interpolated multi-line strings. Verified by
execution — see [Bundled tools](#bundled-tools-verified-cli). The CLI interface
is unchanged, so existing invocations keep working.

### CR-7: Stale cross-reference paths

**The defect:** the source's cross-references pointed at `engineering/...` and
`engineering-team/...` paths that do not exist; the skills live at the top level
of the skills directory.

**Resolution (HIGH):** corrected in [Cross-references](#cross-references), and
each target directory was confirmed to exist.

### CR-8: json flag documented form did not work

**The defect:** the helper defined `--json` on the *parent* parser only, but the
source's own docstring and Quick Start documented it *after* the subcommand
arguments (`... merge --target t ... --json`). That invocation failed with
`error: unrecognized arguments: --json`. Only the undocumented
`--json merge ...` form worked.

**Resolution (HIGH):** `--json` is now inherited by every subcommand, so it
works in both positions. The inherited copy uses `default=argparse.SUPPRESS`
deliberately: since Python 3.7 a subparser parses into a fresh namespace and
copies *all* of its values back over the parent's, so a plain `False` default
would clobber a `--json` given *before* the subcommand. `SUPPRESS` keeps the key
absent when the flag is unseen, preserving the parent's parsed value. Verified
in all three positions: trailing `--json` → JSON, leading `--json` → JSON, no
flag → raw SQL.

---

## Step-by-step procedure

### A. Build a reporting pipeline (Dynamic Table mode)

1. **Land raw data.** Create an external stage pointing at S3/GCS/Azure; set up
   Snowpipe with `AUTO_INGEST = TRUE` for continuous loading. Verify with
   `SYSTEM$PIPE_STATUS('my_pipe')`.
2. **Enable change tracking on the source.**
   `ALTER TABLE raw_events SET CHANGE_TRACKING = TRUE;` — required for
   incremental Dynamic Tables.
3. **Clean with an upstream Dynamic Table.** Tight `TARGET_LAG` (e.g.
   `'5 minutes'`): filter nulls, cast types, deduplicate. Explicit column list.
4. **Aggregate with downstream Dynamic Tables.** Progressively looser lag
   downstream; join cleaned data with dimensions; compute metrics.
5. **Verify refresh mode.**
   `SELECT name, refresh_mode, refresh_mode_reason FROM TABLE(INFORMATION_SCHEMA.DYNAMIC_TABLES());`
   — incremental is the goal; investigate if it reports `FULL`.
6. **Expose via Secure View.** Create `SECURE VIEW` for the BI tool / API layer.
7. **Grant access.** `python scripts/snowflake_query_helper.py grant --role ...`
8. **Monitor.** Check `DYNAMIC_TABLE_REFRESH_HISTORY()` for failures on a
   cadence; alert on `state = 'FAILED'` or lag exceeding `TARGET_LAG`.

### B. Build an imperative CDC pipeline (Streams + Tasks mode)

1. **Create the stream** on the source table. Use `APPEND_ONLY = TRUE` for
   insert-heavy event tables (more efficient); standard for full DML.
2. **Create the task** with `WAREHOUSE =`, `SCHEDULE =`, and a
   `WHEN SYSTEM$STREAM_HAS_DATA('...')` guard so it does not burn credits on
   empty runs.
3. **Build child tasks** with `AFTER parent_task` for dependency chains.
4. **Resume — this is mandatory and easy to forget.** Tasks are created
   `SUSPENDED`. Resume children first, then parents:
   `ALTER TASK child_task RESUME; ALTER TASK parent_task RESUME;`
5. **Verify.**
   `SELECT * FROM TABLE(INFORMATION_SCHEMA.TASK_HISTORY()) WHERE STATE = 'FAILED' ORDER BY SCHEDULED_TIME DESC;`
   and `SHOW STREAMS;` to check the `stale_after` column.

### C. Add AI enrichment to existing data

1. **Identify the column** to classify/extract from (support tickets, reviews,
   documents).
2. **Count the cost first.**
   `SELECT COUNT(*), SUM(AI_COUNT_TOKENS('model', text_col)) FROM my_table;`
3. **Sample before full run.**
   `SELECT AI_CLASSIFY(text_col, ['bug','feature','question']) FROM my_table SAMPLE (100 ROWS);`
   — Cortex AI is billed per token.
4. **Pick the purpose-built function** over `AI_COMPLETE` where one exists
   ([CR-4](#cr-4-deprecated-cortex-function-mapping-was-partly-wrong)).
5. **Create an enrichment Dynamic Table** that applies the function to new rows
   automatically.
6. **Monitor cost and quality** — sample outputs periodically; LLM output drifts.

### D. Debug a failing pipeline

1. **Check task history.** `TASK_HISTORY()` filtered to `STATE = 'FAILED'`.
2. **Check DT refresh.** `DYNAMIC_TABLE_REFRESH_HISTORY('my_dt')`; note that
   `UPSTREAM_FAILED` means fix the *upstream* DT, not this one.
3. **Check stream staleness.** `SHOW STREAMS;` — inspect `stale_after`.
4. **Check pipe status** (Snowpipe). `SYSTEM$PIPE_STATUS('my_pipe')`.
5. **Consult** `references/troubleshooting.md` for error-specific fixes.

---

## SQL best practices

### Naming and style

- `snake_case` for all identifiers, **unquoted**. Double-quoted identifiers force
  case-sensitive names that require quoting forever after.
- CTEs (`WITH`) over nested subqueries — more readable, and Snowflake optimizes
  them well.
- `CREATE OR REPLACE` for idempotent DDL.
- Explicit column lists in production — never `SELECT *` in persisted objects
  ([CR-5](#cr-5-select-star-guidance-vs-select-star-in-the-examples)). Snowflake's
  columnar storage only scans referenced columns, so explicit lists cut I/O too.
- `NUMBER(19,4)` or integer cents for money — never `FLOAT` (rounding errors).
- Table aliases in every join (`t.id`, `s.id`) to dodge "ambiguous column".
- `NULLIF(divisor, 0)` instead of raw division.
- `ORDER BY` only with `LIMIT` — otherwise you sort the entire result set.

### Stored procedures — the colon prefix rule

In SQL stored procedures (`BEGIN...END` blocks), variables and parameters
**must** use the colon `:` prefix inside SQL statements. Without it, Snowflake
treats them as column identifiers and raises "invalid identifier".

```sql
-- WRONG: missing colon prefix
SELECT name INTO result FROM users WHERE id = p_id;

-- CORRECT: colon prefix on both variable and parameter
SELECT name INTO :result FROM users WHERE id = :p_id;
```

Applies to DECLARE variables, LET variables, and procedure parameters when used
inside `SELECT`, `INSERT`, `UPDATE`, `DELETE`, or `MERGE`.

### Semi-structured data

- `VARIANT`, `OBJECT`, `ARRAY` for JSON/Avro/Parquet/ORC.
- Access nested fields as `src:customer.name::STRING` — **always cast** with
  `::TYPE`. Uncast VARIANT access causes "Numeric value not recognized".
- Load with `STRIP_NULL_VALUES = TRUE`
  ([CR-2](#cr-2-strip_null_value-vs-strip_null_values)).
- Flatten arrays:
  `SELECT f.value:name::STRING FROM my_table, LATERAL FLATTEN(input => src:items) f;`
- Nested flatten (array of arrays): chain `LATERAL FLATTEN` on `f1.value:tags`.
- Build JSON with `OBJECT_CONSTRUCT(...)` and `ARRAY_AGG(OBJECT_CONSTRUCT(...))`.
- Filter on window-function output with `QUALIFY`, not `HAVING`
  ([CR-3](#cr-3-filtering-on-window-function-output-having-vs-qualify)).

### MERGE for upserts

```sql
MERGE INTO target t USING source s ON t.id = s.id
WHEN MATCHED THEN UPDATE SET t.name = s.name, t.updated_at = CURRENT_TIMESTAMP()
WHEN NOT MATCHED THEN INSERT (id, name, updated_at) VALUES (s.id, s.name, CURRENT_TIMESTAMP());
```

For de-duplicating a staging table with multiple versions per key, drive the
source from a `ROW_NUMBER() OVER (PARTITION BY key ORDER BY updated_at DESC)`
subquery and match on `rn = 1` — full template in
`references/snowflake_sql_and_pipelines.md`. Or generate it:
`snowflake_query_helper.py merge`.

### Time Travel

```sql
SELECT * FROM my_table AT(TIMESTAMP => '2026-03-20 10:00:00'::TIMESTAMP);
SELECT * FROM my_table BEFORE(STATEMENT => '<query_id>');
UNDROP TABLE accidentally_dropped_table;
```

Retention defaults to 1 day (standard edition), up to 90 days (enterprise+). Set
per table with `DATA_RETENTION_TIME_IN_DAYS = 7`.

---

## Data pipelines

### Dynamic Tables

```sql
CREATE OR REPLACE DYNAMIC TABLE cleaned_events
    TARGET_LAG = '5 minutes'
    WAREHOUSE = transform_wh
    AS
    SELECT event_id, event_type, user_id, event_timestamp
    FROM raw_events
    WHERE event_type IS NOT NULL;
```

Key rules:

- **Progressive `TARGET_LAG`:** tight at the top of the DAG, looser downstream
  (e.g. 1 min → 5 min → 1 hour down a three-layer chain).
- **Incremental DTs cannot depend on Full-refresh DTs** — a full-refresh
  dependency forces this DT full too.
- **No non-deterministic functions** (`CURRENT_TIMESTAMP()` and friends) in the
  DT query — they force full refresh. Use a timestamp column from the source.
- **`SELECT *` breaks on upstream schema changes** — explicit column lists.
- **No views between two Dynamic Tables** in the DAG.
- **Change tracking must be enabled on source tables:**
  `ALTER TABLE src SET CHANGE_TRACKING = TRUE;`
- Verify the refresh mode actually achieved: query
  `INFORMATION_SCHEMA.DYNAMIC_TABLES()` for `refresh_mode` /
  `refresh_mode_reason`.

### Streams and Tasks

```sql
CREATE OR REPLACE STREAM raw_stream ON TABLE raw_events;

CREATE OR REPLACE TASK process_events
    WAREHOUSE = transform_wh
    SCHEDULE = 'USING CRON 0 */1 * * * America/Los_Angeles'
    WHEN SYSTEM$STREAM_HAS_DATA('raw_stream')
    AS INSERT INTO cleaned_events SELECT ... FROM raw_stream;

-- Tasks start SUSPENDED. You MUST resume them.
ALTER TASK process_events RESUME;
```

Stream types: **standard** (all DML), **append-only** (`APPEND_ONLY = TRUE`,
cheaper for insert-heavy tables), **insert-only** (external tables, new files).

Task trees use `AFTER parent_task`; resume children first, then parents. For
lightweight work, use serverless tasks
(`USER_TASK_MANAGED_INITIAL_WAREHOUSE_SIZE = 'XSMALL'`) and skip the warehouse.

### Snowpipe

```sql
CREATE OR REPLACE PIPE my_pipe
    AUTO_INGEST = TRUE
    AS COPY INTO raw_table
    FROM @my_s3_stage
    FILE_FORMAT = (TYPE = JSON, STRIP_NULL_VALUES = TRUE);
```

Then wire the S3 event notification to the pipe's SQS queue — get the queue ARN
from `SHOW PIPES LIKE 'my_pipe'` (the `notification_channel` column). Monitor
with `SYSTEM$PIPE_STATUS('my_pipe')` and `INFORMATION_SCHEMA.COPY_HISTORY()`.

---

## Cortex AI

### Function reference

| Function | Purpose |
|----------|---------|
| `AI_COMPLETE` | LLM completion (text, images, documents) |
| `AI_CLASSIFY` | Classify text into categories |
| `AI_EXTRACT` | Structured extraction from text/images/documents |
| `AI_FILTER` | Boolean filter on text or images |
| `AI_SENTIMENT` | Sentiment score (-1 to 1) |
| `AI_SUMMARIZE` | Summarize text |
| `AI_TRANSLATE` | Translate text between languages |
| `AI_REDACT` | PII removal from text |
| `AI_PARSE_DOCUMENT` | OCR / layout extraction from documents |
| `AI_EMBED` | Vector embedding |
| `AI_AGG` | Aggregate-level LLM synthesis over a column |
| `AI_COUNT_TOKENS` | Token count for cost estimation |

**Deprecated names — do NOT use**, and map one-to-one, not via `AI_COMPLETE`
([CR-4](#cr-4-deprecated-cortex-function-mapping-was-partly-wrong)):
`COMPLETE`, `CLASSIFY_TEXT`, `EXTRACT_ANSWER`, `PARSE_DOCUMENT`, `SUMMARIZE`,
`TRANSLATE`, `SENTIMENT`, `EMBED_TEXT_768`.

> **Model availability varies by region and changes often.** Confirm what your
> account offers with `SHOW MODELS` before hardcoding a model identifier; the
> `'claude-4-sonnet'` examples are illustrative, not a fixed list. See
> [Confidence & unverified claims](#confidence--unverified-claims).

### TO_FILE — the classic pitfall

Stage and filename are **two separate arguments**:

```sql
-- WRONG: single combined argument
TO_FILE('@stage/file.pdf')

-- CORRECT: two arguments
TO_FILE('@db.schema.mystage', 'invoice.pdf')
```

### Cortex Agents

Agent specs are JSON with top-level keys `models`, `instructions`, `tools`,
`tool_resources`.

- Delimiter is `$spec$` — **not** `$$` (conflicts with SQL dollar-quoting).
- `models` must be an **object** (`{"orchestration": "auto"}`), not an array.
- `tool_resources` is a **separate top-level key**, not nested inside `tools`.
- When editing a spec, **do not include `null` or empty-string values** — they
  clear existing values.
- **Tool descriptions are the single biggest factor in agent quality.** Be
  specific about what data each tool accesses and which questions it answers.
- Never modify production agents directly — clone, test, then swap.

Call with `SELECT SNOWFLAKE.CORTEX.AGENT('db.schema.agent', 'question');`.

### Cortex Search

```sql
CREATE OR REPLACE CORTEX SEARCH SERVICE my_db.my_schema.docs_search
ON text_column
ATTRIBUTES category, department
WAREHOUSE = search_wh
TARGET_LAG = '1 hour'
AS (SELECT text_column, category, department, doc_id FROM documents);
```

Query via `SNOWFLAKE.CORTEX.SEARCH_PREVIEW(...)` with a JSON payload of
`query` / `columns` / `filter` / `limit`; wrap in `PARSE_JSON`.

### Cost awareness

Cortex AI is billed per token. **Always** estimate before a full-table run:

```sql
SELECT COUNT(*) AS row_count,
       SUM(AI_COUNT_TOKENS('claude-4-sonnet', text_column)) AS total_tokens
FROM my_table;
```

Then process a sample first: `... FROM my_table SAMPLE (100 ROWS);`

---

## Snowpark Python

```python
from snowflake.snowpark import Session
import os

session = Session.builder.configs({
    "account": os.environ["SNOWFLAKE_ACCOUNT"],
    "user": os.environ["SNOWFLAKE_USER"],
    "password": os.environ["SNOWFLAKE_PASSWORD"],
    "role": "my_role", "warehouse": "my_wh",
    "database": "my_db", "schema": "my_schema"
}).create()
```

- **Never hardcode credentials.** Environment variables, key-pair auth, or
  Snowflake's built-in connection config.
- **DataFrames are lazy** — nothing executes until `collect()` / `show()`.
- **Do not `collect()` large DataFrames** — it pulls the whole result set into
  client memory. Process server-side with DataFrame operations instead.
- **Vectorized UDFs (`pandas_udf`) are 10-100x faster** than scalar UDFs for
  batch and ML workloads.
- **Close sessions when done:** `session.close()`.
- Register Python stored procedures with `session.sproc.register(...)`; keep the
  signature `(session: Session, ...) -> str`.

---

## dbt on Snowflake

```sql
-- Dynamic table materialization (streaming / near-real-time marts):
{{ config(materialized='dynamic_table', snowflake_warehouse='transforming', target_lag='1 hour') }}

-- Incremental materialization (large fact tables):
{{ config(materialized='incremental', unique_key='event_id') }}

-- Snowflake-specific configs (combine with any materialization):
{{ config(transient=true, copy_grants=true, query_tag='team_daily') }}
```

- Do **NOT** use `{{ this }}` without an `{% if is_incremental() %}` guard.
- Use `dynamic_table` materialization for streaming or near-real-time marts.
- Incremental models on Snowflake pair naturally with cluster keys on the
  filter columns.

---

## Performance

- **Cluster keys:** only for multi-TB tables. Apply on the columns used in
  `WHERE` / `JOIN` / `GROUP BY`. Check health with
  `SYSTEM$CLUSTERING_INFORMATION('my_table', '(date_col, region)')`.
- **Search optimization:**
  `ALTER TABLE t ADD SEARCH OPTIMIZATION ON EQUALITY(col);` for point lookups.
- **Warehouse sizing:** start X-Small and scale up on evidence. Set
  `AUTO_SUSPEND = 60`, `AUTO_RESUME = TRUE`.
- **Separate warehouses per workload** (load, transform, query) — a single
  warehouse for everything is the classic contention anti-pattern.
- Diagnose with `INFORMATION_SCHEMA.QUERY_HISTORY()` (slow queries),
  `WAREHOUSE_LOAD_HISTORY()` (queuing), and `TABLE_STORAGE_METRICS` (storage).

---

## Security

- **Least-privilege RBAC.** Prefer database roles for object-level grants.
  Generate grants with `snowflake_query_helper.py grant`.
- **Audit ACCOUNTADMIN regularly:** `SHOW GRANTS OF ROLE ACCOUNTADMIN;`
- **Network policies** for IP allowlisting.
- **Masking policies** for PII columns; **row access policies** for multi-tenant
  isolation.
- Expose downstream via `SECURE VIEW` rather than granting on base tables.

---

## Proactive triggers

Surface these without being asked when you notice them in context — each is a
live bug or a slow fuse:

- **Missing colon prefix** in a SQL stored procedure — flag immediately; this is
  a guaranteed "invalid identifier" at runtime.
- **`SELECT *` in a Dynamic Table or view** — flag as a schema-change time bomb.
- **Non-deterministic function** (`CURRENT_TIMESTAMP()`) inside a DT query —
  flag as a silent full-refresh downgrade.
- **Deprecated Cortex function names** (`CLASSIFY_TEXT`, `SUMMARIZE`, etc.) —
  suggest the one-to-one `AI_*` equivalent.
- **Task created without `RESUME`** — remind that tasks start `SUSPENDED`.
- **Task without `WHEN SYSTEM$STREAM_HAS_DATA`** — remind it will run on
  schedule even with no new data, wasting credits.
- **`TO_FILE('@stage/file.pdf')`** — single combined argument; needs two.
- **Hardcoded credentials** in Snowpark code — flag as a security risk.
- **`FLOAT` for money** — suggest `NUMBER(19,4)`.
- **`HAVING` on a window alias** — suggest `QUALIFY`.
- **Single warehouse serving load + transform + query** — flag the contention.

---

## Common errors

| Error | Cause | Fix |
|-------|-------|-----|
| "Object does not exist or not authorized" | Wrong database/schema context, missing grants, or typo | Fully qualify names (`db.schema.table`); check `SHOW GRANTS ON TABLE` |
| "Invalid identifier" in procedure | Missing colon prefix on variable | Use `:variable_name` inside SQL statements |
| "Numeric value not recognized" | VARIANT field not cast | Cast explicitly: `src:field::NUMBER(10,2)` |
| "Ambiguous column name" | Same column name across joined tables | Use table aliases: `t.id`, `s.id` |
| "Division by zero" | Divisor column contains 0 | `NULLIF(divisor, 0)` |
| Task not running | Forgot to resume after creation | `ALTER TASK task_name RESUME;` (children first) |
| DT refresh failing | Upstream schema change or change tracking disabled | Explicit columns; verify `CHANGE_TRACKING = TRUE` |
| DT stuck `UPSTREAM_FAILED` | An upstream DT failed | Fix the upstream DT; downstream recovers |
| DT is full-refresh, not incremental | Non-deterministic function or unsupported pattern | Check `refresh_mode_reason`; drop `CURRENT_TIMESTAMP()` |
| Stream shows no data | Stream consumed, or table recreated | Verify stream is on the right table; check `STALE_AFTER` |
| Snowpipe not loading | SQS notification misconfigured or format mismatch | `SYSTEM$PIPE_STATUS()`; verify notification channel |
| "Function X does not exist" (Cortex) | Deprecated function name | Use `AI_*` names |
| TO_FILE error | Combined path as single argument | Split: `TO_FILE('@stage', 'file.pdf')` |
| "Invalid specification" (agent) | JSON structure error | `models` is object not array; `tool_resources` top-level; no trailing commas |

---

## Practical workflows

### Workflow 1: Build a reporting pipeline (30 min)

Dynamic Table mode — see
[Step-by-step procedure A](#a-build-a-reporting-pipeline-dynamic-table-mode).
Land via Snowpipe → clean DT → aggregate DT → Secure View → generated grants.

### Workflow 2: Add AI classification to existing data

Cortex mode — see
[Step-by-step procedure C](#c-add-ai-enrichment-to-existing-data).
Count tokens → sample on 100 rows → enrichment DT → monitor cost and drift.

### Workflow 3: Debug a failing pipeline

See [Step-by-step procedure D](#d-debug-a-failing-pipeline). Task history → DT
refresh history → stream staleness → pipe status → troubleshooting reference.

---

## Anti-patterns

| Anti-pattern | Why it fails | Better approach |
|---|---|---|
| `SELECT *` in Dynamic Tables / views | Upstream schema changes break it silently | Explicit column lists |
| Missing colon prefix in procedures | "Invalid identifier" runtime error | `:variable_name` in SQL blocks |
| Single warehouse for all workloads | Load/transform/query contention | Separate warehouses per workload |
| Hardcoded credentials in Snowpark | Security risk; breaks in CI/CD | `os.environ[]` or key pair auth |
| `collect()` on large DataFrames | Pulls entire result set to client | Process server-side with DataFrame ops |
| Nested subqueries instead of CTEs | Unreadable, hard to debug | `WITH` clauses |
| Using deprecated Cortex functions | `CLASSIFY_TEXT`, `SUMMARIZE` etc. are removed | One-to-one `AI_*` equivalents |
| Replacing `SUMMARIZE` with `AI_COMPLETE` | Loses the purpose-built function | `AI_SUMMARIZE` ([CR-4](#cr-4-deprecated-cortex-function-mapping-was-partly-wrong)) |
| Tasks without `WHEN SYSTEM$STREAM_HAS_DATA` | Runs on schedule with no new data, wasting credits | Add the `WHEN` clause |
| Task created but never resumed | Task never runs | `ALTER TASK ... RESUME` |
| `CURRENT_TIMESTAMP()` in a DT query | Forces full refresh | Timestamp column from the source |
| Double-quoted identifiers | Case-sensitive names forever | Unquoted `snake_case` |
| `HAVING` on a window-function alias | Does not compile | `QUALIFY` |
| `FLOAT` for money | Rounding errors | `NUMBER(19,4)` or integer cents |
| `ORDER BY` without `LIMIT` | Sorts the entire result set | Add `LIMIT` or drop the `ORDER BY` |

---

## Output format

When generating Snowflake artifacts, produce them in this form so they are
directly usable and reviewable:

- **DDL / SQL blocks** in fenced `sql` code blocks, fully qualified
  (`db.schema.object`), with `CREATE OR REPLACE` for idempotency and explicit
  column lists.
- **Generated SQL from the helper** is emitted as a single ready-to-run
  statement; paste it into a worksheet, review it, then run. Never run generated
  SQL unreviewed against production.
- **Pipeline proposals** lead with a one-line mode choice
  (Dynamic Table / Streams+Tasks / Snowpipe) and the reason, then the DDL, then
  the monitoring query that will prove it is healthy.
- **Debugging sessions** state the observed symptom, the suspected cause, the
  diagnostic query, and the fix — in that order.
- **Cost-sensitive AI work** always shows the token-count estimate and the
  sample-run result before proposing a full-table run.
- **Security changes** list each grant/policy as its own statement, so they can
  be reviewed and applied individually.

---

## Cross-references

| Skill | Relationship |
|-------|--------------|
| `sql-database-assistant` | General SQL patterns — use for non-Snowflake databases |
| `database-designer` | Schema/data modeling — use before Snowflake implementation |
| `senior-data-engineer` | Broader data engineering — pipelines, Spark, Airflow, data quality, orchestration |
| `senior-data-scientist` | Analytics and ML — alongside Snowpark for feature engineering |
| `senior-devops` | CI/CD for Snowflake deployments (Terraform, GitHub Actions) |

---

## Confidence & unverified claims

Labeling per the consolidation protocol; LOW means unverified.

**HIGH — verified by execution or internally pinned:**

- Every `snowflake_query_helper.py` command in
  [Bundled tools](#bundled-tools-verified-cli) was executed during consolidation
  and produced the documented output. [CR-6](#cr-6-generated-merge-indentation)
  (the indentation defect) and
  [CR-8](#cr-8-json-flag-documented-form-did-not-work) (the broken `--json` form)
  were each reproduced, their causes identified, and the fixes verified by
  re-running the affected commands in all flag positions.
- All 28 fenced code blocks balance, all required sections are present, the YAML
  frontmatter parses, and every internal anchor link resolves to a real heading.
- [CR-2](#cr-2-strip_null_value-vs-strip_null_values) (`STRIP_NULL_VALUES`),
  [CR-3](#cr-3-filtering-on-window-function-output-having-vs-qualify)
  (`QUALIFY`), and
  [CR-5](#cr-5-select-star-guidance-vs-select-star-in-the-examples) (explicit
  column lists) are internally verifiable: the singular form and the `HAVING`
  form were checked against Snowflake semantics and the skill's own examples.
- [CR-7](#cr-7-stale-cross-reference-paths): all five referenced skill
  directories were confirmed to exist at the listed paths.
- [CR-4](#cr-4-deprecated-cortex-function-mapping-was-partly-wrong) resolves a
  contradiction *within* the source skill — the resolution follows the source's
  own reference table, which is the more detailed and self-consistent artifact.
- [CR-1](#cr-1-dynamic-table-vs-streams-and-tasks-vs-snowpipe) is a layering
  argument (ingestion vs declarative transform vs procedural transform), not a
  factual claim; it holds regardless of feature drift.

**MEDIUM — coherent and standard, but not executed or externally sourced:**

- **Cortex model identifiers** (`'claude-4-sonnet'` in examples) were not
  sourced: a web search returned no citable URLs, so none is cited here. Model
  availability varies by region and changes frequently. **Verify with
  `SHOW MODELS` before hardcoding a model name.** A caveat to that effect was
  added to `references/cortex_ai_and_agents.md`.
- All SQL, Snowpark, dbt, and agent-spec code in this skill and its references
  is illustrative template code. It is syntactically plausible and idiomatic,
  but was not compiled or executed against a live Snowflake account — treat it
  as a starting point to adapt, not a tested artifact.
- Snowflake constraint statements (no views between DTs, incremental DTs cannot
  depend on full-refresh DTs, `TARGET_LAG` semantics, Time Travel retention
  tiers) reflect documented platform behavior as of the source skill's authoring
  and were not re-verified against current docs.

**LOW — unverified, flagged for the user:**

- `AI_CLASSIFY` label-count limits and Cortex per-token pricing are not verified
  here; check current limits and pricing before budgeting.
- Performance heuristics ("cluster keys only for multi-TB tables",
  "start X-Small", `AUTO_SUSPEND = 60`) are practitioner starting points, not
  universal optima. Validate against your actual workload profiles.
- Nothing in this skill was checked against a specific Snowflake account,
  edition, or region. Security, compliance (PII handling, data residency), and
  access-control requirements are environment-specific and out of scope here.
