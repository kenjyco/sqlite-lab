# Rowid allocation and AUTOINCREMENT

## Can SQLite reuse a deleted rowid?

In this bounded ordinary `INTEGER PRIMARY KEY` fixture, deleting the largest
identity 2 leaves 1; the next automatic allocation reuses 2. This observation
is not a general promise that ordinary allocation always reuses deleted IDs.

`INTEGER PRIMARY KEY AUTOINCREMENT` instead applies a committed high-water
policy. The committed insertion of 2 remains relevant after its deletion, so
this fixture's next automatic identity is 3; `sqlite_sequence` reports 3.
Neither policy guarantees gap-free IDs: deletion itself leaves gaps, and
AUTOINCREMENT does not promise to fill them. The sequence table is read only
here; the lesson never edits it.

`INT PRIMARY KEY` is not the exact `INTEGER PRIMARY KEY` rowid alias required
by AUTOINCREMENT. The boundary is only its invalid CREATE TABLE, predicted to
fail during preparation, not an insertion or data-constraint failure.

## Runtime and source-review gate

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**

The [Python source](lesson.py) uses the standard-library `sqlite3` binding.
Prerequisites: [Schema catalog and row identity](../013/README.md) and
[Data changes and surviving rows](../015/README.md). No prior code, database or state is reused.

From the clone root, follow shared [host-binding discovery and
isolation](../../goals/CONVENTIONS.md#host-binding-fallback) to set reviewed
`PYTHON_BIN`. Require Python **>=3.11**, standard-library `sqlite3` and linked
SQLite **>=3.43.2**. Review exact [source](lesson.py) and preserve predictions
before authorized execution. `runtime` reports imported metadata only: no
connection or SQL. Failed gates block SQL; do not install or substitute tools.
Capture stdout, stderr, versions and immediate status separately. In a shell
without `set -e`, run these four selectors independently:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/016/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/016/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/016/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/016/lesson.py boundary
printf 'exit=%s\n' "$?"
```

Cleared environment and `-I -S -B` isolate Python startup and suppress bytecode
writes; they are not an OS sandbox.

## Predictions — preserved before execution

Baseline / variation / boundary execute exactly **5 / 6 / 1 SQL statements**
in the original procedure, individually. Each SQL case owns a fresh literal
`sqlite3.connect(":memory:")`, sets `isolation_level = None` before any SQL,
and closes in `finally`. Disabling implicit host transactions lets the fixed
statements control SQLite autocommit. In-memory autocommit is **not persistent
durability**. There are no extra SQL probes or post-error statements.

**No result set** below means `columns: None` and
`rows: not fetched (no result set)`, not an empty SELECT (`rows: []`).

| Case / statement | Exact SQL | Predicted columns | Predicted rows / outcome |
|---|---|---|---|
| baseline / 1 | `CREATE TABLE ticket(id INTEGER PRIMARY KEY);` | None | No result set |
| baseline / 2 | `INSERT INTO ticket VALUES(1),(2);` | None | No result set |
| baseline / 3 | `DELETE FROM ticket WHERE id=2;` | None | No result set |
| baseline / 4 | `INSERT INTO ticket DEFAULT VALUES;` | None | No result set |
| baseline / 5 | `SELECT id FROM ticket ORDER BY id;` | `('id',)` | `[(1,), (2,)]` |
| variation / 1 | `CREATE TABLE ticket(id INTEGER PRIMARY KEY AUTOINCREMENT);` | None | No result set |
| variation / 2 | `INSERT INTO ticket VALUES(1),(2);` | None | No result set |
| variation / 3 | `DELETE FROM ticket WHERE id=2;` | None | No result set |
| variation / 4 | `INSERT INTO ticket DEFAULT VALUES;` | None | No result set |
| variation / 5 | `SELECT id FROM ticket ORDER BY id;` | `('id',)` | `[(1,), (3,)]` |
| variation / 6 | `SELECT seq FROM sqlite_sequence WHERE name='ticket';` | `('seq',)` | `[(3,)]` |
| boundary / 1 | `CREATE TABLE ticket(id INT PRIMARY KEY AUTOINCREMENT);` | Unavailable: execute fails | Invalid declaration preparation error; no fetched rows |

Runtime, baseline and variation predict empty stderr and host status **0**.
Boundary predicts status **1**, at `statement 1: execute (includes prepare)`:
`OperationalError`, code **1**, name **`SQLITE_ERROR`**, anticipated message
`AUTOINCREMENT is only allowed on an INTEGER PRIMARY KEY`. Exact wording is
runtime-specific. This is a preparation-error prediction; the Python execute
phase includes preparation and does not separately instrument engine stages.
The host's expected-error label checks position/class/code/name, not diagnostic
meaning; the reviewer must independently verify the message/category as well.

All selectors print `HOST-BINDING FALLBACK`. SQL cases print actual SQL and
numbered execute phases. Successful DDL/DML report no result set; SELECTs report
actual cursor column names, fetch phases and fetched rows. Errors report actual
phase, SQL, exception class, code, name and message. Host policy: **0** success,
**1** caught SQLite error (including the expected boundary), **2** usage/import/
version gate or unexpected boundary success. Any SQLite failure stops; a wrong
error or phase is not acceptance merely because status is 1.

SQLite supplies values and engine diagnostics. Python supplies exception
wrappers, tuple/list formatting, labels, streams and process statuses. These
host statuses are not SQLite CLI statuses.

## Actual evidence and stop

Observed independently on 2026-11-17 after source review and preserved predictions.
Runtime reported Python 3.12.7 / SQLite 3.43.2, status 0 and empty stderr.
Each successful SQL case had four DDL/DML successes without result sets;
SELECT column labels matched `('id',)` and, for the sequence query, `('seq',)`.

| Case | Actual SELECT results, in order | Host status |
|---|---|---|
| baseline | `[(1,), (2,)]` | 0 |
| variation | `[(1,), (3,)]`, then `[(3,)]` | 0 |
| boundary | No result; CREATE TABLE failed | 1 |

Success stderr was empty. Boundary stderr was:

```text
error position: expected invalid AUTOINCREMENT declaration
error phase: statement 1: execute (includes prepare)
error SQL: 'CREATE TABLE ticket(id INT PRIMARY KEY AUTOINCREMENT);'
error class: OperationalError
error code: 1
error name: 'SQLITE_ERROR'
error message: 'AUTOINCREMENT is only allowed on an INTEGER PRIMARY KEY'
```

All predictions matched, including the diagnostic's invalid-declaration category.
Exact wording is runtime-specific. Source review confirmed explicit `finally`
closure and all processes terminated. Complete learner file/hash inventories
were unchanged, with no database, sidecar or bytecode artifacts. Stop after
reviewed comparison and closure; park unexpected outcomes. **CLI startup/
presentation/diagnostics/status and physical durability remain unverified.**

Source: SQLite [AUTOINCREMENT](https://www.sqlite.org/autoinc.html) (live
reference; only the lesson's fixed syntax and bounded inputs are in scope).

Continue to [Explicit transactions and statement errors](../017/README.md).

Course chapter · [Schema, identity and constraints](../../course/05-schema-identity-and-constraints.md)
