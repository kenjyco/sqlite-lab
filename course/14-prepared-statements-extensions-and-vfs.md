# 14 — Prepared statements, extensions and VFS

[Course index](README.md) · Previous optional branch: [JSON, FTS5 and R*Tree](13-json-fts5-and-rtree.md) · Next: [Integrity, backup and VACUUM](15-integrity-backup-and-vacuum.md)

A SQL statement is not a connection, a result pointer is not an owned string,
and a successful storage call is not independent proof of physical persistence.
These distinctions become explicit in SQLite's native API. Learning the contracts
does not require implementing a wrapper or writing C: track who owns each
resource, what operation changes its state, and what the caller must check.

This chapter is **documentary throughout**. Goals 038–040 supply source-backed
contracts targeting SQLite **3.43.2**, not executed C traces. No native calls,
callbacks, extension loads, custom VFS, threads or fault tests ran. Numeric codes
below are predicted SQLite return codes, not observed process statuses.
The linked version-matched `sqlite.h.in` is header input, not an installed
header or evidence of the loaded runtime.

Prepared-statement reasoning (038) needs results, surviving DML state and
transactions (001, 015, 017). Extension study (039) is elective and additionally
needs VDBE orientation (034). VFS study (040) joins WAL, engine layers and native
lifetimes (031, 034, 038); extension execution and Chapter 13 are not prerequisites.

## Preparation creates a program; binding supplies values

Goal 038's exact baseline is API notation, **not a complete runnable C program**:

| Ordered call | Documentary return and resource state |
|---|---|
| `sqlite3_open_v2(":memory:", &db, SQLITE_OPEN_READWRITE \| SQLITE_OPEN_CREATE, NULL)` | OK (0); one owned connection; extension loading remains disabled |
| `sqlite3_prepare_v2(db, "SELECT ?1;", -1, &stmt, &tail)` | OK; one owned statement, prepared but not run; slot 1 initially NULL; tail points to the terminating NUL, with no extra SQL |
| `sqlite3_bind_text(stmt, 1, "O'Reilly", -1, SQLITE_TRANSIENT)` | OK; slot 1 becomes TEXT; TRANSIENT copies bytes before return |
| `sqlite3_step(stmt)` | ROW (100); column 0 is TEXT `O'Reilly`, readable while this row is current |
| `sqlite3_step(stmt)` | DONE (101); exhausted, not an error; previous row pointer no longer usable |
| `sqlite3_reset(stmt)` | OK after this successful execution; ready to run again, with TEXT binding retained |

The apostrophe is data supplied to a parameter slot, not a quote to insert into
SQL source. Binding does not rewrite the prepared SQL grammar. It also does not
run the statement. That separation is useful for both reuse and SQL/data safety,
without granting any authority to access a particular table or function.

While ROW is current, column type and value accessors expose a result. The
pointer from `sqlite3_column_text` is **borrowed SQLite-owned memory**, not a
new allocation for the caller to free. Read or copy it before another step,
reset or finalize; representation conversions can invalidate pointers too.
A host language may copy results into its own objects, but its behavior is not
a direct observation of these C pointer lifetimes.

## Reset, clear and finalize change different state

The reset statement is reusable without a rebind; the contract predicts the
same O'Reilly value if executed again. That replay did not occur. Goal 038's
documented variation instead binds integer 7, steps to ROW then DONE,
resets, clears bindings, and steps to ROW then DONE again. The first ROW is
INTEGER 7; after `sqlite3_clear_bindings(stmt)` the second is SQL NULL, not
text `"NULL"` and not an empty result. Finally it finalizes the statement once
and closes the connection.

These operations have sharply different responsibilities:

- **reset** rewinds execution and retains bindings. It can return a previous
  execution error **while still resetting**.
- **clear_bindings** changes every parameter to NULL. It neither rewinds
  execution nor destroys the program.
- **finalize** destroys the statement, including when its return reports an
  earlier evaluation error. Never finalize that pointer a second time.

None is a general SQL ROLLBACK. Explicit transaction state belongs to the
connection: `sqlite3_get_autocommit` is the documented check when an error might
have changed it. The constant SELECT baseline has no explicit BEGIN and keeps
autocommit on. Finishing a statement and finishing an explicit transaction are
not interchangeable operations.

## Error phase determines what was acquired

Binding slot 2 of the one-slot program predicts **SQLITE_RANGE (25)**. Check it
before stepping; otherwise the caller may execute with an unintended old or
NULL value. Preparing `SELECT * FROM ?1;` instead predicts **SQLITE_ERROR (1)**
and a NULL output statement pointer: a value parameter cannot replace a table
name. If an identifier must vary, it needs separately allowlisted SQL construction,
not a bind slot.

The UNIQUE branch prepares, steps and finalizes two separate setup statements:
`CREATE TABLE names(v TEXT UNIQUE);` and `INSERT INTO names VALUES('a');`.
It then prepares `INSERT INTO names VALUES(?1);`, binds text a and steps.
The constraint fails at **step**, predicting primary 19 and extended UNIQUE
2067 if enabled/read. Default ABORT rejects the duplicate while the earlier
completed insertion survives; count one is a deduction, not an executed count
query. Capture error phase/code/message before another API can overwrite them,
then reset or finalize under the ownership contract. A failed step has not
released its owned statement.

Closing with a statement outstanding can return **BUSY (5)** and leave the
connection alive. Release dependents, then check close again. Even a failed open
can return a non-NULL handle requiring diagnostic capture and closure; allocation
failure can leave NULL. Resource handling must branch on what was acquired,
not merely on whether the last call succeeded. URI read-only opening also has
its own flags/configuration gate; it does not make an unknown database trusted.
No file is opened by this contract study.

## SQL names can dispatch into host code

Goal 039 uses a hypothetical registered scalar `twice`. Under its explicit
application policy, `SELECT twice(3);` predicts INTEGER 6 and changing only the
argument to 4 predicts INTEGER 8. The callback accepts only SQL INTEGER values
in **−4611686018427387904 through 4611686018427387903**, inclusive, so doubling
fits signed 64-bit INTEGER. TEXT, even numeric-looking text, is rejected rather
than implicitly accepted through an integer conversion.

For `SELECT twice('bad');`, successful registration leads to a callback-defined
execution error through `sqlite3_result_error`. Without registration, the same
SQL fails name resolution during preparation: no callback ran and no input
policy was reached. These values and errors are predictions; no callback code
or native executable is supplied.

Other extension points cross the same SQL/host boundary in different ways:

| Mechanism | Responsibility and meaningful boundary |
|---|---|
| Scalar function | Supplies a SQL value or reports an error. DETERMINISTIC asserts repeatability, not purity or confinement. DIRECTONLY restricts schema-controlled invocation; INNOCUOUS is a safety assertion requiring audit, not an engine sandbox test. |
| Collation | Supplies a consistent negative/zero/positive comparison result, not an ordinary error-code channel. Changing its ordering changes dependent index assumptions; no indexed collation is replaced here. |
| Virtual table | `xBestIndex` advertises constraints and cost; `xFilter`, `xNext`, `xColumn` and `xEof` provide scan behavior. Planning success is not safe execution or external-source consistency. Planning too can invoke host effects. |
| Loadable extension | Permission, library resolution and a compatible initialization entrypoint cross into native code. A registered SQL name does not prove dynamic loading occurred or is enabled. |
| Session/changeset | Captures eligible logical changes, not schema and all unchanged data. It is neither a whole-database backup nor an automatic replication/conflict policy. Build support is conditional and untested here. |

The session contract concerns eligible ordinary tables with declared primary
keys; tables without them are ignored and rows with NULL primary-key components
are not recorded. A changeset needs its own transport and conflict decisions.
Documentary API availability does not establish installed session support.

“Allow loading because input is SELECT-only” is therefore the wrong boundary.
SELECT can invoke functions, collations and modules with filesystem effects;
SQL `load_extension` can initialize native code. Loading remains disabled here.
The documented API-only loading permission differs from enabling both the C
loader and SQL loader, but even API-only loading requires trusted code and is
not sandboxing. No enabling call or loading command is part of this chapter.

## Callback ownership lasts beyond one statement

Keep callback state **and its executable code** valid until no further calls
can occur. The registration APIs have deliberately asymmetric failure rules:

- `sqlite3_create_function_v2` invokes supplied `xDestroy` on registration
  failure as well as replacement/deletion or connection closure. Do not free
  the same context again.
- `sqlite3_create_collation_v2` does **not** invoke `xDestroy` on registration
  failure; the caller must dispose of that failed context. Copying the scalar
  rule would leak it or mismanage ownership.
- Plain `sqlite3_create_module` has no automatic client-data destructor; v2
  provides one, including for failed registration. Module definitions must
  remain valid while used. Virtual-table cursors and instances have separate
  `xClose`, `xDisconnect` and `xDestroy` responsibilities.
- An allocated loader error message uses `sqlite3_free`, not an invented manual
  library unload step. A session object must be deleted before its connection
  closes; generated changeset buffers and optional iterators have separate
  release and input-buffer lifetime obligations.

This is why a single generic “free everything after execute” rule is unsafe.
Finish statements, release dependent resources according to their particular
contracts, and check connection closure. Nothing was allocated or released at
runtime in these documentary lessons.

## VFS opens; per-file I/O methods read, write, sync and lock

Below SQL and the VDBE, B-tree code organizes records into pages and the pager
manages transactional page protection. The host boundary has two method owners:
`xOpen` belongs to **sqlite3_vfs**. It initializes a **sqlite3_file**, whose
`pMethods` points to **sqlite3_io_methods**. That per-file table owns `xRead`,
`xWrite`, `xSync`, `xLock` and `xUnlock`. Calling all of these VFS structure
fields would conceal a real interface distinction.

The 3.43.2 per-file interface version 1 contains core I/O methods; version 2
adds shared-memory mapping/locking/barrier/unmapping; version 3 adds xFetch and
xUnfetch. These `iVersion` values are interface revisions, **not SQLite release
numbers**. sqlite3_vfs has a separate iVersion. Declarations alone prove neither
that a deployed VFS implements usable shared memory nor that any I/O succeeded.

Goal 040 changes rollback journaling to WAL in a responsibility comparison:

| Boundary | Rollback-journal contract | WAL contract |
|---|---|---|
| Page protection | Preserve needed original page contents in the journal; required journal synchronization precedes overwriting protected main-file pages | Append changed pages and commit records to the log; readers retain end-mark snapshots |
| Coordination | Host locks support reader/writer exclusion and commit transitions | Still one writer; shared-memory methods coordinate the WAL index and reader/checkpoint state |
| Transfer and persistence | Configured flush/order protocol depends on honest host services | Checkpoint transfers eligible committed pages; sync ordering protects transfer and safe log reuse; exact requirements depend on configuration |

This is not an exact syscall trace. A lying xSync invalidates the relevant
persistence premise; ignored locks invalidate exclusion assumptions. No exact
lost-row or corruption result follows without a separately designed fault test.
Returned **IOERR (10)** or **FULL (13)** is instead an operational error the
caller can detect: capture it, determine transaction state and release resources,
not repair SQL spelling or blindly repeat writes.

[Chapter 11](11-persistence-locking-and-wal.md) supplies bounded prior clean
reopen and two-process observations, not VFS instrumentation. Clean persistence
is not power-loss survival; a successful COMMIT does not independently measure
device flush honesty. Normal shared-memory WAL needs supported local storage and
participants on one host; arbitrary VFS/network-filesystem compatibility is
not promised, nor are later WAL fixes attributed to 3.43.2.

Thread mutexes are another separate contract. Single-thread mode omits mutex
protection; multi-thread mode permits different connections but not simultaneous
use of one connection or its derived objects; serialized mode serializes object
calls. None creates extra writer slots or makes an application's multi-call
transaction operation indivisible. `sqlite3_threadsafe()` reports the compile-time
setting, not subsequent runtime/per-connection choices. No threads ran here.

## Reasoning checkpoint and reading route

Track three lifetimes: copied parameter bytes, the owned statement and a borrowed
result pointer. Which survive reset? Why can finalize report an error yet forbid
a second finalize? Then compare two false assurances: DETERMINISTIC does not
prove host purity, and successful xSync does not independently prove honest
media persistence. Each is a promise made at a boundary, not a sandbox or fault
test supplied by the caller.

Read the full documentary tables and the
[documentation conventions](../goals/CONVENTIONS.md#documentation-contracts).
There are no replay commands or native build requirements here. Optional native
traces need their own bounded procedure, matching headers and loaded-library
identity, not a Python stand-in. SQLite's existing prepare/bind/step and storage
interfaces are the native mechanisms; no new wrapper or custom VFS is needed
to understand their contracts.

| Study | Complete documentary lesson | Original specification |
|---|---|---|
| 038 — statement lifetime | [Lesson](../lessons/038/README.md) | [Goal 038](../goals/038.md) |
| 039 — elective extension contracts | [Lesson](../lessons/039/README.md) | [Goal 039](../goals/039.md) |
| 040 — VFS responsibilities | [Lesson](../lessons/040/README.md) | [Goal 040](../goals/040.md) |

Official background: [prepare](https://www.sqlite.org/c3ref/prepare.html),
[bind](https://www.sqlite.org/c3ref/bind_blob.html),
[reset](https://www.sqlite.org/c3ref/reset.html),
[application functions](https://www.sqlite.org/appfunc.html),
[collations](https://www.sqlite.org/c3ref/create_collation.html),
[virtual tables](https://www.sqlite.org/vtab.html),
[VFS](https://www.sqlite.org/vfs.html),
[I/O methods](https://www.sqlite.org/c3ref/io_methods.html),
[atomic commit](https://www.sqlite.org/atomiccommit.html) and
[threading](https://www.sqlite.org/threadsafe.html).
The [3.43.2 header input](https://raw.githubusercontent.com/sqlite/sqlite/version-3.43.2/src/sqlite.h.in)
anchors version applicability; live manuals may include newer interfaces.

**Takeaway:** follow ownership, execution state and trust through each interface
instead of inferring them from SQL text alone. Next,
[integrity, backup and VACUUM](15-integrity-backup-and-vacuum.md) separates three
operations that answer very different questions about a database.
