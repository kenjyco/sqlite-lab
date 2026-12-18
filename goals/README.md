# SQLite goal specifications

The 45 canonical goals describe each objective, its prerequisites, the numbered experiments and the evidence needed to check them. Open the lesson for the fixture and connection schedule. The 40 runnable lessons contain 113 teaching files and 23 fixtures. Five lessons use documentary evidence. The [seven separate cases for 001–002](../OPERATORS-GUIDE.md#seven-separate-batch-cases) were also verified on Linux/ARM64 SQLite 3.49.2. Native 3.43.2 and ordinary macOS replay remain pending.

[Learner introduction](../README.md) · [Execution and evidence conventions](CONVENTIONS.md)

## Tracks and dependency rules

**Essential** means native SQLite concepts. Some essential goals have gated runtime or a documentary contract: API, VFS and defensive reasoning do not require writing C. **Conditional core** syntax extends the course where the runtime supports it. **Elective** modules and native code traces never gate the essential path. The 3.43.2 target is a compatibility baseline, not a claim that any particular installation enables all modules. No post-3.43.2 syntax is required.

The ordered index is a topological reading order, not a requirement to finish every lower number. Follow only each goal's listed prerequisites. In particular, 021, 025–026 and 035–037 do not gate file/planner/API core; 039 is elective. Features unavailable on an existing runtime remain explicitly parked without installation or fabricated output.

## Goal index

### Opening observations and scalar semantics (7)

| Goal | Focus | Prerequisites | Track |
|---|---|---|---|
| [001](001.md) | One statement and one result ([lesson](../lessons/001/README.md) · [01-select-literals.sql](../lessons/001/01-select-literals.sql)) | Startup gate only | Essential |
| [002](002.md) | Two rows, projection, filtering and order ([lesson](../lessons/002/README.md) · [setup](../lessons/002/setup.sql) · [01-order-and-filter.sql](../lessons/002/01-order-and-filter.sql)) | [001](001.md) | Essential |
| [003](003.md) | NULL and three-valued predicates ([lesson](../lessons/003/README.md) · [01-null-predicates.sql](../lessons/003/01-null-predicates.sql)) | [002](002.md) | Essential |
| [004](004.md) | Arithmetic and explicit conversion ([lesson](../lessons/004/README.md) · [01-arithmetic-and-overflow.sql](../lessons/004/01-arithmetic-and-overflow.sql)) | [003](003.md) | Essential |
| [005](005.md) | Scalar functions and fixed date inputs ([lesson](../lessons/005/README.md) · [01-scalar-functions-and-errors.sql](../lessons/005/01-scalar-functions-and-errors.sql)) | [004](004.md) | Essential |
| [006](006.md) | Storage classes and column affinity ([lesson](../lessons/006/README.md) · [setup](../lessons/006/setup.sql) · [01-literal-storage-classes.sql](../lessons/006/01-literal-storage-classes.sql) · [02-stored-affinities.sql](../lessons/006/02-stored-affinities.sql) · [03-type-name-affinity.sql](../lessons/006/03-type-name-affinity.sql)) | [004](004.md) | Essential |
| [007](007.md) | Affinity in comparisons and collations ([lesson](../lessons/007/README.md) · [01-comparisons-and-collations.sql](../lessons/007/01-comparisons-and-collations.sql)) | [006](006.md), [003](003.md) | Essential |

### Relational query construction (5)

| Goal | Focus | Prerequisites | Track |
|---|---|---|---|
| [008](008.md) | Row sources, distinctness and limiting ([lesson](../lessons/008/README.md) · [01-row-order-and-alias-scope.sql](../lessons/008/01-row-order-and-alias-scope.sql)) | [002](002.md), [007](007.md) | Essential |
| [009](009.md) | Compound query multiplicity ([lesson](../lessons/009/README.md) · [01-compound-query-shapes.sql](../lessons/009/01-compound-query-shapes.sql)) | [008](008.md) | Essential |
| [010](010.md) | Join cardinality and outer-row filtering ([lesson](../lessons/010/README.md) · [setup](../lessons/010/setup.sql) · [01-join-predicates.sql](../lessons/010/01-join-predicates.sql)) | [008](008.md), [003](003.md) | Essential |
| [011](011.md) | Scalar and correlated subqueries ([lesson](../lessons/011/README.md) · [setup](../lessons/011/setup.sql) · [01-scalar-subquery-shapes.sql](../lessons/011/01-scalar-subquery-shapes.sql)) | [010](010.md) | Essential |
| [012](012.md) | Aggregation and group boundaries ([lesson](../lessons/012/README.md) · [setup](../lessons/012/setup.sql) · [01-groups-and-aggregate-scope.sql](../lessons/012/01-groups-and-aggregate-scope.sql)) | [011](011.md), [003](003.md) | Essential |

### Schema, data changes and transactions (9)

| Goal | Focus | Prerequisites | Track |
|---|---|---|---|
| [013](013.md) | Schema catalog and row identity ([lesson](../lessons/013/README.md) · [01-integer-primary-key.sql](../lessons/013/01-integer-primary-key.sql) · [02-primary-key-affinity.sql](../lessons/013/02-primary-key-affinity.sql) · [03-duplicate-rowid.sql](../lessons/013/03-duplicate-rowid.sql)) | [006](006.md), [008](008.md) | Essential |
| [014](014.md) | Constraint truth and uniqueness ([lesson](../lessons/014/README.md) · [01-check-and-unique.sql](../lessons/014/01-check-and-unique.sql) · [02-null-constraints.sql](../lessons/014/02-null-constraints.sql) · [03-false-check.sql](../lessons/014/03-false-check.sql) · [04-not-null.sql](../lessons/014/04-not-null.sql) · [05-duplicate-tag.sql](../lessons/014/05-duplicate-tag.sql)) | [013](013.md), [003](003.md) | Essential |
| [015](015.md) | Data changes and surviving rows ([lesson](../lessons/015/README.md) · [setup](../lessons/015/setup.sql) · [01-read-stock.sql](../lessons/015/01-read-stock.sql) · [02-update-and-delete.sql](../lessons/015/02-update-and-delete.sql) · [03-rejected-and-unmatched-update.sql](../lessons/015/03-rejected-and-unmatched-update.sql)) | [014](014.md) | Essential |
| [016](016.md) | Rowid allocation and AUTOINCREMENT ([lesson](../lessons/016/README.md) · [01-reuse-largest-rowid.sql](../lessons/016/01-reuse-largest-rowid.sql) · [02-autoincrement-sequence.sql](../lessons/016/02-autoincrement-sequence.sql) · [03-invalid-autoincrement-key.sql](../lessons/016/03-invalid-autoincrement-key.sql)) | [013](013.md), [015](015.md) | Essential |
| [017](017.md) | Explicit transactions and statement errors ([lesson](../lessons/017/README.md) · [setup](../lessons/017/setup.sql) · [01-rollback.sql](../lessons/017/01-rollback.sql) · [02-commit.sql](../lessons/017/02-commit.sql) · [03-error-and-recovery.sql](../lessons/017/03-error-and-recovery.sql)) | [015](015.md) | Essential |
| [018](018.md) | Savepoint rollback and release ([lesson](../lessons/018/README.md) · [setup](../lessons/018/setup.sql) · [01-rollback-to-savepoint.sql](../lessons/018/01-rollback-to-savepoint.sql) · [02-release-then-rollback.sql](../lessons/018/02-release-then-rollback.sql) · [03-released-savepoint-error.sql](../lessons/018/03-released-savepoint-error.sql)) | [017](017.md) | Essential |
| [019](019.md) | Conflict actions and rollback scope ([lesson](../lessons/019/README.md) · [setup](../lessons/019/setup.sql) · [01-abort-conflict.sql](../lessons/019/01-abort-conflict.sql) · [02-fail-conflict.sql](../lessons/019/02-fail-conflict.sql) · [03-rollback-conflict.sql](../lessons/019/03-rollback-conflict.sql) · [04-ignore-and-replace.sql](../lessons/019/04-ignore-and-replace.sql)) | [017](017.md), [018](018.md) | Essential |
| [020](020.md) | Foreign-key activation and deferred enforcement ([lesson](../lessons/020/README.md) · [01-valid-parent.sql](../lessons/020/01-valid-parent.sql) · [02-immediate-orphan.sql](../lessons/020/02-immediate-orphan.sql) · [03-failed-deferred-commit.sql](../lessons/020/03-failed-deferred-commit.sql) · [04-repair-deferred-key.sql](../lessons/020/04-repair-deferred-key.sql)) | [014](014.md), [017](017.md) | Essential |
| [021](021.md) | UPSERT and returned change values ([lesson](../lessons/021/README.md) · [setup](../lessons/021/setup.sql) · [01-insert-returning.sql](../lessons/021/01-insert-returning.sql) · [02-upsert-returning.sql](../lessons/021/02-upsert-returning.sql) · [03-do-nothing-constraint.sql](../lessons/021/03-do-nothing-constraint.sql)) | [019](019.md) | Conditional core syntax; optional to the essential path |

### Native SQL composition (7)

| Goal | Focus | Prerequisites | Track |
|---|---|---|---|
| [022](022.md) | Views as stored queries ([lesson](../lessons/022/README.md) · [setup](../lessons/022/setup.sql) · [01-read-view.sql](../lessons/022/01-read-view.sql) · [02-update-base-table.sql](../lessons/022/02-update-base-table.sql) · [03-rejected-view-update.sql](../lessons/022/03-rejected-view-update.sql)) | [011](011.md), [015](015.md) | Essential |
| [023](023.md) | Trigger side effects and rejection ([lesson](../lessons/023/README.md) · [setup](../lessons/023/setup.sql) · [01-log-update-to-three.sql](../lessons/023/01-log-update-to-three.sql) · [02-log-update-to-four.sql](../lessons/023/02-log-update-to-four.sql) · [03-reject-negative-gauge.sql](../lessons/023/03-reject-negative-gauge.sql)) | [022](022.md), [019](019.md) | Essential |
| [024](024.md) | Transactional schema evolution ([lesson](../lessons/024/README.md) · [setup](../lessons/024/setup.sql) · [01-rollback-added-column.sql](../lessons/024/01-rollback-added-column.sql) · [02-commit-column-rename.sql](../lessons/024/02-commit-column-rename.sql) · [03-drop-nonkey-column.sql](../lessons/024/03-drop-nonkey-column.sql) · [04-reject-primary-key-drop.sql](../lessons/024/04-reject-primary-key-drop.sql)) | [017](017.md), [022](022.md), [020](020.md) | Essential |
| [025](025.md) | STRICT and WITHOUT ROWID table contracts ([lesson](../lessons/025/README.md) · [01-ordinary-affinity.sql](../lessons/025/01-ordinary-affinity.sql) · [02-strict-coercion.sql](../lessons/025/02-strict-coercion.sql) · [03-without-rowid-key.sql](../lessons/025/03-without-rowid-key.sql) · [04-invalid-strict-type.sql](../lessons/025/04-invalid-strict-type.sql)) | [014](014.md), [007](007.md) | Conditional core |
| [026](026.md) | Generated values and schema restrictions ([lesson](../lessons/026/README.md) · [01-virtual-generated-column.sql](../lessons/026/01-virtual-generated-column.sql) · [02-stored-generated-column.sql](../lessons/026/02-stored-generated-column.sql) · [03-reject-generated-write.sql](../lessons/026/03-reject-generated-write.sql) · [04-reject-nondeterministic-column.sql](../lessons/026/04-reject-nondeterministic-column.sql)) | [014](014.md), [015](015.md) | Conditional core |
| [027](027.md) | CTEs and bounded recursion ([lesson](../lessons/027/README.md) · [01-bounded-recursion.sql](../lessons/027/01-bounded-recursion.sql)) | [011](011.md), [009](009.md) | Essential |
| [028](028.md) | Window frames and peers ([lesson](../lessons/028/README.md) · [setup](../lessons/028/setup.sql) · [01-window-frames-and-placement.sql](../lessons/028/01-window-frames-and-placement.sql)) | [012](012.md), [008](008.md) | Essential |

### Files, concurrency, planning and internals (6)

| Goal | Focus | Prerequisites | Track |
|---|---|---|---|
| [029](029.md) | Persistence, pages and the pager boundary ([lesson](../lessons/029/README.md) · [setup](../lessons/029/setup.sql) · [01-commit-marker.sql](../lessons/029/01-commit-marker.sql) · [02-read-committed-marker.sql](../lessons/029/02-read-committed-marker.sql) · [03-rollback-second-marker.sql](../lessons/029/03-rollback-second-marker.sql) · [04-inspect-pages.sql](../lessons/029/04-inspect-pages.sql) · [05-final-read.sql](../lessons/029/05-final-read.sql)) | [013](013.md), [017](017.md) | Essential |
| [030](030.md) | Rollback-journal locking and transaction modes ([lesson](../lessons/030/README.md) · [setup](../lessons/030/setup.sql) · [01-check-journal-mode.sql](../lessons/030/01-check-journal-mode.sql) · [02-reserve-writer.sql](../lessons/030/02-reserve-writer.sql) · [03-release-transaction.sql](../lessons/030/03-release-transaction.sql) · [04-commit-first-update.sql](../lessons/030/04-commit-first-update.sql) · [05-hold-read-lock.sql](../lessons/030/05-hold-read-lock.sql) · [06-update-under-reader.sql](../lessons/030/06-update-under-reader.sql) · [07-retry-commit.sql](../lessons/030/07-retry-commit.sql) · [08-hold-exclusive-lock.sql](../lessons/030/08-hold-exclusive-lock.sql) · [09-read-counter.sql](../lessons/030/09-read-counter.sql)) | [029](029.md), [017](017.md) | Essential |
| [031](031.md) | WAL snapshots and checkpoint boundaries ([lesson](../lessons/031/README.md) · [setup](../lessons/031/setup.sql) · [01-check-wal-settings.sql](../lessons/031/01-check-wal-settings.sql) · [02-open-snapshot.sql](../lessons/031/02-open-snapshot.sql) · [03-commit-new-value.sql](../lessons/031/03-commit-new-value.sql) · [04-read-counter.sql](../lessons/031/04-read-counter.sql) · [05-full-checkpoint.sql](../lessons/031/05-full-checkpoint.sql) · [06-refresh-snapshot.sql](../lessons/031/06-refresh-snapshot.sql) · [07-reserve-writer.sql](../lessons/031/07-reserve-writer.sql) · [08-release-writer.sql](../lessons/031/08-release-writer.sql) · [09-confirm-writer-release.sql](../lessons/031/09-confirm-writer-release.sql)) | [030](030.md) | Essential, filesystem/build gated |
| [032](032.md) | Indexes as access paths and constraints ([lesson](../lessons/032/README.md) · [setup](../lessons/032/setup.sql) · [01-scan-and-sort.sql](../lessons/032/01-scan-and-sort.sql) · [02-compare-indexes.sql](../lessons/032/02-compare-indexes.sql) · [03-unique-index-conflict.sql](../lessons/032/03-unique-index-conflict.sql)) | [010](010.md), [014](014.md), [029](029.md) | Essential |
| [033](033.md) | Index eligibility and statistics ([lesson](../lessons/033/README.md) · [setup](../lessons/033/setup.sql) · [01-index-eligibility.sql](../lessons/033/01-index-eligibility.sql) · [02-statistics-and-automatic-indexes.sql](../lessons/033/02-statistics-and-automatic-indexes.sql) · [03-reject-nondeterministic-index.sql](../lessons/033/03-reject-nondeterministic-index.sql)) | [032](032.md) | Essential reasoning; feature-gated syntax |
| [034](034.md) | VDBE programs and engine layers ([lesson](../lessons/034/README.md) · [01-explain-arithmetic.sql](../lessons/034/01-explain-arithmetic.sql) · [02-explain-lookup-and-update.sql](../lessons/034/02-explain-lookup-and-update.sql) · [03-explain-unresolved-name.sql](../lessons/034/03-explain-unresolved-name.sql)) | [017](017.md), [029](029.md), [032](032.md) | Essential |

### Conditional native modules (3)

| Goal | Focus | Prerequisites | Track |
|---|---|---|---|
| [035](035.md) | JSON text and SQL values ([lesson](../lessons/035/README.md) · [01-json-values-and-malformed-input.sql](../lessons/035/01-json-values-and-malformed-input.sql)) | [011](011.md), [003](003.md), [006](006.md) | Conditional native branch |
| [036](036.md) | FTS5 token matching ([lesson](../lessons/036/README.md) · [setup](../lessons/036/setup.sql) · [01-match-green.sql](../lessons/036/01-match-green.sql) · [02-match-versus-equality.sql](../lessons/036/02-match-versus-equality.sql) · [03-malformed-match.sql](../lessons/036/03-malformed-match.sql)) | [010](010.md), [032](032.md) | Elective, conditional module |
| [037](037.md) | R*Tree spatial bounds ([lesson](../lessons/037/README.md) · [setup](../lessons/037/setup.sql) · [01-point-containment.sql](../lessons/037/01-point-containment.sql) · [02-move-box.sql](../lessons/037/02-move-box.sql) · [03-reject-reversed-bounds.sql](../lessons/037/03-reject-reversed-bounds.sql)) | [010](010.md), [032](032.md) | Elective, conditional module |

### Native APIs and host boundaries (3)

| Goal | Focus | Prerequisites | Track |
|---|---|---|---|
| [038](038.md) | Prepared statement and native API lifetime ([lesson](../lessons/038/README.md)) | [001](001.md), [015](015.md), [017](017.md) | Essential conceptual contract; executable host trace elective |
| [039](039.md) | Native extensibility crosses into host code ([lesson](../lessons/039/README.md)) | [034](034.md), [038](038.md) | Elective contract study; no extension execution required |
| [040](040.md) | VFS and the limits of durability evidence ([lesson](../lessons/040/README.md)) | [031](031.md), [034](034.md), [038](038.md) | Essential architectural contract; custom VFS/source depth elective |

### Integrity, maintenance and defensive operations (5)

| Goal | Focus | Prerequisites | Track |
|---|---|---|---|
| [041](041.md) | Integrity checks and PRAGMA scope ([lesson](../lessons/041/README.md) · [01-check-valid-relationship.sql](../lessons/041/01-check-valid-relationship.sql) · [02-detect-orphan.sql](../lessons/041/02-detect-orphan.sql) · [03-misspelled-pragma.sql](../lessons/041/03-misspelled-pragma.sql)) | [020](020.md), [029](029.md) | Essential |
| [042](042.md) | Consistent backup and independent reopen ([lesson](../lessons/042/README.md) · [setup](../lessons/042/setup.sql) · [01-read-tokens.sql](../lessons/042/01-read-tokens.sql) · [02-check-copy-integrity.sql](../lessons/042/02-check-copy-integrity.sql) · [03-add-elm-to-source.sql](../lessons/042/03-add-elm-to-source.sql)) | [031](031.md), [038](038.md), [041](041.md) | Essential backup concept; file execution gated |
| [043](043.md) | VACUUM as a bounded database rewrite ([lesson](../lessons/043/README.md)) | [029](029.md), [041](041.md), [017](017.md) | Reviewed documentary contract, execution parked |
| [044](044.md) | ATTACH changes the database boundary ([lesson](../lessons/044/README.md) · [setup](../lessons/044/setup.sql) · [01-read-main.sql](../lessons/044/01-read-main.sql) · [02-rollback-across-schemas.sql](../lessons/044/02-rollback-across-schemas.sql) · [03-read-after-detach.sql](../lessons/044/03-read-after-detach.sql)) | [010](010.md), [017](017.md), [031](031.md) | Essential boundary contract; bounded memory demonstration |
| [045](045.md) | Defensive connection policy and bounded execution ([lesson](../lessons/045/README.md)) | [038](038.md), [041](041.md), [044](044.md) | Essential conceptual contract; executable callbacks elective |

## Dependency path through native core

A main spine, with the additional prerequisite branches below, is:

`001 → 002 → 003 → 004 → 006 → 007 → 008 → 010 → 011 → 012`

Schema and transaction branch:

`006 + 008 → 013 → 014 → 015 → 017 → 018 → 019`

`013 + 015 → 016` covers allocation independently. `014 + 017 → 020` establishes FK activation/deferred enforcement. Query composition branches from `011 + 015 → 022`, then `022 + 019 → 023`; `017 + 022 + 020 → 024`. Compound queries `008 → 009` join `011` at `027`; aggregation `012 + 008 → 028` supplies windows. Scalar functions `004 → 005` form a short independent branch.

File/planner/native spine:

`013 + 017 → 029 → 030 → 031`

`010 + 014 + 029 → 032 → 033`; `017 + 029 + 032 → 034`.

`001 + 015 + 017 → 038`; `031 + 034 + 038 → 040`.

`020 + 029 → 041`; `031 + 038 + 041 → 042`; `029 + 041 + 017 → 043`; `010 + 017 + 031 → 044`; `038 + 041 + 044 → 045`.

These are dependency joins: **all** listed inputs are needed; an arrow does not erase branches. VDBE (034), VFS (040), and defensive operations (045) provide advanced core endpoints. Conditional syntax and modules branch without reconnecting as mandatory gates: `019 → 021`, `014 + 007 → 025`, `014 + 015 → 026`, `011 + 003 + 006 → 035`, `010 + 032 → 036/037`, and `034 + 038 → 039`.

## Capability and safety gates

- All CLI execution: independently verified native binary, version, startup isolation and owned input. The source-supported POSIX candidate is `-init /dev/null`; Apple/vendor-specific verification remains pending. See the precise [startup gate](CONVENTIONS.md#runtime-and-startup-gate).
- Conditional syntax: UPSERT 3.24.0, RETURNING 3.35.0; WITHOUT ROWID 3.8.2, generated columns 3.31.0, STRICT 3.37.0; CTE 3.8.3, windows 3.25.0; partial indexes 3.8.0 and expression indexes 3.9.0. Actual build support still matters.
- Foreign keys require readback and enforcement evidence, not a declaration or version alone. JSON/FTS5/R*Tree use narrow in-memory capability probes only after execution authorization. No JSONB dependency, new aggregate ORDER BY syntax, or modern PRAGMA optimize assumptions.
- Persistent files, two-session concurrency, backup, VACUUM and attachments are explicitly bounded by their own contracts. VACUUM also needs verified temporary-directory confinement and free space. The memory-only ATTACH demonstration grants no external path access.
- Native callbacks/extensions/VFS code execution and toolchain setup are elective and require their own exact procedure. Documentary acceptance is labeled as such. No hidden worker, service, credential or parent-workspace prerequisite exists.

## Completion and hard stops

For each future execution, record exact input/version, prior predictions, actual stdout/stderr/status or API return codes, state checks and cleanup separately. Independent review compares the full contract, including meaningful negative cases. Unexpected results, unavailable capability, uncertain ownership or safety gates park the affected goal. Successful EXPLAIN, mock output or an in-memory query cannot establish durable behavior.

Each canonical goal links its lesson and states its prerequisites, expected evidence and limits. See the [operators guide](../OPERATORS-GUIDE.md)
for the native input routes and qualification. Documentary grades describe
source-reviewed contracts. Execution, owner acceptance and retirement of
historical source are separate decisions.
