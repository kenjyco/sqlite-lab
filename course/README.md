# Understanding SQLite

SQLite runs inside its caller's process, but its SQL has its own rules for
values, truth, rows and state. This course builds those rules into a connected
mental model: explain a small observed result, change one feature, and use the
boundary case to discover what the explanation does—and does not—cover.
No database-server, ORM or separate SQL curriculum is required.

Start with [Chapter 01](01-expressions-null-and-errors.md). Chapters explain
mechanisms; the linked lessons retain exact source, measured observations and
complete replay procedures. The [goal index](../goals/README.md) preserves the
original specifications and their actual prerequisites, rather than requiring
every earlier goal for every later topic.

## Values and relational reasoning

1. [Expressions, NULL and errors](01-expressions-null-and-errors.md) — distinguish
   a value, a zero-row result and a failed statement; reason through SQL truth,
   integer/real arithmetic and scalar functions. Covers Goals 001–005.
2. [Storage, affinity and comparison](02-storage-affinity-and-comparison.md) —
   separate stored value kinds, column conversion preferences and text comparison
   rules. Covers Goals 006–007.
3. [Rows, sets and joins](03-rows-sets-and-joins.md) — account for duplicates,
   explicit ordering, matching pairs and outer-join NULL rows. Covers Goals 008–010.
4. [Subqueries and aggregation](04-subqueries-and-aggregation.md) — choose between
   existence, one selected value and a group summary; handle empty inputs without
   erasing NULL. Covers Goals 011–012.

## Tables and controlled change

5. [Schema, identity and constraints](05-schema-identity-and-constraints.md) —
   distinguish rowid aliases, nullable ordinary keys, constraint truth, surviving
   DML state and automatic allocation. Covers Goals 013–016.
6. [Transactions and failure scopes](06-transactions-and-failure-scopes.md) —
   locate changes within statements, savepoints and transactions; compare all
   five conflict actions. Covers Goals 017–019.
7. [Foreign keys and UPSERT](07-foreign-keys-and-upsert.md) — require enforcement
   readback, understand deferred failed COMMIT, and separate uniqueness-driven
   updates and returned values from stored state. Covers Goals 020–021.
8. [Views, triggers and schema evolution](08-views-triggers-and-schema-evolution.md)
   — connect stored queries, statement side effects and transactional schema
   changes. Covers Goals 022–024.
9. [STRICT and generated columns](09-strict-and-generated-columns.md) — separate
   typing, key organization and derived values. Covers Goals 025–026.

These chapters are a connected reading order, not a cumulative prerequisite
chain. Identity branches from affinity and row sources; transactions require
DML, not AUTOINCREMENT. Foreign keys require constraints and transactions;
views branch from subqueries and DML. Triggers add conflict-action knowledge,
while schema evolution joins transactions, views and foreign keys. UPSERT /
RETURNING (021) and the specialized contracts (025–026) are conditional branches,
not universal prerequisites for file, planner or API core. Consult the
[exact dependency map](../goals/README.md#tracks-and-dependency-rules) when
choosing a branch.

## Composition and engine behavior

10. [CTEs and window frames](10-ctes-and-window-frames.md) — name statement-local
    row sources, bound recursive expansion and distinguish positional frames
    from peer-inclusive frames. Covers Goals 027–028.
11. [Persistence, locking and WAL](11-persistence-locking-and-wal.md) — separate
    clean reopen persistence, reader-delayed COMMIT, WAL snapshots, checkpoint
    progress and extended BUSY categories. Covers Goals 029–031.
12. [Indexes, query plans and VDBE](12-indexes-query-plans-and-vdbe.md) — distinguish
    access paths and uniqueness, eligibility and cost-based selection, ordinary
    results and program listings. Covers Goals 032–034.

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
    arbitrary real storage. Covers Goals 035–037; conditional/elective branches.
14. [Prepared statements, extensions and VFS](14-prepared-statements-extensions-and-vfs.md)
    — track binding, execution and pointer lifetimes; callback ownership/trust;
    pager and host sync/locking responsibilities. Covers documentary Goals 038–040;
    extension study is elective, native execution unperformed.
15. [Integrity, backup and VACUUM](15-integrity-backup-and-vacuum.md) — separate
    structural checks, foreign-key validity, configuration readback, independent
    backups and physical rewriting. Covers Goals 041–043; VACUUM has partial
    documentary coverage with execution parked.
16. [ATTACH and defensive connections](16-attach-and-defensive-connections.md) —
    follow literal-memory attachment, rollback and namespace lifetime, then reason
    through authorization, resource limits and layered policy. Covers executable
    Goal 044 and documentary Goal 045, not a tested security sandbox.

JSON branches from subqueries, NULL and storage classes; FTS5/R*Tree branch from
joins and indexes. None is a prerequisite for API or storage core. Prepared
statements need results, DML and transactions; VFS additionally joins WAL and
engine layers. Elective extensions do not gate VFS. Integrity needs foreign keys
and persistence; backup joins WAL, API lifetimes and integrity. ATTACH needs joins,
transactions and WAL, then defensive policy joins attachment, API lifetimes and
configuration/integrity knowledge. VACUUM execution gates neither ATTACH nor
policy study. These are dependency joins, not a requirement to execute every
preceding chapter. The [exact prerequisite map](../goals/README.md#dependency-path-through-native-core)
retains the branches and individual capability gates.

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
lesson's database. File-backed experiments were not rerun in the teaching pass.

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
These classes cover all 45 goals meaningfully without claiming 45 fully executed
CLI/native contracts. File and concurrency lessons need their own complete
ownership, wait and cleanup protocols, not the memory examples' procedure.
See the [evidence overview](../README.md#what-the-evidence-establishes) and
[shared conventions](../goals/CONVENTIONS.md) for those distinctions.

Official SQLite links in chapters are live documents that can describe newer
versions. Their presence does not establish a new experiment or universal
capability: the available explanations use the fixed source syntax and the
recorded 3.43.2 observations, with any reasoning beyond them labeled as such.
