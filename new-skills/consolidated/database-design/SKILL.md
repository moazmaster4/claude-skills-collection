---
name: database-design
description: >-
  Design, analyze, and evolve database schemas. Use when the user asks to
  "design a database", "create a schema", "normalize this schema", "review my
  schema", "generate an ERD", "optimize indexes", "find missing indexes",
  "plan a migration", "zero-downtime migration", "choose a database",
  "SQL vs NoSQL", "design table relationships", "add multi-tenancy",
  "write RLS policies", or "generate seed data". Covers greenfield schema
  generation (Prisma/Drizzle/Alembic, RLS, seed data, Mermaid ERD), schema and
  normalization auditing, index optimization, migration planning, and
  performance triage.
version: 2.0.0
source_members:
  - database-designer        # /root/.claude/skills/database-designer — analysis, index, migration, selection, perf
  - database-schema-designer # /root/.claude/skills/database-schema-designer — greenfield generative design, RLS, ORM codegen
domain: engineering
---

# Database Design

Expert-level schema design, analysis, optimization, and migration for modern
database systems. Two complementary traditions are preserved here as distinct
modes, because they solve genuinely different problems:

- **Generative** (`database-schema-designer`): from *requirements* to a working
  schema — entities, relationships, cross-cutting concerns, ORM code, RLS, seed
  data, ERD.
- **Analytic / evolutionary** (`database-designer`): from an *existing* schema to
  a better one — normalization audit, index optimization, migration planning,
  performance triage, technology selection.

---

## When to use

- Designing a new feature that needs database tables.
- Reviewing an existing schema for normalization or performance problems.
- Adding multi-tenancy, soft deletes, audit trails, or optimistic locking.
- Planning a schema migration, especially a breaking or zero-downtime one.
- Choosing between SQL engines or SQL vs. NoSQL.
- Generating types, seed data, or an ERD from a schema.

**When NOT to use:**
- Writing or debugging a day-to-day query — that belongs to a query-writing /
  SQL-assistant skill. This skill covers *structure*, not syntax tutorials.
- Large cross-engine data-center migrations — scope that as a dedicated
  migration-architecture effort; the patterns here still apply per-step.

---

## Modes

| # | Mode | Origin | Use when |
|---|---|---|---|
| 1 | **Generative Design** | `database-schema-designer` | Greenfield: requirements → schema + ORM code + RLS + seed + ERD |
| 2 | **Schema Audit & Normalization Review** | `database-designer` | Existing DDL/JSON schema needs a normalization and constraint review |
| 3 | **Index Optimization** | `database-designer` | Slow queries, missing-index hunt, redundant-index cleanup |
| 4 | **Migration Planning** | *both* | Schema evolution: raw SQL expand-contract, or ORM migrations |
| 5 | **Performance Triage** | `database-designer` | EXPLAIN plan reading, N+1 detection, pooling, read replicas |

---

## Mode 1 — Generative Design (greenfield)

### Step 1: Requirements → entities
Extract nouns and relationships from the requirement prose.

> "Users can create projects. Each project has tasks. Tasks can have labels.
> Tasks can be assigned to users. We need a full audit trail."

```
User, Project, Task, Label, TaskLabel (junction), TaskAssignment, AuditLog
```

### Step 2: Identify relationships
```
User 1──* Project         (owner)
Project 1──* Task
Task *──* Label            (via TaskLabel)
Task *──* User            (via TaskAssignment)
User 1──* AuditLog
```

### Step 3: Add cross-cutting concerns
- **Multi-tenancy** — `organization_id` on all tenant-scoped tables.
- **Soft deletes** — `deleted_at TIMESTAMPTZ` *instead of* hard deletes (see
  Conflict C4 — this is a decision, not a default).
- **Audit trail** — `created_by`, `updated_by`, `created_at`, `updated_at`.
- **Versioning** — `version INTEGER` for optimistic locking.

### Step 4: Emit artifacts
- ORM schema (Prisma / Drizzle / TypeORM) or migrations (Alembic).
- TypeScript interfaces / Python dataclasses / Pydantic models.
- RLS policies for multi-tenant isolation (see Conflict C5).
- Realistic seed data.
- Mermaid ERD.

Worked end-to-end example (Prisma + Drizzle + Alembic, task-management SaaS):
`references/full-schema-examples.md`.

**ERD generation from an existing Prisma schema:**
```bash
npx prisma-erd-generator
# or: npx @dbml/cli prisma2dbml -i schema.prisma | npx dbml-to-mermaid
```

---

## Mode 2 — Schema Audit & Normalization Review

```bash
# Analyze SQL DDL
python3 scripts/schema_analyzer.py --input assets/sample_schema.sql \
  --output-format text --generate-erd

# Analyze JSON schema, machine-readable output
python3 scripts/schema_analyzer.py --input assets/sample_schema.json \
  --output-format json --output results.json
```

The analyzer reports normalization violations (1NF/2NF/3NF/BCNF), constraint
gaps (NOT NULL, UNIQUE, CHECK, FK), data-type antipatterns, naming-convention
issues, and generates a Mermaid ERD. Example output:
`expected_outputs/schema_analysis_sample.txt`.

**Tooling caveats — verified by running it:**
- The analyzer reported **"Total Foreign Keys: 0"** against `assets/sample_schema.sql`,
  which contains several `REFERENCES` clauses. Its DDL parser does not reliably
  extract inline FK declarations. **Count foreign keys by hand** from the DDL
  before trusting the overview line.
- Its recommendations are heuristic — "email should have a UNIQUE constraint"
  is a good default, but it can also flag intentional denormalization. Review
  every recommendation against business intent before applying.

### Normalization quick reference (full guide: `references/normalization_guide.md`)
- **1NF** — atomic values, no repeating groups or comma-separated lists.
- **2NF** — no partial dependency on part of a composite key.
- **3NF** — no transitive dependency (non-key depending on non-key).
- **BCNF** — every determinant is a candidate key.

### Denormalization
Default to full normalization, then denormalize **selectively and
deliberately**: redundant storage, materialized aggregates, and historical
snapshots are valid when read load justifies them. Denormalization *requires* a
mechanism to keep the derived data correct (trigger, app-layer dual-write, or
materialized view refresh) and a written note of why it was chosen. Both source
members flag **premature denormalization** as an anti-pattern.

---

## Mode 3 — Index Optimization

```bash
python3 scripts/index_optimizer.py --schema assets/sample_schema.json \
  --queries assets/sample_query_patterns.json --min-priority 2

# JSON output + analysis of existing indexes for redundancy
python3 scripts/index_optimizer.py --schema assets/sample_schema.json \
  --queries assets/sample_query_patterns.json --format json --analyze-existing
```

Provide **real query patterns with frequency and selectivity** — theoretical
queries produce theoretical recommendations. Example output:
`expected_outputs/index_optimization_sample.txt`.

**Tooling caveat — verified by running it:** the optimizer emitted
`CREATE INDEX idx_orders_id ON orders (id)` where `id` is already the primary
key. It does not always suppress recommendations already satisfied by a PK/unique
constraint. **Filter out any recommendation whose columns are already covered by
an existing PK, unique constraint, or a left-prefix-superset index** before
presenting the plan.

### Index type selection
| Type | Use case |
|---|---|
| **B-tree** (default) | Equality, range, `ORDER BY`, `LIKE 'prefix%'` |
| **Hash** | Exact-match equality only (no range/sort) |
| **GIN** | Full-text search, JSONB, arrays |
| **GiST** | Geometry, range types, nearest-neighbor |
| **Partial** | Subset of rows (`WHERE deleted_at IS NULL`) — smaller, faster |
| **Covering** (`INCLUDE`) | Index-only scans |
| **Functional/expression** | `LOWER(email)`, `EXTRACT(...)`, `jsonb->>'key'` |

Full pattern catalog and anti-patterns: `references/index_strategy_patterns.md`.

---

## Mode 4 — Migration Planning

**Decision rule — which toolchain:**

- **Raw SQL up/down + expand-contract** (`database-designer`) when the change is
  breaking, touches a large or hot table, or production cannot take a lock.
  Use `scripts/migration_generator.py` for the diff → plan → forward/rollback SQL.
- **ORM migrations** (Drizzle / Prisma / TypeORM / Alembic)
  (`database-schema-designer`) for ordinary application schema evolution, where
  the ORM is the source of truth and the team ships migrations with the app.

The two are **not** mutually exclusive: generate the diff mechanically, then
hand-tune the hot steps into expand-contract SQL the ORM migration invokes.

### Up/down file convention
```
migrations/
├── 20260101_000001_create_users.up.sql
├── 20260101_000001_create_users.down.sql
├── 20260115_000002_add_users_email_index.up.sql
└── 20260115_000002_add_users_email_index.down.sql
```

### Zero-downtime (expand-contract)
1. **Expand** — add the new column/table nullable, with a default.
2. **Migrate data** — backfill in batches; dual-write from the application.
3. **Transition** — application reads from the new column; stop writing to old.
4. **Contract** — drop the old column in a follow-up migration.

Batch backfill to avoid long locks:
```sql
UPDATE users SET email_normalized = LOWER(email)
WHERE id IN (SELECT id FROM users WHERE email_normalized IS NULL LIMIT 5000);
-- Repeat until 0 rows affected.
```

### Rollback discipline
- Test `down.sql` in staging before deploying `up.sql` to production.
- Keep the rollback window short — once the **contract** step has run, rollback
  requires a *new forward migration*, not the old `down.sql`.
- For irreversible changes (dropping a column holding data), take a logical
  backup first.

```bash
python3 scripts/migration_generator.py --current current.json --target target.json \
  --zero-downtime --include-validations --output migration_plan.txt
```

### Tooling note
`scripts/migration_generator.py` in this merged copy has a **fix applied** (see
Confidence section, item 8) that the original shipped without. Inputs are JSON
schemas; see `assets/sample_schema.json` for the format and
`expected_outputs/migration_sample.txt` for sample output.

---

## Mode 5 — Performance Triage

### EXPLAIN plan reading
```sql
EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT) SELECT ...;
```
- **Seq Scan on a large table** — missing index.
- **Nested Loop with high row estimates** — consider hash/merge join, or add an index.
- **`shared read` ≫ `hit`** — working set exceeds memory.

### N+1 detection
Symptom: one query per row in an application loop. Fixes: `JOIN`/subquery in one
round-trip; ORM eager loading (`select_related` / `includes` / `with`);
DataLoader pattern for GraphQL resolvers.

### Connection pooling
| Tool | Best for |
|---|---|
| **PgBouncer** | PostgreSQL transaction/statement pooling, low overhead |
| **ProxySQL** | MySQL query routing, read/write splitting |
| **Built-in pool** (HikariCP, SQLAlchemy) | Application-level pooling |

**Starting heuristic:** pool size ≈ `2 × CPU cores + effective spindles`; on
cloud SSDs start at `2 × vCPUs` and tune against measured contention. This is a
*starting point*, not a tuning result.

### Read replicas
- Route `SELECT` to replicas; writes to primary.
- Account for replication lag before reading-after-write on a replica.
- Detect lag (PostgreSQL) with `pg_last_wal_replay_lsn()` before critical reads.

---

## Technology Selection

Full decision tree: `references/database_selection_decision_tree.md`.

**Default: SQL.** Reach for NoSQL only when the access pattern clearly benefits.

- **PostgreSQL** — default for new projects; best extensibility, JSONB, standards
  compliance.
- **MySQL** — existing MySQL ecosystem; simple read-heavy web apps.
- **SQLite** — mobile, CLI tools, unit-test databases, IoT/edge.
- **SQL Server** — mandated enterprise policy; deep .NET/Azure integration.
- **Distributed SQL** (CockroachDB, TiDB, Spanner) — global scale + ACID.
- **MongoDB** — flexible schema, content management, rapid prototyping.
- **Redis** — sessions, rate limiting, leaderboards, pub/sub.
- **DynamoDB** — serverless AWS, single-digit-ms latency at scale.

Selection should be driven by use case, data structure, consistency needs,
scaling needs, and team expertise — and the answer is often *polyglot*: a
primary SQL store plus Redis for cache and Elasticsearch for search.

---

## Conflict Resolutions

The two members overlap on several points where they give different — sometimes
opposite — advice. Each was resolved explicitly.

### C1 — Primary key strategy: surrogate integers vs. UUID/CUID
- `database-schema-designer`: "UUIDs or CUIDs as PKs — avoid sequential integer
  leakage"; "never use email or slug as PK".
- `database-designer`: every sample schema uses `INTEGER PRIMARY KEY`; never
  mentions UUIDs.

**Resolution — both conditionally true. Decision rule:**
- **Public-facing APIs where IDs are exposed** → unguessable IDs (UUID/CUID).
  Sequential integers leak record counts and permit enumeration attacks.
- **High-write OLTP with many secondary indexes** → prefer small integer/bigint
  keys, or a **time-ordered** UUID (UUIDv7) / ULID / sorted CUID. Random UUIDv4
  values cause B-tree page splits, index bloat, and roughly 4× larger secondary
  indexes than a 4-byte int — a real cost at scale.
- **Either way**: never use a mutable natural key (email, slug, phone) as the PK.
  Change of email must not rewrite every referencing row.

Confidence: **high** — the tradeoff (randomness vs. insert locality) is
well-established B-tree behavior.

### C2 — Composite index column ordering (an internal contradiction)
`database-designer`'s own `references/index_strategy_patterns.md` states
**"Rule: Most Selective First"** with example `idx_users_city_age_status ON
users (city, age, status)` — yet the same file's "Pattern 1: Equality + Range"
gives `idx_orders_customer_date ON orders (customer_id, order_date)`, where
`customer_id` is the *least* selective column. The SKILL.md example
`idx_task_status_date_priority ON tasks (status, created_date, priority DESC)`
puts a low-selectivity `status` first too.

**Resolution — "most selective first" is wrong as an absolute rule.**
Correct ordering, in priority order:
1. **Equality columns first** (`col = value`).
2. **Range columns next** (`>`, `<`, `BETWEEN`, `LIKE 'x%'`) — a range breaks
   index ordering for everything to its right.
3. **`ORDER BY` / `GROUP BY` columns last**, so the index provides order and the
   planner avoids a Sort node.
4. Among columns in the *same* predicate class, **then** prefer higher
   selectivity, and prefer columns used in more frequent queries.

Reason: a B-tree is ordered left-to-right; once a leading column is scanned over
a *range*, subsequent columns cannot use index ordering. Putting the most
selective column first can therefore make a *usable* index unusable. Selectivity
is a tie-breaker, never the first criterion.

**Always verify with `EXPLAIN (ANALYZE, BUFFERS)`:** `Index Cond` should cover
all intended columns; an unexpected `Filter` on an indexed column signals wrong
ordering.

Confidence: **high** — matches PostgreSQL's documented multicolumn-index
behavior. An attempted web verification returned no citable sources (search
service unavailable), so this rests on the documented B-tree left-prefix rule
rather than a fetched citation; treat the *mechanism* as solid and the
*corroboration* as absent.

### C3 — Normalize-by-default vs. denormalized-from-the-start
- `database-designer` / `normalization_guide.md`: "Start with full
  normalization… selectively denormalize"; premature denormalization is an
  anti-pattern.
- `database-schema-designer` ships patterns that are denormalized from day one:
  a `settings Json` blob on `Project`, polymorphic `Attachment` with
  `entity_type`/`entity_id` (no FK), denormalized `customer_name` in the orders
  example.

**Resolution — both conditionally true. Decision rule:**
- **Core transactional data** → normalize to 3NF first; denormalize only on
  measured read-pressure, with the maintenance mechanism written down.
- **Deliberate exceptions** where denormalization is the correct default:
  tenant-level config blobs (JSONB), polymorphic attachments, audit-log
  snapshots, and analytics aggregates.
- The exception must be **a decision, not an omission**: for polymorphic FKs,
  state explicitly that referential integrity is enforced in the application
  layer because the database cannot express a FK to multiple tables; for JSON
  blobs, state that cross-document joins and constraints are unavailable.

Confidence: **high**.

### C4 — Soft deletes by default vs. not mentioned
`database-schema-designer` prescribes `deleted_at` on every table and an
`deleted_at IS NULL` RLS policy. `database-designer` never discusses soft
deletes and its migration patterns delete for real.

**Resolution — soft delete is a domain decision, not a default.**
- **Use soft deletes when** the data is auditable, compliance-relevant, or
  restorable-by-design (users, orders, medical records).
- **Avoid them when** the row is genuinely ephemeral (cache rows, expired
  sessions, scratch data) — dead rows bloat every index and force a filter on
  every query.
- **Consequence the source members miss:** a `UNIQUE` constraint on a soft-deleted
  row blocks re-creating it. Either include `deleted_at` in the uniqueness key or
  use a partial unique index scoped to `WHERE deleted_at IS NULL`.
- Always index the partial predicate: `WHERE deleted_at IS NULL` without an index
  is a full scan (the source member does flag this).

Confidence: **high**.

### C5 — RLS vs. application-level tenancy filtering
`database-schema-designer`: "RLS over application-level filtering — the database
enforces tenancy, not just app code." `database-designer`'s security section
never mentions RLS.

**Resolution — RLS is correct as defense-in-depth for multi-tenant isolation,
with two operational footguns the source example glosses over:**
1. **`set_config('app.current_user_id', $1, true)` is transaction-local.** The
   third argument `is_local = true` means the setting is discarded at transaction
   commit/rollback. It must therefore be re-set for *every* transaction, and it
   must **not** be relied on to survive across requests on a pooled connection —
   if the pool hands the connection to a different request without resetting,
   tenant A can see tenant B's rows. Set it in a transaction-scoped init hook
   (or a `SECURITY DEFINER` login function), never once at connection open.
2. **RLS policies add a per-query re-check** and can alter plan shape. Test with
   a **non-superuser role** — `BYPASSRLS` makes policies silently invisible, so
   testing as superuser proves nothing.

Keep RLS; treat it as the *last* line of defense alongside, not instead of,
application-level authorization.

Confidence: **high** — `set_config`'s `is_local` semantics and `BYPASSRLS`
behavior are documented PostgreSQL behavior.

### C6 — "Index every foreign key" vs. cost-based index decisions
`database-schema-designer` best practice #5: "every FK column should have an
index." `database-designer`'s optimizer instead prioritizes by measured query
patterns and treats over-indexing as an anti-pattern.

**Resolution — index FKs by default, verify by measurement, drop the unused.**
- The strongest justification is not joins but **`ON DELETE CASCADE`**: an
  unindexed FK on the child forces a full table scan on the child for every
  parent row deleted.
- On small or low-churn tables, and for FKs never joined or filtered, the index
  may never pay for its write-amplification. Confirm with `pg_stat_user_indexes`
  (`idx_scan = 0` over a representative period) and drop what is unused.

Confidence: **high**.

### C7 — Migration toolchain (raw SQL vs. ORM)
Resolved in Mode 4 above: complementary, not conflicting, with an explicit
decision rule. Confidence: **high**.

---

## Step-by-Step Procedure (all modes)

1. **Classify the request** — greenfield design (Mode 1), existing-schema review
   (Mode 2), slow queries (Mode 3), schema change (Mode 4), or runtime perf
   (Mode 5). Misrouting is the main failure mode: do not run an index
   optimization against a schema that was never normalized.
2. **Get the ground truth** — real DDL or a real JSON schema, plus real query
   patterns and frequencies. Refuse to optimize against hypothetical queries.
3. **Run the relevant tool** (Modes 2–4) and **filter its output** through the
   verified tooling caveats above (PK false positives, missed FK declarations).
4. **Apply the conflict-resolution decision rules** (C1–C7) to any
   recommendation that touches PK strategy, index ordering, normalization level,
   soft deletes, RLS, or FK indexing.
5. **Verify with the database, not with intuition** — `EXPLAIN (ANALYZE,
   BUFFERS)` for index and query decisions; test `down.sql` in staging for
   migrations; test RLS as a non-superuser.
6. **Present forward + rollback together**, with risk level per step and an
   explicit ordering/dependency list.

---

## Output Format

Deliver, in order:

1. **Verdict** — what the schema/query needs and the single most important change.
2. **Findings** — ranked by impact; each tagged with the mode and tool that
   produced it.
3. **Forward artifacts** — DDL, `CREATE INDEX` statements, migration steps, ORM
   code, or ERD, as requested.
4. **Rollback / safety** — `down.sql` or equivalent, plus risk level per step.
5. **Verification queries** — the `EXPLAIN` or validation SQL that proves the
   change worked.

---

## Confidence & Unverified Claims

1. **High** — both members' core procedures are coherent and executable; the
   tooling (3 Python scripts, stdlib-only) was run against the shipped sample
   assets and produces the documented output.
2. **High (reproduced defect)** — `migration_generator.py` in the *original*
   skill crashes with `TypeError: Object of type Column is not JSON serializable`
   on **any** schema diff that adds, drops, or modifies a column. Root cause:
   `columns_added`/`columns_dropped`/`columns_modified` embed raw `Column`
   dataclass objects, which `_generate_migration_id`/`_calculate_changes_hash`
   pass to `json.dumps`. Fixed in this merged copy only — a `default=`
   serializer was added to both call sites, and the fix was verified against a
   real column-addition diff in both text and `--zero-downtime --format sql`
   modes. **The original file under `/root/.claude/skills/` was left untouched.**
3. **High (reproduced defect)** — `index_optimizer.py` recommends indexing
   columns already covered by a primary key; `schema_analyzer.py` undercounts
   foreign keys in inline `REFERENCES` DDL. Both documented as caveats rather
   than silently trusted.
4. **High** — conflict resolutions C1–C7 rest on documented database behavior
   (B-tree left-prefix ordering, `set_config` transaction locality, `BYPASSRLS`,
   FK cascade scan behavior).
5. **Medium** — C2's resolution could not be corroborated with a fetched source:
   the web search returned no citable links (search service unavailable). The
   resolution is derived from PostgreSQL's documented multicolumn-index
   semantics and stands on the mechanism, not on external citation.
6. **Medium** — the pool-size formula (`2 × cores + spindles`) is a widely cited
   starting heuristic of HikariCP provenance, not a measured tuning result. It
   is presented as a starting point only.
7. **Low** — the "max practical size ~1 TB (single-writer)" figure for SQLite is
   an approximation from the source member; the *single-writer* limitation is the
   meaningful constraint, not the byte figure. Do not quote the number as a hard
   limit.
8. **Low** — no claim in either member about specific vendor licensing terms or
   cloud-service SLAs was re-verified in this consolidation; treat the selection
   tables as directionally correct snapshots, and confirm current terms before a
   binding technology decision.

## References

- `references/database-design-reference.md` — normalization forms with worked
  violations, denormalization patterns, index strategy, data-modeling patterns
  (star/snowflake/document/graph), expand-contract migrations, partitioning,
  pooling, caching, database selection.
- `references/normalization_guide.md` — 1NF→BCNF with full BAD/GOOD examples,
  denormalization patterns and trade-offs, anti-patterns.
- `references/index_strategy_patterns.md` — index types, composite ordering,
  selectivity estimation SQL, anti-patterns, monitoring queries. (Note: its
  "most selective first" rule is superseded by Conflict C2.)
- `references/database_selection_decision_tree.md` — full selection decision
  tree, category deep-dives, criteria matrix, common decision patterns.
- `references/full-schema-examples.md` — complete task-management SaaS schema in
  Prisma, Drizzle, and Alembic, with partial indexes and RLS.
- `assets/` — `sample_schema.sql`, `sample_schema.json`, `sample_query_patterns.json`.
- `expected_outputs/` — sample tool outputs for all three scripts.
