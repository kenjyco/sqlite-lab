# SQLite goal specifications

This is the complete authored specification set: **45 goals**. Goals 001–037, 041–042 and 044 have independently verified **HOST-BINDING FALLBACK** lessons through Python, linked from the [goal index](#goal-index). CLI-specific criteria remain unverified. Goals 038–040 and 045 have independently reviewed **DOCUMENTARY** native API, architecture and defensive-policy contracts; optional executable traces are not run. Goal 043 has a reviewed documentary maintenance fallback; VACUUM execution is **parked** because actual temporary-file containment is unverified. The bounded implementation sequence ends at Goal 045; these evidence classes do not establish full CLI or runtime verification of all 45 goals. Read [execution and evidence conventions](CONVENTIONS.md) before any goal. The [learner introduction](../README.md) and [context entrypoint](../.context/README.md) provide orientation. Specifications alone do not authorize execution, staging or commits.

Each numbered goal contains an outcome, actual conceptual prerequisites, version/build gates, exact commands or an inspectable API contract, baseline/variation/boundary predictions, evidence requirements, resource/cleanup limits and a natural stop. Related statements share a connection; separate goals never inherit a database. All predictions remain unverified until separately accepted execution or documentary review.

- [Goal 038 documentary lesson](../lessons/038/README.md) — native prepared-statement lifecycle; source-backed contract accepted, executable trace not run.

- [Goal 039 documentary lesson](../lessons/039/README.md) — native extension dispatch and ownership; no callback or loading execution.

- [Goal 040 documentary lesson](../lessons/040/README.md) — VFS responsibilities, threading and durability limits; no new runtime or fault tests.

- [Goal 041 host-binding lesson](../lessons/041/README.md) — integrity versus foreign-key checks and silent PRAGMA no-op; engine results verified, CLI criteria pending.

- [Goal 042 host-binding lesson](../lessons/042/README.md) — bounded backup, independent reopen and destination failure; owned-file cleanup verified, CLI criteria pending.

- [Goal 043 documentary fallback](../lessons/043/README.md) — VACUUM maintenance contract reviewed; execution parked at the temporary-file containment gate.

- [Goal 044 host-binding lesson](../lessons/044/README.md) — memory-only attachment, rollback and detached-name failure; engine results verified, CLI criteria pending.

- [Goal 045 documentary lesson](../lessons/045/README.md) — defensive policy, authorization and bounded-execution contracts; no native callbacks or SQL workload executed.

## Tracks and dependency rules

**Essential** means native SQLite concepts. Some essential goals have gated runtime or a documentary contract: API, VFS and defensive reasoning do not require writing C. **Conditional core** syntax extends the course where the runtime supports it. **Elective** modules and native code traces never gate the essential path. The 3.43.2 target is a compatibility baseline, not a claim that any particular installation enables all modules. No post-3.43.2 syntax is required.

The ordered index is a topological reading order, not a requirement to finish every lower number. Follow only each goal's listed prerequisites. In particular, 021, 025–026 and 035–037 do not gate file/planner/API core; 039 is elective. Features unavailable on an existing runtime remain explicitly parked without installation or fabricated output.

## Goal index

### Opening observations and scalar semantics (7)

| Goal | Focus | Prerequisites | Track |
|---|---|---|---|
| [001](001.md) | One statement and one result ([lesson](../lessons/001/README.md)) | Startup gate only | Essential |
| [002](002.md) | Two rows, projection, filtering and order ([lesson](../lessons/002/README.md)) | [001](001.md) | Essential |
| [003](003.md) | NULL and three-valued predicates ([lesson](../lessons/003/README.md)) | [002](002.md) | Essential |
| [004](004.md) | Arithmetic and explicit conversion ([lesson](../lessons/004/README.md)) | [003](003.md) | Essential |
| [005](005.md) | Scalar functions and fixed date inputs ([lesson](../lessons/005/README.md)) | [004](004.md) | Essential |
| [006](006.md) | Storage classes and column affinity ([lesson](../lessons/006/README.md)) | [004](004.md) | Essential |
| [007](007.md) | Affinity in comparisons and collations ([lesson](../lessons/007/README.md)) | [006](006.md), [003](003.md) | Essential |

### Relational query construction (5)

| Goal | Focus | Prerequisites | Track |
|---|---|---|---|
| [008](008.md) | Row sources, distinctness and limiting ([lesson](../lessons/008/README.md)) | [002](002.md), [007](007.md) | Essential |
| [009](009.md) | Compound query multiplicity ([lesson](../lessons/009/README.md)) | [008](008.md) | Essential |
| [010](010.md) | Join cardinality and outer-row filtering ([lesson](../lessons/010/README.md)) | [008](008.md), [003](003.md) | Essential |
| [011](011.md) | Scalar and correlated subqueries ([lesson](../lessons/011/README.md)) | [010](010.md) | Essential |
| [012](012.md) | Aggregation and group boundaries ([lesson](../lessons/012/README.md)) | [011](011.md), [003](003.md) | Essential |

### Schema, data changes and transactions (9)

| Goal | Focus | Prerequisites | Track |
|---|---|---|---|
| [013](013.md) | Schema catalog and row identity ([lesson](../lessons/013/README.md)) | [006](006.md), [008](008.md) | Essential |
| [014](014.md) | Constraint truth and uniqueness ([lesson](../lessons/014/README.md)) | [013](013.md), [003](003.md) | Essential |
| [015](015.md) | Data changes and surviving rows ([lesson](../lessons/015/README.md)) | [014](014.md) | Essential |
| [016](016.md) | Rowid allocation and AUTOINCREMENT ([lesson](../lessons/016/README.md)) | [013](013.md), [015](015.md) | Essential |
| [017](017.md) | Explicit transactions and statement errors ([lesson](../lessons/017/README.md)) | [015](015.md) | Essential |
| [018](018.md) | Savepoint rollback and release ([lesson](../lessons/018/README.md)) | [017](017.md) | Essential |
| [019](019.md) | Conflict actions and rollback scope ([lesson](../lessons/019/README.md)) | [017](017.md), [018](018.md) | Essential |
| [020](020.md) | Foreign-key activation and deferred enforcement ([lesson](../lessons/020/README.md)) | [014](014.md), [017](017.md) | Essential |
| [021](021.md) | UPSERT and returned change values ([lesson](../lessons/021/README.md)) | [019](019.md) | Conditional core syntax; optional to the essential path |

### Native SQL composition (7)

| Goal | Focus | Prerequisites | Track |
|---|---|---|---|
| [022](022.md) | Views as stored queries ([lesson](../lessons/022/README.md)) | [011](011.md), [015](015.md) | Essential |
| [023](023.md) | Trigger side effects and rejection ([lesson](../lessons/023/README.md)) | [022](022.md), [019](019.md) | Essential |
| [024](024.md) | Transactional schema evolution ([lesson](../lessons/024/README.md)) | [017](017.md), [022](022.md), [020](020.md) | Essential |
| [025](025.md) | STRICT and WITHOUT ROWID table contracts ([lesson](../lessons/025/README.md)) | [014](014.md), [007](007.md) | Conditional core |
| [026](026.md) | Generated values and schema restrictions ([lesson](../lessons/026/README.md)) | [014](014.md), [015](015.md) | Conditional core |
| [027](027.md) | CTEs and bounded recursion ([lesson](../lessons/027/README.md)) | [011](011.md), [009](009.md) | Essential |
| [028](028.md) | Window frames and peers ([lesson](../lessons/028/README.md)) | [012](012.md), [008](008.md) | Essential |

### Files, concurrency, planning and internals (6)

| Goal | Focus | Prerequisites | Track |
|---|---|---|---|
| [029](029.md) | Persistence, pages and the pager boundary ([lesson](../lessons/029/README.md)) | [013](013.md), [017](017.md) | Essential |
| [030](030.md) | Rollback-journal locking and transaction modes ([lesson](../lessons/030/README.md)) | [029](029.md), [017](017.md) | Essential |
| [031](031.md) | WAL snapshots and checkpoint boundaries ([lesson](../lessons/031/README.md)) | [030](030.md) | Essential, filesystem/build gated |
| [032](032.md) | Indexes as access paths and constraints ([lesson](../lessons/032/README.md)) | [010](010.md), [014](014.md), [029](029.md) | Essential |
| [033](033.md) | Index eligibility and statistics ([lesson](../lessons/033/README.md)) | [032](032.md) | Essential reasoning; feature-gated syntax |
| [034](034.md) | VDBE programs and engine layers ([lesson](../lessons/034/README.md)) | [017](017.md), [029](029.md), [032](032.md) | Essential |

### Conditional native modules (3)

| Goal | Focus | Prerequisites | Track |
|---|---|---|---|
| [035](035.md) | JSON text and SQL values ([lesson](../lessons/035/README.md)) | [011](011.md), [003](003.md), [006](006.md) | Conditional native branch |
| [036](036.md) | FTS5 token matching ([lesson](../lessons/036/README.md)) | [010](010.md), [032](032.md) | Elective, conditional module |
| [037](037.md) | R*Tree spatial bounds ([lesson](../lessons/037/README.md)) | [010](010.md), [032](032.md) | Elective, conditional module |

### Native APIs and host boundaries (3)

| Goal | Focus | Prerequisites | Track |
|---|---|---|---|
| [038](038.md) | Prepared statement and native API lifetime | [001](001.md), [015](015.md), [017](017.md) | Essential conceptual contract; executable host trace elective |
| [039](039.md) | Native extensibility crosses into host code | [034](034.md), [038](038.md) | Elective contract study; no extension execution required |
| [040](040.md) | VFS and the limits of durability evidence | [031](031.md), [034](034.md), [038](038.md) | Essential architectural contract; custom VFS/source depth elective |

### Integrity, maintenance and defensive operations (5)

| Goal | Focus | Prerequisites | Track |
|---|---|---|---|
| [041](041.md) | Integrity checks and PRAGMA scope | [020](020.md), [029](029.md) | Essential |
| [042](042.md) | Consistent backup and independent reopen | [031](031.md), [038](038.md), [041](041.md) | Essential backup concept; file execution gated |
| [043](043.md) | VACUUM as a bounded database rewrite | [029](029.md), [041](041.md), [017](017.md) | Essential maintenance contract; execution explicitly file/resource gated |
| [044](044.md) | ATTACH changes the database boundary | [010](010.md), [017](017.md), [031](031.md) | Essential boundary contract; bounded memory demonstration |
| [045](045.md) | Defensive connection policy and bounded execution | [038](038.md), [041](041.md), [044](044.md) | Essential conceptual contract; executable callbacks elective |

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

The opening pilot consists of [001](001.md) and [002](002.md) only. A bounded pilot execution does not include 003. This specification set stops at review; teaching chapters, host operators guidance, general frameworks and additional coverage are separate work. The accepted fallbacks linked above have verified host-binding evidence; their original CLI contracts are not fully verified. No package manifest, database or test harness is supplied here.
