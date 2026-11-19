# Join cardinality and outer-row filtering

## When does an unmatched left row survive?

The inner JOIN returns only matching pairs: red has a tag, blue does not.
LEFT JOIN also preserves an unmatched left row by extending its right-hand
columns with SQL NULL. Restricting matches with `AND t.flag=1` in ON preserves
that unmatched blue row. Moving `t.flag=1` into WHERE rejects it: comparing its
NULL flag with 1 is UNKNOWN, and WHERE retains only true predicates.

Multiple matching right rows would multiply output: each matching pair yields
an output row, so two matching tags for red would yield two red rows. This is
reasoning, not an additional measured fixture. These relational distinctions
do not imply a physical execution order. The successful queries specify output
order with `ORDER BY c.id`. The boundary's unqualified `id` is ambiguous because
both tables expose it; the join equality does not resolve the reference.

## Runtime and source-review gate

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**

The [Python source](lesson.py) uses the standard-library `sqlite3` binding. Prerequisites: [Row sources, distinctness and limiting](../008/README.md) and
[NULL and three-valued predicates](../003/README.md). No code, database or state is imported.

From the clone root, follow shared [host-binding discovery and
isolation](../../goals/CONVENTIONS.md#host-binding-fallback) to set reviewed
`PYTHON_BIN`. Require Python **>=3.11**, standard-library `sqlite3` and linked
SQLite **>=3.43.2**. Review exact [source](lesson.py) before authorized SQL.
Run `runtime` first: import-only metadata, no connection or SQL. Failed gates
block execution. Preserve these predictions; capture stdout, stderr and immediate
status separately, without `set -e`.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/010/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/010/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/010/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/010/lesson.py boundary
printf 'exit=%s\n' "$?"
```

## Predictions — preserved before execution

Each SQL case uses a fresh literal `sqlite3.connect(":memory:")`, sets
`isolation_level = None` before SQL, and executes statements individually.
Every case first executes exactly this fixture, with no extra probe or rows:

```sql
CREATE TABLE colors(id INTEGER, name TEXT);
CREATE TABLE tags(id INTEGER, flag INTEGER);
INSERT INTO colors VALUES(1,'red'),(2,'blue');
INSERT INTO tags VALUES(1,1);
```

Each setup statement predicts DDL/DML success with no result set, not an empty
SELECT. Queries follow in the listed order:

| Case / query | Exact SQL | Predicted columns | Predicted rows / outcome |
|---|---|---|---|
| baseline / 1 | `SELECT c.id,c.name,t.flag FROM colors AS c JOIN tags AS t ON t.id=c.id ORDER BY c.id;` | `('id', 'name', 'flag')` | `[(1, 'red', 1)]` |
| variation / 1 | `SELECT c.id,t.flag FROM colors AS c LEFT JOIN tags AS t ON t.id=c.id AND t.flag=1 ORDER BY c.id;` | `('id', 'flag')` | `[(1, 1), (2, None)]` |
| variation / 2 | `SELECT c.id,t.flag FROM colors AS c LEFT JOIN tags AS t ON t.id=c.id WHERE t.flag=1 ORDER BY c.id;` | `('id', 'flag')` | `[(1, 1)]` |
| boundary / 1 | `SELECT id FROM colors JOIN tags ON colors.id=tags.id;` | None returned | Ambiguous-column preparation error; no result |

Runtime, baseline and variation predict empty stderr and host status **0**.
Only boundary query 1 predicts an error: phase `query 1: execute (includes prepare)`,
`OperationalError`, code `1`, name `'SQLITE_ERROR'`, message identifying ambiguous
column `id` (anticipated `ambiguous column name: id`; exact wording not asserted).
It predicts host status **1**, no query columns or fetched rows. Setup errors are
separate, unexpected failures, not the required boundary observation.

The program reports actual SQL/phase, DDL/DML success or cursor columns/fetched
rows, and exception phase/SQL/class/code/name/message. Execute includes prepare;
it is not separate internal engine instrumentation. SQL results/errors are engine
evidence; Python formatting, labels, streams and statuses are host policy:
**0** success, **1** caught SQLite error, **2** usage/import/version gates or
unexpected boundary query success. Status alone does not establish acceptance.
Python `None` represents SQL NULL; `[]` would mean a successful zero-row SELECT.

## Actual evidence and stop

Observed independently on 2026-11-17 after source review and preserved predictions.
Runtime reported Python 3.12.7 / SQLite 3.43.2, empty stderr and status 0.
All four fixture statements succeeded in every SQL case without result sets.
Successful query columns matched the prediction table.

| Case | Actual query rows, in order | Host status |
|---|---|---|
| baseline | `[(1, 'red', 1)]` | 0 |
| variation | `[(1, 1), (2, None)]`, then `[(1, 1)]` | 0 |
| boundary | No query result metadata or rows | 1 |

Success stderr was empty. Boundary stderr was:

```text
error phase: query 1: execute (includes prepare)
error SQL: 'SELECT id FROM colors JOIN tags ON colors.id=tags.id;'
error class: OperationalError
error code: 1
error name: 'SQLITE_ERROR'
error message: 'ambiguous column name: id'
```

All predictions matched; exact diagnostic wording is runtime-specific.
Source review confirmed explicit `finally` closure; all processes terminated.
The complete learner file/hash inventory was unchanged, with no database,
sidecar or bytecode artifacts. Stop after reviewed comparison and closure;
park unexpected outcomes. **CLI startup/presentation/diagnostics/status and
physical durability remain unverified.**

Source: SQLite [SELECT](https://www.sqlite.org/lang_select.html) (live documentation;
only the fixed lesson syntax is in scope).

Continue to [Scalar and correlated subqueries](../011/README.md).

Course chapter · [Rows, sets and joins](../../course/03-rows-sets-and-joins.md)
