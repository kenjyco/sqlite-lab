# Storage classes and column affinity

## What happens to a value when a column has affinity?

A value has a storage class: NULL, INTEGER, REAL, TEXT or BLOB; `typeof()`
reports it. A column's declared type instead determines its affinity, a
conversion preference in these ordinary, non-STRICT tables, not a rigid type.
INTEGER affinity converts numeric text `'003'` to integer `3`; TEXT affinity
retains `'003'`. The blob literal `x'303033'` stores those three bytes.
BLOB affinity does not force blob storage: inserted text `'x'` remains text.
An ordinary INTEGER column can likewise hold nonnumeric text `'x'`.

Affinity rules match declared type names in order. The first rule, containing
`INT`, wins: `FLOATING POINT` contains `INT` in `POINT`, so has INTEGER affinity,
not REAL affinity. `STRING` matches none of the special rules and defaults to
NUMERIC affinity. Both convert `'003'` to integer here. This boundary is
surprising successful conversion, not a manufactured error.

## Runtime and review gate

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**
The [Python source](lesson.py) uses the standard-library `sqlite3` binding. Prerequisite: [Arithmetic and explicit conversion](../004/README.md).

From the clone root, follow the shared
[host-binding discovery and isolation rules](../../goals/CONVENTIONS.md#host-binding-fallback)
for the reviewed `PYTHON_BIN`. Require Python **>=3.11**, standard-library
`sqlite3`, and linked SQLite **>=3.43.2**. Review the exact [source](lesson.py)
before any execution and preserve predictions. Run `runtime` first: it reports
imported versions without a connection or SQL. Failed gates block SQL.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/006/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/006/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/006/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/006/lesson.py boundary
printf 'exit=%s\n' "$?"
```

## Predictions — BEFORE execution, not measured output

Every selector prints `HOST-BINDING FALLBACK`. Runtime reports actual versions.
Each SQL selector uses one fresh literal `:memory:` connection. Before SQL,
`connection.isolation_level = None` disables implicit host transaction control;
native SQLite controls transactions, with no additional SQL. Statements run
sequentially; each prints its number and exact SQL. SELECTs print actual cursor
column labels and fetched rows. Successful DDL/DML prints
`success: no result columns (DDL/DML)`, not an empty SELECT result.

| Case / statement | Exact SQL | Predicted rows or outcome |
|---|---|---|
| baseline / 1 | `SELECT typeof(NULL),typeof(3),typeof(3.5),typeof('3'),typeof(x'33');` | `[('null', 'integer', 'real', 'text', 'blob')]` |
| baseline / 2 | `CREATE TABLE jars(id INTEGER, n INTEGER, t TEXT, b BLOB);` | Success; no result columns |
| baseline / 3 | `INSERT INTO jars VALUES(1,'003','003',x'303033');` | Success; no result columns |
| baseline / 4 | `SELECT n,typeof(n),t,typeof(t),hex(b),typeof(b) FROM jars ORDER BY id;` | `[(3, 'integer', '003', 'text', '303033', 'blob')]` |
| variation / 1 | `CREATE TABLE jars(id INTEGER, n INTEGER, t TEXT, b BLOB);` | Success; no result columns |
| variation / 2 | `INSERT INTO jars VALUES(1,'003','003',x'303033');` | Success; no result columns |
| variation / 3 | `INSERT INTO jars VALUES(2,'x','x','x');` | Success; no result columns |
| variation / 4 | `SELECT n,typeof(n),typeof(b) FROM jars WHERE id=2;` | `[('x', 'text', 'text')]` |
| boundary / 1 | `CREATE TABLE odd(a FLOATING POINT, b STRING);` | Success; no result columns |
| boundary / 2 | `INSERT INTO odd VALUES('003','003');` | Success; no result columns |
| boundary / 3 | `SELECT typeof(a),typeof(b) FROM odd;` | `[('integer', 'integer')]` |

Predicted column labels are the SELECT expressions exactly as written, in
source order. All four selectors predict empty stderr and host status 0.
There is no expected SQLite error. Any SQLite error reports actual phase, SQL,
class, code, name and message to stderr and returns host status 1. Execute
includes preparation; these host phases are not internal engine instrumentation.
Status 2 means usage/import/version gate failure. Labels, tuple/list formatting
and exit statuses are host policy, not SQLite CLI behavior.

## Actual evidence and stop

Independently observed on 2026-11-17 after source review and preserved predictions.
Runtime reported Python 3.12.7 / SQLite 3.43.2. All selectors had empty stderr
and host status 0. Every result label and DDL/DML outcome matched predictions.

| Case | Actual SELECT rows, in statement order |
|---|---|
| baseline | `[('null', 'integer', 'real', 'text', 'blob')]`, then `[(3, 'integer', '003', 'text', '303033', 'blob')]` |
| variation | `[('x', 'text', 'text')]` |
| boundary | `[('integer', 'integer')]` |

All predictions matched. The variation directly shows text accepted in an
ordinary INTEGER column. Source review confirmed explicit `finally` closure;
all processes terminated, and the complete learner file/hash inventory remained
unchanged during execution, with no database, sidecar or bytecode artifacts.
Stop after reviewed comparison and closure; park unexpected outcomes or artifacts.
**CLI startup, presentation, diagnostics and statuses remain unverified.**
No durability or timing claim follows.

Source: SQLite [datatypes and affinity](https://www.sqlite.org/datatype3.html)
(live documentation; only the fixed lesson syntax is in scope).

Continue to [Affinity in comparisons and collations](../007/README.md).

Course chapter · [Storage, affinity and comparison](../../course/02-storage-affinity-and-comparison.md)
