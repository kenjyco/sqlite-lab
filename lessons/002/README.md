# Ordering and filtering two rows

The fixture inserts `(2,'beta')` before `(1,'alpha')`. `SELECT label` projects
only the label, while `ORDER BY n` explicitly orders by a column not projected.
Insertion order is not the output-order rule; without `ORDER BY`, no particular
row order is promised. `WHERE n > 1` selects a subset; `WHERE n > 2` selects
zero rows, not a row containing SQL NULL. Explicit `NOT NULL` rejects the bad
INSERT. A subsequent baseline SELECT in the **same connection** observes the
two surviving rows before closure; this is not a durability or transaction
experiment.

Prerequisite: [One SQLite expression and its result](../001/README.md).

## Replay from the repository root

This example runs SQLite through Python's standard-library `sqlite3` binding
(**HOST-BINDING FALLBACK**). Recorded evidence uses Python **3.12.7** / SQLite
**3.43.2**. SQLite CLI startup, headers, empty-result presentation, diagnostics
and exit statuses were not tested.

Read [lesson.py](lesson.py) and use the guide to
[replay this lesson’s fixed memory cases](../../OPERATORS-GUIDE.md#replay-a-fixed-memory-case).
[Select an existing direct Python 3.11+ executable](../../OPERATORS-GUIDE.md#select-and-check-an-existing-interpreter),
set `PYTHON_BIN`, and require linked SQLite >=3.43.2. No installation is included. In a POSIX shell,
first run the import-only gate, which opens no database:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/002/lesson.py runtime
printf 'exit=%s\n' "$?"
```

Stop on a failed import or version gate. Within an authorized SQL execution
scope, run each fixed case separately. Use a shell without `set -e` so the
negative case's status is recorded; retain stdout, stderr and immediate status.
The cleared environment and `-I -S -B` isolate Python startup and prevent bytecode
writes; they are not an OS sandbox.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/002/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/002/lesson.py filter
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/002/lesson.py empty
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/002/lesson.py notnull
printf 'exit=%s\n' "$?"
```

## Predictions — preserve before execution

Every SQL case opens one fresh literal `sqlite3.connect(":memory:")` connection
and executes exactly this fixed setup:

```sql
CREATE TABLE sample(n INTEGER NOT NULL, label TEXT NOT NULL);
INSERT INTO sample VALUES (2,'beta'),(1,'alpha');
```

Each prints `HOST-BINDING FALLBACK` on stdout, then actual cursor `columns:`
and fetched `rows:`. Predictions below are **not measured output**.

| Case | SQL after setup | Predicted columns | Predicted fetched rows | Predicted stderr | Host exit |
|---|---|---|---|---|---|
| baseline | `SELECT label FROM sample ORDER BY n;` | `('label',)` | `[('alpha',), ('beta',)]` | Empty | 0 |
| filter | `SELECT label FROM sample WHERE n > 1 ORDER BY n;` | `('label',)` | `[('beta',)]` | Empty | 0 |
| empty | `SELECT label FROM sample WHERE n > 2 ORDER BY n;` | `('label',)` | `[]` | Empty | 0 |
| notnull | `INSERT INTO sample VALUES (NULL,'bad');` then `SELECT label FROM sample ORDER BY n;` in the same connection | `('label',)` from SELECT | `[('alpha',), ('beta',)]` from surviving-state SELECT | Phase `notnull INSERT`; `IntegrityError`, code `1299`, name `SQLITE_CONSTRAINT_NOTNULL`; NOT NULL diagnostic (wording not asserted) | 1 |

The source reads actual metadata and rows from the cursor. Python `[]` means
zero rows; SQL NULL would appear as `None` inside a row. The rejected INSERT
reports an exception, then the SELECT observes surviving state before closure.
Setup and observation failures have separate error phases and are not evidence
of the expected NOT NULL rejection.

Caught SQLite errors exit 1, after the surviving-state query for the expected
rejection. Success exits 0; usage/version failures or unexpected negative-case
success exit 2. Python formatting and these statuses are host policies, not CLI
behavior. Compare rows, error phase and SQLite code/name as well as status.

## Actual evidence — HOST-BINDING FALLBACK

Independently observed on 2026-11-16 with Python 3.12.7 and linked SQLite 3.43.2,
after review of the exact source and preservation of the predictions above.
All four cases match those predictions. Every invocation printed
`HOST-BINDING FALLBACK` on stdout. All four SQL cases reported
`columns: ('label',)`; the remaining observations follow.

| Case | Actual rows | Actual stderr | Host exit |
|---|---|---|---|
| baseline | `[('alpha',), ('beta',)]` | Empty | 0 |
| filter | `[('beta',)]` | Empty | 0 |
| empty | `[]` | Empty | 0 |
| notnull | `[('alpha',), ('beta',)]` from surviving-state SELECT | Diagnostic below | 1 |

The import-only gate printed Python 3.12.7's build description and
`linked SQLite: 3.43.2`, with empty stderr and status 0. The negative case's
entire stderr was:

```text
error phase: notnull INSERT
error class: IntegrityError
error code: 1299
error name: 'SQLITE_CONSTRAINT_NOTNULL'
error message: 'NOT NULL constraint failed: sample.n'
```

The wording is runtime-specific. The failed INSERT is distinct from the
successful zero-row SELECT. The subsequent ordered projection observes both
valid labels and no `bad` row **in the same connection** before closure.
The recorded runs left no database, sidecar or bytecode artifacts.

Each selector starts with a fresh literal `:memory:` connection and fixed setup;
`finally` closes it on success or failure. No state carries between invocations,
and no file cleanup or durability claim follows.

Next: [NULL and three-valued predicates](../003/README.md).

Course chapter · [Expressions, NULL and errors](../../course/01-expressions-null-and-errors.md)
