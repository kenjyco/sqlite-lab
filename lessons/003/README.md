# NULL and three-valued predicates

## When does a predicate return NULL?

SQL NULL represents missing/unknown information. `NULL=NULL` is unknown
(SQL NULL), not true or false; `NULL IS NULL` is true. With `AND`, true AND
unknown remains unknown, but false AND unknown is false: the false operand
already determines that the conjunction cannot be true.

`2 NOT IN (1,NULL)` is unknown: although 2 differs from 1, its comparison
with NULL is unknown. Used as a WHERE predicate, this null-containing list
would remove every candidate (matches are false; other comparisons remain
unknown). Replacing NULL with the nonmatching value 3 makes `2 NOT IN (1,3)`
true. `coalesce(NULL,7)` returns the first non-NULL argument, 7.
`CASE WHEN NULL THEN 1 ELSE 9 END` takes ELSE because WHEN needs true.
Likewise, WHERE keeps only true, not false or unknown: `SELECT 8 WHERE NULL;`
succeeds with **zero rows**, distinct from both a row containing NULL and a
name-resolution error from `SELECT missing_column;`.

## Reviewed runtime and replay

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**
The [Python source](lesson.py) uses the standard-library `sqlite3` binding. Prerequisite: [Two rows, projection, filtering and order](../002/README.md). Each case is
standalone; no earlier lesson's code or database is reused.

Work from the standalone clone root. Follow the guide to
[select the interpreter](../../OPERATORS-GUIDE.md#select-and-check-an-existing-interpreter) and
[replay this lesson’s fixed memory cases](../../OPERATORS-GUIDE.md#replay-a-fixed-memory-case).
Bind `PYTHON_BIN` to a reviewed existing absolute interpreter executable.
Require Python **>=3.11**, standard-library `sqlite3`, and linked SQLite
**>=3.43.2**. No installation or silent runtime substitution. Review the exact
[lesson source](lesson.py) before execution; preserve the predictions below first.

First run the import-only gate (no connection or SQL):

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/003/lesson.py runtime
printf 'exit=%s\n' "$?"
```

Record the reviewed executable, Python and linked SQLite versions, stdout,
stderr and immediate status. Failed import/version gates block SQL execution.
After source review and execution authorization, run each selector in a fresh
process/connection, recording the same evidence separately:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/003/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/003/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/003/lesson.py boundary
printf 'exit=%s\n' "$?"
```

Use a shell that continues after nonzero status, not `set -e`. The cleared
environment and `-I -S -B` isolate Python startup and suppress bytecode writes;
they are not an OS sandbox. This measures the binding, not CLI startup.

## Predictions — preserve before execution

All selectors print `HOST-BINDING FALLBACK`. Runtime also prints actual Python
and linked SQLite versions; predicted status is 0 and stderr empty. SQL cases
print each statement number and exact SQL before attempting it. The following
are predictions, **not measured output**:

| Case / statement | Exact SQL | Predicted cursor column labels | Predicted fetched rows |
|---|---|---|---|
| baseline / 1 | `SELECT NULL=NULL, NULL IS NULL, 1 AND NULL, 0 AND NULL;` | `('NULL=NULL', 'NULL IS NULL', '1 AND NULL', '0 AND NULL')` | `[(None, 1, None, 0)]` |
| baseline / 2 | `SELECT 2 NOT IN (1,NULL), coalesce(NULL,7), CASE WHEN NULL THEN 1 ELSE 9 END;` | `('2 NOT IN (1,NULL)', 'coalesce(NULL,7)', 'CASE WHEN NULL THEN 1 ELSE 9 END')` | `[(None, 7, 9)]` |
| variation / 1 | `SELECT 1=1, 1 IS NULL, 1 AND 1, 0 AND 1;` | `('1=1', '1 IS NULL', '1 AND 1', '0 AND 1')` | `[(1, 0, 1, 0)]` |
| variation / 2 | `SELECT 2 NOT IN (1,3);` | `('2 NOT IN (1,3)',)` | `[(1,)]` |
| boundary / 1 | `SELECT 8 WHERE NULL;` | `('8',)` | `[]` |
| boundary / 2 | `SELECT missing_column;` | Unavailable: execute fails | Not fetched; no result |

Baseline and variation predict empty stderr and host status **0**. Boundary
predicts its first SELECT succeeds, then the second fails name resolution:
`OperationalError`, code `1`, name `'SQLITE_ERROR'`, message identifying
`missing_column` as unavailable (exact wording is not asserted). Expected
error phase is `statement 2: execute (includes prepare)`, with exact error SQL
`'SELECT missing_column;'`; host status **1**. No columns/rows are reported for
the failed statement. Python's execute combines preparation/execution; this
is not separate instrumentation of internal engine phases.

Column labels and rows come from the cursor. SQLite evaluates every expression;
Python `None` only represents returned SQL NULL. Formatting and statuses are
host policy: 0 success, 1 caught SQLite error, 2 usage/version gate or unexpected
negative success. An error in connection, statement 1 or fetch is unexpected;
status 1 alone never establishes the required boundary error.

## Actual evidence and stop

Independently observed on 2026-11-17 after source review and preservation of
the predictions above. Runtime reported Python 3.12.7 / linked SQLite 3.43.2,
empty stderr and status 0. All column labels matched the prediction table.

| Case | Actual fetched rows, in statement order | stderr | Host exit |
|---|---|---|---|
| baseline | `[(None, 1, None, 0)]`, then `[(None, 7, 9)]` | Empty | 0 |
| variation | `[(1, 0, 1, 0)]`, then `[(1,)]` | Empty | 0 |
| boundary | `[]`, then no result for the failed statement | Below | 1 |

```text
error phase: statement 2: execute (includes prepare)
error SQL: 'SELECT missing_column;'
error class: OperationalError
error code: 1
error name: 'SQLITE_ERROR'
error message: 'no such column: missing_column'
```

All predictions matched. Exact diagnostic wording is an observation for this
runtime. Source review confirmed one literal in-memory connection and explicit
`finally` closure per SQL invocation; all processes terminated. The complete
learner file/hash inventory was unchanged by execution: no database, sidecar or
bytecode artifacts appeared. No code or state comes from another lesson.

Stop after comparing every result and error with the predictions and reviewing
closure/artifacts; park unexpected results or failed gates. No durability claim
follows. **CLI startup, presentation, diagnostics and status remain unverified.**

Source: SQLite [SQL expressions](https://www.sqlite.org/lang_expr.html)
(live documentation; only the lesson's fixed syntax is in scope).

Continue to [Arithmetic and explicit conversion](../004/README.md).

Course chapter · [Expressions, NULL and errors](../../course/01-expressions-null-and-errors.md)
