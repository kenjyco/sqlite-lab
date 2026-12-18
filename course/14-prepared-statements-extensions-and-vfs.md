# 14 — Prepared statements, extensions and VFS

[Course index](README.md) · Previous optional branch: [JSON, FTS5 and R*Tree](13-json-fts5-and-rtree.md) · Next: [Integrity, backup and VACUUM](15-integrity-backup-and-vacuum.md)

How do statements, callbacks and storage services divide responsibility between
SQLite and its host? A SQL statement is not a connection, a result pointer is not an owned string,
and a successful storage call is not independent proof of physical persistence.
These distinctions become explicit in SQLite's native API. Learning the contracts
does not require implementing a wrapper or writing C: track who owns each
resource, what operation changes its state, and what the caller must check.

This chapter is **documentary throughout**. The three studies supply source-backed
contracts targeting SQLite **3.43.2**. No native calls,
callbacks, extension loads, custom VFS, threads or fault tests ran. Numeric codes
below are predicted SQLite return codes, not observed process statuses.
The linked version-matched `sqlite.h.in` is header input, not an installed
header or evidence of the loaded runtime.

Prepared-statement reasoning needs results, surviving DML state and
transactions. The elective extension study draws on statement lifetimes and
VDBE orientation. You can go straight from statements to VFS once you know
WAL and the engine layers. Reading those concepts is enough to start. You
can skip Chapter 13 and the extension study entirely.

The [statement](../lessons/038/README.md),
[extension](../lessons/039/README.md) and [VFS](../lessons/040/README.md) studies
contain the complete reviewed contract tables. Their source review dates from
2026-11-17; it established documentary applicability, not runtime availability.
There are no numbered SQL files or fixtures for these three lessons. Optional
execution requires a separately bounded procedure. See
[Documentation contracts](../OPERATORS-GUIDE.md#documentation-contracts) in
the guide for what to record in a source study.

## Preparation creates a program; binding supplies values

The [statement study's baseline](../lessons/038/README.md#callstate-table--documentary-contract)
is this exact six-call sequence, in API notation, **not a complete runnable C
program**. Assume successful allocation and ordinary successful operations.

```c
sqlite3_open_v2(":memory:", &db, SQLITE_OPEN_READWRITE | SQLITE_OPEN_CREATE, NULL);
sqlite3_prepare_v2(db, "SELECT ?1;", -1, &stmt, &tail);
sqlite3_bind_text(stmt, 1, "O'Reilly", -1, SQLITE_TRANSIENT);
sqlite3_step(stmt);
sqlite3_step(stmt);
sqlite3_reset(stmt);
```

**Reason first.** In `SELECT ?1;`, does the apostrophe in the bound value become
SQL syntax? At which call does a row become available? Which resources and
values should still exist after the last call? Separate a connection, a program,
input bytes and a borrowed result pointer before checking the contract.
Before you read the table, predict where execution stands, what slot 1 holds,
and whether you can access borrowed text just after each of calls 4, 5 and 6.

**Verified documentary contract — not runtime output:**

| Ordered call | Documentary return and resource state |
|---|---|
| `sqlite3_open_v2(":memory:", &db, SQLITE_OPEN_READWRITE \| SQLITE_OPEN_CREATE, NULL)` | OK (0); one owned connection; extension loading remains disabled |
| `sqlite3_prepare_v2(db, "SELECT ?1;", -1, &stmt, &tail)` | OK; one owned statement, prepared but not run; slot 1 initially NULL; tail points to the terminating NUL, with no extra SQL |
| `sqlite3_bind_text(stmt, 1, "O'Reilly", -1, SQLITE_TRANSIENT)` | OK; slot 1 becomes TEXT; TRANSIENT copies bytes before return |
| `sqlite3_step(stmt)` | ROW (100); column 0 is TEXT `O'Reilly`, readable while this row is current |
| `sqlite3_step(stmt)` | DONE (101); exhausted, not an error; previous row pointer no longer usable |
| `sqlite3_reset(stmt)` | OK after this successful execution; ready to run again, with TEXT binding retained |

[Prepare](https://www.sqlite.org/c3ref/prepare.html),
[bind](https://www.sqlite.org/c3ref/bind_blob.html) and
[step](https://www.sqlite.org/c3ref/step.html) specify these transitions.
Numeric 0, 100 and 101 are API return codes; no process was launched.

`SQLITE_TRANSIENT` leaves the original input buffer with the caller and
gives SQLite its own copy. `SQLITE_STATIC` requires the caller to keep
the buffer valid until the parameter is rebound or the statement is
finalized. With an application-supplied destructor, SQLite calls it
when done with the input, including a failed bind except when the input
pointer is NULL or the length is negative.

The apostrophe is data supplied to a parameter slot, not a quote to insert into
SQL source. Binding does not rewrite the prepared SQL grammar. It also does not
run the statement. That separation is useful for both reuse and SQL/data safety,
without granting any authority to access a particular table or function.

While ROW is current, column type and value accessors expose a result. The
pointer from `sqlite3_column_text` is **borrowed SQLite-owned memory**, not a
new allocation for the caller to free. Read or copy it before another step,
reset or finalize; representation conversions can invalidate pointers too.
A host language may copy results into its own objects, but its behavior is not
a direct observation of these C pointer lifetimes. The
[column-value contract](https://www.sqlite.org/c3ref/column_blob.html) defines
the borrowed pointer boundary.

## Reset, clear and finalize change different state

**Reason first.** If the reset statement is stepped without rebinding, which
value should survive? In the documented variation, which operation changes the
value, which changes execution state, and which destroys a resource?

Review **calls 1–6** using the worked example above. Start with no handles.
At calls 4, 5 and 6, check the execution position, slot 1 and the borrowed
text against your earlier predictions.

Now predict **calls 7–15** one at a time. On paper or in the trace,
follow the connection, the statement and the current row separately.
After each call, ask what you can still read and what you still own.
Continue directly from call 6. The question about stepping without
rebinding is a thought experiment outside this sequence.

<!-- interactive:sqlite.statement-lifetime.primary -->

The unchanged-binding replay predicts TEXT `O'Reilly` but is **not an inserted
call** in the original sequence. The controlled variation instead continues
from baseline call 6, exactly as shown in the
[full variation table](../lessons/038/README.md#controlled-variation-and-successful-release).
All rows below are documentary contracts, not observed native calls:

| Ordered call | Predicted return, value and ownership |
|---|---|
| `sqlite3_bind_int(stmt,1,7)` | OK; slot 1 is INTEGER 7; connection and statement remain owned |
| `sqlite3_step(stmt)` | ROW; column 0 is INTEGER 7; read/copy its result while current |
| `sqlite3_step(stmt)` | DONE; earlier row is no longer current; binding remains |
| `sqlite3_reset(stmt)` | OK after this successful run; program rewound; INTEGER binding retained |
| `sqlite3_clear_bindings(stmt)` | OK; every binding becomes SQL NULL; program remains owned |
| `sqlite3_step(stmt)` | ROW; column 0 is SQL NULL, not text "NULL" or zero rows |
| `sqlite3_step(stmt)` | DONE; result exhausted |
| `sqlite3_finalize(stmt)` | OK after this successful run; statement destroyed exactly once |
| `sqlite3_close(db)` | OK with all dependents released; connection destroyed; memory state discarded |

![Lesson 038 calls 0–15 showing owned db and stmt, the borrowed text window, execution state and slot 1](figures/statement-lifetime.svg)

*Read across a numbered call to compare what is live at its end with the state of execution and slot 1.*

At call 3, `SQLITE_TRANSIENT` gives SQLite a copy of the caller's `O'Reilly`
bytes. At call 4, the arrow traces the slot value into column 0. The borrowed
text is usable while that ROW is current, unless a representation conversion
invalidates it first. At call 5, `SQLITE_DONE` ends that access window while
slot 1 keeps the TEXT value. Reset at call 6 rewinds the statement with that
value still bound.

At call 7 the INTEGER binding replaces the TEXT. A scalar 7 copied into caller
storage at call 8 survives call 9 without keeping the row current. Call 10
rewinds with 7 still bound. Call 11 clears the slot to SQL NULL without another
rewind. Call 12 still gives a ROW, with SQL NULL in column 0 and no borrowed text
pointer. Call 13 exhausts the result. Call 14 ends the statement and removes
its slot. The connection remains live until call 15.

**Transfer.** If you needed the text after finalize, what would you save during
call 4's ROW window, and who would own it?

Compare [reset](https://www.sqlite.org/c3ref/reset.html),
[clear bindings](https://www.sqlite.org/c3ref/clear_bindings.html),
[finalize](https://www.sqlite.org/c3ref/finalize.html) and
[close](https://www.sqlite.org/c3ref/close.html). Their different responsibilities
explain why reuse and release require more than one generic cleanup operation.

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

**Reason first.** Compare an invalid bind slot, invalid parameter placement,
and a duplicate value accepted by preparation. At which phase can each fail,
and what must the caller still release? Could a failed close mean that the
connection has already disappeared?

**Source-backed boundary cases — hypothetical alternatives**, not calls on
the already closed baseline handle:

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
not merely on whether the last call succeeded. Compare `:memory:` with documentary-only `file:owned.db?mode=ro`. URI
interpretation requires `SQLITE_OPEN_URI` or applicable global/build
configuration. Read-only opening requests no creation but does not make an
unknown database trusted.
No file is opened by this contract study. The
[full negative-case tables](../lessons/038/README.md#negative-and-boundary-contracts--hypothetical-alternatives)
and [open](https://www.sqlite.org/c3ref/open.html),
[prepare](https://www.sqlite.org/c3ref/prepare.html),
[error capture](https://www.sqlite.org/c3ref/errcode.html) and
[close](https://www.sqlite.org/c3ref/close.html) contracts support these branches.

For a separately bounded native trace, `sqlite3_libversion()`,
`sqlite3_sourceid()` and `sqlite3_libversion_number()` would identify the loaded
library. `SQLITE_VERSION`, `SQLITE_SOURCE_ID` and `SQLITE_VERSION_NUMBER` identify
the compile-time header. Neither an installed header nor loaded runtime was
examined here. [Runtime version identity](https://www.sqlite.org/c3ref/libversion.html)

## SQL names can dispatch into host code

The [extension study](../lessons/039/README.md) assumes a hypothetical
one-argument scalar `twice` whose host policy accepts only SQL INTEGER values
in **−4611686018427387904 through 4611686018427387903**, inclusive. Doubling
must fit signed 64-bit INTEGER. Other storage classes, including numeric-looking
TEXT, and out-of-range integers are rejected through `sqlite3_result_error`.
That policy is an application design assumption; it is not SQLite's automatic
conversion rule. No callback implementation is supplied.

**Reason first.** Compare the hypothetical SQL `SELECT twice(3);`,
`SELECT twice(4);` and `SELECT twice('bad');`. Predict values or failure phases
when registration succeeds on this connection. Then remove registration and
predict again: can either missing-function case reach the input policy?

**Verified documentary contract — all calls unexecuted:**

| Hypothetical SQL and state | Source-backed prediction |
|---|---|
| Registered: `SELECT twice(3);` | One INTEGER value 6, supplied by the host callback |
| Registered: `SELECT twice(4);` | One INTEGER value 8; only the argument changes |
| Registered: `SELECT twice('bad');` | Callback-defined execution/step error; ordinarily SQLITE_ERROR, with no exact message prescribed |
| Unregistered: `SELECT twice(3);` | Missing-function preparation failure; no callback runs |
| Unregistered: `SELECT twice('bad');` | Same preparation failure; no callback input rejection occurs |

The [scalar dispatch table](../lessons/039/README.md#scalar-dispatch-and-error-contract--not-executed),
[application functions](https://www.sqlite.org/appfunc.html) and
[prepare](https://www.sqlite.org/c3ref/prepare.html) contracts explain the phase
difference. They do not promise a callback invocation count or optimizer placement.

**Reason onward.** Which other mechanisms can call host code while planning,
comparing or reading rows? Does documenting their interfaces establish that
this machine has a module installed or loading enabled?

Other extension points cross the same SQL/host boundary in different ways:

| Mechanism | Responsibility and meaningful boundary |
|---|---|
| Scalar function | Supplies a SQL value or reports an error. DETERMINISTIC asserts repeatability, not purity or confinement. DIRECTONLY restricts schema-controlled invocation; INNOCUOUS is a safety assertion requiring audit, not an engine sandbox test. |
| Collation | Supplies a consistent negative/zero/positive comparison result, not an ordinary error-code channel. Changing its ordering changes dependent index assumptions; no indexed collation is replaced here. |
| Virtual table | `xBestIndex` advertises constraints and cost; `xFilter`, `xNext`, `xColumn` and `xEof` provide scan behavior. Planning success is not safe execution or external-source consistency. Planning too can invoke host effects. |
| Loadable extension | Permission, library resolution and a compatible initialization entrypoint cross into native code. A registered SQL name does not prove dynamic loading occurred or is enabled. |
| Session/changeset | Captures eligible logical changes, not schema and all unchanged data. It is neither a whole-database backup nor an automatic replication/conflict policy. Build support is conditional and untested here. |

The [full five-mechanism table](../lessons/039/README.md#five-mechanisms--dispatch-variation-errors-and-capability)
keeps dispatch, error boundaries and capability uncertainty separate. All
capabilities here are untested; documentation presence is not a host probe.

By default, session capture considers attached ordinary tables with a
declared primary key and skips rows with NULL key components. The tagged
3.43.2 session API also has an opt-in `SQLITE_SESSION_OBJCONFIG_ROWID` mode
for tables without a declared key, configured before the first table
attachment. A changeset needs its own transport and conflict decisions.
Session support depends on the build. [3.43.2 session header](https://raw.githubusercontent.com/sqlite/sqlite/version-3.43.2/ext/session/sqlite3session.h)

**Reason about the proposal.** Would permitting only SELECT make arbitrary
SQL extension loading safe? Name the host effects that SQL syntax cannot rule
out, then compare your answer with the rejected proposal below.

“Allow loading because input is SELECT-only” is therefore the wrong boundary.
SELECT can invoke functions, collations and modules with filesystem effects;
SQL `load_extension` can initialize native code. Loading remains disabled here.
The documented API-only loading permission differs from enabling both the C
loader and SQL loader, but even API-only loading requires trusted code and is
not sandboxing. No enabling call or loading command is part of this chapter.

## Callback ownership lasts beyond one statement

**Reason first.** A scalar registration fails and a collation registration
fails. Should the caller free each context in the same way? Track callback
code, context, cursors, error buffers and iterators separately before checking
the ownership contracts.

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
  library unload step. Delete a session before closing its connection. Finalize
  a caller-created changeset iterator while its input buffer is live, then
  release the generated buffer with `sqlite3_free`. SQLite owns the iterator
  borrowed by an apply conflict callback.

This is why a single generic “free everything after execute” rule is unsafe.
Finish statements, release dependent resources according to their particular
contracts, and check connection closure. Nothing was allocated or released at
runtime in these documentary lessons.
See the [complete ownership matrix](../lessons/039/README.md#hypothetical-live-ownership-and-release-obligations).

## VFS and per-file responsibilities

**Reason first.** Starting with a newly opened file, which structure owns
`xOpen`, and which owns the later read, write, sync and lock methods? Do interface
version fields identify SQLite releases or a particular deployment's capabilities?

**Verified documentary contract.** Below SQL and the VDBE, B-tree code organizes records into pages and the pager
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

The [VFS study's responsibility matrix](../lessons/040/README.md#reviewer-checked-responsibility-matrix)
changes rollback journaling to WAL. Before reading it, **predict** which page
protection work moves to a log and which host promises still matter. Is commit
the same event as transferring pages to the main database?

The following is a documentary comparison, not a measured call sequence:

| Boundary | Rollback-journal contract | WAL contract |
|---|---|---|
| Page protection | Preserve needed original page contents in the journal; required journal synchronization precedes overwriting protected main-file pages | Append changed pages and commit records to the log; readers retain end-mark snapshots |
| Coordination | Host locks support reader/writer exclusion and commit transitions | Still one writer; shared-memory methods coordinate the WAL index and reader/checkpoint state |
| Transfer and persistence | Configured flush/order protocol depends on honest host services | Checkpoint transfers eligible committed pages; sync ordering protects transfer and safe log reuse; exact requirements depend on configuration |

The [VFS](https://www.sqlite.org/vfs.html),
[I/O methods](https://www.sqlite.org/c3ref/io_methods.html),
[atomic commit](https://www.sqlite.org/atomiccommit.html) and
[WAL](https://www.sqlite.org/wal.html) sources describe these responsibilities.

**Reason about failure.** Compare an xSync that falsely reports success, ignored
filesystem locks and an honestly returned I/O error. Which case gives the caller
an error to handle, and which undermines a premise of the protocol? Can the
contract alone predict exactly which rows would be lost?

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

**Reason about threads.** If two calls are serialized on a connection, is an
application's entire multi-call transaction indivisible? Would more mutexes
create a second database writer slot?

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
[guide’s documentation contracts](../OPERATORS-GUIDE.md#documentation-contracts).
There are no replay commands or native build requirements here. Optional native
traces need their own bounded procedure, matching headers and loaded-library
identity. SQLite's existing prepare/bind/step and storage
interfaces are the native mechanisms; no new wrapper or custom VFS is needed
to understand their contracts.

- [Statement lifetime](../lessons/038/README.md) (documentary)
- [Elective extension contracts](../lessons/039/README.md) (documentary)
- [VFS responsibilities](../lessons/040/README.md) (documentary)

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

Follow ownership, execution state and trust through each interface. Next,
[integrity, backup and VACUUM](15-integrity-backup-and-vacuum.md) separates three
operations that answer very different questions about a database.
