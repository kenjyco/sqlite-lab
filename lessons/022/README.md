# Views as stored queries

## What does a view read after its base table changes?

A view stores a query, not snapshot result rows. Baseline reads `(1, 'ochre')`
through `palette`. Updating the base table makes the **same view** return
`(1, 'teal')`; no view recreation is needed. Direct writes to this view are
unsupported without an INSTEAD OF trigger (none is executed here). The boundary
rejects the view UPDATE, then reads the unchanged base row `(1, 'ochre')` on the
same connection.

## Runtime and source-review gate

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**

The [Python source](lesson.py) uses the standard-library `sqlite3` binding.
Prerequisites: [Scalar and correlated subqueries](../011/README.md) and
[Data changes and surviving rows](../015/README.md). No prior code, connection or state is reused.

From the clone root, follow shared [host-binding discovery and
isolation](../../goals/CONVENTIONS.md#host-binding-fallback) to set reviewed
`PYTHON_BIN`. Require Python **>=3.11**, standard-library `sqlite3` and linked
SQLite **>=3.43.2**. Review exact [source](lesson.py) and preserve predictions
before authorized execution. Run `runtime` first: imported version metadata
only, no connection or SQL. Failed gates block SQL; do not install or substitute
tools. Capture stdout, stderr, versions and immediate status separately in a
shell without `set -e`. Run these four selectors independently:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/022/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/022/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/022/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/022/lesson.py boundary
printf 'exit=%s\n' "$?"
```

The cleared environment and `-I -S -B` isolate startup and suppress bytecode
writes; they are not an OS sandbox.

## Predictions — before execution

Baseline / variation / boundary execute exactly **4 / 5 / 5 SQL statements**.
Each uses a fresh literal `sqlite3.connect(":memory:")`, sets
`isolation_level = None` before SQL, executes statements individually and closes
in `finally`. No probes, triggers or other SQL are added. `.bail off` is a CLI
instruction, **not SQL**; it is not sent to the engine.

All cases start with these exact statements:

1. `CREATE TABLE paint(id INTEGER PRIMARY KEY,shade TEXT);`
2. `INSERT INTO paint VALUES(1,'ochre');`
3. `CREATE VIEW palette AS SELECT id,shade FROM paint;`

Each predicts success with `columns: None` and
`rows: not fetched (no result set)`, not an empty SELECT (`rows: []`).

| Case / statement | Exact SQL | Predicted columns | Predicted rows / outcome |
|---|---|---|---|
| baseline / 4 | `SELECT id,shade FROM palette ORDER BY id;` | `('id', 'shade')` | `[(1, 'ochre')]` |
| variation / 4 | `UPDATE paint SET shade='teal' WHERE id=1;` | None | No result set |
| variation / 5 | `SELECT id,shade FROM palette ORDER BY id;` | `('id', 'shade')` | `[(1, 'teal')]` |
| boundary / 4 | `UPDATE palette SET shade='teal' WHERE id=1;` | Unavailable: execute fails | View-write rejection; no fetched rows |
| boundary / 5 | `SELECT id,shade FROM paint ORDER BY id;` | `('id', 'shade')` | `[(1, 'ochre')]` |

Runtime, baseline and variation predict empty stderr and host status **0**.
Boundary predicts an `OperationalError` at **statement 4: execute (includes
prepare)**, code **1**, name **`SQLITE_ERROR`**, with a message identifying an
attempt to modify `palette` as a view (anticipated `cannot modify palette because
it is a view`; exact incidental wording is not asserted). Boundary predicts
only those diagnostics on stderr and final host status **1**.

Only boundary statement 4 with that class/code/name permits continuation to
statement 5 on the **same connection**; its later success retains status 1.
Other SQLite errors, including fetch failures, stop immediately. Unexpected
statement-4 success stops before SELECT with gate status **2**. Because
`SQLITE_ERROR` is generic, this guard is not acceptance: independent review must
confirm that the actual diagnostic category is a **view-write rejection**, not
another operational error, and compare the surviving base state.

All selectors print `HOST-BINDING FALLBACK`. SQL cases report actual numbered
SQL and execute phase; result sets report actual cursor column names, fetch
phase and fetched rows. Successful statements without result sets are labeled
explicitly. Errors report phase, SQL, exception class, code, name and message.
Execute includes preparation; this is not separate engine-stage instrumentation.
SQLite supplies values and diagnostics; Python's exception wrapper, formatting,
labels, streams and statuses are host behavior. `None` represents SQL NULL.
Host policy: **0** success, **1** caught SQLite error, **2** usage/import/version
gate or unexpected boundary success. Status alone never proves acceptance.

## Actual evidence and stop

Observed independently on 2026-11-17 after exact source review and preservation
of predictions. Runtime reported Python 3.12.7 / SQLite 3.43.2, status 0,
empty stderr.

| Case | Actual fetched rows | Host status |
|---|---|---|
| baseline | `[(1, 'ochre')]` through the view | 0 |
| variation | `[(1, 'teal')]` through the same view after base UPDATE | 0 |
| boundary | `[(1, 'ochre')]` from the base after rejected view UPDATE | 1 |

All result columns were `('id', 'shade')`. Baseline and variation had empty
stderr. Boundary statement 4, `UPDATE palette SET shade='teal' WHERE id=1;`,
failed at `execute (includes prepare)` with `OperationalError`, code **1**,
name `SQLITE_ERROR`, message `cannot modify palette because it is a view`.
Independent review classified the actual diagnostic as a view-write rejection;
code 1 alone would not establish that. Statement 5 succeeded on the same
connection while the final host status remained 1. Successful statements without
result sets numbered 3 / 4 / 3. All predictions matched.

Explicit `finally` closure and process termination were verified. Complete
before/after file and hash inventories were identical; no database, sidecar or
bytecode artifacts appeared. Stop after comparison and closure; park unexpected
outcomes. Memory closure discards state. CLI startup/presentation/diagnostics/
statuses, physical durability, concurrency, timing and crash recovery remain
unverified.

Source: SQLite [CREATE VIEW](https://www.sqlite.org/lang_createview.html)
(consulted 2026-11-17; only the lesson's fixed syntax is in scope).

Continue to [Trigger side effects and rejection](../023/README.md).

Course chapter · [Views, triggers and schema evolution](../../course/08-views-triggers-and-schema-evolution.md)
