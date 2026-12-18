# Understanding SQLite

SQLite runs inside its caller's process, but its SQL has its own rules for
values, truth, rows and state. This course builds those rules into a connected
mental model: explain a small observed result, change one feature, and use the
boundary case to discover what the explanation does—and does not—cover.
No database-server, ORM or separate SQL curriculum is required.

In the lesson procedures, **clone root** and **repository root** both mean
the top-level folder containing `README.md`, `OPERATORS-GUIDE.md`, `course/`
and `lessons/`, however you obtained it. Start there when a procedure uses
relative paths such as `lessons/001/01-select-literals.sql`.

[Lesson index](#lesson-index) · [SQLite setup and operators guide](../OPERATORS-GUIDE.md)

## Read or replay the first example

Read the native prompt session in [Expressions, NULL and errors](01-expressions-null-and-errors.md). Predict the result of changing a number, compare a NULL cell with zero rows, and follow recovery from a typo. The actual Linux/ARM64 SQLite 3.49.2 displays are on the page; reading requires no installation. For live practice, [choose and qualify a shell and input route](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt).

Inspect [Lesson 001 SQL](../lessons/001/01-select-literals.sql), then follow
[native practice 001](../lessons/001/README.md) →
[002](../lessons/002/README.md). Lesson 002 separates its
[setup](../lessons/002/setup.sql) from its [queries](../lessons/002/01-order-and-filter.sql).
Predict before checking each statement.
Start a fresh literal `:memory:` session for each branch, load its fixture once
where specified, and run each numbered file in full. The manual typo or rejected
insert and recovery follow the successful file on the same connection. The
recorded Linux runs used both complete batch inputs and also loaded the 002
fixture and query file interactively. You can follow the recorded results on
the page without launching a shell.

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
   compare rowid aliases, nullable keys and automatic allocation. Test which
   changes survive constraints on inserts, updates and deletes. These operations
   belong to SQL’s data manipulation language (DML).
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
    arbitrary real storage. JSON is a conditional native branch. FTS5 and R*Tree
    are electives that need their respective built-in modules.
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

The [lesson index](#lesson-index) gives all 45 procedures. Forty have
numbered SQL experiments. The historical Linux/ARM64 SQLite 3.49.2
whole-file observations cover the scoped inputs, diagnostics and state checks.
One successful opening batch run used the complete Lesson 001 file. The
other used the complete Lesson 002 fixture and query file on one connection.
The [seven separate batch cases](../OPERATORS-GUIDE.md#seven-separate-batch-cases)
also ran on that build. In 002 the empty result printed no heading, even
with headers enabled. Ordinary macOS shell startup and replay remain unverified.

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
establish clean persistence and the observed state transitions. See the
[inputs and evidence to record](../OPERATORS-GUIDE.md#replay-a-fixed-memory-case),
[owned-file protocol](../OPERATORS-GUIDE.md#owned-file-protocol),
[concurrency protocol](../OPERATORS-GUIDE.md#concurrency-protocol) and
[documentation contracts](../OPERATORS-GUIDE.md#documentation-contracts).

## Lesson index

Each entry links to the lesson procedure and lists all its direct concept
prerequisites. Learn those concepts by reading or by qualified replay. You do
not have to run a prerequisite exercise. **Essential** marks the core concepts.
**Conditional core** and the **conditional native branch** cover optional SQL
when the build supports it. **Elective** studies are optional. Documentary
lessons use source-backed predictions without a live procedure.

Memory practice requires the [runtime and startup gate](../OPERATORS-GUIDE.md#runtime-and-startup-gate)
and the lesson's [input route](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt).
Start a fresh connection for each independent branch. Keep its fixture, file
and recovery checks on the same handle as directed. File lessons have
[separate gates](../OPERATORS-GUIDE.md#treat-file-lessons-as-a-separate-operation).
If startup, capability or storage cannot be qualified, read the predictions
and any recorded results, then continue with the concepts you need.

### 01 — Expressions, NULL and errors

- [001 One SQLite expression and its result](../lessons/001/README.md) — No lesson prerequisite. Essential · memory with manual error and recovery.
- [002 Ordering and filtering two rows](../lessons/002/README.md) — Needs 001. Essential · memory with manual error and same-handle readback.
- [003 NULL and three-valued predicates](../lessons/003/README.md) — Needs 002. Essential · memory with manual error and recovery.
- [004 Arithmetic and explicit conversion](../lessons/004/README.md) — Needs 003. Essential · memory.
- [005 Scalar functions and fixed date inputs](../lessons/005/README.md) — Needs 004. Essential · memory with text and date functions.

### 02 — Storage, affinity and comparison

- [006 Storage classes and column affinity](../lessons/006/README.md) — Needs 004. Essential · memory.
- [007 Affinity in comparisons and collations](../lessons/007/README.md) — Needs 006 and 003. Essential · memory.

After 004 you can go straight to 006. Return to 005 for scalar functions.

### 03 — Rows, sets and joins

- [008 Row sources, distinctness and limiting](../lessons/008/README.md) — Needs 002 and 007. Essential · memory with echo for the empty `LIMIT 0` result.
- [009 Compound query multiplicity](../lessons/009/README.md) — Needs 008. Essential · memory.
- [010 Join cardinality and outer-row filtering](../lessons/010/README.md) — Needs 008 and 003. Essential · memory with manual error and recovery.

After 008 and 003 you can go straight to 010. Read 009 before studying 027.

### 04 — Subqueries and aggregation

- [011 Scalar and correlated subqueries](../lessons/011/README.md) — Needs 010. Essential · memory.
- [012 Aggregation and group boundaries](../lessons/012/README.md) — Needs 011 and 003. Essential · memory.

### 05 — Schema, identity and constraints

- [013 Schema catalog and row identity](../lessons/013/README.md) — Needs 006 and 008. Essential · memory.
- [014 Constraint truth and uniqueness](../lessons/014/README.md) — Needs 013 and 003. Essential · memory.
- [015 Data changes and surviving rows](../lessons/015/README.md) — Needs 014. Essential · memory.
- [016 Rowid allocation and AUTOINCREMENT](../lessons/016/README.md) — Needs 013 and 015. Essential · memory.

After 015 you can go straight to 017. Rowid allocation in 016 is a separate branch.

### 06 — Transactions and failure scopes

- [017 Explicit transactions and statement errors](../lessons/017/README.md) — Needs 015. Essential · memory.
- [018 Savepoint rollback and release](../lessons/018/README.md) — Needs 017. Essential · memory.
- [019 Conflict actions and rollback scope](../lessons/019/README.md) — Needs 017 and 018. Essential · memory.

### 07 — Foreign keys and UPSERT

- [020 Foreign-key activation and deferred enforcement](../lessons/020/README.md) — Needs 014 and 017. Essential · memory with foreign-key preflight on the same handle.
- [021 UPSERT and returned change values](../lessons/021/README.md) — Needs 019. Conditional core · memory with UPSERT and RETURNING support.

You can skip 021 and take up 022 once you know 011 and 015. Keep 020 for
024 and 041.

### 08 — Views, triggers and schema evolution

- [022 Views as stored queries](../lessons/022/README.md) — Needs 011 and 015. Essential · memory.
- [023 Trigger side effects and rejection](../lessons/023/README.md) — Needs 022 and 019. Essential · memory.
- [024 Transactional schema evolution](../lessons/024/README.md) — Needs 017, 022 and 020. Essential · memory.

### 09 — STRICT and generated columns

- [025 STRICT and WITHOUT ROWID table contracts](../lessons/025/README.md) — Needs 014 and 007. Conditional core · memory with declaration support checked per branch.
- [026 Generated values and schema restrictions](../lessons/026/README.md) — Needs 014 and 015. Conditional core · memory with generated-column support.

Skip 025–026 to study 027–028 with their relational prerequisites, or go
directly to 029 once you know 013 and 017.

### 10 — CTEs and window frames

- [027 CTEs and bounded recursion](../lessons/027/README.md) — Needs 011 and 009. Essential · memory with recursive CTE support.
- [028 Window frames and peers](../lessons/028/README.md) — Needs 012 and 008. Essential · memory with window-function support.

### 11 — Persistence, locking and WAL

- [029 Persistence, pages and the pager boundary](../lessons/029/README.md) — Needs 013 and 017. Essential · owned file with fresh read-only reopens.
- [030 Rollback-journal locking and transaction modes](../lessons/030/README.md) — Needs 029 and 017. Essential · two scheduled handles on one owned file.
- [031 WAL snapshots and checkpoint boundaries](../lessons/031/README.md) — Needs 030. Essential · scheduled owned-file exercise gated by the build and local storage. Follow the [WAL advisory and schedule limits](../OPERATORS-GUIDE.md#concurrency-protocol).

If you cannot run 029, read it for the page and persistence concepts used in
032, 034 and 041. The planner lessons do not need 030 or 031. Read 031 for
the WAL concepts used in 040, 042 and 044 even if the live schedule is unavailable.

### 12 — Indexes, query plans and VDBE

- [032 Indexes as access paths and constraints](../lessons/032/README.md) — Needs 010, 014 and 029. Essential · memory with raw plan display.
- [033 Index eligibility and statistics](../lessons/033/README.md) — Needs 032. Essential reasoning · memory with feature-gated index syntax and raw plan display.
- [034 VDBE programs and engine layers](../lessons/034/README.md) — Needs 017, 029 and 032. Essential · memory with raw instruction display.

### 13 — JSON, FTS5 and R*Tree

- [035 JSON text and SQL values](../lessons/035/README.md) — Needs 011, 003 and 006. Conditional native branch · memory with JSON capability checks.
- [036 FTS5 token matching](../lessons/036/README.md) — Needs 010 and 032. Elective · memory with an FTS5 check and separately confined non-safe launch.
- [037 R*Tree spatial bounds](../lessons/037/README.md) — Needs 010 and 032. Elective · memory with an R*Tree check and separately confined non-safe launch.

Skip 035–037 to study 038 once you know 001, 015 and 017. No later lesson
requires these modules.

### 14 — Prepared statements, extensions and VFS

- [038 Prepared statements and native API lifetime](../lessons/038/README.md) — Needs 001, 015 and 017. Essential · documentary. A live host trace is elective.
- [039 Native extensibility crosses into host code](../lessons/039/README.md) — Needs 034 and 038. Elective · documentary with no extension execution.
- [040 VFS and the limits of durability evidence](../lessons/040/README.md) — Needs 031, 034 and 038. Essential · documentary. Custom VFS and deeper source study are elective.

From 038 go straight to 040 if you know 031 and 034. You can skip 039
and all optional native traces.

### 15 — Integrity, backup and VACUUM

- [041 Integrity checks and PRAGMA scope](../lessons/041/README.md) — Needs 020 and 029. Essential · memory with foreign-key preflight on the same handle.
- [042 Consistent backup and independent reopen](../lessons/042/README.md) — Needs 031, 038 and 041. Essential · gated owned-file backup, with an independent read-only copy check before changing the source.
- [043 VACUUM as a bounded database rewrite](../lessons/043/README.md) — Needs 029, 041 and 017. Documentary · hypothetical cases only. Execution is parked at the temporary-file containment gate.

You can go to 044 once you know 010, 017 and 031, without running a backup
or working through the VACUUM predictions. Keep 041 for 045.

### 16 — ATTACH and defensive connections

- [044 ATTACH changes the database boundary](../lessons/044/README.md) — Needs 010, 017 and 031. Essential · memory only, with separately confined non-safe launch for attachment branches.
- [045 Defensive connection policy and bounded execution](../lessons/045/README.md) — Needs 038, 041 and 044. Essential · documentary. Live callback traces are elective.
