# VFS and the limits of durability evidence

Follow the pager’s requests through the VFS and per-file methods.

SQLite relies on host storage and locking services. This contract study maps
rollback-journal and WAL responsibilities across that boundary and explains
why a successful commit or clean reopen cannot prove power-loss survival.

**Documentary · SQLite storage interfaces.** Follow a rollback-journal commit
through the responsibility matrix, then predict which work moves to the log
and checkpoint in WAL. Read the official references and note their access dates
and version applicability as you fill in the matrix on paper. See the guide’s
[Documentation contracts](../../OPERATORS-GUIDE.md#documentation-contracts).
Prerequisites: [WAL snapshots and checkpoint boundaries](../031/README.md),
[VDBE programs and engine layers](../034/README.md), and
[Prepared statement and native API lifetime](../038/README.md).

Target: **SQLite 3.43.2**. This lesson reasons about responsibilities, not an
exact syscall sequence. No SQL, native API call, VFS registration, thread,
compiler or fault test is run here. No database files or handles are created;
there is no runtime cleanup. All new runtime behavior is **NOT RUN**.
Documentary review is not verification of a production VFS or storage device.

## Initial predictions — preserved separately from review

- SQL/VDBE requests changes; B-tree code organizes records into pages; the pager
  manages transactional page protection and the journal/locking protocol.
  VFS services bridge that protocol to host storage and locks.
- In the rollback baseline, original pages needed for recovery receive journal
  protection, with required synchronization before protected main-file pages
  are overwritten. Correctness depends on the host honoring the promises used
  by that protocol.
- Changing only the journal mechanism to WAL moves changed pages and commit
  records into the log. Readers retain snapshots; checkpointing transfers
  eligible committed content to the main file under coordination and ordering
  constraints. A successful commit need not mean that content is already in
  the main file.
- An xSync that falsely reports persistence, or a VFS that ignores locks,
  invalidates the corresponding durability or concurrency assumption. No exact
  loss or corruption outcome is predicted.
- Returned I/O or full-storage errors require caller error handling, not a SQL
  syntax repair. Thread serialization is distinct from database writer locking.
- Clean reopen and bounded lock/snapshot experiments do not independently prove
  power-loss survival, physical flush honesty or arbitrary VFS correctness.

These are initial documentary predictions, not measured outcomes. The reviewer-checked
matrix below supplies their source basis and explicitly limits prior evidence.

## Sources and version applicability

Use these official references at the indicated claim boundaries:

- [Architecture](https://www.sqlite.org/arch.html): SQL/VDBE, B-tree, pager and
  OS-interface responsibilities.
- [VFS](https://www.sqlite.org/vfs.html): host abstraction and the separation of
  `sqlite3_vfs`, `sqlite3_file` and `sqlite3_io_methods`.
- [I/O methods](https://www.sqlite.org/c3ref/io_methods.html): per-file methods,
  synchronization, locking and shared-memory interfaces.
- [Atomic commit](https://www.sqlite.org/atomiccommit.html): rollback-journal
  protocol, flush ordering and filesystem/hardware assumptions.
- [WAL](https://www.sqlite.org/wal.html): log commits, reader end marks,
  checkpoints and shared-memory/local-host requirements.
- [Threading](https://www.sqlite.org/threadsafe.html): thread modes and
  compile-time, start-time and connection-level choices.
- [Result codes](https://www.sqlite.org/rescode.html),
  [transaction errors](https://www.sqlite.org/lang_transaction.html#response_to_errors_within_a_transaction)
  and [autocommit state](https://www.sqlite.org/c3ref/get_autocommit.html):
  operational failures and transaction-state handling.
- Exact target
  [`version-3.43.2/src/sqlite.h.in`](https://raw.githubusercontent.com/sqlite/sqlite/version-3.43.2/src/sqlite.h.in):
  version-matched header **input**, not an installed generated header or a
  loaded-runtime capability report.

Live pages can describe newer releases. The basic contracts here concern
3.43.2; newer WAL bug-fix descriptions do **not** establish that 3.43.2 contains
those fixes. Official references were accessed and independently reviewed on **2026-11-17**,
including the exact target header input. No retrieval process status or native
runtime result is claimed.

### Two different method owners and two different version fields

`xOpen` belongs to **`sqlite3_vfs`**. It initializes a `sqlite3_file` whose
`pMethods` points to **`sqlite3_io_methods`**; that per-file table owns `xRead`,
`xWrite`, `xSync`, `xLock` and `xUnlock`. Do not describe all of them as fields
of one VFS structure. ([VFS](https://www.sqlite.org/vfs.html),
[I/O methods](https://www.sqlite.org/c3ref/io_methods.html).)

In the exact 3.43.2 header input, the `sqlite3_io_methods` declaration
groups the core I/O methods under interface version **1**,
`xShmMap`, `xShmLock`, `xShmBarrier`, `xShmUnmap` under version **2**, and
`xFetch`, `xUnfetch` under version **3**. `iVersion` is a structure-interface
revision, **not SQLite's release number**. `sqlite3_vfs` has its own separate
`iVersion`; its revision must not be substituted for the per-file method-table
revision. These declarations do not prove that an installed VFS implements
usable shared memory, optional mapping, or successful I/O.
([Target header input](https://raw.githubusercontent.com/sqlite/sqlite/version-3.43.2/src/sqlite.h.in),
[VFS](https://www.sqlite.org/vfs.html),
[I/O methods](https://www.sqlite.org/c3ref/io_methods.html).)

## Reviewer-checked responsibility matrix

Row labels distinguish **source contract**, **prior actual evidence** and
**untested assumption**. Source contract means documented responsibility, not
an observation of this host. Prior evidence is only the linked lesson's
bounded observation; it is not new execution here.

| Evidence label / boundary | Rollback-journal baseline | WAL variation | Source or evidence limit |
|---|---|---|---|
| **source contract — SQL/VDBE and B-tree** | VDBE executes requested changes through B-tree interfaces; B-tree code organizes records/pages. | Same logical responsibilities; changing journaling does not turn SQL into host I/O calls. | [Architecture](https://www.sqlite.org/arch.html); this is a role map, not every query's call trace. |
| **source contract — pager and recovery protection** | Pager manages page transactions, journal protection and locking protocol. Original page contents needed for rollback are journaled; required journal flush precedes overwriting protected main-file pages. | Changed pages go to WAL with a commit record rather than immediate main-file overwrite; readers use their snapshot/end mark. | [Architecture](https://www.sqlite.org/arch.html), [atomic commit](https://www.sqlite.org/atomiccommit.html), [WAL](https://www.sqlite.org/wal.html). Not one absolute syscall sequence for every configuration/build. |
| **source contract — host I/O and synchronization** | VFS opens files; per-file methods read/write/sync and lock/unlock. The host must honor the persistence, ordering and lock promises on which the pager relies. | The same host boundary applies to WAL writes and synchronization. Checkpoint ordering includes synchronizing WAL before database transfer and synchronizing the database before safe log reuse. | [VFS](https://www.sqlite.org/vfs.html), [I/O methods](https://www.sqlite.org/c3ref/io_methods.html), [atomic commit](https://www.sqlite.org/atomiccommit.html), [WAL](https://www.sqlite.org/wal.html). Actual sync requirements depend on configuration; a successful return is not independent media verification. |
| **source contract — concurrency and coordination** | The locking protocol coordinates readers and the single writer; readers can delay exclusive access needed for commit. | Readers can overlap a writer while retaining snapshots, but there is still only one writer. Shared-memory mapping/locking/barriers/unmapping support WAL-index coordination; checkpoint progress respects readers. | [Atomic commit](https://www.sqlite.org/atomiccommit.html), [WAL](https://www.sqlite.org/wal.html), [I/O methods](https://www.sqlite.org/c3ref/io_methods.html). Normal shared-memory WAL use requires supported local storage and participants on one host; arbitrary VFS/network-filesystem support is not promised. |
| **source contract — commit and checkpoint distinction** | Commit completes the configured rollback-journal protocol, whose guarantees depend on stated host assumptions. | Commit records the transaction in WAL; checkpoint transfers eligible pages to the main file. Copying a live main file alone can omit committed WAL content. | [Atomic commit](https://www.sqlite.org/atomiccommit.html), [WAL](https://www.sqlite.org/wal.html). Neither COMMIT success nor checkpoint success is an unperformed power-loss test. |
| **prior actual evidence — clean persistence** | [The clean-reopen experiment](../029/README.md#what-survived-and-what-the-pages-tell-you) observed DELETE/FULL readbacks and committed rows surviving clean close/reopen; rolled-back rows were absent. | That experiment used DELETE journaling. | Historical host-binding observation on 2026-11-17, Python 3.12.7 / SQLite 3.43.2. Scope is clean reopen. The linked lesson describes the current native route. |
| **prior actual evidence — bounded concurrency** | [The rollback-locking experiment](../030/README.md#interpret-the-three-lock-boundaries) observed two-process writer contention, reader-delayed COMMIT and EXCLUSIVE blocking a reader. | [The WAL experiment](../031/README.md#explain-the-two-errors-and-the-two-checkpoint-rows) observed old/new snapshots, blocked then completed FULL checkpoint, BUSY_SNAPSHOT and writer contention. | Historical host-binding observations on 2026-11-17, Python 3.12.7 / SQLite 3.43.2, in fixed acknowledged schedules. The linked lessons describe the current native routes. |
| **untested assumption — deployment services** | A particular deployed VFS/filesystem/device truthfully implements required sync, ordering and locks. | Additionally, that deployment supplies usable WAL shared-memory coordination and checkpoint services. | **NOT RUN**. Header declarations, prior toy observations and SQL success cannot certify a production stack. |

The [bytecode lesson](../034/README.md) supplies prior EXPLAIN/ordinary-result
distinctions, not disk-I/O traces. The [prepared-statement lesson](../038/README.md) supplies a
reviewed native lifetime contract, not executed C calls. Neither fills the
untested host-service row.

## Negative boundaries — hypothetical, not fault injection

| Evidence label / case | Predicted boundary | New runtime status |
|---|---|---|
| **source contract — lying xSync** | If success is reported without honoring required persistence, the relevant durability premise fails. No particular lost row, corruption pattern or recovery outcome follows without a separately designed fault test. | **NOT RUN** |
| **source contract — ignored locks** | If required locks are ignored, the protocol cannot rely on exclusion/coordination. Mutex-serialized calls do not repair dishonest filesystem locking. No exact corruption outcome is asserted. | **NOT RUN** |
| **source contract — returned error** | `SQLITE_IOERR` (10) and `SQLITE_FULL` (13) are operational failures, not syntax errors. Check the returned code and diagnostics; determine transaction state and handle rollback/resource release appropriately. Do not assume every error leaves the same state or blindly repeat writes. | **NOT RUN** |

Sources: [atomic-commit assumptions](https://www.sqlite.org/atomiccommit.html),
[I/O method obligations](https://www.sqlite.org/c3ref/io_methods.html),
[WAL coordination](https://www.sqlite.org/wal.html),
[result codes](https://www.sqlite.org/rescode.html),
[transaction error handling](https://www.sqlite.org/lang_transaction.html#response_to_errors_within_a_transaction),
[autocommit](https://www.sqlite.org/c3ref/get_autocommit.html).
A returned error is distinct from a false success that conceals an unmet promise.
Callers must check errors, resolve transaction state, finalize statements and
close connections as appropriate; this is not an automatic retry-loop recipe.

## Thread modes are another host contract

All rows below are **source contract**, from
[SQLite threading](https://www.sqlite.org/threadsafe.html), cross-checkable in
[the target header input](https://raw.githubusercontent.com/sqlite/sqlite/version-3.43.2/src/sqlite.h.in).
All thread execution is **NOT RUN**.

| Mode | Caller boundary |
|---|---|
| Single-thread | SQLite mutexes are disabled; do not use SQLite concurrently from multiple threads. |
| Multi-thread | Different connections can be used concurrently, but one connection or its derived objects (such as prepared statements) must not be used simultaneously by multiple threads. |
| Serialized | SQLite mutexes serialize calls on a connection and its derived objects; this is an object-call safety contract, not extra database writer slots. |

Mode selection can occur at compile time, start time and, where permitted,
per connection. A single-thread build cannot acquire omitted mutex support by
a later choice; start-time single-thread mode cannot be overridden by a
connection. `sqlite3_threadsafe()` returns the **compile-time** setting and does
not report later runtime or per-connection choices. Serialized object calls do
not imply transaction-level application operations are indivisible, and no
thread mode permits multiple simultaneous writers to one database.
([Threading](https://www.sqlite.org/threadsafe.html),
[WAL writer limit](https://www.sqlite.org/wal.html).)

## Actual review / execution status and hard stop

| Item | Status |
|---|---|
| Initial predictions and responsibility matrix | Historical documentary review on 2026-11-17 checked sources and evidence boundaries |
| Official source-access date and 3.43.2 applicability review | Official references accessed 2026-11-17; exact 3.43.2 header input checked |
| New rollback/WAL runtime, VFS instrumentation, sync/lock fault cases, error cases and thread cases | **NOT RUN** |
| Database/resource creation and runtime cleanup | Not applicable: no database files or handles created here; no cleanup performed |
| Production VFS/storage verification or power-loss evidence | Not established |

Independent review checked method ownership and interface versions against the
exact target header input, each source-backed responsibility, prior-evidence
limits, hypothetical failure and thread boundaries, source access and version
applicability. Documentary acceptance is separate
from runtime evidence; every new runtime case remains **NOT RUN**. Do not promote successful COMMIT, clean reopen or the fixed WAL
schedule into crash-proof or later-bug-fix evidence.

Custom VFS implementation, deeper source tracing,
crash recovery, fault injection and native thread experiments are optional,
separately bounded work, not prerequisites for this lesson. No runtime procedure
is provided here.

Next: [Integrity checks and PRAGMA scope](../041/README.md).

Course chapter · [Prepared statements, extensions and VFS](../../course/14-prepared-statements-extensions-and-vfs.md)
