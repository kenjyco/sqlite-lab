# Defensive connection policy and bounded execution

Compare the effective connection limits with the statement’s byte length.

Parameter binding, authorization, schema trust and resource limits address
different parts of connection policy. This documentary study combines their
contracts while keeping their limits and resource lifetimes explicit.

**Documentary · SQLite connection policy.** Compare the supplied SELECT
and DELETE statements while keeping the fixture and policy fixed. For each row in the case table,
predict which API returns first and who still owns the statement and
connection. Native execution remains **NOT RUN**.
Use the guide’s [Documentation contracts](../../OPERATORS-GUIDE.md#documentation-contracts).
Read the official references and note their access dates and version applicability
as you fill in the case table on paper.
Read the prerequisites
[Prepared statement and native API lifetime](../038/README.md),
[Integrity checks and PRAGMA scope](../041/README.md), and
[ATTACH changes the database boundary](../044/README.md).

Target: **SQLite 3.43.2**. Nothing here executes SQL, opens a database, installs
callbacks, probes native headers, compiles code or loads extensions. All fixture,
return-code, state and cleanup descriptions are hypothetical.

## Initial predictions — before independent review

- With policy installed **before preparation**, the permitted parameterized
  SELECT should prepare successfully. Binding integer 1 should yield TEXT
  `safe`, then exhaustion, for the hypothetical fixture below.
- Changing only that statement to DELETE should fail at preparation with
  `SQLITE_AUTH` (23), leaving the fixture unchanged. IGNORE is not denial.
- Defensive mode, untrusted schema policy and disabled extension loading
  constrain different capabilities; none supplies a complete sandbox.
- A progress budget can interrupt preparation or execution if reached. A small
  statement may complete first; neither an exact row nor elapsed time is promised.
- A 257-byte statement submitted with explicit byte count 257 should fail
  preparation with `SQLITE_TOOBIG` (18) under an effective SQL-length limit of
  256 or less. The limit setter returns the **old** value, not the new limit.
- Every acquired statement and connection still needs release, including on
  denied preparation, interruption and configuration failure.

These predictions are preserved separately from the source-backed table and
actual evidence status below.

## Sources, date and version gate

Official references supporting the contract:

- [Authorizer](https://www.sqlite.org/c3ref/set_authorizer.html),
  [action codes and callback parameters](https://www.sqlite.org/c3ref/c_alter_table.html).
- [Progress handler](https://www.sqlite.org/c3ref/progress_handler.html),
  [runtime limits](https://www.sqlite.org/c3ref/limit.html),
  [limit categories](https://www.sqlite.org/c3ref/c_limit_attached.html).
- [Connection configuration](https://www.sqlite.org/c3ref/c_dbconfig_defensive.html),
  [db_config return/readback contract](https://www.sqlite.org/c3ref/db_config.html),
  [security guidance](https://www.sqlite.org/security.html).
- [Update hook](https://www.sqlite.org/c3ref/update_hook.html),
  [commit and rollback hooks](https://www.sqlite.org/c3ref/commit_hook.html).
- [Prepare](https://www.sqlite.org/c3ref/prepare.html),
  [bind](https://www.sqlite.org/c3ref/bind_blob.html),
  [step](https://www.sqlite.org/c3ref/step.html),
  [result codes](https://www.sqlite.org/rescode.html),
  [error capture](https://www.sqlite.org/c3ref/errcode.html),
  [autocommit](https://www.sqlite.org/c3ref/get_autocommit.html).
- Version-matched official repository mirror:
  [3.43.2 header input](https://raw.githubusercontent.com/sqlite/sqlite/version-3.43.2/src/sqlite.h.in),
  [prepare.c](https://raw.githubusercontent.com/sqlite/sqlite/version-3.43.2/src/prepare.c),
  [auth.c](https://raw.githubusercontent.com/sqlite/sqlite/version-3.43.2/src/auth.c),
  [resolve.c](https://raw.githubusercontent.com/sqlite/sqlite/version-3.43.2/src/resolve.c).

The official references and version-matched source were accessed and
independently reviewed on **2026-11-17**. No retrieval command,
HTTP status or process exit status is claimed by this lesson. Live pages may
cover newer releases. The version-matched `sqlite.h.in` is header **input**, not
an installed generated header or proof of loaded-library capability.

For any separately authorized future native trace, match headers and loaded
runtime and verify the named controls exist: `SQLITE_DBCONFIG_DEFENSIVE`
(introduced 3.26.0), `SQLITE_DBCONFIG_TRUSTED_SCHEMA` (3.31.0),
`sqlite3_set_authorizer`, `sqlite3_progress_handler`, and `sqlite3_limit`.
Use no newer configuration flags as a silent replacement. Missing controls,
non-OK configuration returns or unexpected readbacks park the affected trace;
do not install tooling or substitute a Python binding for native evidence.

## Hypothetical baseline and layered policy

One fresh memory connection contains only the trusted fixture
`notes(id INTEGER PRIMARY KEY, body TEXT)` with row `(1,'safe')`.
This describes assumed setup, **not setup SQL to run here**. There is no explicit
BEGIN and no external attachment. Establish configuration and policy before
accepting untrusted SQL, after trusted fixture setup:

1. Request `sqlite3_db_config(db, SQLITE_DBCONFIG_DEFENSIVE, 1, &effective)`;
   require `SQLITE_OK` and effective value 1. Query with negative input for
   readback in a future trace. Defensive mode disables features capable of
   deliberately corrupting the database; it does not ban all writes.
2. Request `SQLITE_DBCONFIG_TRUSTED_SCHEMA` value 0, requiring `SQLITE_OK` and
   readback 0. This restricts dangerous function/virtual-table use from schema
   constructs; it does not make arbitrary directly submitted SQL safe.
3. On a build with extension loading support, require successful
   `sqlite3_enable_load_extension(db, 0)` to disable both the C loader
   and SQL loader. Query
   `sqlite3_db_config(db, SQLITE_DBCONFIG_ENABLE_LOAD_EXTENSION, -1, &effective)`
   and require `SQLITE_OK` and effective value 0. This readback covers the
   C loader only. The no-function baseline independently denies SQL
   `load_extension` through the authorizer. A missing control, failure or
   unexpected readback parks the affected future native case.
   [3.43.2 configuration and loader contracts](https://raw.githubusercontent.com/sqlite/sqlite/version-3.43.2/src/sqlite.h.in)
4. Install the authorizer and require its registration to return `SQLITE_OK`
   before any untrusted prepare. Its callback state must remain alive through
   preparation, stepping and possible automatic reprepare.

The **default-deny authorizer** returns `SQLITE_OK` only for `SQLITE_SELECT`
and the `SQLITE_READ` accesses needed to `main.notes.id` and
`main.notes.body`. Check database, table and column identities, not just the
action number. Deny all other actions, including DELETE and other writes,
ATTACH, PRAGMAs and `SQLITE_FUNCTION` outside an explicit allowlist; the
baseline has **no function allowlist entries**. For a FUNCTION action the
function name is supplied in the second action-specific string parameter.
All callback string parameters are potentially NULL: test for NULL before
comparison, and default-deny missing required identities. The last argument
identifies a responsible trigger/view when applicable; do not assume it is
always non-NULL. Consult the action-code parameter contract, not a guessed
uniform interpretation. No exact callback order or invocation count is claimed.

The target `auth.c` resolves the rowid alias to the explicit primary-key
name `id` for this READ authorization. In the baseline prediction, preparing
`SELECT body FROM notes WHERE id=?1;` leaves the tail at the terminating NUL.
Bind with `sqlite3_bind_int(stmt, 1, 1)` before step.
[3.43.2 authorizer implementation](https://raw.githubusercontent.com/sqlite/sqlite/version-3.43.2/src/auth.c)
The fixed SQL sets the query shape, including the `WHERE` clause. Binding
supplies the integer value for `?1` and cannot choose an identifier or authorize
an operation. The action and column checks do not enforce `WHERE id=?1` or
guarantee one returned row. Check bind success rather than executing with an
unintended binding. During the first ROW, inspect/copy the TEXT result while
its borrowed column pointer is valid. The next step predicts DONE.

Authorization normally occurs during preparation, not for each row.
`sqlite3_prepare_v2` statements can automatically reprepare during step, so
retain the authorizer and its policy through that phase. A statement prepared
before a policy change must **not** be treated as freshly authorized: arrange
policy first and explicitly manage old statements, rather than assuming a
registration change revalidates them.

### DENY and IGNORE are different contracts

Returning `SQLITE_DENY` for `SQLITE_DELETE` predicts prepare-time `SQLITE_AUTH`
and no deletion. By contrast, `SQLITE_IGNORE` for `SQLITE_READ` substitutes SQL
NULL for that read; it is not the same as rejecting the statement.
`SQLITE_IGNORE` for `SQLITE_DELETE` **allows deletion but disables the truncate
optimization**, causing rows to be deleted individually. Never use IGNORE as a
generic safe fallback. These are source contracts, not extra experiments.

## Separate resource-policy branches — not executable instructions

### Finite progress budget

The exact fixed, pure documentary candidate is:

```sql
WITH RECURSIVE r(x) AS (VALUES(1) UNION ALL SELECT x+1 FROM r WHERE x<10000) SELECT sum(x) FROM r;
```

It generates 1 through 10000 and, **if completed**, returns INTEGER 50005000
then DONE. This is not authorization to execute a 10000-row workload.

For this branch only, explicitly extend the baseline allowlist to permit the
needed `SQLITE_SELECT`, `SQLITE_RECURSIVE`, and `SQLITE_FUNCTION` for **sum only**.
Keep all other actions denied and the baseline table-read restrictions intact.
Without this separate resource-case policy, default-denying FUNCTION would
reject `sum` before a progress-budget demonstration; that is authorization
failure, not interruption. The 3.43.2 `auth.c` `sqlite3AuthRead` early return for
subquery/temporary-table references with `iDb<0`, together with
`resolve.c`'s column authorization call to `sqlite3AuthRead`, supports this candidate
without inventing a `main.r` base-table read permission. No exact callback
sequence is inferred from that source check.

Design a progress callback interval of **100 approximate virtual-machine
instructions** and a counter that returns zero for invocations 1–9 and nonzero
on invocation 10. This is finite cooperative cancellation, not a precise
instruction meter, memory cap or wall-clock deadline. Since 3.41.0, including
3.43.2, progress callbacks may also occur directly during preparation of complex
statements. A future trace must record whether **prepare or step** actually
returns `SQLITE_INTERRUPT` (9). Predict interruption only if the budget is
reached; a tiny query can complete before the first callback. Do not promise an
exact row, callback total, interruption phase or elapsed time.

The callback must not modify the invoking connection, prepare/step SQL
recursively or otherwise use reentrant SQL. Keep the counter alive until the
handler is disabled with interval 0, before disposing of its state. The handler
has no return code proving that a budget was reached; only future observations
could establish the phase and result. See the progress-handler contract.

### SQL-length rejection, with progress disabled

Use a separate branch with the progress handler disabled so that interruption
cannot mask the length boundary. The future native call contract is:

- Save `prior = sqlite3_limit(db, SQLITE_LIMIT_SQL_LENGTH, 256)`.
  This returns the **prior** limit. Requests can be capped by hard limits.
- Read `effective = sqlite3_limit(db, SQLITE_LIMIT_SQL_LENGTH, -1)`; -1 queries
  without changing it. Require effective 256 for the requested test; any other
  effective value is a gate discrepancy to report, not silently accept.
- Define an exact valid ASCII buffer as `"SELECT" + 249 spaces + "1;"`:
  **6 + 249 + 2 = 257 bytes**, also 257 UTF-8 bytes. The semicolon is the last
  byte; all padding is **inside the first statement**, not after its terminator.
- The hypothetical `sqlite3_prepare_v2` call uses **nByte=257**, excluding a
  terminating NUL. Do not use -1 for this particular boundary contract.
  In 3.43.2 `prepare.c`, the `sqlite3Prepare` check `nBytes>mxLen`
  in the positive-length copy path runs before parsing. Exceeding
  `SQLITE_LIMIT_SQL_LENGTH` yields `SQLITE_TOOBIG` (18). Thus effective 256 or
  lower predicts that primary code at prepare, without an exact message claim.
- Restore `prior` and query with -1 to verify restoration, or close this owned
  connection. The restore call again returns the value *before* restoration;
  do not misread it as the restored limit.

## Source-backed case table — independently reviewed

All rows are alternative hypothetical branches, not observed output. Numeric
values are SQLite return codes, **not shell statuses**. Success assumes normal
allocation and all preceding gates passed. Each branch uses no explicit BEGIN.

| Input / branch | Authorizer action | Predicted API return class | Resource / transaction effect | Cleanup |
| --- | --- | --- | --- | --- |
| `SELECT body FROM notes WHERE id=?1;`, bind INTEGER 1 | Allow SELECT and required READ of main.notes id/body | Prepare OK (0), bind OK; step ROW (100), TEXT `safe`; next step DONE (101) | One owned statement; no write or explicit transaction; active reads end when finished | Copy borrowed result while current; finalize owned statement exactly once; release policies and close |
| Change only input to `DELETE FROM notes WHERE id=?1;` | DENY DELETE | Prepare AUTH (23); no bind/step of a failed prepare | Failed-prepare output statement NULL; hypothetical row remains `(1,'safe')`; no deletion or explicit transaction | Capture diagnostics; no statement acquired to finalize; release policies and close |
| Exact recursive candidate above; progress interval 100, nonzero tenth call | Separate allowlist allows SELECT, RECURSIVE, FUNCTION sum; everything else still denied | INTERRUPT (9) from prepare or step **if budget reached**; otherwise normal prepare and ROW 50005000 / DONE if completed | Failed prepare leaves NULL; interrupted step retains an owned statement to finalize; no write; do not infer transaction state from an error alone | Capture phase/code first; disable progress before freeing counter; finalize any acquired statement once, including interrupted one; close |
| Exact 257-byte ASCII SELECT, nByte=257; progress off; effective SQL_LENGTH 256 | SELECT is allowed, but length validation can reject before any authorizer callback; do not require one | Prepare TOOBIG (18) for effective limit <=256; any effective value other than requested 256 is a reported gate discrepancy | No result or execution; failed-prepare statement NULL; saved prior limit retained; no explicit transaction | Capture diagnostic; restore prior limit and read back or close; no nonexistent statement to finalize |

### Ownership and failure drain

Follow [the prepared-statement ownership contract](../038/README.md), not merely its success path:

- Initialize statement outputs to NULL. On a failed prepare the output statement
  is NULL; on success it is owned until finalized exactly once. Do not step a
  NULL pointer or assume an interrupted step released its statement.
- Copy the API phase, return code and relevant extended code/message before
  another API call can overwrite connection diagnostics. Do not require exact
  error wording. Unexpected results stop the branch rather than extending it.
- [Reset](https://www.sqlite.org/c3ref/reset.html) can return a prior execution
  error **while still resetting**. It retains bindings and is not rollback.
  [Finalize](https://www.sqlite.org/c3ref/finalize.html) destroys the statement
  even if it reports the prior execution error: never finalize that pointer
  again. Capture interruption diagnostics before either call.
- If a runtime error could roll back a transaction, inspect
  `sqlite3_get_autocommit(db)` rather than inferring state from reset or a code.
  This fixture never opens an explicit transaction; it is not a rollback test.
- Disable progress and unregister the authorizer and any registered hooks
  **before freeing callback state**, after their last possible use. Do not
  remove authorization while untrusted statements can still run or reprepare.
  Finalize all owned statements; restore limits with readback or close.
- Check [close](https://www.sqlite.org/c3ref/close.html): an outstanding dependent
  can cause BUSY and leave the handle alive. Resolve owned dependents, then close;
  do not pretend BUSY destroyed it. A failed
  [open](https://www.sqlite.org/c3ref/open.html) can still return a non-NULL
  connection requiring diagnostic capture and closure. NULL handles are not used.

No actual cleanup is needed here because no native resources were acquired.

## Notifications are not an authorization boundary

[Update hooks](https://www.sqlite.org/c3ref/update_hook.html) report selected
row changes, not every conceivable change: in particular, they do not report
changes to WITHOUT ROWID tables. They cannot replace prepare-time authorization
or prove a complete audit trail. This is a cited limitation, not a new fixture.

[Commit/rollback hooks](https://www.sqlite.org/c3ref/commit_hook.html) notify
commit and rollback events subject to their API restrictions. The commit hook
runs before completion: zero allows the commit to continue, without proving it
will finish successfully. A nonzero return vetoes the commit and causes rollback,
but it is not a general
operation authorizer. Do not modify the invoking connection or run recursive
SQL inside these hooks (even preparing or stepping SELECT is modifying the
connection for this restriction). Queue any follow-up work for **after the
outer SQLite call returns**. The rollback hook is not invoked for automatic
rollback caused by closing a connection. Retain hook state until unregistered and callbacks
can no longer reference it. No hook is installed or invoked here.

## What each layer does not prove

| Layer | Boundary and residual risk |
| --- | --- |
| Parameter binding | Separates SQL syntax from values; does not choose permitted tables, functions or operations |
| Authorizer | Filters prepare-time actions, including reprepare; not an OS access-control system or resource budget |
| Defensive / untrusted-schema policy | Restricts dangerous engine features and schema-sourced callbacks; requires checked settings, not merely successful-looking SQL |
| Read-only file open | Restricts database writes through that open; does not make an unknown file safe, prevent all filesystem effects or deny ATTACH by itself |
| Progress / length limits | Bound selected computation and input size; not total CPU, memory, I/O or wall-time isolation |
| Host / OS controls | Separately govern filesystem, process, memory and external effects; thread/mutex concerns remain separate from SQL policy |

An allowed host function or virtual table can have side effects outside the
database. An arbitrary allowlist entry is therefore a host trust decision, not
proof that SELECT is harmless. Read-only access and these callbacks together
are **not a complete sandbox or production-hardening proof**.

## Actual evidence, independent acceptance and stop

| Evidence item | Actual status |
| --- | --- |
| Initial predictions and cited case table | Historical documentary review on 2026-11-17 checked the case contract and official sources |
| Source date/version applicability | Official references reviewed **2026-11-17**; exact 3.43.2 header input and named source conditions cross-checked |
| Baseline, DELETE, budget and length cases | **NOT RUN**; no SQL or native callback execution |
| Configuration returns/readbacks, callback phase, diagnostics and cleanup | **NOT RUN**; predictions only |
| Installed native headers and loaded-runtime capability | **UNVERIFIED**; no build, probe or Python stand-in |

Independent review checked SQL/data separation, preparation-time policy and
reprepare lifetime, DENY versus IGNORE, the resource-case function allowlist,
finite cooperative bounds, exact length-call byte contract, schema trust,
external-function risk and exactly-once ownership drain. The historical review used named source conditions and clarified that a
commit-hook callback runs before commit completes.

This lesson ends at the documentary contract. Any optional native trace needs
a separately bounded procedure using an existing reviewed toolchain and explicit
runtime evidence. Return to the [topic guide](../../README.md#find-a-topic) to
choose another area to study.

Course chapter · [ATTACH and defensive connections](../../course/16-attach-and-defensive-connections.md)
