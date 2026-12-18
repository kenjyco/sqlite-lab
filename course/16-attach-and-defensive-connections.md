# 16 — ATTACH and defensive connections

[Course index](README.md) · Previous: [Integrity, backup and VACUUM](15-integrity-backup-and-vacuum.md)

One connection need not mean one database resource. Attachment can expand its
namespace, while functions and virtual tables can expand what SQL can do in the
host. Defensive connection design therefore asks several independent questions:
which syntax is fixed, which actions are permitted, which schema code is trusted,
how much work may proceed, and who owns the resources after rejection.

The central question is: **how do database attachments and connection-level
policy affect what a statement may access?** Lesson 044 supplies a confined
memory experiment. Lesson 045 supplies documentary policy reasoning, with no
native callbacks, configuration measurements or security test.

The recorded native observations use **Linux/ARM64 SQLite 3.49.2**. The
compatibility and documentary target is **3.43.2**; ordinary macOS replay is
unverified.

[044 ATTACH changes the database boundary](../lessons/044/README.md)
builds directly on [010 Join cardinality and outer-row filtering](../lessons/010/README.md),
[017 Explicit transactions and statement errors](../lessons/017/README.md), and
[031 WAL snapshots and checkpoint boundaries](../lessons/031/README.md).
[045 Defensive connection policy and bounded execution](../lessons/045/README.md)
builds directly on [038 Prepared statements and native API lifetime](../lessons/038/README.md),
[041 Integrity checks and PRAGMA scope](../lessons/041/README.md), and
[044 ATTACH changes the database boundary](../lessons/044/README.md).
Reading the prerequisite lessons is enough for either study. You do not need
to run their exercises.

## Schema qualification identifies the database as well as the table

A database schema name qualifies a table's location. `main.items` identifies
the items table in the connection's main database; `aux.items` can identify a
different table after attachment. A table alias such as `m` merely names a
query input. Equal table names and equal keys do not make two tables one object.

Read the [Lesson 044 startup gate](../lessons/044/README.md#open-a-fresh-memory-connection-for-each-branch)
before executing anything. The reviewed safe-mode shell rejected ATTACH with
`cannot run ATTACH in safe mode`. The accepted attachment route uses a
**separately qualified confined non-safe shell**, fresh literal `:memory:` main,
synthetic startup/history and only trusted read-only inputs. It excludes personal
and persistent files, network, extension loading and shell escapes. Keep that
boundary even for typed attachment SQL; do not disable protections mid-session.
If qualification fails, read the recorded observations. No disk-backed ATTACH
is authorized by this lesson.

Complete the main-only branch before attachment. On its fresh connection load
[setup.sql](../lessons/044/setup.sql) once. This is the **complete fixture**:

```sql
CREATE TABLE main.items(id INTEGER PRIMARY KEY,label TEXT);
INSERT INTO main.items VALUES(1,'main');
```

Then run complete [01-read-main.sql](../lessons/044/01-read-main.sql):

```sql
SELECT id,label FROM main.items ORDER BY id;
```

**Predict:** which namespace supplies the row, and does qualification imply
that a disk file exists?

**Recorded native observation:** the shell displayed 1 and `main` under `id`
and `label`. The interactive process exited 0. The separately captured batch stderr was empty. The main database here is
in memory: schema naming does not imply file storage. Close this connection.

The next branch needs another fresh connection with setup once, then the complete
[02-rollback-across-schemas.sql](../lessons/044/02-rollback-across-schemas.sql).
Read it in order. Its **first four statements** are:

```sql
ATTACH DATABASE ':memory:' AS aux;
CREATE TABLE aux.items(id INTEGER PRIMARY KEY,label TEXT);
INSERT INTO aux.items VALUES(1,'aux');
SELECT m.label,a.label FROM main.items m JOIN aux.items a ON m.id=a.id ORDER BY m.id;
```

**Predict:** how many join rows follow from the equal ids? Which projected
position comes from which database?

**Recorded native observation:** the first SELECT displayed `main`, `aux` under
two headings both named `label`. Projection position identifies the values;
these headings are not unique dictionary keys. The literal `:memory:` creates a
second memory database. It is not an empty filename, external pathname or a
placeholder to replace. [ATTACH contract](https://www.sqlite.org/lang_attach.html)

## A rollback spans both memory databases, without proving disk atomicity

Remain on that connection. The **remaining statements of file 02** are:

```sql
BEGIN;
UPDATE main.items SET label='changed';
UPDATE aux.items SET label='changed';
ROLLBACK;
SELECT m.label,a.label FROM main.items m JOIN aux.items a ON m.id=a.id ORDER BY m.id;
DETACH DATABASE aux;
```

**Predict:** which updates fall within BEGIN/ROLLBACK? Does the source contain
any query that observes the pending changed labels?

**Recorded native observation:** the second join displayed `main`, `aux` again
under the same duplicate headings. Both updates succeeded, then rollback
restored both originals. No query inside the transaction observed
`changed,changed`; that is a reasoned pending state, not a recorded row.
DETACH completed without a diagnostic; the process closed with status 0.
Transaction control and DETACH produced no result rows.

The third branch starts on another **empty** memory connection, with **no setup**.
This is complete [03-read-after-detach.sql](../lessons/044/03-read-after-detach.sql):

```sql
ATTACH DATABASE ':memory:' AS aux;
CREATE TABLE aux.items(id INTEGER);
DETACH DATABASE aux;
SELECT id FROM aux.items;
PRAGMA database_list;
```

**Predict:** will an existing SQL name remain usable after its database detaches?
How can the next statement distinguish an absent attachment from an empty table?

**Recorded native observation:** the file continued after this diagnostic:

```text
Parse error near line 4: no such table: aux.items
```

The following `database_list` displayed one row: `seq` 0, `name` main, and an
**empty string** in `file`, not SQL NULL. With `.bail off` the prompt returned;
after `.quit` the waited interactive status was 1. The separate batch reported the same missing table near line 6 of its complete stdin, preserved the readback and exited 1. A later successful statement
did not erase the earlier failure. Final closure discarded the main memory
database. DETACH had already removed aux and its contents; reattaching new
memory would not restore its table (a documented lifetime deduction, not an
additional executed case). [DETACH](https://www.sqlite.org/lang_detach.html)

The contrast is logical rollback versus namespace removal: rollback restores
row values in attached schemas; DETACH removes the schema from the connection.
Do not turn either observation into **cross-file crash atomicity**. The
[ATTACH contract](https://www.sqlite.org/lang_attach.html) conditions crash-atomic
multi-database commits on factors including a non-memory main database and
journal mode not WAL, with applicable rollback-journal/super-journal, host
sync and locking assumptions. Those conditions do not bless disabled journaling
or synchronization. WAL transactions are atomic per database, without the same
guarantee across all attached files. This memory trial tests none of those disk
protocols. Policy must also account for the authority attachment could add.

## Parameterization fixes values, not permissions

[Lesson 045](../lessons/045/README.md) is **documentary only**. Its case table
is grounded in the official API manuals and version-3.43.2 source, reviewed on
2026-11-17. No native headers/runtime match, configuration returns, authorizer,
progress callback, hook, diagnostics or cleanup were measured. Numeric API
codes below are predicted engine returns, not shell exit statuses. Do not turn
these studies into executable C callbacks.

The proposed memory fixture contains `(1,'safe')` in
`notes(id INTEGER PRIMARY KEY, body TEXT)`. The statement is
`SELECT body FROM notes WHERE id=?1;` with integer 1 bound to slot 1.

**Reason before reading the policy.** If the connection permits this read,
what does the first step return? What does the next step report? Which part
of the example determines whether reading the table is permitted?

The contract predicts ROW (100) with TEXT `safe`, then DONE (101).
The fixed SQL sets the query shape, including which column to return, which
table to read and the `WHERE` clause. Binding supplies the integer value for
`?1`. The authorizer checks actions and column identities for this read.
Those checks do not enforce `WHERE id=?1` or guarantee one returned row.

Install policy **before** untrusted preparation. The reviewed design requests
DEFENSIVE=1, TRUSTED_SCHEMA=0, leaves extension loading disabled, and requires
successful configuration returns and effective readbacks. Defensive mode
restricts features capable of deliberate database corruption; it does not forbid
all DML. Untrusted-schema policy restricts dangerous function/virtual-table use
from schema constructs; it does not make directly submitted SQL harmless.
Neither replaces authorization.

The default-deny authorizer permits only SQLITE_SELECT and the SQLITE_READ
accesses needed for **main.notes.id and main.notes.body**. It checks database,
table and column identities and denies other actions, including writes, ATTACH,
PRAGMAs and functions outside an explicit allowlist. Baseline has no allowed
functions. Callback string arguments may be NULL, and meanings vary by action:
for FUNCTION the function name is the second action-specific string parameter.
A guessed uniform parameter interpretation is not a safe policy.

Now change only the SQL to `DELETE FROM notes WHERE id=?1;`.
**Predict:** at which phase should the policy reject it, and does failed
preparation acquire an executable statement?

**Documentary interpretation:** it predicts denial during
preparation with **SQLITE_AUTH (23)**, a NULL failed-prepare statement pointer,
no step and the hypothetical row unchanged. No denied DELETE was executed.
Authorization normally happens at preparation, not once per returned row.
prepare_v2 can automatically reprepare during step, so policy and callback state
must remain alive through that phase too. Statements prepared under an earlier
policy are not to be treated as freshly authorized without managing that state.

## IGNORE is not a softer spelling of DENY

**Reason:** would returning IGNORE for every rejected action preserve a
no-delete policy? Compare the operation-specific
[authorizer contract](https://www.sqlite.org/c3ref/set_authorizer.html):

- DENY on DELETE rejects preparation.
- IGNORE on READ replaces that read with SQL NULL rather than rejecting the
  statement.
- IGNORE on DELETE **allows deletion**, disabling the truncate optimization so
  deletion proceeds row by row.

A generic IGNORE fallback would violate a no-delete policy. Likewise, replacing
a rejected read with NULL changes the result's meaning; it is not proof that
no query ran. This connects authorization back to the course's first distinction
among a NULL value, no rows and an error.

## Resource controls need their own permitted workload

The separate documentary progress case uses this exact candidate, **not a
workload to execute here**:

```sql
WITH RECURSIVE r(x) AS (VALUES(1) UNION ALL SELECT x+1 FROM r WHERE x<10000) SELECT sum(x) FROM r;
```

Read `r(x)` as a one-column row source. It starts with 1. Each row
below 10000 supplies its successor, so 10000 is the last value it
would generate. The outer query asks for their sum.
[How recursive queries build rows](10-ctes-and-window-frames.md)

**Predict.** Under the baseline no-function allowlist, would this demonstrate
computation cancellation or fail authorization first? Could a callback budget
promise an exact elapsed time?

**Documentary interpretation:** if completed, summing 1 through 10000 predicts
INTEGER **50005000** then DONE.
For this branch only, the allowlist adds the needed SELECT, RECURSIVE and FUNCTION
**sum** permissions. Otherwise default-denying sum would demonstrate authorization
failure before a computation budget, not interruption. The reviewed 3.43.2 source
contract for subquery/temporary references does not require inventing a main.r
base-table permission. No exact callback sequence is claimed.

The proposed progress interval is **100 approximate VM instructions**, with
zero returned on callbacks 1–9 and nonzero on callback 10. If reached, this
predicts **SQLITE_INTERRUPT (9)**; a small statement can complete before the
first callback. In 3.43.2 progress can occur during complex preparation as well
as execution, so any future trace must identify which API returned interruption.
This is cooperative cancellation, not an exact instruction meter, total memory
cap or wall-clock deadline. The callback must not modify its invoking connection
or recursively prepare/step SQL. Disable the handler before disposing of its
counter state.

A separate length case disables progress so interruption cannot mask the intended
boundary. **Reason first:** does a limit setter return its old value or prove
the requested value took effect? Does padding after a statement terminator
necessarily test the length of that first statement?

The [runtime-limit contract](https://www.sqlite.org/c3ref/limit.html) and
[3.43.2 prepare.c](https://raw.githubusercontent.com/sqlite/sqlite/version-3.43.2/src/prepare.c)
resolve these questions. `sqlite3_limit(db, SQLITE_LIMIT_SQL_LENGTH, 256)` returns the **prior**
limit. Save it; query the effective limit with -1 and require 256 for this test.
The exact hypothetical input buffer is `"SELECT" + 249 spaces + "1;"`:
6+249+2 = **257 ASCII/UTF-8 bytes**, padding inside the first statement, semicolon
last. Preparing with **nByte=257**, excluding a terminating NUL, exceeds effective
256 and predicts **SQLITE_TOOBIG (18)** under the reviewed 3.43.2 positive-byte-count
check. This is not a -1-terminated-buffer experiment. Restore the prior limit
and verify it, or close the connection; the restore setter again returns the
previous value, not its newly effective setting. No length case was executed.

## Rejection does not erase ownership obligations

**Reason:** compare a denied prepare with an interrupted step. Which branch
still owns a statement? When can a callback context safely be released?

The [statement lifetime contract](../lessons/038/README.md) supplies the answer.
An interrupted step leaves an owned statement to finalize once; failed prepare
leaves NULL, not an acquired statement to step or finalize. Capture diagnostic
phase/code/message before reset/finalize or another API overwrites it. Reset may
report an error while resetting and retaining bindings; finalize destroys the
statement even on an error return. Check autocommit when an error could affect
transaction state, rather than inferring rollback from a code alone.

Keep authorizer, progress and hook contexts valid through their last possible
callback. Finish owned statements and disable/unregister callbacks before freeing
their contexts; do not remove authorization while untrusted work can still run
or reprepare. Check close: BUSY with outstanding dependents leaves the connection
alive. A failed open's non-NULL handle can require closure too. All of these are
source-backed lifetime predictions, not cleanup performed in the defensive policy study.

**Reason:** if an update hook misses a class of changes, can it enforce a
complete authorization policy? If a commit hook returns zero, has commit
already succeeded?

The [update-hook](https://www.sqlite.org/c3ref/update_hook.html) and
[commit/rollback-hook](https://www.sqlite.org/c3ref/commit_hook.html) contracts
answer those separately. Notifications are not substitute authorizers. Update hooks omit some changes,
including WITHOUT ROWID table changes, so they do not prove a complete audit
trail. A commit hook runs before completion. Returning zero permits the attempt to continue. Returning nonzero vetoes it and causes rollback. The rollback hook is not
invoked for automatic rollback caused by closing a connection. These hooks must
not modify the invoking connection or run recursive SQL; arrange any follow-up
after the outer call returns. No hook was installed or observed here.

## Defense is layered because the boundaries differ

| Layer | What it addresses, and what remains |
|---|---|
| Binding | Separates SQL values from syntax, not allowed operations or identifiers |
| Authorizer | Filters preparation/reprepare actions, not OS authority or resource usage |
| Defensive/untrusted-schema settings | Restrict dangerous engine/schema capabilities, not all writes or direct host calls |
| Read-only open | Restricts database writes through that open; does not trust file contents, deny ATTACH by itself or prevent every host effect |
| Progress/length limits | Bound selected computation/input dimensions, not total CPU, memory, I/O or time |
| Host/OS controls | Govern external resources independently; SQL callbacks do not supply an OS sandbox |

Keep extension loading disabled for all SQL input in this policy. A
separate native-loading design would need explicit authorization for the
trusted library and entrypoint, an isolated environment and a reviewed
API-only permission gate that keeps SQL `load_extension` unavailable.
SELECT-only validation cannot supply that gate.
[Extension trust and ownership](../lessons/039/README.md) · [Defensive policy](../lessons/045/README.md)

An allowed native function or virtual table is still a host trust decision and
may have external side effects. A SELECT-only surface, read-only file, mutex
mode or deterministic flag cannot certify safety on its own. This documentary
design is **not a tested sandbox or production-hardening proof**. Prefer fixed
trusted SQL and narrow bound values when the task permits, instead of accepting
arbitrary SQL and inventing a policy framework unnecessarily.

## Reasoning checkpoint, replay and sources

Trace what survived each boundary: ROLLBACK preserves the two original memory
labels; DETACH removes aux's namespace; denied preparation acquires no statement;
interrupted stepping still owns one. Why would IGNORE on DELETE contradict the
policy? Why must sum be separately allowed before a progress demonstration is
meaningful? Explain why a valid binding cannot choose an authorized table.

Use a fresh qualified literal `:memory:` session for each attachment branch. Follow the [Lesson 044 isolation gate](../lessons/044/README.md#open-a-fresh-memory-connection-for-each-branch) before the specific `ATTACH DATABASE ':memory:' AS aux;` statement. Keep loader permission off and the non-safe session confined to the trusted runtime, synthetic startup and history and the exact read-only fixture and numbered files when using `.read`. If the gate fails, read the observations. At the post-DETACH diagnostic, stay on the same connection for the database-list readback. Read Lesson 045 to trace the separate authorization, schema trust and resource budgets without invoking a loader or callback.

- [Memory attachment](../lessons/044/README.md) · [setup.sql](../lessons/044/setup.sql) · [01-read-main.sql](../lessons/044/01-read-main.sql) · [02-rollback-across-schemas.sql](../lessons/044/02-rollback-across-schemas.sql) · [03-read-after-detach.sql](../lessons/044/03-read-after-detach.sql)
- [Defensive policy](../lessons/045/README.md) (documentary)

Further official background: [ATTACH](https://www.sqlite.org/lang_attach.html),
[DETACH](https://www.sqlite.org/lang_detach.html),
[authorizer](https://www.sqlite.org/c3ref/set_authorizer.html),
[progress handler](https://www.sqlite.org/c3ref/progress_handler.html),
[limits](https://www.sqlite.org/c3ref/limit.html),
[connection configuration](https://www.sqlite.org/c3ref/c_dbconfig_defensive.html),
[security](https://www.sqlite.org/security.html) and
[hooks](https://www.sqlite.org/c3ref/commit_hook.html).
Live pages may include later features; the documentary claims here use the reviewed
3.43.2 contracts, not newer controls or runtime guarantees.

**Takeaway:** one connection has several scopes—names, transactions, native
resources, host authority and computation. The course ends by keeping them
separate, just as it began by separating a value, a missing row and an error.
Return to the [course index](README.md) to choose another branch and its lessons.
