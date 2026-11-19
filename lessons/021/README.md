# UPSERT and returned change values

## Which value does UPSERT update?

UPSERT handles a uniqueness conflict: the variation updates the existing `red`
row, adding stored `tally.n` (1) to proposed `excluded.n` (2). It is not
REPLACE's deletion of the conflicting row followed by insertion. `excluded`
refers to the proposed insertion values, not another stored row.

`DO NOTHING` does not catch a NOT NULL violation. The boundary must report that
failure and then inspect the surviving `red` row on the same connection.

DML can have a result set: `RETURNING k,n` supplies top-level statement output.
Returned values alone are not proof of committed stored state; the subsequent
SELECT independently inspects state on this connection after fully draining
RETURNING. Per the [RETURNING source contract](https://www.sqlite.org/lang_returning.html),
this output is not composable as a DML subquery. No extra SQL tests that limit
here. Each RETURNING has one row; this makes no RETURNING row-order promise.

## Runtime gate and commands

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**

The [Python source](lesson.py) uses the standard-library `sqlite3` binding. Prerequisite:
[Conflict actions and rollback scope](../019/README.md). No earlier code or state is reused.

From the clone root, follow shared [host-binding discovery and
isolation](../../goals/CONVENTIONS.md#host-binding-fallback) to set reviewed
`PYTHON_BIN`. Require Python **>=3.11**, standard-library `sqlite3`, and linked
SQLite **>=3.43.2**. UPSERT's **3.24.0** and RETURNING's **3.35.0** minima are
syntax screens, not acceptance of a particular build: required behavior still
needs these exact cases. `runtime` reports imported version metadata only,
without opening a connection or issuing SQL. Failed gates block SQL. Park a
genuinely unsupported build without installing or substituting tools; the
conditional-core label alone is not a reason to skip supported cases.

Review [lesson.py](lesson.py) and preserve predictions before separately
authorized execution. In a shell without `set -e`, run these four selectors
independently, capturing stdout, stderr and each immediate status separately:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/021/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/021/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/021/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/021/lesson.py boundary
printf 'exit=%s\n' "$?"
```

Cleared environment and `-I -S -B` isolate Python startup and suppress bytecode
writes; they are not an OS sandbox.

## Predictions — preserved before execution

Baseline / variation / boundary contain exactly **3 / 4 / 4 SQL statements**.
Each case opens a fresh literal `sqlite3.connect(":memory:")`, sets
`isolation_level = None` before SQL, executes statements individually and closes
in `finally`. This disables the binding's implicit BEGIN, not SQLite's implicit
statement transactions. No extra SQL/probes, `executescript()`, host commit or
rollback calls are used. The CLI handles `.bail off` before SQL reaches SQLite. The
host implements only the specific expected-error continuation.

**NR** below means `columns: None`, rows **not fetched (no result set)**, not
an empty result `[]`. All successful result sets anticipate actual column
labels `('k', 'n')`, obtained from `cursor.description`; actual rows come from
`fetchall()`, including INSERT RETURNING, fully drained before later SELECT.

| Case / statement | Exact SQL | Predicted outcome |
|---|---|---|
| all / 1 | `CREATE TABLE tally(k TEXT PRIMARY KEY,n INTEGER NOT NULL);` | NR |
| baseline / 2 | `INSERT INTO tally VALUES('red',1) RETURNING k,n;` | returned `[('red', 1)]` |
| baseline / 3 | `SELECT k,n FROM tally ORDER BY k;` | stored `[('red', 1)]` |
| variation, boundary / 2 | `INSERT INTO tally VALUES('red',1);` | NR |
| variation / 3 | `INSERT INTO tally VALUES('red',2) ON CONFLICT(k) DO UPDATE SET n=tally.n+excluded.n RETURNING k,n;` | returned `[('red', 3)]` |
| variation / 4 | `SELECT k,n FROM tally ORDER BY k;` | stored `[('red', 3)]` |
| boundary / 3 | `INSERT INTO tally VALUES('blue',NULL) ON CONFLICT(k) DO NOTHING;` | NOT NULL error; columns unavailable, no fetched rows |
| boundary / 4 | `SELECT k,n FROM tally ORDER BY k;` | stored `[('red', 1)]` |

Anticipated boundary diagnostic, **not actual evidence**: statement **3**, phase
**execute (includes prepare)**, class `IntegrityError`, code **1299**, name
`SQLITE_CONSTRAINT_NOTNULL`, message `NOT NULL constraint failed: tally.n`.
Exact wording is runtime-specific; the reviewer must verify the actual category.
Only that statement with that class/code/name permits continuation on the same
connection. Its later SELECT must retain host status **1**. Wrong/other SQLite
errors, including fetch failures, stop immediately. Unexpected success of
boundary statement 3 stops with gate status **2**, before SELECT.

Runtime, baseline and variation predict status **0** and empty stderr. Boundary
predicts status **1** with only the expected diagnostic on stderr. Every selector
prints `HOST-BINDING FALLBACK`. SQL cases print actual numbered SQL and execute
phase, then no-result-set labels or actual columns, fetch phase and rows. Errors
print actual phase, SQL, class, code, name and message. Execute includes prepare;
these are host call phases, not separate instrumentation of engine phases.

SQLite supplies values and engine diagnostics; Python supplies exception
wrappers, tuple/list formatting, labels, streams and process control. Host
policy is **0** success, **1** caught SQLite error (including intentional error),
**2** usage/import/version gate or unexpected expected-error-statement success.
These are not CLI statuses.

## Actual evidence and stop

Observed independently on 2026-11-17 after exact source review. Runtime reported
Python 3.12.7 / SQLite 3.43.2, status 0 and empty stderr. The actual cases
establish this build's required UPSERT and RETURNING behavior.

| Case | Actual fetched rows, in order | Host status |
|---|---|---|
| baseline | returned `[('red', 1)]`; stored `[('red', 1)]` | 0 |
| variation | returned `[('red', 3)]`; stored `[('red', 3)]` | 0 |
| boundary | stored `[('red', 1)]` after rejected INSERT | 1 |

All result columns were `('k', 'n')`. RETURNING was fully fetched before each
subsequent SELECT. Baseline and variation had empty stderr. Boundary statement 3,
`INSERT INTO tally VALUES('blue',NULL) ON CONFLICT(k) DO NOTHING;`, failed at
`execute (includes prepare)` with `IntegrityError`, code **1299**, name
`SQLITE_CONSTRAINT_NOTNULL`, message `NOT NULL constraint failed: tally.n`.
Independent review confirmed the NOT NULL category; wording is runtime-specific.
The later SELECT succeeded on the same connection while host status remained 1.
Successful statements without result sets numbered 1 / 2 / 2 respectively.
All predictions matched. Processes terminated,
explicit closure was reviewed, and complete file/hash inventories were unchanged
with no database, sidecar or bytecode artifacts. Stop after these comparisons
and closure; park unexpected outcomes.

Explicit `finally` closure discards the memory state. No disk database, extension
or external resource is used. Host observations do not verify CLI startup,
presentation, diagnostics or exit status, nor durability, crash recovery or
concurrent safety. Returned values and same-connection SELECTs prove no durable
commit.

Sources: SQLite [UPSERT](https://www.sqlite.org/lang_upsert.html) and
[RETURNING](https://www.sqlite.org/lang_returning.html); only the fixed lesson
syntax and toy fixture are in scope. Sources consulted 2026-11-17; the
non-composability limit is documentary reasoning, not an extra executed case.

Continue to [Views as stored queries](../022/README.md).

Course chapter · [Foreign keys and UPSERT](../../course/07-foreign-keys-and-upsert.md)
