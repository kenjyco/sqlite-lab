# Aggregation and group boundaries

## What does each aggregate count?

`count(*)` counts rows; `count(x)` counts only non-NULL x values. `sum(x)`
ignores NULL inputs but returns NULL when there are no non-NULL inputs;
`total(x)` instead returns floating-point 0.0 in that case. Thus group a has
three rows but two counted x values and a sum of 2; group b has one row but
no counted x values, NULL sum and 0.0 total.

`GROUP BY g` produces one result row per group, not per input row. `WHERE`
filters input rows before grouping and cannot use `sum(x)` here. `HAVING`
filters groups using aggregate results: `HAVING count(x)>0` removes b.
The ungrouped aggregate over `WHERE 0` still returns **one aggregate row**,
with count 0 and sum NULL. By contrast, grouped empty input has no groups
and therefore no result rows; that is reasoning here, not an added SQL probe.

The variation's `label` is a **bare column**: neither grouped nor aggregated.
For a, predict only membership in `{'first', 'middle', 'last'}`, never an
exact label. For b, the sole possible label is `'only'` and the count is 1.
A later measured label for a is an observation, not a selection guarantee.
`ORDER BY g` orders output groups; it does not choose their bare labels.
No performance or physical-order claim follows.

## Runtime and source-review gate

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**

The [Python source](lesson.py) uses the standard-library `sqlite3` binding.
Prerequisites: [Scalar and correlated subqueries](../011/README.md) and
[NULL and three-valued predicates](../003/README.md). No prior code, database or state is imported.

From the clone root, follow shared [host-binding discovery and
isolation](../../goals/CONVENTIONS.md#host-binding-fallback) to set reviewed
`PYTHON_BIN`. Require Python **>=3.11**, standard-library `sqlite3` and linked
SQLite **>=3.43.2**. Review exact [source](lesson.py) before authorized SQL.
Run `runtime` first: metadata only, no connection or SQL. Failed gates block
execution; do not install or substitute tools. Preserve predictions and capture
stdout, stderr and immediate status separately, without `set -e`.
Run each case independently from the clone root:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/012/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/012/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/012/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/012/lesson.py boundary
printf 'exit=%s\n' "$?"
```

## Predictions — preserved before execution

Each SQL case uses a fresh literal `sqlite3.connect(":memory:")`, sets
`isolation_level = None` before SQL, and executes statements individually.
Each first executes exactly this fixture, with no extra SQL or probes:

```sql
CREATE TABLE readings(g TEXT,x INTEGER,label TEXT);
INSERT INTO readings VALUES('a',1,'first'),('a',NULL,'middle'),('a',1,'last'),('b',NULL,'only');
```

Both setup statements predict DDL/DML success: `columns: None` and
`rows: not fetched (no result set)`, not an empty SELECT result.
Queries follow in the listed order; column labels are full expression text.

| Case / query | Exact SQL | Predicted columns | Predicted rows / outcome |
|---|---|---|---|
| baseline / 1 | `SELECT g,count(*),count(x),sum(x),total(x) FROM readings GROUP BY g ORDER BY g;` | `('g', 'count(*)', 'count(x)', 'sum(x)', 'total(x)')` | `[('a', 3, 2, 2, 2.0), ('b', 1, 0, None, 0.0)]` |
| variation / 1 | `SELECT g,sum(x) FROM readings GROUP BY g HAVING count(x)>0 ORDER BY g;` | `('g', 'sum(x)')` | `[('a', 2)]` |
| variation / 2 | `SELECT count(*),sum(x) FROM readings WHERE 0;` | `('count(*)', 'sum(x)')` | `[(0, None)]` |
| variation / 3 | `SELECT g,label,count(*) FROM readings GROUP BY g ORDER BY g;` | `('g', 'label', 'count(*)')` | Two rows: `('a', L, 3)` with L in `{'first', 'middle', 'last'}` (underdetermined), then `('b', 'only', 1)` |
| boundary / 1 | `SELECT x FROM readings WHERE sum(x)>0;` | Unavailable: execute fails | Aggregate-misuse preparation error; no fetched rows |

Runtime, baseline and variation predict empty stderr and host status **0**.
Only boundary query 1 predicts an error, at
`query 1: execute (includes prepare)`: `OperationalError`, code `1`, name
`'SQLITE_ERROR'`, message identifying aggregate misuse (anticipated
`misuse of aggregate function sum()`; exact wording not asserted).
Boundary predicts host status **1**. Connection, configuration, setup or fetch
errors are unexpected, not the required boundary observation. Status alone
is not acceptance; compare the exact failing SQL, phase and error category.

The program reports actual SQL/phase, DDL/DML success or actual cursor columns
and fetched rows, and error phase/SQL/class/code/name/message. Execute includes
prepare; this is not separate instrumentation of internal engine phases.
SQL values/errors are engine evidence; Python formatting, labels, streams and
statuses are host policy: **0** success, **1** caught SQLite error, **2**
usage/import/version gate or unexpected boundary success. `None` represents
SQL NULL; `[]` means a successful zero-row SELECT, not a missing result set.

## Actual evidence and stop

Observed independently on 2026-11-17 after source review and preserved predictions.
Runtime reported Python 3.12.7 / SQLite 3.43.2 with status 0 and empty stderr.
Both setup statements succeeded in every SQL case without result sets;
all successful column labels matched the prediction table.

| Case | Actual query rows, in order | Host status |
|---|---|---|
| baseline | `[('a', 3, 2, 2, 2.0), ('b', 1, 0, None, 0.0)]` | 0 |
| variation | `[('a', 2)]`; `[(0, None)]`; `[('a', 'first', 3), ('b', 'only', 1)]` | 0 |
| boundary | No query result | 1 |

The observed bare label `'first'` is a member of group a, satisfying the
prediction; it is **not a guaranteed choice**. Counts remain 3 and 1.
Success stderr was empty. Boundary stderr was:

```text
error phase: query 1: execute (includes prepare)
error SQL: 'SELECT x FROM readings WHERE sum(x)>0;'
error class: OperationalError
error code: 1
error name: 'SQLITE_ERROR'
error message: 'misuse of aggregate function sum()'
```

All predictions matched, including the deliberately underdetermined label.
Exact diagnostic wording is runtime-specific. Source review confirmed explicit
`finally` closure; all processes terminated. Complete learner file/hash
inventories were unchanged, with no database, sidecar or bytecode artifacts.
Stop after reviewed comparison and closure; park unexpected outcomes.
**CLI startup/presentation/diagnostics/status and physical durability remain
unverified.**

Sources: SQLite [aggregate functions](https://www.sqlite.org/lang_aggfunc.html)
and [SELECT](https://www.sqlite.org/lang_select.html) (live documentation;
only the lesson's fixed syntax is in scope).

Continue to [Schema catalog and row identity](../013/README.md).

Course chapter · [Subqueries and aggregation](../../course/04-subqueries-and-aggregation.md)
