# Understanding SQLite

SQLite runs inside its caller's process, but its SQL has its own rules for
values, truth, rows and state. This course builds those rules into a connected
mental model: explain a small observed result, change one feature, and use the
boundary case to discover what the explanation does—and does not—cover.
No database-server, ORM or separate SQL curriculum is required.

## Read or replay the first example

Start with [Expressions, NULL and errors](01-expressions-null-and-errors.md).
Read [One SQLite expression and its result](../lessons/001/README.md) alongside
[its Python source](../lessons/001/lesson.py). For `SELECT 1 AS answer;`, expect
one column named `answer` and one row containing `1`. You can follow the
rest of the course by reading the recorded observations.

To replay, work from the repository root (the directory containing `lessons/`).
Follow the operators guide to [select a reviewed interpreter and run the
metadata-only runtime check](../OPERATORS-GUIDE.md#select-and-check-an-existing-interpreter).
Use Python 3.11+ with standard-library `sqlite3` linked to SQLite 3.43.2 or later
and the guide's POSIX shell environment. Once the gate passes,
[compare the baseline, variation and malformed statement](../OPERATORS-GUIDE.md#run-the-first-memory-example).

## Values and relational reasoning

1. [Expressions, NULL and errors](01-expressions-null-and-errors.md) — distinguish
   a value, a zero-row result and a failed statement; reason through SQL truth,
   integer/real arithmetic and scalar functions.
2. [Storage, affinity and comparison](02-storage-affinity-and-comparison.md) —
   separate stored value kinds, column conversion preferences and text comparison
   rules.
3. [Rows, sets and joins](03-rows-sets-and-joins.md) — account for duplicates,
   explicit ordering, matching pairs and outer-join NULL rows.
4. [Subqueries and aggregation](04-subqueries-and-aggregation.md) — choose between
   existence, one selected value and a group summary; handle empty inputs without
   erasing NULL.

## Tables and controlled change

5. [Schema, identity and constraints](05-schema-identity-and-constraints.md) —
   distinguish rowid aliases, nullable ordinary keys, constraint truth, surviving
   DML state and automatic allocation.
6. [Transactions and failure scopes](06-transactions-and-failure-scopes.md) —
   locate changes within statements, savepoints and transactions; compare all
   five conflict actions.
7. [Foreign keys and UPSERT](07-foreign-keys-and-upsert.md) — require enforcement
   readback, understand deferred failed COMMIT, and separate uniqueness-driven
   updates and returned values from stored state.
8. [Views, triggers and schema evolution](08-views-triggers-and-schema-evolution.md)
   — connect stored queries, statement side effects and transactional schema
   changes.
9. [STRICT and generated columns](09-strict-and-generated-columns.md) — separate
   typing, key organization and derived values.

These chapters are a connected reading order, not a cumulative prerequisite
chain. Identity branches from affinity and row sources; transactions require
DML, not AUTOINCREMENT. Foreign keys require constraints and transactions;
views branch from subqueries and DML. Triggers add conflict-action knowledge,
while schema evolution joins transactions, views and foreign keys. UPSERT /
RETURNING and the specialized contracts are conditional branches,
not universal prerequisites for file, planner or API core. From schema evolution you may skip directly to [CTEs and windows](10-ctes-and-window-frames.md).

## Composition and engine behavior

10. [CTEs and window frames](10-ctes-and-window-frames.md) — name statement-local
    row sources, bound recursive expansion and distinguish positional frames
    from peer-inclusive frames.
11. [Persistence, locking and WAL](11-persistence-locking-and-wal.md) — separate
    clean reopen persistence, reader-delayed COMMIT, WAL snapshots, checkpoint
    progress and extended BUSY categories.
12. [Indexes, query plans and VDBE](12-indexes-query-plans-and-vdbe.md) — distinguish
    access paths and uniqueness, eligibility and cost-based selection, ordinary
    results and program listings.

Chapter 10 branches from relational reasoning: CTEs join subqueries and compound
queries; windows join aggregation and row sources. Chapter 09 is optional and
may be bypassed. Files branch from identity and transactions, not windows.
Indexes need joins, constraints and page/storage concepts; VDBE orientation also
needs transactions. WAL execution is not an extra prerequisite for the memory
planner examples. Logical query meaning comes before physical explanations;
clean reopen does not prove crash durability, and plans do not promise speed.

## Capabilities and host boundaries

13. [JSON, FTS5 and R*Tree](13-json-fts5-and-rtree.md) — distinguish JSON text
    from SQL values, token queries from equality, and spatial bounds from exact
    arbitrary real storage. This branch is elective.
14. [Prepared statements, extensions and VFS](14-prepared-statements-extensions-and-vfs.md)
    — track binding, execution and pointer lifetimes; callback ownership/trust;
    pager and host sync/locking responsibilities. These are documentary studies. Extension study is elective.
15. [Integrity, backup and VACUUM](15-integrity-backup-and-vacuum.md) — separate
    structural checks, foreign-key validity, configuration readback, independent
    backups and physical rewriting. VACUUM execution remains parked.
16. [ATTACH and defensive connections](16-attach-and-defensive-connections.md) —
    follow literal-memory attachment, rollback and namespace lifetime, then reason
    through authorization, resource limits and layered policy. Attachment was observed in memory. Defensive policy is documentary.

JSON branches from subqueries, NULL and storage classes; FTS5/R*Tree branch from
joins and indexes. None is a prerequisite for API or storage core. Prepared
statements need results, DML and transactions; VFS additionally joins WAL and
engine layers. Elective extensions do not gate VFS. Integrity needs foreign keys
and persistence; backup joins WAL, API lifetimes and integrity. ATTACH needs joins,
transactions and WAL, then defensive policy joins attachment, API lifetimes and
configuration/integrity knowledge. VACUUM execution gates neither ATTACH nor
policy study. From the planner chapter you may go directly to [native interfaces](14-prepared-statements-extensions-and-vfs.md). After backup, continue to [attachment and connection policy](16-attach-and-defensive-connections.md).

## Read evidence before replaying

The executable examples use historical observations through Python **3.12.7** with
standard-library `sqlite3` linked to SQLite **3.43.2**. SQL results and errors
come from SQLite; lists, tuples, `None`, stream labels and process statuses are
host presentation. In particular, SQL NULL inside a row is displayed as `None`,
whereas `[]` means zero fetched rows. The CLI's startup, formatting, diagnostics
and exit behavior remain unverified.

Reading requires no execution. For replay, review the exact lesson source and
follow its complete procedure plus the shared
[runtime and isolation instructions](../goals/CONVENTIONS.md#host-binding-fallback).
Use an existing reviewed Python 3.11+ executable linked to SQLite >=3.43.2; no
installation is supplied. The memory cases use fresh literal `:memory:`
connections and explicit closure; file cases instead use their complete owned-file
procedures. SQL excerpts in
chapters are not standalone runners, and one lesson never inherits another
lesson's database. The file observations come from the original lesson runs.

The complete 16-chapter course preserves three evidence classes:

- **Executable host-binding observations:** 40 lessons, 001–037, 041–042 and
  044. Conditional JSON/FTS5/R*Tree availability was observed only on the tested
  linked build. File-backed and two-process observations (029–031, 042) establish
  their bounded local clean-persistence, locking/snapshot and backup results,
  not crash survival or arbitrary filesystem safety. Plans and VDBE listings
  are distinct from executed query results and promise no speedup.
- **Documentary native contracts:** 038–040 and 045. Prepared statements,
  callbacks, VFS and defensive-policy tables reason from sources; no C/API,
  custom VFS or security-sandbox trace ran. Header input is not installed-header
  or loaded-runtime capability evidence.
- **Partial documentary maintenance coverage:** 043. **VACUUM execution remains
  parked** because actual vendor-runtime temporary-file selection/global state
  and VFS containment were not established. No VACUUM fixture or rewrite ran.

All original CLI-specific contracts remain unverified; Python results do not
establish shell startup isolation, formatting, diagnostics or process statuses.
File and concurrency lessons need their own complete
ownership, wait and cleanup protocols, not the memory examples' procedure.
See the [evidence overview](../README.md#what-the-evidence-establishes) and
[shared conventions](../goals/CONVENTIONS.md) for those distinctions.

Official SQLite links in chapters are live documents that can describe newer
versions. Their presence does not establish a new experiment or universal
capability: the available explanations use the fixed source syntax and the
recorded 3.43.2 observations, with any reasoning beyond them labeled as such.
