# Compound query multiplicity

## Which compound queries keep duplicate rows?

`UNION ALL` retains duplicate rows: combining `2`, `1`, `2` keeps both copies
of `2`. `UNION` removes duplicates; `EXCEPT` keeps rows from the left not in
the right; `INTERSECT` keeps rows common to both. These set operations remove
duplicates rather than preserving their multiplicity.

Compound operators associate left to right: `1 UNION 2 EXCEPT 1` means
`(1 UNION 2) EXCEPT 1`, yielding `2`. The final `ORDER BY n` governs the complete
compound result, not an individual component. No intermediate row order is
claimed. Every component must return the same number of result columns;
the boundary's one-column and two-column SELECTs cannot form a valid compound.

## Runtime and source-review gate

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**

The [Python source](lesson.py) uses the standard-library `sqlite3` binding. Prerequisite: [Row sources, distinctness and limiting](../008/README.md). No code, database or state is imported from it.

From the clone root, follow [host-binding runtime discovery and
isolation](../../goals/CONVENTIONS.md#host-binding-fallback) to set reviewed
`PYTHON_BIN`. Require Python **>=3.11**, standard-library `sqlite3` and linked
SQLite **>=3.43.2**. Review exact [source](lesson.py) before SQL.
Run `runtime` first: import-only metadata, no connection or SQL. Failed gates
block execution. Capture stdout, stderr and immediate status separately,
without `set -e`; preserve the predictions below before execution.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/009/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/009/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/009/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/009/lesson.py boundary
printf 'exit=%s\n' "$?"
```

## Predictions — preserved before execution

Each SQL case opens one fresh literal `sqlite3.connect(":memory:")`, sets
`isolation_level = None` before SQL, and uses individual `execute` calls.
Exactly these five statements are present; variation uses three separate queries.

| Case / statement | Exact SQL | Predicted columns | Predicted rows / outcome |
|---|---|---|---|
| baseline / 1 | `SELECT 2 AS n UNION ALL SELECT 1 UNION ALL SELECT 2 ORDER BY n;` | `('n',)` | `[(1,), (2,), (2,)]` |
| variation / 1 | `SELECT 2 AS n UNION SELECT 1 UNION SELECT 2 ORDER BY n;` | `('n',)` | `[(1,), (2,)]` |
| variation / 2 | `SELECT 1 AS n UNION SELECT 2 EXCEPT SELECT 1 ORDER BY n;` | `('n',)` | `[(2,)]` |
| variation / 3 | `SELECT 1 AS n INTERSECT SELECT 1 ORDER BY n;` | `('n',)` | `[(1,)]` |
| boundary / 1 | `SELECT 1 UNION SELECT 1,2;` | None returned | Column-count preparation error; no result |

Runtime prints actual versions. SQL cases print actual SQL, execute/fetch phase,
cursor column names and fetched rows. Runtime, baseline and variation predict
empty stderr and host status **0**. Boundary predicts status **1**, no cursor
columns or fetched result, and stderr at `statement 1: execute (includes prepare)`:
`OperationalError`, code `1`, name `'SQLITE_ERROR'`, with a message identifying
unequal result-column counts on the two sides of UNION. Exact wording is not
asserted. Python execute includes preparation, not separate engine instrumentation.

Only that boundary preparation error is expected. Connection, configuration or
fetch errors block acceptance. Exceptions report their actual class, code, name,
message, SQL and phase; no expected error is manufactured. Host policy is **0**
success, **1** caught SQLite error, **2** usage/import/version gate failure or
unexpected boundary success. Any nonzero alone is not a correct boundary result.
SQL values and diagnostics are engine evidence; Python tuple/list formatting,
labels, streams and process statuses are host presentation, not CLI behavior.

## Actual evidence and natural stop

Observed independently on 2026-11-17 after source review and preserved predictions.
Runtime reported Python 3.12.7 / SQLite 3.43.2, empty stderr and status 0.
All successful SELECTs reported `columns: ('n',)`.

| Case | Actual rows, in query order | Host status |
|---|---|---|
| baseline | `[(1,), (2,), (2,)]` | 0 |
| variation | `[(1,), (2,)]`, then `[(2,)]`, then `[(1,)]` | 0 |
| boundary | No result metadata or rows | 1 |

Success stderr was empty. Boundary stderr was:

```text
error phase: statement 1: execute (includes prepare)
error SQL: 'SELECT 1 UNION SELECT 1,2;'
error class: OperationalError
error code: 1
error name: 'SQLITE_ERROR'
error message: 'SELECTs to the left and right of UNION do not have the same number of result columns'
```

All predictions matched; exact wording is runtime-specific. Source review
confirmed explicit `finally` closure, and every process terminated. The complete
learner file/hash inventory was unchanged by execution, with no database,
sidecar or bytecode artifacts. Stop after reviewed comparison and closure;
park unexpected outcomes. **CLI startup/presentation/diagnostics/status and
physical durability remain unverified.**

Source: SQLite [SELECT](https://www.sqlite.org/lang_select.html) (live documentation;
only the fixed lesson syntax is in scope).

Continue to [Join cardinality and outer-row filtering](../010/README.md).

Course chapter · [Rows, sets and joins](../../course/03-rows-sets-and-joins.md)
