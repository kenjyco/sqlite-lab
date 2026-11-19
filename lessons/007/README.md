# Affinity in comparisons and collations

## Why can a comparison change when the stored value stays the same?

Storage class belongs to a value; affinity belongs to a column or expression.
Here `n` stores integer `3`. In `n='3'`, the column's INTEGER affinity causes
comparison coercion of text `'3'` to numeric `3`; it does not rewrite stored data.
Unary `+` leaves the value unchanged but removes column affinity: `+n='3'` is
false. Literal comparison `3='3'` has no column affinity either, so integer and
text remain unequal. Stored value and comparison coercion are separate ideas.

Collation governs text comparison, not numeric affinity. BINARY distinguishes
`'a'` from `'A'`; built-in NOCASE folds ASCII letters, making them equal.
It does not fold `'æ'` to `'Æ'`: no general Unicode case folding or
locale-sensitive ordering is supplied. `x'61'` is a BLOB, while `'a'` is TEXT.
The boundary names an unavailable collation, rather than another comparison rule.

## Runtime and review gate

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**
The [Python source](lesson.py) uses the standard-library `sqlite3` binding. Prerequisites: [Storage classes and column affinity](../006/README.md) and
[NULL and three-valued predicates](../003/README.md). Each case is standalone.

From the clone root, follow shared
[host-binding runtime discovery](../../goals/CONVENTIONS.md#host-binding-fallback)
for the reviewed `PYTHON_BIN`. Require Python **>=3.11**, standard-library
`sqlite3`, and linked SQLite **>=3.43.2**. Review exact [source](lesson.py)
before execution. Preserve predictions; run `runtime` first (imports/version
report only, no connection or SQL). Failed gates block SQL. Capture stdout,
stderr and immediate status separately, in a shell without `set -e`:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/007/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/007/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/007/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/007/lesson.py boundary
printf 'exit=%s\n' "$?"
```

## Predictions and metadata correction

Row and failure-category predictions were written before execution. The
error code/name below were corrected afterward; the original prediction and
measured difference are preserved in the actual-evidence section.

All selectors print `HOST-BINDING FALLBACK`; runtime prints actual versions.
Each SQL selector opens one fresh literal `:memory:` connection, sets
`isolation_level = None` before SQL, and executes statements individually.
Output prints actual statement number/SQL and cursor column labels/fetched rows.
Successful DDL/DML prints `success: no result columns (DDL/DML)`, distinct from
an empty SELECT (`rows: []`). No extra SQL is used.

| Case / statement | Exact SQL | Predicted rows or outcome |
|---|---|---|
| baseline / 1 | `CREATE TABLE measures(n INTEGER);` | Success; no result columns |
| baseline / 2 | `INSERT INTO measures VALUES(3);` | Success; no result columns |
| baseline / 3 | `SELECT n='3', +n='3', 3='3' FROM measures;` | `[(1, 0, 0)]` |
| variation / 1 | `SELECT 'a'='A' COLLATE BINARY, 'a'='A' COLLATE NOCASE;` | `[(0, 1)]` |
| variation / 2 | `SELECT 'æ'='Æ' COLLATE NOCASE, typeof(x'61'), typeof('a');` | `[(0, 'blob', 'text')]` |
| boundary / 1 | `SELECT 'a' = 'a' COLLATE absent_collation;` | Preparation error; no columns/rows |

Predicted SELECT column labels are the expressions exactly as written, in
source order (without separating commas/spaces). Runtime, baseline and variation
predict empty stderr and host status **0**. Boundary predicts
`OperationalError`, extended code `257`, name `'SQLITE_ERROR_MISSING_COLLSEQ'`,
with a message identifying
`absent_collation` as unavailable; exact wording is not asserted. Expected phase:
`statement 1: execute (includes prepare)`; error SQL:
`"SELECT 'a' = 'a' COLLATE absent_collation;"`; host status **1**.

Errors print actual phase, SQL, class, code, name and message to stderr and stop
the case. Only this missing-collation error is expected; connection/configuration,
earlier statement or fetch errors block acceptance, even with status 1.
Python execute includes preparation, not separate internal engine instrumentation.
Host policy is **0** success, **1** caught SQLite error, **2** usage/import/version
gate failure or unexpected boundary success. SQLite values/errors are evidence;
Python tuple/list representation, labels, streams and statuses are presentation,
not CLI behavior. A status alone never proves the predicted error.

## Actual evidence and natural stop

Observed on 2026-11-17 after independent source review. Runtime reported
Python 3.12.7 / SQLite 3.43.2, empty stderr, status 0. Successful column labels
matched the SELECT expressions above; DDL/DML had no result columns.

| Case | Actual rows | Host status |
|---|---|---|
| baseline | `[(1, 0, 0)]` | 0 |
| variation | `[(0, 1)]`, then `[(0, 'blob', 'text')]` | 0 |
| boundary | No result metadata or rows | 1 |

Success stderr was empty. Boundary stderr was:

```text
error phase: statement 1: execute (includes prepare)
error SQL: "SELECT 'a' = 'a' COLLATE absent_collation;"
error class: OperationalError
error code: 257
error name: 'SQLITE_ERROR_MISSING_COLLSEQ'
error message: 'no such collation sequence: absent_collation'
```

The initial prediction was primary code `1`, `'SQLITE_ERROR'`. This runtime
exposes the more specific extended code `257`; its low byte is primary code 1.
The prediction above is corrected to this observed metadata. The specified
missing-collation failure and all values matched; SQL source needed no repair.
Exact diagnostic wording is runtime-specific.

Source review confirmed explicit `finally` closure on success/error and all
processes terminated. The complete learner file/hash inventory was unchanged,
with no database, sidecar or bytecode artifacts. Stop after reviewed comparison
and closure; park unexpected outcomes. CLI startup/presentation/diagnostics/status
remain unverified; no durability or timing claim follows.

Source: SQLite [datatypes and collations](https://www.sqlite.org/datatype3.html)
(live documentation; only the fixed lesson syntax is in scope).

See also SQLite [result codes](https://www.sqlite.org/rescode.html#error_missing_collseq).

Continue to [Row sources, distinctness and limiting](../008/README.md).

Course chapter · [Storage, affinity and comparison](../../course/02-storage-affinity-and-comparison.md)
