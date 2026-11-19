# Scalar and correlated subqueries

## What does a subquery return when nothing matches?

The inner `WHERE bin=bins.id` references the current outer bin: this is
correlation, not a claim about physical execution order. `EXISTS` returns integer
**0 or 1** according to whether any matching row exists; it does not return the
stored value. The variation instead selects a scalar value: bin 1 yields 4,
while bin 2's empty scalar subquery yields SQL NULL (Python `None`).

SQLite uses the first row of a scalar subquery even without `LIMIT`, as boundary
query 1 demonstrates. `ORDER BY value` makes that choice meaningful here; there
is no promise about which row an unordered scalar subquery would choose.
Multiple rows are allowed, but multiple columns are not: boundary query 2 must
fail because its scalar subquery selects two columns.

## Runtime and source-review gate

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**

The [Python source](lesson.py) uses the standard-library `sqlite3` binding. Prerequisite: [Join cardinality and outer-row filtering](../010/README.md).
No code, database or state is imported.

From the clone root, follow shared [host-binding discovery and
isolation](../../goals/CONVENTIONS.md#host-binding-fallback) to set reviewed
`PYTHON_BIN`. Require Python **>=3.11**, standard-library `sqlite3` and linked
SQLite **>=3.43.2**. Review exact [source](lesson.py) before authorized SQL.
Run `runtime` first: import-only metadata, no connection or SQL. Failed gates
block execution; do not install or substitute tools. Preserve predictions and
capture stdout, stderr and immediate status separately, without `set -e`.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/011/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/011/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/011/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/011/lesson.py boundary
printf 'exit=%s\n' "$?"
```

## Predictions — preserved before execution

Each SQL case uses a fresh literal `sqlite3.connect(":memory:")`, sets
`isolation_level = None` before SQL, and executes statements individually.
Every case first executes exactly these four statements, with no extra SQL:

```sql
CREATE TABLE bins(id INTEGER);
CREATE TABLE contents(bin INTEGER, value INTEGER);
INSERT INTO bins VALUES(1),(2);
INSERT INTO contents VALUES(1,9),(1,4);
```

Each setup statement predicts DDL/DML success: `columns: None` and
`rows: not fetched (no result set)`, not a successful empty SELECT.
Queries follow in the listed order; column labels below are full expression text.

| Case / query | Exact SQL | Predicted columns | Predicted rows / outcome |
|---|---|---|---|
| baseline / 1 | `SELECT id,EXISTS(SELECT 1 FROM contents WHERE bin=bins.id) FROM bins ORDER BY id;` | `('id', 'EXISTS(SELECT 1 FROM contents WHERE bin=bins.id)')` | `[(1, 1), (2, 0)]` |
| variation / 1 | `SELECT id,(SELECT value FROM contents WHERE bin=bins.id ORDER BY value LIMIT 1) FROM bins ORDER BY id;` | `('id', '(SELECT value FROM contents WHERE bin=bins.id ORDER BY value LIMIT 1)')` | `[(1, 4), (2, None)]` |
| boundary / 1 | `SELECT (SELECT value FROM contents ORDER BY value);` | `('(SELECT value FROM contents ORDER BY value)',)` | `[(4,)]` |
| boundary / 2 | `SELECT (SELECT bin,value FROM contents);` | None returned | Scalar-subquery column-count preparation error; no fetched rows |

Runtime, baseline and variation predict empty stderr and host status **0**.
Boundary query 1 must succeed with `[(4,)]` before query 2 is attempted.
Only query 2 predicts an error, at `query 2: execute (includes prepare)`:
`OperationalError`, code `1`, name `'SQLITE_ERROR'`, message identifying a
scalar subquery with two columns where one is required (anticipated
`sub-select returns 2 columns - expected 1`; exact wording not asserted).
Boundary predicts host status **1**. Setup errors or a query 1 error are
unexpected failures, not the required boundary observation.

The program reports actual SQL/phase, DDL/DML success or actual cursor columns
and fetched rows, and error phase/SQL/class/code/name/message. Execute includes
prepare; it is not separate internal engine instrumentation. SQL values/errors
are engine evidence; Python formatting, labels, streams and statuses are host
policy: **0** success, **1** caught SQLite error, **2** usage/import/version gates,
a wrong boundary query 1 value, or unexpected boundary query 2 success.
Status alone is not acceptance. `None` represents SQL NULL; `[]` would mean a
successful zero-row SELECT, not an error or missing result set.

## Actual evidence and stop

Observed independently on 2026-11-17 after source review and preserved predictions.
Runtime reported Python 3.12.7 / SQLite 3.43.2; status 0 and empty stderr.
All four setup statements succeeded in every SQL case without result sets.
Successful column labels matched the prediction table.

| Case | Actual query rows, in order | Host status |
|---|---|---|
| baseline | `[(1, 1), (2, 0)]` | 0 |
| variation | `[(1, 4), (2, None)]` | 0 |
| boundary | Query 1: `[(4,)]`; query 2: no result | 1 |

Success stderr was empty. Boundary stderr was:

```text
error phase: query 2: execute (includes prepare)
error SQL: 'SELECT (SELECT bin,value FROM contents);'
error class: OperationalError
error code: 1
error name: 'SQLITE_ERROR'
error message: 'sub-select returns 2 columns - expected 1'
```

All predictions matched; exact diagnostic wording is runtime-specific.
Source review confirmed explicit `finally` closure; all processes terminated.
The complete learner file/hash inventory was unchanged, with no database,
sidecar or bytecode artifacts. Stop after reviewed comparison and closure;
park unexpected outcomes. **CLI startup/presentation/diagnostics/status and
physical durability remain unverified.**

Source: SQLite [expressions](https://www.sqlite.org/lang_expr.html) (live
documentation; only the fixed lesson syntax is in scope).

Continue to [Aggregation and group boundaries](../012/README.md).

Course chapter · [Subqueries and aggregation](../../course/04-subqueries-and-aggregation.md)
