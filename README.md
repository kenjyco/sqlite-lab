# One Technology Deep — SQLite

This standalone learning repository contains **45 authored goal specifications** for studying **SQLite itself**. Goals 001–037, 041–042 and 044 have independently verified **HOST-BINDING FALLBACK** lessons through Python, linked from the [goal index](goals/README.md). CLI-specific criteria remain unverified. Goals 038–040 and 045 have independently reviewed **DOCUMENTARY** native API, architecture and defensive-policy contracts; optional executable traces are not run. Goal 043 has a reviewed documentary maintenance fallback; VACUUM execution is **parked** because actual temporary-file containment is unverified. The bounded implementation sequence ends at Goal 045; these evidence classes do not establish full CLI or runtime verification of all 45 goals. Begin with the [goal index](goals/README.md) and [execution and evidence conventions](goals/CONVENTIONS.md).

## What SQLite is

SQLite is an in-process embedded SQL relational database engine; unlike a client/server database, it does not require a separate SQL server. The main subject is SQLite's own SQL semantics and native engine contracts: value/storage classes and affinity, expressions and `NULL`, relational queries, schemas and row identity, constraints and data changes, prepared statements, transactions and files, indexing and query plans, extensions, concurrency, recovery, and selected planner/virtual-machine/storage internals.

The SQL is **SQLite's dialect**, not a promise of behavior on PostgreSQL, MySQL, or every SQL-standard implementation. The `sqlite3` CLI is a useful interface but **CLI dot commands and output modes are not SQL statements**. Host-language bindings and the C API can expose SQLite in different ways; their installation and language-specific details are not prerequisites for elementary SQL lessons. Avoid assuming that a locally installed shell matches a library embedded in another program.

## Conceptual progression

1. **One statement, one observation:** the simplest no-table SQLite SQL expression and result; preparation, execution, shell formatting and error are separate events.
2. **Values and rows:** five storage classes (`NULL`, `INTEGER`, `REAL`, `TEXT`, `BLOB`), expression typing, conversions/affinity, collation, SQL `NULL`, row sources and explicit ordering.
3. **Queries and schema:** `SELECT`, filtering, joins, aggregates, subqueries and CTEs; tables, rowid, primary keys, constraints, foreign-key enforcement, views, triggers and schema changes.
4. **Writes and transaction behavior:** data-change statements, prepared parameter binding, conflict actions, auto-commit, explicit transactions/savepoints, connection boundaries and error recovery.
5. **Performance contracts:** indexes and planner choices, `EXPLAIN QUERY PLAN`, statistics, resource limits; demonstrate semantic results separately from cost and plan assumptions.
6. **Database mechanics and advanced native core:** pages/B-trees, journal/WAL, concurrent readers and a single writer, file safety, built-in functions, version-gated `STRICT` and optional JSON/FTS/virtual tables, as well as selected VDBE, C API, extension and VFS interfaces.

The [goal index](goals/README.md) maps these study areas to numbered specifications with explicit prerequisites and core/elective gates. Specifications describe future observations; they are not evidence of completed execution. No goal depends on a long-lived sample schema, web app, ORM, cloud account or external data dump. Each experiment uses small neutral datasets and independent state.

## Conventions for future experiments

Each later lesson should be explainable and replayable from an independent checkout. The goal specifications state: conceptual question, prerequisite concepts, required SQLite feature version and optional compile flags, an explicit working directory and command or SQL statement, bounded baseline and controlled variation, a meaningful negative case, exact expected results or version-sensitive error class, cleanup, and a natural stopping point. Compare observed results against predictions without conflating shell output, SQL semantics, file effects, query plans or operating-system behavior.

Prefer ephemeral `:memory:` demonstrations for early lessons, with planned file-backed scratch experiments only when durability, journal, locks or backup are *the point*. Using `sqlite3` to open an arbitrary filename can create or mutate a file and sidecar journals. Even a `SELECT` may not be safely observational on an unfamiliar database. Use only deliberately created neutral scratch data when later authorized. Never run experiments on real financial, family or organizational databases.

Future platform-specific installation steps belong in a separately reviewed operators guide, not as hidden requirements in foundational goals. If SQLite CLI or some extension is unavailable on a learner's machine, a goal must document a supported alternative or a clear blocker; it must not silently install dependencies, reinterpret an unexecuted prediction as a pass, or presume external credentials. Tests and fixture files will be added *only* alongside accepted goals where justified.

## Repository navigation

- [`lessons/001/README.md`](lessons/001/README.md) — Goal 001 host-binding fallback; engine results verified, CLI criteria pending.
- [`lessons/002/README.md`](lessons/002/README.md) — Goal 002 host-binding fallback; engine results verified, CLI criteria pending.
- [`lessons/003/README.md`](lessons/003/README.md) — Goal 003 host-binding fallback; engine results verified, CLI criteria pending.
- [`lessons/004/README.md`](lessons/004/README.md) — Goal 004 host-binding fallback; engine results verified, CLI criteria pending.
- [`lessons/005/README.md`](lessons/005/README.md) — Goal 005 host-binding fallback; engine results verified, CLI criteria pending.
- [`.context/README.md`](.context/README.md) — short independent learner entrypoint.
- [`goals/README.md`](goals/README.md) — index and prerequisite map for all 45 specifications.
- [`goals/CONVENTIONS.md`](goals/CONVENTIONS.md) — runtime, startup isolation, safety and evidence gates.
- [`AGENTS.md`](AGENTS.md) — stage-neutral work and safety rules for this repository.

## Documentation pointers

Official, version-matched SQLite documents are the primary reference: [SQLite documentation](https://www.sqlite.org/docs.html), [SQL language](https://www.sqlite.org/lang.html), [datatypes](https://www.sqlite.org/datatype3.html), [transaction control](https://www.sqlite.org/lang_transaction.html), [query planning](https://www.sqlite.org/queryplanner.html), [architecture](https://www.sqlite.org/arch.html) and [CLI](https://www.sqlite.org/cli.html). Access to these sites and the installed SQLite version are **not** established by this foundation.

The repository remains independent: no personal absolute paths, private parent materials, undocumented shell aliases, remote accounts, or host-specific installation prefixes are required. A goal and its runnable artifacts should continue to work when this directory is cloned as the entire project.
