# Understanding SQLite

SQLite runs inside its caller's process, but its SQL has its own rules for
values, truth, rows and state. This course builds those rules into a connected
mental model: explain a small observed result, change one feature, and use the
boundary case to discover what the explanation does—and does not—cover.
No database-server, ORM or separate SQL curriculum is required.

## Read or replay the first example

Read the native prompt session in [Expressions, NULL and errors](01-expressions-null-and-errors.md). Predict the result of changing a number, compare a NULL cell with zero rows, and follow recovery from a typo. The actual Linux/ARM64 SQLite 3.49.2 displays are on the page; reading requires no installation. For live replay, begin with the [SQLite setup and operators guide](../OPERATORS-GUIDE.md), then follow its [launch conditions and dot commands](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt).

Inspect [Lesson 001 SQL](../lessons/001/01-select-literals.sql), then follow
[native practice 001](../lessons/001/README.md) →
[002](../lessons/002/README.md). Lesson 002 separates its
[setup](../lessons/002/setup.sql) from its [queries](../lessons/002/01-order-and-filter.sql).
Predict before checking each statement. Open a fresh literal `:memory:`
session for each branch, load its fixture once where specified, and run each numbered file in full. In the opening pilots the typo or rejected insert and recovery follow the successful file.
The Linux pilot verified the exact successful source bytes in batch and
002's interactive file loads. Read the [startup and input routes](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
to qualify your own shell, or follow the recorded results on the page.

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

The [complete lesson index](../goals/README.md#goal-index) gives all 45
routes. Forty have numbered SQL experiments. The native runs used
Linux/ARM64 SQLite 3.49.2 and exercised the scoped inputs, diagnostics
and state checks. This includes teaching and batch-source evidence in
001–002 and 38 verified runnable lessons in 003–045. The opening pilot's
evidence covers its recorded inputs. Ordinary macOS shell startup and
replay remain unverified.

Historical Python 3.12.7 / SQLite 3.43.2 observations in the chapters
preserve binding details such as `None` for SQL NULL, `[]` for zero
fetched rows and extended error metadata. Use the native lesson for
the shell's actual output and diagnostic. The 3.43.2 compatibility
target and a feature's version minimum still require build checks.

Lessons 038–040 and 045 are reviewed source contracts. Track statement
and callback ownership, VFS responsibilities and authorization without
running native code. Lesson 043 is a reviewed documentary maintenance
study. VACUUM execution remains parked at the temporary-file containment
gate.

Read memory examples directly and follow their fixture and connection
boundaries. File and concurrency lessons require the complete owned-file
protocol, ordered process schedule and cleanup rules. The bounded runs
establish clean persistence and the observed state transitions. Consult
the [operator gates](../OPERATORS-GUIDE.md) and [evidence conventions](../goals/CONVENTIONS.md).
