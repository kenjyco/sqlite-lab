# Data changes and surviving rows

## Which rows survive a rejected change?

`INSERT` stores `(1,4)` and `(2,7)`. The variation's `UPDATE` adds 3 to id=1's
quantity, then `DELETE` removes id=2, leaving exactly `(1,7)`. Inspect stored
rows, not change counts.

The boundary's attempt to set required `n` to NULL fails as a statement; its
first surviving result set is the unchanged baseline `(1,4)`, `(2,7)`. The next
UPDATE succeeds but matches no id=99; its second surviving result set is also
`(1,4)`, `(2,7)`. A rejected statement and a successful zero-match statement are
not the same outcome. Neither changes this fixture.

## Runtime and source-review gate

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**

The [Python source](lesson.py) uses the standard-library `sqlite3` binding.
Prerequisite: [Constraint truth and uniqueness](../014/README.md). No prior code or state is reused.

From the clone root, follow shared [host-binding discovery and
isolation](../../goals/CONVENTIONS.md#host-binding-fallback) to set reviewed
`PYTHON_BIN`. Require Python **>=3.11**, standard-library `sqlite3` and linked
SQLite **>=3.43.2**. Review exact [source](lesson.py) and preserve predictions
before authorized execution. `runtime` reports imported version metadata only:
no connection or SQL. A failed gate blocks SQL; do not install or substitute tools.
Capture stdout, stderr, versions and immediate status separately. Use a shell
without `set -e`; run these four selectors independently:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/015/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/015/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/015/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/015/lesson.py boundary
printf 'exit=%s\n' "$?"
```

The cleared environment and `-I -S -B` isolate Python startup and suppress
bytecode writes; they are not an OS sandbox.

## Predictions — preserved before execution

Baseline, variation and boundary contain exactly **3 / 5 / 6 SQL statements**
in the original procedure. Each uses a fresh literal `sqlite3.connect(":memory:")`, sets
`isolation_level = None` before SQL, executes statements individually and closes
in `finally`. There are no extra SQL probes or change-count substitutes.
`.bail off` is a CLI instruction, **not SQL**; it is not passed to SQLite here.

In the table, **no result set** means `columns: None` and
`rows: not fetched (no result set)`, not an empty SELECT (`rows: []`).

| Case / statement | Exact SQL | Predicted columns | Predicted rows / outcome |
|---|---|---|---|
| baseline / 1 | `CREATE TABLE stock(id INTEGER PRIMARY KEY,n INTEGER NOT NULL);` | None | No result set |
| baseline / 2 | `INSERT INTO stock VALUES(1,4),(2,7);` | None | No result set |
| baseline / 3 | `SELECT id,n FROM stock ORDER BY id;` | `('id', 'n')` | `[(1, 4), (2, 7)]` |
| variation / 1 | `CREATE TABLE stock(id INTEGER PRIMARY KEY,n INTEGER NOT NULL);` | None | No result set |
| variation / 2 | `INSERT INTO stock VALUES(1,4),(2,7);` | None | No result set |
| variation / 3 | `UPDATE stock SET n=n+3 WHERE id=1;` | None | No result set |
| variation / 4 | `DELETE FROM stock WHERE id=2;` | None | No result set |
| variation / 5 | `SELECT id,n FROM stock ORDER BY id;` | `('id', 'n')` | `[(1, 7)]` |
| boundary / 1 | `CREATE TABLE stock(id INTEGER PRIMARY KEY,n INTEGER NOT NULL);` | None | No result set |
| boundary / 2 | `INSERT INTO stock VALUES(1,4),(2,7);` | None | No result set |
| boundary / 3 | `UPDATE stock SET n=NULL WHERE id=1;` | Unavailable: execute fails | NOT NULL rejection; no fetched rows |
| boundary / 4 | `SELECT id,n FROM stock ORDER BY id;` | `('id', 'n')` | `[(1, 4), (2, 7)]` |
| boundary / 5 | `UPDATE stock SET n=9 WHERE id=99;` | None | Successful zero-match UPDATE; no result set |
| boundary / 6 | `SELECT id,n FROM stock ORDER BY id;` | `('id', 'n')` | `[(1, 4), (2, 7)]` |

Anticipated boundary diagnostic, separate from the row predictions:

| Statement / phase | Category | Exception class | Extended code | Extended name | Anticipated message |
|---|---|---|---|---|---|
| 3 / execute (includes prepare) | Required value rejected | `IntegrityError` | 1299 | `SQLITE_CONSTRAINT_NOTNULL` | `NOT NULL constraint failed: stock.n` |

Exact message wording is runtime-specific. The reviewer must compare actual
phase, SQL, class/code/name/category and message, not merely nonzero status.
Only this exact statement position and NOT NULL class/code/name permit
continuation. The host catches that expected error and continues on the **same
connection** through SELECT, successful no-match UPDATE, SELECT. This explicit
host policy mirrors the original CLI procedure's `.bail off` intent; it is not CLI proof.
Later successes never reset host status **1**. Any earlier/later SQLite error,
wrong error category or fetch failure stops immediately, with diagnostics.
If statement 3 unexpectedly succeeds, stop with gate-failure status **2**.

Runtime, baseline and variation predict empty stderr and host status **0**.
Boundary predicts only the expected statement-3 diagnostics on stderr and final
host status **1**, despite its subsequent successes. All selectors print
`HOST-BINDING FALLBACK`. SQL cases print actual SQL and numbered execute phases;
SELECTs report cursor column names, fetch phases and fetched rows. DDL/DML
report no result set. Errors report actual phase, SQL, class, code, name and
message. Execute includes preparation; this does not separately instrument
SQLite's internal prepare and execution stages.

SQLite supplies stored values and constraint diagnostics. Python's exception
wrapper, tuple/list formatting, `None` for SQL NULL, labels, streams and process
statuses are host behavior. Host policy: **0** success, **1** caught SQLite
error (including the expected boundary failure), **2** usage/import/version
gate or unexpected boundary-statement success. No status alone proves acceptance.

## Actual evidence and stop

Observed independently on 2026-11-17 after source review and preserved predictions.
Runtime reported Python 3.12.7 / SQLite 3.43.2, status 0 and empty stderr.
Successful DDL/DML had no result set; all SELECT column labels were `('id', 'n')`.

| Case | Actual SELECT results, in order | Host status |
|---|---|---|
| baseline | `[(1, 4), (2, 7)]` | 0 |
| variation | `[(1, 7)]` | 0 |
| boundary | `[(1, 4), (2, 7)]`, then `[(1, 4), (2, 7)]` | 1 |

Success stderr was empty. The boundary's statement 5 succeeded without a result
set; statement 6 confirmed unchanged rows. Its only stderr diagnostic was:

```text
error position: expected NOT NULL failure; continuing same connection
error phase: statement 3: execute (includes prepare)
error SQL: 'UPDATE stock SET n=NULL WHERE id=1;'
error class: IntegrityError
error code: 1299
error name: 'SQLITE_CONSTRAINT_NOTNULL'
error message: 'NOT NULL constraint failed: stock.n'
```

All predictions matched. Both surviving result sets were fetched from the same
connection after the expected error; later successes preserved host status 1.
Exact wording is runtime-specific. Source review confirmed explicit `finally`
closure and all processes terminated. Complete learner file/hash inventories
were unchanged, with no database, sidecar or bytecode artifacts. Stop after
reviewed comparison and closure; park unexpected outcomes. **CLI startup/
presentation/diagnostics/status and physical durability remain unverified.**

Sources: SQLite [INSERT](https://www.sqlite.org/lang_insert.html),
[UPDATE](https://www.sqlite.org/lang_update.html),
[DELETE](https://www.sqlite.org/lang_delete.html) (live documentation; only the
lesson's fixed syntax is in scope).

Continue to [Rowid allocation and AUTOINCREMENT](../016/README.md).

Course chapter · [Schema, identity and constraints](../../course/05-schema-identity-and-constraints.md)
