# Explicit transactions and statement errors

## Does a statement error end the transaction?

A transaction is the wider unit; an individual statement is not that unit.
Outside explicit `BEGIN`, SQLite starts implicit transactions as needed and
commits them when the last active statement finishes. Here the CREATE and initial INSERT
complete before `BEGIN`. Setting Python's `isolation_level = None` before the
first SQL disables the binding's implicit BEGIN; it does **not** disable SQLite's
own implicit statement transactions.

Baseline rolls back the update, restoring `(1,4)`, `(2,7)`. Variation commits it,
so the following SELECT sees `(1,8)`, `(2,7)` **in this connection only**.
The boundary's duplicate primary key uses default conflict handling **ABORT**:
it rejects the failed INSERT statement, not the entire explicit transaction.
The prior update is still pending; the first SELECT sees `(1,8)`, `(2,7)`.
Explicit ROLLBACK then undoes that update; the second SELECT sees `(1,4)`, `(2,7)`.
This surviving same-connection state is the proof here, not close/reopen,
file durability, crash recovery or power-loss behavior.

## Runtime and source-review gate

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**

The [Python source](lesson.py) uses the standard-library `sqlite3` binding.
Prerequisite: [Data changes and surviving rows](../015/README.md). No prior code or state is reused.

From the clone root, follow shared [host-binding discovery and
isolation](../../goals/CONVENTIONS.md#host-binding-fallback) to set reviewed
`PYTHON_BIN`. Require Python **>=3.11**, standard-library `sqlite3` and linked
SQLite **>=3.43.2**. Review exact [source](lesson.py) and preserve predictions
before authorized execution. `runtime` reports imported metadata only: no
connection or SQL. Failed gates block SQL; do not install or substitute tools.
Capture stdout, stderr, versions and immediate status separately. In a shell
without `set -e`, run these four selectors independently:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/017/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/017/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/017/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/017/lesson.py boundary
printf 'exit=%s\n' "$?"
```

Cleared environment and `-I -S -B` isolate Python startup and suppress bytecode
writes; they are not an OS sandbox.

## Predictions — preserved before execution

Baseline / variation / boundary contain exactly **6 / 6 / 8 SQL statements**
in the original procedure. Each SQL case uses a fresh literal `sqlite3.connect(":memory:")`,
sets `isolation_level = None` before its first SQL, executes individually and
closes in `finally`. Only the listed SQL controls BEGIN/COMMIT/ROLLBACK;
there is no `executescript()`, `connection.commit()` or extra SQL probe.
`.bail off` is a CLI instruction, **not SQL**. Host exception handling implements
only its intended continuation here, not CLI behavior.

**No result set** means `columns: None` and
`rows: not fetched (no result set)`, not an empty SELECT (`rows: []`).
DDL, DML and transaction control have no result set in this fixture.

| Case / statement | Exact SQL | Predicted columns | Predicted rows / outcome |
|---|---|---|---|
| baseline / 1 | `CREATE TABLE stock(id INTEGER PRIMARY KEY,n INTEGER NOT NULL);` | None | No result set |
| baseline / 2 | `INSERT INTO stock VALUES(1,4),(2,7);` | None | No result set |
| baseline / 3 | `BEGIN;` | None | No result set |
| baseline / 4 | `UPDATE stock SET n=8 WHERE id=1;` | None | No result set |
| baseline / 5 | `ROLLBACK;` | None | No result set |
| baseline / 6 | `SELECT id,n FROM stock ORDER BY id;` | `('id', 'n')` | `[(1, 4), (2, 7)]` |
| variation / 1 | `CREATE TABLE stock(id INTEGER PRIMARY KEY,n INTEGER NOT NULL);` | None | No result set |
| variation / 2 | `INSERT INTO stock VALUES(1,4),(2,7);` | None | No result set |
| variation / 3 | `BEGIN;` | None | No result set |
| variation / 4 | `UPDATE stock SET n=8 WHERE id=1;` | None | No result set |
| variation / 5 | `COMMIT;` | None | No result set |
| variation / 6 | `SELECT id,n FROM stock ORDER BY id;` | `('id', 'n')` | `[(1, 8), (2, 7)]` |
| boundary / 1 | `CREATE TABLE stock(id INTEGER PRIMARY KEY,n INTEGER NOT NULL);` | None | No result set |
| boundary / 2 | `INSERT INTO stock VALUES(1,4),(2,7);` | None | No result set |
| boundary / 3 | `BEGIN;` | None | No result set |
| boundary / 4 | `UPDATE stock SET n=8 WHERE id=1;` | None | No result set |
| boundary / 5 | `INSERT INTO stock VALUES(1,9);` | Unavailable: execute fails | Duplicate primary key rejection; no fetched rows |
| boundary / 6 | `SELECT id,n FROM stock ORDER BY id;` | `('id', 'n')` | `[(1, 8), (2, 7)]` |
| boundary / 7 | `ROLLBACK;` | None | No result set |
| boundary / 8 | `SELECT id,n FROM stock ORDER BY id;` | `('id', 'n')` | `[(1, 4), (2, 7)]` |

Anticipated boundary diagnostic (not actual evidence):

| Statement / phase | Category | Exception class | Extended code | Extended name | Anticipated message |
|---|---|---|---|---|---|
| 5 / execute (includes prepare) | Duplicate PRIMARY KEY | `IntegrityError` | 1555 | `SQLITE_CONSTRAINT_PRIMARYKEY` | `UNIQUE constraint failed: stock.id` |

Exact message wording is runtime-specific. Only that statement position and
class/code/name allow continuation on the **same connection**, through SELECT,
ROLLBACK, SELECT. Later successes never reset host status **1**. Any other
SQLite error, wrong category or fetch failure stops immediately with diagnostics;
an unexpectedly successful boundary statement 5 stops with gate status **2**.
The reviewer must compare actual message/category as well as position/class/code/name;
a host label or nonzero status alone is not acceptance.

Runtime, baseline and variation predict empty stderr and status **0**. Boundary
predicts only the expected statement-5 diagnostics on stderr and final status
**1**, despite later successes. All selectors print `HOST-BINDING FALLBACK`.
SQL cases print actual SQL and numbered execute phases. SELECTs report actual
cursor column names, fetch phases and fetched rows; other successful statements
report no result set. Errors report actual phase, SQL, class, code, name and
message. Execute includes preparation; it does not separately instrument
SQLite's internal prepare and execution stages.

SQLite supplies values and engine diagnostics. Python supplies exception
wrappers, tuple/list formatting, labels, streams and process statuses. Host
policy is **0** success, **1** caught SQLite error (including the expected
boundary), **2** usage/import/version gate or unexpected boundary success.
These are not SQLite CLI statuses. `finally` closure discards in-memory state;
it does not replace the specified SQL ROLLBACK or prove its result.

## Actual evidence and stop

Observed independently on 2026-11-17 after source review and preserved predictions.
Runtime reported Python 3.12.7 / SQLite 3.43.2, status 0 and empty stderr.
Each SQL case had five successful statements without result sets; every SELECT
reported columns `('id', 'n')`.

| Case | Actual SELECT results, in order | Host status |
|---|---|---|
| baseline | `[(1, 4), (2, 7)]` | 0 |
| variation | `[(1, 8), (2, 7)]` | 0 |
| boundary | `[(1, 8), (2, 7)]`, then `[(1, 4), (2, 7)]` | 1 |

Success stderr was empty. Boundary stderr was:

```text
error position: expected duplicate PRIMARY KEY failure; continuing same connection
error phase: statement 5: execute (includes prepare)
error SQL: 'INSERT INTO stock VALUES(1,9);'
error class: IntegrityError
error code: 1555
error name: 'SQLITE_CONSTRAINT_PRIMARYKEY'
error message: 'UNIQUE constraint failed: stock.id'
```

All predictions matched. Boundary statement 6 observed the earlier update after
the rejected INSERT; statement 7's explicit ROLLBACK succeeded; statement 8
observed restored rows. These queries used the same connection. Later successes
preserved host status 1. Exact diagnostic wording is runtime-specific.
Source review confirmed explicit `finally` closure and all processes terminated.
Complete learner file/hash inventories were unchanged, with no database,
sidecar or bytecode artifacts. Stop after reviewed comparison and closure;
park unexpected outcomes. **CLI startup/presentation/diagnostics/status and
physical durability remain unverified.**

Sources: SQLite [transactions](https://www.sqlite.org/lang_transaction.html)
and [conflict handling](https://www.sqlite.org/lang_conflict.html) (live
references; only the lesson's fixed syntax and toy fixture are in scope).

Continue to [Savepoint rollback and release](../018/README.md).

Course chapter · [Transactions and failure scopes](../../course/06-transactions-and-failure-scopes.md)
