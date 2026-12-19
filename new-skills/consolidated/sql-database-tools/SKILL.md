---
name: sql-database-tools
description: "Write, optimize, and migrate SQL databases. Use when the user asks to write or debug a SQL query, translate natural language into SQL, speed up a slow query, read an EXPLAIN plan, add an index, explore or document a database schema, generate up/down migrations, apply zero-downtime schema changes, or work with ORMs (Prisma, Drizzle, TypeORM, SQLAlchemy) across PostgreSQL, MySQL, SQLite, or SQL Server. Triggers: 'slow query', 'EXPLAIN', 'index', 'N+1', 'migration', 'UPSERT', 'window function', 'CTE', 'schema', 'ORM'."
version: 2.0.0
metadata:
  family: sql-database-tools
  domain: engineering
  merged_from:
    - sql-database-assistant
  assets:
    - scripts/query_optimizer.py
    - scripts/migration_generator.py
    - scripts/schema_explorer.py
    - references/query_patterns.md
    - references/optimization_guide.md
    - references/orm_patterns.md
---

# SQL Database Tools

Day-to-day database workhorse: translating requests into SQL, introspecting live
databases, making queries fast, and changing schemas safely. Covers PostgreSQL,
MySQL, SQLite, and SQL Server, plus the four major ORMs.

This is the **operational** companion to schema-design skills. Use it when the
question is "how do I write/run/fix/change this," not "how should I model this
domain."

## When to use

Reach for this skill when the user wants to:

- Turn a natural-language request into a SQL query
- Diagnose and fix a slow query (EXPLAIN plans, missing indexes, N+1)
- Explore or document an existing database's schema
- Generate a migration with a working rollback
- Do a zero-downtime schema change (expand-contract, backfill, concurrent index)
- Write Prisma / Drizzle / TypeORM / SQLAlchemy code or fix ORM query patterns
- Ship cross-dialect SQL that works on more than one engine

**When NOT to use** — hand off to the sibling skill instead:

| Need | Better skill |
|------|--------------|
| Normalize a schema, choose keys, model a domain from scratch | database-designer |
| Draw an ERD / visual relationship map | database-schema-designer |
| Multi-step orchestrated data migrations across services | migration-architect |

It is normal to use this skill *and* one of the above on the same task — design
the schema there, migrate and query it here.

## Modes

Each mode is a distinct, self-contained way to get a job done. All six come from
the source member **sql-database-assistant**.

| Mode | Job | Key tool |
|------|-----|----------|
| **NL-to-SQL** | Requirement → correct, performant query | 5-step translation sequence |
| **Schema Exploration** | Introspect and document a live database | `scripts/schema_explorer.py` |
| **Query Optimization** | Find and fix slow queries | `scripts/query_optimizer.py` + EXPLAIN workflow |
| **Migration Generation** | Change schema with a reversible rollback | `scripts/migration_generator.py` |
| **ORM Integration** | Express the above in Prisma / Drizzle / TypeORM / SQLAlchemy | `references/orm_patterns.md` |
| **Data Integrity & Backup** | Constraints, isolation, deadlocks, backup/restore | checklists below |

### Mode 1 — Natural Language to SQL

Translation sequence, in order:

1. **Identify entities** — nouns become tables
2. **Identify relationships** — verbs become JOINs or subqueries
3. **Identify filters** — adjectives/conditions become WHERE
4. **Identify aggregations** — "total", "average", "count" become GROUP BY
5. **Identify ordering** — "top", "latest", "highest" become ORDER BY + LIMIT

Reach for the template library in `references/query_patterns.md` rather than
composing from scratch: JOINs, CTEs (including recursive), window functions
(ROW_NUMBER / RANK / LAG / NTILE), subqueries, GROUPING SETS / ROLLUP / CUBE,
UPSERT, JSON operations, pagination (offset vs keyset), bulk operations, and
utility patterns (generate_series, dedup, pivot, conditional INSERT).

Two pagination rules that matter:

- **Offset pagination** (`LIMIT 20 OFFSET 40`) is simple but degrades on deep pages.
- **Keyset pagination** (`WHERE id > :last_seen_id`) is fast and needs an ordered
  unique column. Use it for infinite-scroll / "load more" UIs.

### Mode 2 — Schema Exploration

`scripts/schema_explorer.py` runs **without a live connection** — it emits the
correct introspection queries for your dialect plus a documentation template to
fill in from the results.

```bash
python scripts/schema_explorer.py --dialect postgres --tables all --format md
python scripts/schema_explorer.py --dialect mysql --tables users,orders --json
python scripts/schema_explorer.py --dialect sqlite --tables all --json
```

Dialects: `postgres`, `mysql`, `sqlite`, `sqlserver`. If you already have a live
shell, skip the script and run the introspection SQL directly (postgres:
`information_schema.columns` + `pg_indexes`; sqlite: `PRAGMA table_info` /
`sqlite_master`; SQL Server: `sys.columns` / `sys.indexes`).

### Mode 3 — Query Optimization

**Workflow:** run `EXPLAIN ANALYZE` (postgres) or `EXPLAIN FORMAT=JSON` (MySQL)
→ find the costliest node → check for missing indexes → compare estimated vs
actual rows (divergence = stale stats, run `ANALYZE`) → verify join order puts
the smallest result set first.

**Then** run static analysis for the mechanical anti-patterns:

```bash
python scripts/query_optimizer.py --query "SELECT * FROM orders WHERE status = 'pending'"
python scripts/query_optimizer.py --query queries.sql --dialect mysql --json
```

The checker catches: `SELECT *`, UPDATE/DELETE with no WHERE, cartesian joins,
subqueries in the SELECT list, missing LIMIT, non-sargable functions in WHERE,
`LIKE '%...'`, `ORDER BY RAND()`, `UNION` without `ALL`, and NULL-unsafe
`NOT IN (SELECT ...)`.

Known limitations of the static checker (do not over-trust its silence):

- It splits statements on `;` naively — mis-handles semicolons inside string
  literals and procedural blocks. Feed one statement at a time for those.
- It is regex-based, not a parser — it can match inside string literals.
- "Subquery in SELECT" and "non-sargable function" fire on position, not
  correlation or index status. Confirm against the actual EXPLAIN plan before
  rewriting.

**Index checklist:** high-selectivity WHERE columns, JOIN/FK columns, ORDER BY +
LIMIT, composite indexes with the most selective column first, partial indexes
for constant filters (`WHERE status = 'active'`), covering indexes (`INCLUDE`)
for read-heavy queries. Index-type selection table is in
`references/optimization_guide.md` (B-tree / hash / GIN / GiST / BRIN / partial
/ covering / expression).

**N+1 symptoms:** an app loop issuing one query per parent row, ORM lazy-loading
inside a loop, a query log full of identical SELECTs with different IDs.
**Fixes:** eager loading, `WHERE id IN (...)` batching, or the DataLoader
pattern. Per-ORM eager-loading syntax is in `references/orm_patterns.md`.

**Connection pooling:** always configured, sized to roughly 2-4x CPU cores for
OLTP (lower for OLAP). More connections past ~20-50 makes throughput *worse*,
not better. PgBouncer in transaction mode is the postgres default choice.

### Mode 4 — Migration Generation

```bash
python scripts/migration_generator.py --change "add email_verified boolean to users" --dialect postgres
python scripts/migration_generator.py --change "rename column name to full_name in customers" --dialect mysql
python scripts/migration_generator.py --change "add index on orders(status, created_at)" --dialect postgres
python scripts/migration_generator.py --change "create table reviews with id, user_id, rating int, body" --format alembic
```

Supported: add/drop/rename column, create/drop table, add (unique) index, change
column type. Formats: `sql`, `prisma`, `alembic`. Every generated migration
includes a down script plus warnings where the rollback cannot be fully
automatic (DROP COLUMN, DROP TABLE, and type changes get a placeholder you must
replace with the original DDL/type — the script says so explicitly; do not
deploy those placeholders).

**Zero-downtime patterns** (use these in preference to the naive one-shot ALTER
on any table with live traffic):

- **Add NOT NULL column** — add nullable → backfill → add NOT NULL + default.
  Never `ALTER TABLE ... ADD COLUMN x NOT NULL` on a large table; it rewrites
  the table and takes an exclusive lock.
- **Rename a column** — expand-contract: add new column → backfill → deploy
  reads-both → deploy writes-new-only → drop old.
- **Create an index on postgres** — `CREATE INDEX CONCURRENTLY`. This cannot
  run inside a transaction, so it must be issued outside the migration
  transaction (the generator warns about this; alembic/prisma wrappers need the
  SQL split out). On MySQL use `ALGORITHM=INPLACE, LOCK=NONE`.
- **Backfills** — batch in 1000-10000 row chunks, or run as a background job
  with progress tracking; dual-write during the transition; verify row counts
  after each batch.

**Rollback discipline:** every migration needs a reversible down script. For
irreversible changes, back up first (`pg_dump` the affected tables), use feature
flags so the app can read old/new schema, or keep a shadow copy of the original
table for the migration window.

### Mode 5 — ORM Integration

`references/orm_patterns.md` has side-by-side Prisma / Drizzle / TypeORM /
SQLAlchemy for: schema definition, CRUD, eager loading, raw-SQL escape hatches,
transactions, migration workflows, N+1 prevention, and connection pooling.

Rules that hold across all four:

- **Always parameterize raw SQL** — every escape hatch accepts bound parameters.
  Never interpolate user input.
- **Eager-load relations in every list query** — the default lazy mode is where
  N+1 comes from.
- **Review generated SQL in dev** — enable query logging and read what the ORM
  actually emitted.
- **Index your foreign keys** — ORMs frequently do not do this for you.
- **Test down migrations** — verify they actually reverse the up.

### Mode 6 — Data Integrity & Backup

**Constraints:** every table gets a primary key (prefer surrogate: serial or
UUID); enforce foreign keys with an explicit `ON DELETE`; UNIQUE for business
identity (email, slug, API key); CHECK for ranges/enums/business rules; default
to NOT NULL and make a column nullable only when genuinely optional.

**Isolation levels:** READ COMMITTED is the postgres default and fine for
general OLTP. REPEATABLE READ for financial calculations (InnoDB's RR also
blocks phantoms via next-key locking). SERIALIZABLE for critical consistency —
billing, inventory. READ UNCOMMITTED is never recommended.

**Deadlock prevention:** consistent lock ordering, short transactions,
`pg_advisory_lock()` for app-level coordination, retry on deadlock with
exponential backoff.

**Backup:** automate (cron/systemd timer, never manual-only), test restores
(an untested backup is not a backup), keep offsite copies, set a retention
policy (e.g. daily 7d / weekly 4w / monthly 12m), and monitor backup size and
duration for sudden changes. Commands per engine:

```bash
# PostgreSQL
pg_dump -Fc --no-owner dbname > backup.dump
pg_restore -d dbname --clean --no-owner backup.dump

# MySQL
mysqldump --single-transaction --routines --triggers dbname > backup.sql
mysql dbname < backup.sql

# SQLite (safe alongside concurrent reads)
sqlite3 dbname ".backup backup.db"
```

## Conflict resolutions and decision rules

These are the judgment calls where two pieces of advice pull in different
directions. Rule given explicitly; apply as stated.

1. **ORM query builder vs raw SQL** — prefer the ORM builder for correctness,
   typing, and relation handling. Drop to the raw-SQL escape hatch when you need
   a CTE, a window function, a dialect-specific feature, or a query the ORM
   cannot express. Always parameterize. *Resolution: conditional, both kept.*

2. **`SELECT *`** — the checker flags it as a warning and it is genuinely wrong
   in shipped code (transfers unneeded data, breaks on schema change). The one
   acceptable use is a throwaway exploratory query in a read-only session.

3. **`UNION` vs `UNION ALL`** — use `UNION ALL` unless you specifically need
   deduplication; the dedup sort is wasted work when duplicates are impossible
   or acceptable.

4. **`NOT IN (SELECT ...)` vs `NOT EXISTS`** — always `NOT EXISTS`. `NOT IN`
   returns no rows at all if any subquery value is NULL. This is a correctness
   rule, not a style preference.

5. **Offset vs keyset pagination** — offset for simple admin/internal pages and
   shallow result sets; keyset for anything user-facing that scrolls deep.

6. **`CREATE INDEX CONCURRENTLY`** — correct for postgres production, but it
   cannot run inside a transaction. When the migration framework wraps every
   migration in a transaction (Alembic, Prisma), split the index creation out
   and run it separately, or it will fail.

7. **Soft deletes** — the anti-pattern table flags "soft deletes everywhere."
   Use them deliberately for audit/undo requirements; otherwise prefer archive
   tables, because a `WHERE deleted_at IS NULL` filter on every query is a
   standing source of bugs and lost index benefit.

8. **Money** — never FLOAT. `DECIMAL(19,4)` or integer cents. Non-negotiable.

9. **Migration tooling vs hand-written SQL** — the generator is a starting
   point that gets the dialect-specific DDL and a first-pass rollback right. Its
   placeholder rollbacks (DROP COLUMN / DROP TABLE / type change) must be
   replaced with the real original definition before production.

## Step-by-step procedure

A typical end-to-end task (adjust per mode):

1. **Establish the dialect and engine version.** Dialect determines UPSERT
   syntax, index syntax, JSON support, and whether CTEs/window functions exist
   at all. If unknown, ask or introspect.
2. **Understand the current shape.** If working on an existing database, run
   schema exploration first (`scripts/schema_explorer.py` or direct
   introspection SQL). You cannot optimize a schema you have not seen.
3. **Write the query / change.** Use the template library rather than
   composing from scratch. Name columns explicitly. Parameterize all input.
4. **Static-check it.** `scripts/query_optimizer.py` on the query or `.sql`
   file. Read the warnings, but confirm the subquery/non-sargable ones against
   the real plan before rewriting.
5. **Plan-check it.** `EXPLAIN ANALYZE` / `EXPLAIN FORMAT=JSON`. Verify: no
   unexpected sequential scans, estimated rows within ~10x of actual, indexes
   used on all WHERE/JOIN/ORDER BY columns, LIMIT present for user-facing lists.
6. **If migrating, generate up AND down.** Check the warnings. Replace any
   placeholder rollback with the original DDL. Apply the zero-downtime pattern
   that fits (nullable-then-backfill, expand-contract, CONCURRENTLY).
7. **Test with production-like volume**, not 10 rows, and test the down
   migration both directions.
8. **Ship and monitor.** Confirm parameterization survived, and set slow-query
   alerting (>100ms OLTP, >5s reports).

## Output format

- **Queries** — formatted SQL in a fenced block, dialect stated when it is not
  the obvious one, with the reasoning for any non-obvious rewrite given as a
  one-line comment or bullet.
- **Optimization findings** — one issue per line: rule name, severity, why it
  matters, the specific fix. Order by severity (critical → warning → info).
  Never present a raw tool dump without the fix.
- **Migrations** — up and down in separate clearly labeled blocks, warnings
  listed after, placeholders for irreversible rollbacks called out explicitly
  rather than left to be discovered in production.
- **Schema docs** — one table per section, columns as a table with
  type/nullable/default/notes, then indexes and foreign keys as bullet lines.

## Confidence & unverified claims

Everything above is internally coherent and consistent across the merged files.
Where a claim carries risk, it is labeled:

- **High confidence** — the anti-pattern table and rewrites (`SELECT *`,
  sargability, `NOT IN`/`NOT EXISTS`, `UNION ALL`, FLOAT for money, N+1) are
  standard and verified against the source references. Index-type selection,
  EXPLAIN field meanings, operator tables, isolation-level semantics, deadlock
  prevention, and backup commands are standard, stable engine behavior.
- **Medium confidence** — version-gated claims: MySQL 8.0.19+ row aliases with
  `VALUES(col)` deprecated as of 8.0.20; Drizzle Kit CLI unifying to
  `generate`/`push`/`migrate` (dropping the `:pg` suffix) around 0.21; TypeORM
  0.3.x taking the migration name as a positional argument instead of `-n`;
  SQLite requiring 3.25.0+ for `RENAME COLUMN` and window functions, 3.8.3+ for
  recursive CTEs; MySQL 8.0+ for CTEs and window functions. These match the
  state of each project at the time of writing, but CLI and dialect features
  drift — verify against the installed version before pasting a command.
- **Medium confidence, defensive** — the UPSERT examples name the column
  `setting_key` rather than `key`, because `KEY` is a reserved word in
  PostgreSQL and an unquoted `key` column can break the example outright. The
  rename is intentional.
- **Unverified** — the `pg_dump`/`mysqldump`/`pgbouncer.ini` snippets and the
  `default_pool_size = num_cpu_cores * 2 + effective_spindle_count` sizing
  formula are rules of thumb, not measurements. Treat the pool formula as a
  starting point and confirm against your own load.
- **Known tool limits** — `scripts/query_optimizer.py` is regex-based, not a
  real SQL parser. Its `;` splitting breaks on semicolons inside literals and
  procedural blocks, and its subquery/non-sargable rules fire on position
  rather than on actual correlation or index usage. A clean score is not proof
  of a good query; always confirm against the real plan.

## Cross-references

| Skill | Relationship |
|-------|--------------|
| **database-designer** | Schema architecture, normalization analysis, ERD generation |
| **database-schema-designer** | Visual ERD modeling, relationship mapping |
| **migration-architect** | Complex multi-step migration orchestration |
| **api-design-reviewer** | Ensuring API endpoints align with query patterns |
| **observability-platform** | Query performance monitoring, slow query alerts |
