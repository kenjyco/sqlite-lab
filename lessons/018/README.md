# Savepoint rollback and release

## What survives ROLLBACK TO?

A savepoint marks a position inside a transaction. Baseline changes `n` from 4
to 5 before the savepoint, then to 6 after it. `ROLLBACK TO inner_work` undoes
only the latter change: the first SELECT should see 5. It **retains the target
savepoint**, so the subsequent `RELEASE inner_work` should succeed. COMMIT then
leaves 5 visible to the final SELECT on this connection.

Variation releases the inner savepoint after changing 4 to 6, but the outer
transaction is still active. Its ROLLBACK restores 4: **RELEASE is not necessarily
a commit**. Boundary releases the name and then tries to roll back to it. The
expected missing-savepoint error is followed on the **same connection** by an
outer ROLLBACK and a SELECT of 4. The fixture has no intervening update in this
boundary; variation supplies the evidence that outer rollback undoes changes
after an inner release.

`BEGIN` does not nest: issuing it inside an active transaction would fail,
not create a nested transaction. Savepoints provide the nested rollback markers.
This is reasoning from transaction semantics, not an extra nested-BEGIN probe.

## Runtime and source-review gate

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**

The [Python source](lesson.py) uses the standard-library `sqlite3` binding.
Prerequisite: [Explicit transactions and statement errors](../017/README.md). No earlier code
or database state is reused.

From the clone root, use shared [host-binding discovery and
isolation](../../goals/CONVENTIONS.md#host-binding-fallback) to set reviewed
`PYTHON_BIN`. Require Python **>=3.11**, standard-library `sqlite3` and linked
SQLite **>=3.43.2**. Version 3.43.2 satisfies the SAVEPOINT **3.6.8** minimum
screening requirement; a version number alone does not establish actual behavior.
Review exact [source](lesson.py) and preserve predictions before execution.
`runtime` reads imported metadata only: no connection or SQL. Failed gates block
SQL; do not install or silently substitute tooling.

In a shell without `set -e`, run these four selectors independently, preserving stdout,
stderr, versions and each immediate status separately:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/018/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/018/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/018/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/018/lesson.py boundary
printf 'exit=%s\n' "$?"
```

Cleared environment and `-I -S -B` isolate Python startup and suppress bytecode
writes; they are not an OS sandbox.

## Predictions — preserved before execution

Baseline / variation / boundary contain exactly **11 / 8 / 8 SQL statements**
in the original procedure. Each case opens a fresh literal `sqlite3.connect(":memory:")`,
sets `isolation_level = None` before SQL, executes statements individually and
closes in `finally`. This setting disables the binding's implicit BEGIN, not
SQLite's own implicit transactions. CREATE and the fixture INSERT finish before
explicit BEGIN. No extra SQL, `executescript()`, host commit/rollback calls or
nested-BEGIN probe is used. `.bail off` is a CLI instruction, **not SQL**;
Python exception handling implements only the requested continuation.

In the table, **NR** means columns `None`, rows **not fetched (no result set)**.
This applies to DDL, DML and transaction control; it is not an empty SELECT
(`rows: []`). All successful SELECTs have columns `('n',)`.

| Case / statement | Exact SQL | Predicted columns / rows or outcome |
|---|---|---|
| baseline / 1 | `CREATE TABLE stock(id INTEGER PRIMARY KEY,n INTEGER NOT NULL);` | NR |
| baseline / 2 | `INSERT INTO stock VALUES(1,4),(2,7);` | NR |
| baseline / 3 | `BEGIN;` | NR |
| baseline / 4 | `UPDATE stock SET n=5 WHERE id=1;` | NR |
| baseline / 5 | `SAVEPOINT inner_work;` | NR |
| baseline / 6 | `UPDATE stock SET n=6 WHERE id=1;` | NR |
| baseline / 7 | `ROLLBACK TO inner_work;` | NR |
| baseline / 8 | `SELECT n FROM stock WHERE id=1;` | `('n',)` / `[(5,)]` |
| baseline / 9 | `RELEASE inner_work;` | NR; target retained by ROLLBACK TO |
| baseline / 10 | `COMMIT;` | NR |
| baseline / 11 | `SELECT n FROM stock WHERE id=1;` | `('n',)` / `[(5,)]` |
| variation / 1 | `CREATE TABLE stock(id INTEGER PRIMARY KEY,n INTEGER NOT NULL);` | NR |
| variation / 2 | `INSERT INTO stock VALUES(1,4),(2,7);` | NR |
| variation / 3 | `BEGIN;` | NR |
| variation / 4 | `SAVEPOINT inner_work;` | NR |
| variation / 5 | `UPDATE stock SET n=6 WHERE id=1;` | NR |
| variation / 6 | `RELEASE inner_work;` | NR |
| variation / 7 | `ROLLBACK;` | NR |
| variation / 8 | `SELECT n FROM stock WHERE id=1;` | `('n',)` / `[(4,)]` |
| boundary / 1 | `CREATE TABLE stock(id INTEGER PRIMARY KEY,n INTEGER NOT NULL);` | NR |
| boundary / 2 | `INSERT INTO stock VALUES(1,4),(2,7);` | NR |
| boundary / 3 | `BEGIN;` | NR |
| boundary / 4 | `SAVEPOINT inner_work;` | NR |
| boundary / 5 | `RELEASE inner_work;` | NR |
| boundary / 6 | `ROLLBACK TO inner_work;` | Missing-savepoint error; columns unavailable, no fetched rows |
| boundary / 7 | `ROLLBACK;` | NR |
| boundary / 8 | `SELECT n FROM stock WHERE id=1;` | `('n',)` / `[(4,)]` |

Anticipated diagnostic, **not actual evidence**:

| Statement / phase | Error category | Class | Code | Name | Message |
|---|---|---|---|---|---|
| boundary 6 / execute (includes prepare) | Missing released savepoint | `OperationalError` | 1 | `SQLITE_ERROR` | `no such savepoint: inner_work` |

Only that position, class, code and name allow continuation through ROLLBACK
and SELECT on the same connection. Independently verify the actual diagnostic
identifies the missing savepoint; exact wording is runtime-specific and is not
a continuation gate. A different error category blocks acceptance. Later
successes retain host status **1**. Other error positions, classes, codes or names,
and fetch failures, stop with diagnostics. Unexpected
success of boundary statement 6 stops with gate status **2**, without executing
statements 7–8.

Runtime, baseline and variation predict status **0**, empty stderr. Boundary
predicts status **1** and only the expected statement-6 diagnostics on stderr.
All selectors print `HOST-BINDING FALLBACK`. SQL cases print actual SQL and
numbered execute phases; SELECTs print actual cursor columns, fetch phases and
fetched rows. Errors print actual phase, SQL, class, code, name and message.
Execute includes preparation; this does not separately instrument SQLite's
internal prepare and execution stages.

SQLite supplies values and engine diagnostics. Python supplies exception
wrappers, labels, tuple/list formatting, streams and process control. Host policy
is **0** success, **1** caught SQLite error (including this expected boundary),
**2** usage/import/version gate or unexpected boundary success. These are not
SQLite CLI statuses. The script does not navigate to other lessons or replace
the reviewer's independent comparison with self-asserted result checks.

## Actual evidence and stop

Observed independently on 2026-11-17 after source review and preserved predictions.
Runtime reported Python 3.12.7 / SQLite 3.43.2, status 0 and empty stderr.
All SELECT column labels were `('n',)`. Baseline, variation and boundary had
9, 7 and 6 successful statements without result sets, respectively.

| Case | Actual SELECT results, in order | Host status |
|---|---|---|
| baseline | `[(5,)]`, then `[(5,)]` | 0 |
| variation | `[(4,)]` | 0 |
| boundary | `[(4,)]` after the error and outer ROLLBACK | 1 |

Baseline RELEASE succeeded after ROLLBACK TO, confirming the target remained.
Variation's outer ROLLBACK succeeded after the inner RELEASE and restored 4.
Success stderr was empty. Boundary stderr was:

```text
error position: expected missing savepoint; continuing same connection
error phase: statement 6: execute (includes prepare)
error SQL: 'ROLLBACK TO inner_work;'
error class: OperationalError
error code: 1
error name: 'SQLITE_ERROR'
error message: 'no such savepoint: inner_work'
```

All predictions matched; independent review classified the actual diagnostic as
a missing released savepoint. Exact wording is runtime-specific. The outer
ROLLBACK and subsequent SELECT succeeded on the same connection, with final
host status 1. Source review confirmed explicit `finally` closure and all
processes terminated. Complete learner file/hash inventories were unchanged,
with no database, sidecar or bytecode artifacts. Stop after reviewed comparison
and closure; park unexpected outcomes. **CLI startup/presentation/diagnostics/
status and physical durability remain unverified.**

Sources: SQLite [savepoints](https://www.sqlite.org/lang_savepoint.html) and
[transactions](https://www.sqlite.org/lang_transaction.html); only the original procedure's
fixed syntax and toy fixture are in scope.

Continue to [Conflict actions and rollback scope](../019/README.md).

Course chapter · [Transactions and failure scopes](../../course/06-transactions-and-failure-scopes.md)
