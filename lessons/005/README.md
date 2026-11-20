# Scalar functions and fixed date inputs

## How do scalar functions interpret their inputs?

Scalar functions transform values: `length('map')` counts three characters;
`substr('planet',2,3)` uses a **1-based** start and returns `'lan'`.
Built-in `lower` converts ASCII letters (`'ABC'` to `'abc'`); do not assume
full Unicode case conversion. Fixed date inputs avoid clock, timezone and
ordering dependencies: one day after 2020-02-28 is leap day, two days is March 1.
`date` and `strftime` return text here, not a native date storage class.
The input `not-a-date` returns SQL NULL (Python `None`), unlike a missing function,
which causes a preparation error rather than returning a value.

## Runtime and review gate

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**
The [Python source](lesson.py) uses the standard-library `sqlite3` binding. Prerequisite: [Arithmetic and explicit conversion](../004/README.md).

From the standalone clone root, [select the interpreter](../../OPERATORS-GUIDE.md#select-and-check-an-existing-interpreter)
for `PYTHON_BIN` and follow the guide to
[replay this lesson’s fixed memory cases](../../OPERATORS-GUIDE.md#replay-a-fixed-memory-case). Require Python **>=3.11**, standard-library
`sqlite3`, and linked SQLite **>=3.43.2**. Review the exact [source](lesson.py)
before SQL; preserve these predictions first. Run the import-only `runtime`
selector before SQL. No connection is opened by `runtime`.
Date/time support may be omitted: a missing `date` or `strftime` blocks the
statement/subcase using it, not proof of the intended boundary. Identify it by
actual statement number, SQL and error; do not install optional support.
Math functions are optional, not a prerequisite. Stop on failed runtime gates.
Capture stdout, stderr and immediate status separately, without `set -e`.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/005/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/005/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/005/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/005/lesson.py boundary
printf 'exit=%s\n' "$?"
```

## Predictions — BEFORE execution, not measured output

Every selector prints `HOST-BINDING FALLBACK`. Runtime reports actual Python
and linked SQLite versions; passing gates predict empty stderr and status 0.
SQL cases print each statement number and exact SQL, then actual cursor column
labels and fetched rows, not hard-coded predicted results.

| Case / statement | Exact SQL | Predicted rows | Error category | Host status |
|---|---|---|---|---|
| baseline / 1 | `SELECT length('map'), substr('planet',2,3), lower('ABC');` | `[(3, 'lan', 'abc')]` | None | 0 after statement 2 |
| baseline / 2 | `SELECT date('2020-02-28','+1 day'), typeof(date('2020-02-28'));` | `[('2020-02-29', 'text')]` | None | 0 |
| variation / 1 | `SELECT date('2020-02-28','+2 days'), strftime('%Y','2020-02-28');` | `[('2020-03-01', '2020')]` | None | 0 |
| boundary / 1 | `SELECT date('not-a-date');` | `[(None,)]` | None | 1 after statement 2 |
| boundary / 2 | `SELECT missing_scalar(1);` | Not fetched; no result | No-such-function preparation error | 1 |

Baseline and variation predict empty stderr. Boundary predicts statement 1
succeeds, then statement 2 raises `OperationalError`, code `1`, name
`'SQLITE_ERROR'`, with a message identifying `no such function: missing_scalar`
(exact wording is not asserted). No columns or rows follow that failed statement.
Expected host phase: `statement 2: execute (includes prepare)`;
error SQL: `'SELECT missing_scalar(1);'`. Python execute combines preparation
and execution; this is not internal engine instrumentation.

The source reports actual exception phase, SQL, class, code, name and message
to stderr. Host policy: 0 success, 1 caught SQLite error, 2 usage/version gate
failure or unexpected success of boundary statement 2. Only that statement's
missing-function error is expected; connection, earlier-statement and fetch
errors are not acceptance. Missing date/time functions also produce errors:
nonzero status or `SQLITE_ERROR` alone cannot identify the intended boundary.
Tuple/list formatting, labels and statuses are host policy, not CLI evidence.

## Actual evidence and stop

Independently observed on 2026-11-17 after source review and preservation of
the predictions. Runtime reported Python 3.12.7 / linked SQLite 3.43.2 with
empty stderr and status 0. Date/time support was present; all predictions matched.

| Case | Actual rows, in statement order | stderr | Host exit |
|---|---|---|---|
| baseline | `[(3, 'lan', 'abc')]`, then `[('2020-02-29', 'text')]` | Empty | 0 |
| variation | `[('2020-03-01', '2020')]` | Empty | 0 |
| boundary | `[(None,)]`, then no result | Below | 1 |

Successful cursor labels were the SELECT expressions exactly as written above,
in source order. Boundary statement 1 had column `date('not-a-date')` and one
NULL row; statement 2 had no result metadata or rows.

```text
error phase: statement 2: execute (includes prepare)
error SQL: 'SELECT missing_scalar(1);'
error class: OperationalError
error code: 1
error name: 'SQLITE_ERROR'
error message: 'no such function: missing_scalar'
```

Exact error wording is an observation for this runtime. Source review confirmed
one literal in-memory connection per SQL invocation and explicit `finally`
closure; all processes terminated. The complete learner file/hash inventory
was unchanged by execution, with no database, sidecar or bytecode artifacts.
Each case is independent. Stop after reviewed comparison and closure, or park
unexpected results, missing capabilities or artifacts. No timing or durability
claim follows. **CLI startup, presentation, diagnostics and status remain pending.**

Sources: SQLite [core functions](https://www.sqlite.org/lang_corefunc.html) and
[date/time functions](https://www.sqlite.org/lang_datefunc.html) (live docs;
only the fixed lesson syntax is in scope).

Continue to [Storage classes and column affinity](../006/README.md).

Course chapter · [Expressions, NULL and errors](../../course/01-expressions-null-and-errors.md)
