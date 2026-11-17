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

## Where the course will go

Chapters 01–12 are available above. The remaining progression is planned,
without links to unwritten chapters:

- **Capabilities and boundaries (13–16):** conditional JSON, FTS5 and R*Tree;
  prepared statements, extensions and VFS responsibilities; integrity, backup
  and VACUUM; ATTACH and defensive connection policy. Optional modules and native
  execution are separate branches, not hidden setup requirements.

The existing [lesson topic guide](../README.md#find-a-topic) remains available
for those subjects while their course chapters are being written.

## Read evidence before replaying

The available chapters use historical observations through Python **3.12.7** with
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

The repository's wider evidence has different limits: executable host-binding
lessons cover 001–037, 041–042 and 044; 038–040 and 045 are documentary native
contracts, not executed C traces. Goal 043 has partial documentary coverage;
**VACUUM execution remains parked** because actual temporary-file containment
was not established. File and concurrency lessons need their own complete
ownership, wait and cleanup protocols, not the memory examples' procedure.
See the [evidence overview](../README.md#what-the-evidence-establishes) and
[shared conventions](../goals/CONVENTIONS.md) for those distinctions.

Official SQLite links in chapters are live documents that can describe newer
versions. Their presence does not establish a new experiment or universal
capability: the available explanations use the fixed source syntax and the
recorded 3.43.2 observations, with any reasoning beyond them labeled as such.
