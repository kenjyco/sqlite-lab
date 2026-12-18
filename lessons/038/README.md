# Prepared statements and native API lifetime

Trace one prepared statement through its owned and borrowed resources.

A prepared statement can be reused without rebuilding its SQL. The key is to
separate execution state, bound values, borrowed result pointers and the
connection's transaction state. This study follows each resource through those
boundaries.

**Documentary · SQLite C API.** Start with the
[six baseline calls in Chapter 14](../../course/14-prepared-statements-extensions-and-vfs.md#preparation-creates-a-program-binding-supplies-values).
Before looking at the chapter’s table or returning to the predictions below,
trace the calls on paper. Compare where execution stands, what slot 1 holds
and whether you can read the borrowed text just after each of calls 4–6.
Predict which resources and bindings survive step, reset and finalize before
checking the tables.

Prerequisites:
[One statement and one result](../001/README.md),
[Data changes and surviving rows](../015/README.md), and
[Explicit transactions and statement errors](../017/README.md).
Use the guide’s [Documentation contracts](../../OPERATORS-GUIDE.md#documentation-contracts).
Read the official references, note their access dates and version applicability,
and fill in the call and state table on paper before comparing your trace with
the reviewed contract.

Source inspection supports the resource-ownership predictions below. Official
references were accessed and independently reviewed on **2026-11-17**, with
binding-retention comments cross-checked against the 3.43.2 header input.
No SQL, C API call, compiler, installed-header probe or database open was run.
There is no runtime transcript, SQL stdout or observed native version here.

## Initial predictions — separate from the cited contract

- Preparing `SELECT ?1;` creates a reusable statement, not a result row.
  Binding `O'Reilly` supplies data, not SQL quoting or syntax.
- First step yields TEXT `O'Reilly`; the next reports exhaustion. Reset makes
  the statement ready again but keeps that binding. Reexecution without a
  rebind is predicted to yield the same `O'Reilly`; it has not been run.
- Rebinding integer 7 changes the value and storage class; clearing bindings
  makes the slot SQL NULL, without destroying the statement.
- An invalid parameter index fails at bind; a parameter cannot stand for a
  table name. A duplicate UNIQUE value fails at step without deleting the
  earlier row.
- Statements must be finalized and the connection closed. These lifetimes
  are distinct from explicit transaction state; reset is not ROLLBACK.

## Sources and version applicability

The target is **SQLite 3.43.2**, using longstanding core contracts, not modern
optional features. Live official pages can describe newer versions. The
version-matched official repository mirror's
[`version-3.43.2/src/sqlite.h.in`](https://raw.githubusercontent.com/sqlite/sqlite/version-3.43.2/src/sqlite.h.in)
is header **input**, not a generated installed `sqlite3.h` or proof of a loaded
runtime. The named contracts can be cross-checked against those declarations and comments;
no native-header download or build is needed for this documentary exercise.

Source keys used below:

- [Open](https://www.sqlite.org/c3ref/open.html),
  [prepare](https://www.sqlite.org/c3ref/prepare.html),
  [bind](https://www.sqlite.org/c3ref/bind_blob.html),
  [step](https://www.sqlite.org/c3ref/step.html).
- [Reset](https://www.sqlite.org/c3ref/reset.html),
  [clear bindings](https://www.sqlite.org/c3ref/clear_bindings.html),
  [finalize](https://www.sqlite.org/c3ref/finalize.html),
  [close](https://www.sqlite.org/c3ref/close.html).
- [Column values and pointer lifetime](https://www.sqlite.org/c3ref/column_blob.html),
  [result codes](https://www.sqlite.org/rescode.html),
  [autocommit](https://www.sqlite.org/c3ref/get_autocommit.html),
  [transactions](https://www.sqlite.org/lang_transaction.html),
  [conflict handling](https://www.sqlite.org/lang_conflict.html).

## Call/state table — documentary contract

Assume successful allocation and no unexpected errors in the success paths.
`db` is an owned connection; `stmt` is an owned prepared statement. A row's
column pointer is borrowed, not another owned allocation. `AC on` means
`sqlite3_get_autocommit(db)` would return nonzero; this is a prediction, not
an additional call in the baseline.

The following are the **exact six ordered baseline calls**. Reading column 0
in row 4 describes the result inspection while `SQLITE_ROW` is current; it
is not an extra SQL statement. Numeric codes below are SQLite return codes,
not process exit statuses.

| Operation | Return category | Live resources | Bound values | Transaction effect |
|---|---|---|---|---|
| 1. `sqlite3_open_v2(":memory:", &db, SQLITE_OPEN_READWRITE \| SQLITE_OPEN_CREATE, NULL)` | `SQLITE_OK` (0) | One owned `db`; extension loading stays disabled | None | Fresh memory connection, AC on; no explicit transaction ([open](https://www.sqlite.org/c3ref/open.html)) |
| 2. `sqlite3_prepare_v2(db, "SELECT ?1;", -1, &stmt, &tail)` | `SQLITE_OK`; prepared, not run | `db` + one owned `stmt`; inspect `tail`: no additional SQL (here it points to the terminating NUL) | One slot, initially NULL | No explicit BEGIN, AC on ([prepare](https://www.sqlite.org/c3ref/prepare.html), [bind](https://www.sqlite.org/c3ref/bind_blob.html)) |
| 3. `sqlite3_bind_text(stmt, 1, "O'Reilly", -1, SQLITE_TRANSIENT)` | `SQLITE_OK` | `db` + `stmt`; SQLite owns its copied parameter bytes | Slot 1 = UTF-8 TEXT `O'Reilly`; `-1` uses the terminating NUL; TRANSIENT copies before return | No execution or transaction control, AC on ([bind](https://www.sqlite.org/c3ref/bind_blob.html)) |
| 4. `sqlite3_step(stmt)` | `SQLITE_ROW` (100); column 0 has type `SQLITE_TEXT`, bytes spell `O'Reilly` | `db` + active `stmt`; borrowed result pointer, read/copy now | Slot 1 remains TEXT `O'Reilly` | Constant SELECT does not BEGIN an explicit transaction; AC on ([step](https://www.sqlite.org/c3ref/step.html), [columns](https://www.sqlite.org/c3ref/column_blob.html)) |
| 5. `sqlite3_step(stmt)` | `SQLITE_DONE` (101): exhausted, not an error | `db` + exhausted `stmt`; prior row pointer is no longer usable | TEXT `O'Reilly` retained | Statement finished, no explicit transaction, AC on ([step](https://www.sqlite.org/c3ref/step.html), [transactions](https://www.sqlite.org/lang_transaction.html)) |
| 6. `sqlite3_reset(stmt)` | `SQLITE_OK` after this successful execution | `db` + reusable `stmt` | TEXT `O'Reilly` retained | Resets program state, not a general rollback; AC on ([reset](https://www.sqlite.org/c3ref/reset.html)) |

The cited reset/bind contracts predict unchanged `O'Reilly` on reexecution
without rebinding. This is a prediction only, not an inserted replay procedure.

**Result ownership:** while row 4 is current, `sqlite3_column_type(stmt,0)`
identifies TEXT and `sqlite3_column_text(stmt,0)` exposes SQLite-owned UTF-8.
Read or copy before another step, reset or finalize; conversions between column
representations can also invalidate pointers. Never free that pointer or carry
it across those boundaries. For the NULL variation below, inspect the type as
`SQLITE_NULL`; it is not the string `"NULL"` or an empty result set.
([Column contract](https://www.sqlite.org/c3ref/column_blob.html).)

**Input ownership.** The application retains its original string and SQLite
takes its own copy before a successful bind with the `SQLITE_TRANSIENT`
sentinel. If the caller instead supplies a real destructor with a non-NULL
buffer and a nonnegative byte count, SQLite calls it when finished with that
buffer, including if the bind fails. The documented exceptions are a NULL data
pointer or negative byte count. This input lifetime is distinct from the
borrowed result pointer exposed at ROW. [Fifth argument to bind](https://www.sqlite.org/c3ref/bind_blob.html)

### Controlled variation and successful release

Continue from baseline row 6, without inserting the predicted unchanged replay.
All values below remain documentary predictions.

| Operation | Return category | Live resources | Bound values | Transaction effect |
|---|---|---|---|---|
| `sqlite3_bind_int(stmt,1,7)` | `SQLITE_OK` | `db` + `stmt` | Slot 1 = INTEGER 7 | No execution, AC on |
| `sqlite3_step(stmt)` | `SQLITE_ROW`; column 0 INTEGER 7 | `db` + active `stmt` | INTEGER 7 | No explicit transaction, AC on |
| `sqlite3_step(stmt)` | `SQLITE_DONE` | `db` + exhausted `stmt` | INTEGER 7 | Statement finished, AC on |
| `sqlite3_reset(stmt)` | `SQLITE_OK` | `db` + reusable `stmt` | INTEGER 7 retained | No general rollback, AC on |
| `sqlite3_clear_bindings(stmt)` | `SQLITE_OK` | `db` + `stmt`, not destroyed | Slot 1 = SQL NULL | No transaction control, AC on |
| `sqlite3_step(stmt)` | `SQLITE_ROW`; column 0 SQL NULL | `db` + active `stmt` | NULL | No explicit transaction, AC on |
| `sqlite3_step(stmt)` | `SQLITE_DONE` | `db` + exhausted `stmt` | NULL | Statement finished, AC on |
| `sqlite3_finalize(stmt)` | `SQLITE_OK` after successful execution | Only `db`; `stmt` released exactly once | No statement or bindings remain | Not a general rollback, AC on |
| `sqlite3_close(db)` | `SQLITE_OK` when no dependent resources remain | None; `db` unusable | None | Memory database discarded, not a durability test |

Sources: [bind](https://www.sqlite.org/c3ref/bind_blob.html),
[step](https://www.sqlite.org/c3ref/step.html),
[columns](https://www.sqlite.org/c3ref/column_blob.html),
[reset](https://www.sqlite.org/c3ref/reset.html),
[clear bindings](https://www.sqlite.org/c3ref/clear_bindings.html),
[finalize](https://www.sqlite.org/c3ref/finalize.html),
[close](https://www.sqlite.org/c3ref/close.html).

**Three different operations:** reset rewinds execution state and retains
bindings; it can return a prior execution error **while still resetting**.
Clear-bindings sets every parameter to NULL, neither resetting execution nor
finalizing. Finalize destroys the statement **even if its return reports the
prior evaluation error**; do not retry finalization on that pointer. None of
these is a general transaction ROLLBACK.

## Negative and boundary contracts — hypothetical alternatives

These are separate branches, not calls on the already closed baseline handle.
Each successfully prepared statement is owned until finalized exactly once.

| Operation / branch | Predicted return and state | Ownership / transaction boundary |
|---|---|---|
| Bind slot 2 of the one-slot `SELECT ?1;` | `SQLITE_RANGE` (25); index out of range | Check the bind return **before execution**; do not step as though the requested value was installed. Finalize the valid statement once, then check close. [Bind](https://www.sqlite.org/c3ref/bind_blob.html), [codes](https://www.sqlite.org/rescode.html) |
| Prepare `SELECT * FROM ?1;` | `SQLITE_ERROR` (1), syntax/prepare failure; output statement pointer NULL | No statement acquired on this failed prepare; retain and later close `db`. Bindings represent values, not identifiers. An identifier requires separately allowlisted SQL construction, not binding. [Prepare](https://www.sqlite.org/c3ref/prepare.html), [parameters](https://www.sqlite.org/lang_expr.html#parameters) |
| `sqlite3_close(db)` while a statement is still outstanding | `SQLITE_BUSY` (5); close did not destroy `db` | Handle remains alive. Finalize that statement once, then close again: predict `SQLITE_OK` if no other dependents remain. No use-after-finalize. [Close](https://www.sqlite.org/c3ref/close.html) |
| Failed `sqlite3_open_v2` | Non-OK; inspect the returned handle, not just the code | A non-NULL handle still requires close; an allocation failure (`SQLITE_NOMEM`) can leave it NULL. Capture available diagnostics before close; never use a NULL handle. [Open](https://www.sqlite.org/c3ref/open.html) |

### Separate UNIQUE-error branch

Use the same hypothetical `:memory:` connection throughout this branch, with
no explicit BEGIN. Its setup is **two separate statements**, each prepared,
stepped to DONE and finalized before the next prepare. This is not one prepare
of a multi-statement string. Any other owned statement must also be finalized
before closing.

| Operation | Return category | Live resources | Bound values | Transaction effect |
|---|---|---|---|---|
| Prepare `CREATE TABLE names(v TEXT UNIQUE);`, step, finalize | `OK`, `DONE`, `OK` | `db` + setup statement during execution; only `db` after finalize | None | Successful implicit statement transaction completes; AC on |
| Separately prepare `INSERT INTO names VALUES('a');`, step, finalize | `OK`, `DONE`, `OK` | `db` + insert statement during execution; only `db` after finalize | None (literal `a`) | Initial row survives completed implicit transaction; AC on |
| Prepare `INSERT INTO names VALUES(?1);` | `SQLITE_OK` | `db` + owned duplicate-insert statement | One slot, NULL | Not executed, AC on |
| Bind text `a` to slot 1 with `-1, SQLITE_TRANSIENT` | `SQLITE_OK` | `db` + duplicate-insert statement | TEXT `a`, copied | No transaction control, AC on |
| Step duplicate insert; capture diagnostics immediately | Primary `SQLITE_CONSTRAINT` (19); extended `SQLITE_CONSTRAINT_UNIQUE` (2067) if enabled/read | `db` + failed statement | TEXT `a` | Default ABORT rejects this statement; earlier row remains; AC on in this no-BEGIN branch |
| Reset failed statement | Can return prior constraint error, while resetting | `db` + reusable statement | TEXT `a` retained | Does not undo the earlier successful INSERT |
| Finalize duplicate-insert statement exactly once | Check return; finalization releases it even if an error is reported | Only `db` | None | No general rollback |
| Close connection | Check `SQLITE_OK` with all dependents released | None | None | Memory state discarded |

Sources: [prepare](https://www.sqlite.org/c3ref/prepare.html),
[bind](https://www.sqlite.org/c3ref/bind_blob.html),
[step](https://www.sqlite.org/c3ref/step.html),
[result codes](https://www.sqlite.org/rescode.html),
[conflict handling](https://www.sqlite.org/lang_conflict.html),
[reset](https://www.sqlite.org/c3ref/reset.html),
[finalize](https://www.sqlite.org/c3ref/finalize.html),
[close](https://www.sqlite.org/c3ref/close.html).

The predicted surviving count is **one**, derived from the UNIQUE/ABORT contract;
no count query was executed. Copy error code and message before other API calls
can overwrite connection diagnostics. Primary and extended codes are distinct:
`sqlite3_extended_errcode(db)` can read 2067, while enabling extended returns can
make step itself return 2067. Exact message wording is not asserted.
([Error capture](https://www.sqlite.org/c3ref/errcode.html),
[extended returns](https://www.sqlite.org/c3ref/extended_result_codes.html).)

## Connection state, URI boundary and version identity

Statement lifetime is **not** explicit transaction lifetime. Autocommit starts
on; the constant SELECT does not execute BEGIN. Explicit BEGIN turns autocommit
off, and COMMIT/ROLLBACK turn it on. Some execution errors can automatically
roll back a transaction, so do not infer transaction state from statement reset
or an error code alone: `sqlite3_get_autocommit(db)` is the relevant documented
check. No such runtime check was performed here.
([Autocommit](https://www.sqlite.org/c3ref/get_autocommit.html),
[transactions](https://www.sqlite.org/lang_transaction.html).)

Compare `:memory:` with **documentary-only** `file:owned.db?mode=ro`:
URI interpretation requires `SQLITE_OPEN_URI` or applicable global/build
configuration. `mode=ro` requests read-only access, not creation, but does not
make an unknown file trusted or safe. This lesson never opens `owned.db` and
does not require shared cache. ([Open flags and URI handling](https://www.sqlite.org/c3ref/open.html),
[URI filenames](https://www.sqlite.org/uri.html).)

For a separately authorized native trace, `sqlite3_libversion()`,
`sqlite3_sourceid()` and `sqlite3_libversion_number()` identify the loaded
library. `SQLITE_VERSION`, `SQLITE_SOURCE_ID` and `SQLITE_VERSION_NUMBER` identify
the compile-time header, not necessarily that runtime. No actual C call,
installed-header capability or CLI version is established here.
([Runtime identity](https://www.sqlite.org/c3ref/libversion.html).)

## Actual review / execution status and stop

| Evidence | Actual status |
|---|---|
| Initial predictions and cited state tables | Historical documentary review on 2026-11-17 checked the source and ownership contracts |
| Source-access date and target-version cross-check | Official references accessed 2026-11-17; 3.43.2 header-input binding comments cross-checked |
| Baseline, variation, negative cases and cleanup at runtime | **NOT RUN**; all results and releases above are predictions |
| Optional native executable trace | **NOT RUN**; separately bounded toolchain/runtime procedure required |

The source review covers binding retention, SQL/data separation, error codes,
pointer validity and exactly-once release, including error branches. All
runtime calls and cleanup remain unexecuted; there is no runnable C artifact.
An optional native trace needs its own bounded toolchain/runtime procedure.

Next reading: [Native extension dispatch](../039/README.md) is elective;
[VFS responsibilities](../040/README.md) continues the architectural study once
its other prerequisites are satisfied.

Course chapter · [Prepared statements, extensions and VFS](../../course/14-prepared-statements-extensions-and-vfs.md)
