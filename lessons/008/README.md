# Row sources, distinctness and limiting

## Which rows survive sorting, DISTINCT and LIMIT?

`VALUES(2),(1),(2)` supplies three rows. Ordinary SELECT retains duplicates;
`ORDER BY n` sorts the projected values as `1, 2, 2`. The result alias `n` is
valid in this ORDER BY. DISTINCT removes duplicate projected rows before the
ordered slice: `1, 2` becomes one row `2` after skipping one and taking one.
OFFSET is meaningful here against an explicit order, not insertion order.

`LIMIT 0` succeeds with a result column but no rows; it does not return NULL.
In the separate boundary statement, `n+1` cannot reference the sibling select
expression's result alias `n`: the VALUES source exposes `column1`, not `n`.
This contrasts ORDER BY with a sibling select expression only; it is not a
rule about alias availability across all SQL clauses.

## Runtime and source-review gate

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**

The [Python source](lesson.py) uses the standard-library `sqlite3` binding. Prerequisites: [Two rows, projection, filtering and order](../002/README.md) and [Affinity in comparisons and collations](../007/README.md).
No code, database or state is imported from those lessons.

From the clone root, follow [host-binding tool discovery and
isolation](../../goals/CONVENTIONS.md#host-binding-fallback) to set the reviewed
`PYTHON_BIN`. Require Python **>=3.11**, standard-library `sqlite3` and linked
SQLite **>=3.43.2**. Review exact [source](lesson.py) before execution. Run
`runtime` first: import-only version metadata, no connection or SQL. A failed
gate blocks SQL; do not install or substitute tooling. Preserve predictions.
Capture stdout, stderr and immediate status separately, without `set -e`:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/008/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/008/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/008/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/008/lesson.py boundary
printf 'exit=%s\n' "$?"
```

## Predictions — preserved before execution

Each SQL selector owns one fresh literal `sqlite3.connect(":memory:")`, sets
`isolation_level = None` before SQL, and executes only its listed statements,
individually. There are exactly four SQL statements across the three cases.

| Case / statement | Exact SQL | Predicted columns | Predicted rows / outcome |
|---|---|---|---|
| baseline / 1 | `SELECT column1 AS n FROM (VALUES(2),(1),(2)) ORDER BY n;` | `('n',)` | `[(1,), (2,), (2,)]` |
| variation / 1 | `SELECT DISTINCT column1 AS n FROM (VALUES(2),(1),(2)) ORDER BY n LIMIT 1 OFFSET 1;` | `('n',)` | `[(2,)]` |
| boundary / 1 | `SELECT column1 AS n FROM (VALUES(1)) LIMIT 0;` | `('n',)` | `[]`, success |
| boundary / 2 | `SELECT column1 AS n, n+1 FROM (VALUES(1));` | None returned | Name-resolution error, no fetched rows |

All selectors print `HOST-BINDING FALLBACK`; runtime prints actual versions.
SQL cases print actual SQL and phase, cursor labels from `cursor.description`,
and rows from `fetchall()`. Runtime, baseline and variation predict empty
stderr and host status **0**. Boundary first prints the successful empty result,
then predicts stderr with phase `statement 2: execute (includes prepare)`,
`OperationalError`, code `1`, name `'SQLITE_ERROR'`, and a message identifying
`n` as unresolved (anticipated `no such column: n`; wording is not asserted).
Boundary predicts host status **1**, not successful empty-result status.

Only that name-resolution error at boundary statement 2 is expected.
Connection/configuration, boundary statement 1 or fetch errors block acceptance.
Errors print actual phase, SQL, exception class/code/name/message and stop.
Python execute includes preparation; this is not separate engine instrumentation.
Host policy: **0** success, **1** caught SQLite error, **2** usage/import/version
failure or unexpected boundary statement 2 success. Status alone proves nothing.
SQL values/errors are engine evidence; Python tuple/list formatting, labels,
streams and statuses are host presentation. `[]` means zero rows, not SQL NULL
(which Python would represent as `None` inside a row).

## Actual evidence and natural stop

Observed independently on 2026-11-17 after source review and preserved predictions.
Runtime reported Python 3.12.7 / SQLite 3.43.2, empty stderr and status 0.
Every successful SELECT reported `columns: ('n',)`.

| Case | Actual rows | Host status |
|---|---|---|
| baseline | `[(1,), (2,), (2,)]` | 0 |
| variation | `[(2,)]` | 0 |
| boundary | `[]`, then no result for statement 2 | 1 |

Success stderr was empty. Boundary stderr was:

```text
error phase: statement 2: execute (includes prepare)
error SQL: 'SELECT column1 AS n, n+1 FROM (VALUES(1));'
error class: OperationalError
error code: 1
error name: 'SQLITE_ERROR'
error message: 'no such column: n'
```

All predictions matched; exact diagnostic wording is runtime-specific.
Source review confirmed explicit `finally` closure and all processes terminated.
The complete learner file/hash inventory stayed unchanged during execution;
no database, sidecar or bytecode artifacts appeared. Stop after reviewed
comparison and closure; park unexpected outcomes. **CLI startup/presentation/
diagnostics/status and physical durability remain unverified.**

Source: SQLite [SELECT](https://www.sqlite.org/lang_select.html) (live documentation;
only the fixed lesson syntax is in scope).

Continue to [Compound query multiplicity](../009/README.md).

Course chapter · [Rows, sets and joins](../../course/03-rows-sets-and-joins.md)
