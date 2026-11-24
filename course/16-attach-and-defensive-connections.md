# 16 — ATTACH and defensive connections

[Course index](README.md) · Previous: [Integrity, backup and VACUUM](15-integrity-backup-and-vacuum.md)

One connection need not mean one database resource. Attachment can expand its
namespace, while functions and virtual tables can expand what SQL can do in the
host. Defensive connection design therefore asks several independent questions:
which syntax is fixed, which actions are permitted, which schema code is trusted,
how much work may proceed, and who owns the resources after rejection.

The native Lesson 044 variation joins `main.items` and `aux.items`, then rolls back updates to both. The same two labels return. After DETACH, selecting from aux fails, and `PRAGMA database_list` on that connection shows only main. The reviewed Linux/ARM64 SQLite 3.49.2 safe mode denies ATTACH, so the exact literal-memory operation uses the separately confined non-safe route. The defensive policy study is documentary and builds on native lifetimes, integrity and attachment.

Where shown below, Python 3.12.7 / SQLite 3.43.2 observations record the earlier binding's rows, codes or policies. The native and documentary lessons give their own evidence.

## Schema qualification identifies the database as well as the table

The attachment example's baseline contains only main:

```sql
CREATE TABLE main.items(id INTEGER PRIMARY KEY,label TEXT);
INSERT INTO main.items VALUES(1,'main');
SELECT id,label FROM main.items ORDER BY id;
```

It returned `[(1, 'main')]` with columns `('id', 'label')`. The fresh variation
recreates the main row, then adds a second memory database:

```sql
ATTACH DATABASE ':memory:' AS aux;
CREATE TABLE aux.items(id INTEGER PRIMARY KEY,label TEXT);
INSERT INTO aux.items VALUES(1,'aux');
SELECT m.label,a.label FROM main.items m JOIN aux.items a ON m.id=a.id ORDER BY m.id;
```

The two items tables are distinct despite their equal table names and equal
id values. Qualification chooses a database namespace; aliases choose the join
inputs. Their matching ids produce `[('main', 'aux')]`. Columns deliberately
remain `('label', 'label')`: tuple position, not a unique column-name dictionary,
identifies which projected value came from which input.

The literal `:memory:` matters. This is not an empty filename, a path placeholder
or permission to attach an external database. Successful attachment proves that
this tested build supports the bounded operation, not that arbitrary paths are
trusted or that other builds enable the same capability.

## A rollback spans both memory databases, without proving disk atomicity

After that join the variation executes:

```sql
BEGIN;
UPDATE main.items SET label='changed';
UPDATE aux.items SET label='changed';
ROLLBACK;
SELECT m.label,a.label FROM main.items m JOIN aux.items a ON m.id=a.id ORDER BY m.id;
DETACH DATABASE aux;
```

The post-rollback join again returned `[('main', 'aux')]`, with the same duplicate
labels. Both updates succeeded inside the explicit transaction and the original
values survived rollback. There is **no query inside the transaction**; a row
`('changed','changed')` was not observed. DETACH succeeded after prior cursors
closed. Transaction control and ATTACH/DETACH have no result metadata or fetch;
they are not zero-row SELECTs.

The separate boundary makes namespace lifetime visible:

```sql
ATTACH DATABASE ':memory:' AS aux;
CREATE TABLE aux.items(id INTEGER);
DETACH DATABASE aux;
SELECT id FROM aux.items;
```

The first three statements succeed. The historical binding reported
`OperationalError`, **1 / SQLITE_ERROR**, with `no such table: aux.items` on the
last statement. The native exercise continues in the same numbered file with
`PRAGMA database_list;` to confirm that aux is absent. A successful
DETACH removes the namespace and discards this attached memory database.
Reattaching new memory would not restore the old table: that is a documentary
lifetime deduction, not another executed case. Final connection closure discards
main and any memory attachment still present on an earlier failure.

All four historical processes terminated without persistent artifacts. Baseline
and variation have host status 0; boundary has status 1 after its specific
expected error. These are binding policies, not CLI statuses or a native C
prepare/step trace.

Do not turn logical rollback here into **cross-file crash atomicity**. The
source-backed ATTACH contract conditions multi-database crash-atomic commits
on factors including a non-memory main database and journal mode not WAL,
with rollback-journal/super-journal and host sync/locking assumptions. Those
conditions alone do not bless disabled journaling or synchronization. WAL
transactions are atomic per database, not necessarily across all attached files.
This memory example neither enters WAL nor tests those disk protocols.
Attachment changes authority and durability assumptions even though the SQL
join remains familiar.

## Parameterization fixes values, not permissions

The defensive policy study assumes a hypothetical fresh memory fixture
`notes(id INTEGER PRIMARY KEY, body TEXT)` containing `(1,'safe')`. No setup SQL
or native callback ran. Its baseline statement is exactly
`SELECT body FROM notes WHERE id=?1;`. Binding integer 1 predicts TEXT safe at
ROW (100), then DONE (101), provided allocation and all policy gates succeed.
The bound value cannot inject SQL syntax—but binding has not decided whether
the caller should be permitted to read notes, invoke a function or attach a file.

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

Changing only the SQL to `DELETE FROM notes WHERE id=?1;` predicts denial during
preparation with **SQLITE_AUTH (23)**, a NULL failed-prepare statement pointer,
no step and the hypothetical row unchanged. No denied DELETE was executed.
Authorization normally happens at preparation, not once per returned row.
prepare_v2 can automatically reprepare during step, so policy and callback state
must remain alive through that phase too. Statements prepared under an earlier
policy are not to be treated as freshly authorized without managing that state.

## IGNORE is not a softer spelling of DENY

The documentary callback contract is operation-specific:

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

If completed, summing 1 through 10000 predicts INTEGER **50005000** then DONE.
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
boundary. `sqlite3_limit(db, SQLITE_LIMIT_SQL_LENGTH, 256)` returns the **prior**
limit. Save it; query the effective limit with -1 and require 256 for this test.
The exact hypothetical input buffer is `"SELECT" + 249 spaces + "1;"`:
6+249+2 = **257 ASCII/UTF-8 bytes**, padding inside the first statement, semicolon
last. Preparing with **nByte=257**, excluding a terminating NUL, exceeds effective
256 and predicts **SQLITE_TOOBIG (18)** under the reviewed 3.43.2 positive-byte-count
check. This is not a -1-terminated-buffer experiment. Restore the prior limit
and verify it, or close the connection; the restore setter again returns the
previous value, not its newly effective setting. No length case was executed.

## Rejection does not erase ownership obligations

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

Notifications are not substitute authorizers. Update hooks omit some changes,
including WITHOUT ROWID table changes, so they do not prove a complete audit
trail. A commit hook runs before completion: zero lets commit continue, not
proves success; nonzero vetoes and causes rollback. The rollback hook is not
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

Official background: [ATTACH](https://www.sqlite.org/lang_attach.html),
[DETACH](https://www.sqlite.org/lang_detach.html),
[authorizer](https://www.sqlite.org/c3ref/set_authorizer.html),
[progress handler](https://www.sqlite.org/c3ref/progress_handler.html),
[limits](https://www.sqlite.org/c3ref/limit.html),
[connection configuration](https://www.sqlite.org/c3ref/c_dbconfig_defensive.html),
[security](https://www.sqlite.org/security.html) and
[hooks](https://www.sqlite.org/c3ref/commit_hook.html).
Live pages may include later features; the native claims here use the reviewed
3.43.2 contracts, not newer controls or runtime guarantees.

**Takeaway:** one connection has several scopes—names, transactions, native
resources, host authority and computation. The course ends by keeping them
separate, just as it began by separating a value, a missing row and an error.
Return to the [course index](README.md) to choose another branch and its lessons.
