# One SQLite expression and its result

An expression can produce a row without a table. `SELECT 1 AS answer;`
returns one value; changing the expression to `1 + 1` changes that value to `2`.
A misspelled statement fails during preparation instead of producing a row.

## Replay from the repository root

This example runs SQLite through Python's standard-library `sqlite3` binding
(**HOST-BINDING FALLBACK**). Recorded evidence uses Python **3.12.7** / SQLite
**3.43.2**. SQLite CLI startup, headers, empty-result presentation, diagnostics
and exit statuses were not tested.

For a guided first run, follow the [operators guide](../../OPERATORS-GUIDE.md#run-the-first-memory-example).
Read [lesson.py](lesson.py) and use the guide to
[replay this lesson’s fixed memory cases](../../OPERATORS-GUIDE.md#replay-a-fixed-memory-case).
[Select an existing direct Python 3.11+ executable](../../OPERATORS-GUIDE.md#select-and-check-an-existing-interpreter),
set `PYTHON_BIN`, and require linked SQLite >=3.43.2. No installation is included. In a POSIX shell,
first run the import-only gate, which opens no database:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/001/lesson.py runtime
printf 'exit=%s\n' "$?"
```

Stop on a failed import or version gate. Within an authorized SQL execution
scope, run each fixed case separately. Use a shell without `set -e` so the
negative case's status is recorded; retain stdout, stderr and immediate status.
The cleared environment and `-I -S -B` isolate Python startup and prevent bytecode
writes; they are not an OS sandbox.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/001/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/001/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/001/lesson.py malformed
printf 'exit=%s\n' "$?"
```

## Predictions — preserve before execution

Every case prints `HOST-BINDING FALLBACK` on stdout. The remaining predicted
observations are below; these are **not measured output**.

| Case | Exact SQL | Predicted cursor columns | Predicted fetched rows | Predicted error / stderr | Host exit status |
|---|---|---|---|---|---|
| baseline | `SELECT 1 AS answer;` | `('answer',)` | `[(1,)]` | None; empty stderr | 0 |
| variation | `SELECT 1 + 1 AS answer;` | `('answer',)` | `[(2,)]` | None; empty stderr | 0 |
| malformed | `SELEC 1 AS answer;` | Not available: execute fails | Not fetched; no result row | `OperationalError`, code `1`, name `SQLITE_ERROR`; syntax/prepare message (wording not asserted) | 1 |

`AS answer` names the result column; it does not store a value. The source reads
actual metadata from `cursor.description` and values from `fetchall()`. The
malformed case prints no columns or rows. Caught SQLite errors exit 1; successful
cases exit 0; unexpected malformed-case success or usage/version failures exit 2.
Compare values and error categories as well as status.

## Actual evidence — HOST-BINDING FALLBACK

Independently observed on 2026-11-16 with Python 3.12.7 and linked SQLite 3.43.2,
after source review and preservation of the prediction table above. All three
cases match their predictions. Every invocation printed `HOST-BINDING FALLBACK`
on stdout; the table gives the remaining stdout and the entire stderr.

| Case | Actual remaining stdout | Actual stderr | Host exit status |
|---|---|---|---|
| runtime | Python 3.12.7 build description; `linked SQLite: 3.43.2` | Empty | 0 |
| baseline | `columns: ('answer',)` then `rows: [(1,)]` | Empty | 0 |
| variation | `columns: ('answer',)` then `rows: [(2,)]` | Empty | 0 |
| malformed | None; no cursor result | `error class: OperationalError`, `error code: 1`, `error name: 'SQLITE_ERROR'`, `error message: 'near "SELEC": syntax error'` (one per line) | 1 |

The exact diagnostic wording belongs to this runtime; the portable boundary is
an `OperationalError` with `SQLITE_ERROR`, not a NULL or an empty successful
result. Python's tuples, lists and labels are host presentation; exit 1 is the
source's policy for caught SQLite errors.

Each SQL case opens one fresh literal `:memory:` connection, attempts its fixed
statement and closes in `finally`. The recorded runs left no database, sidecar
or bytecode artifacts. Closure discards memory state and proves no durability.

Next: [Ordering and filtering two rows](../002/README.md).

Course chapter · [Expressions, NULL and errors](../../course/01-expressions-null-and-errors.md)
