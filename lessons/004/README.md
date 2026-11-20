# Arithmetic and explicit conversion

## What determines the type of a division result?

In SQLite, division of integers truncates toward zero: `5/2` is integer 2.
A real operand makes `5/2.0` real 2.5. Integer arithmetic that overflows the
signed 64-bit range promotes to real; `typeof(9223372036854775807+1)` is
`'real'`. This lesson does not assert the overflowing real's printed value.

Integer casts are permissive, not validation: `CAST('12x' AS INTEGER)` uses
the numeric prefix and returns 12; `CAST('x' AS INTEGER)` has no numeric prefix
and returns 0. Division by zero returns SQL NULL, represented here by Python
`None`, without an error. In contrast, `abs(-9223372036854775808)` cannot
represent its positive integer result and raises an integer-overflow error.
These are SQLite-specific semantics, not a generic portability promise.

## Runtime and review gate

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**
The [Python source](lesson.py) uses the standard-library `sqlite3` binding. Prerequisite: [NULL and three-valued predicates](../003/README.md).

From the standalone clone root, [select the interpreter](../../OPERATORS-GUIDE.md#select-and-check-an-existing-interpreter)
for `PYTHON_BIN` and follow the guide to
[replay this lesson’s fixed memory cases](../../OPERATORS-GUIDE.md#replay-a-fixed-memory-case). Require Python **>=3.11**,
standard-library `sqlite3`, and linked SQLite **>=3.43.2**.
Review the exact [source](lesson.py) before any SQL.
Preserve the predictions below before execution. Run the connection-free
runtime selector first; failed gates block SQL. Run each SQL selector in a
fresh invocation, capturing stdout, stderr and immediate status separately
as specified by the shared rules.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/004/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/004/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/004/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/004/lesson.py boundary
printf 'exit=%s\n' "$?"
```

## Predictions — BEFORE execution, not measured output

Every selector prints `HOST-BINDING FALLBACK`. Runtime prints actual Python
and linked SQLite versions, with predicted empty stderr and host status 0.
SQL cases print the statement number and exact SQL before attempting it,
then actual cursor column labels and fetched rows on success.

| Case / statement | Exact SQL | Predicted rows | Error category | Host status |
|---|---|---|---|---|
| baseline / 1 | `SELECT 5/2, typeof(5/2), CAST('12x' AS INTEGER);` | `[(2, 'integer', 12)]` | None | 0 |
| variation / 1 | `SELECT 5/2.0, typeof(5/2.0), typeof(9223372036854775807+1);` | `[(2.5, 'real', 'real')]` | None | 0 |
| boundary / 1 | `SELECT 1/0, CAST('x' AS INTEGER);` | `[(None, 0)]` | None | 1 after statement 2 |
| boundary / 2 | `SELECT abs(-9223372036854775808);` | Not fetched; no result | Integer-overflow execution error | 1 |

Baseline and variation predict empty stderr. Boundary predicts statement 1
succeeds, then statement 2 raises `OperationalError`, code `1`, name
`'SQLITE_ERROR'`, with a message identifying integer overflow (exact wording
is not asserted). Expected host phase: `statement 2: execute (includes prepare)`;
error SQL: `'SELECT abs(-9223372036854775808);'`. No cursor labels or rows
are expected for that failed statement. Python execute combines preparation
and execution; phase reporting is not internal engine instrumentation.

The source reports actual error phase, SQL, class, code, name and message to
stderr. Host policy is 0 for success, 1 for a caught SQLite error, 2 for
usage/version gate failure or unexpected success of the negative statement.
An error at connection, statement 1 or fetch is unexpected: nonzero status
alone never proves the intended boundary error. Labels and tuple/list
formatting are host presentation, not CLI evidence.

## Actual evidence and stop

Independently observed on 2026-11-17 after source review and preservation of
the predictions. Runtime reported Python 3.12.7 / linked SQLite 3.43.2 with
empty stderr and status 0. All predicted outcomes matched.

| Case | Actual rows | stderr | Host exit |
|---|---|---|---|
| baseline | `[(2, 'integer', 12)]` | Empty | 0 |
| variation | `[(2.5, 'real', 'real')]` | Empty | 0 |
| boundary | `[(None, 0)]`, then no result | Below | 1 |

Successful cursor labels were the SELECT expressions in source order:
`5/2`, `typeof(5/2)`, `CAST('12x' AS INTEGER)`;
`5/2.0`, `typeof(5/2.0)`, `typeof(9223372036854775807+1)`;
and `1/0`, `CAST('x' AS INTEGER)`.

```text
error phase: statement 2: execute (includes prepare)
error SQL: 'SELECT abs(-9223372036854775808);'
error class: OperationalError
error code: 1
error name: 'SQLITE_ERROR'
error message: 'integer overflow'
```

Exact error wording is observed for this runtime. Source review confirmed one
literal in-memory connection per SQL invocation and explicit `finally` closure;
all processes terminated. The complete learner file/hash inventory was unchanged
by execution, with no database, sidecar or bytecode artifacts. Each case is
independent of earlier lessons. Stop after reviewed comparison and cleanup;
park unexpected results or failed gates. No durability claim follows.
**CLI startup, presentation, diagnostics and process status remain pending.**

Sources: SQLite [expressions](https://www.sqlite.org/lang_expr.html) and
[core functions](https://www.sqlite.org/lang_corefunc.html) (live documentation;
only the lesson's fixed syntax is in scope).

Continue to [Scalar functions and fixed date inputs](../005/README.md).

Course chapter · [Expressions, NULL and errors](../../course/01-expressions-null-and-errors.md)
