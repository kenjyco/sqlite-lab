# Schema catalog and row identity

## When does a primary key name the rowid?

In this ordinary rowid table, `id INTEGER PRIMARY KEY` aliases the hidden
integer rowid: inserting id 7 gives both names the same identity. The omitted
`label` receives its declared default `'blank'`. The catalog query reads
`sqlite_schema`'s `type` and `name`: the object is a table named cards.

`INT PRIMARY KEY` is not the `INTEGER PRIMARY KEY` alias, despite INT having
INTEGER affinity. Here its two NULL values coexist with distinct hidden rowids
1 and 2. The ordinary `TEXT PRIMARY KEY` likewise permits two NULLs. These are
ordinary primary-key NULL exceptions, **not** permission for NULL in every table
or constraint: explicit NOT NULL, INTEGER PRIMARY KEY identity semantics,
STRICT and WITHOUT ROWID tables differ (the latter two are not exercised here).

A declared column named `rowid` shadows that hidden-name spelling: its value is
`'label'`. The unshadowed `_rowid_` still accesses hidden identity 1. In the
boundary, a second identity 7 is rejected; INTEGER PRIMARY KEY does not permit
two rows with that identity. No surviving-state SQL is added after the error.

## Runtime and source-review gate

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**

The [Python source](lesson.py) uses the standard-library `sqlite3` binding.
Prerequisites: [Storage classes and column affinity](../006/README.md) and
[Row sources, distinctness and limiting](../008/README.md). No prior code, database or state is imported.

From the clone root, follow shared [host-binding discovery and
isolation](../../goals/CONVENTIONS.md#host-binding-fallback) to set reviewed
`PYTHON_BIN`. Require Python **>=3.11**, standard-library `sqlite3` and linked
SQLite **>=3.43.2**. Review exact [source](lesson.py) before authorized execution.
Run `runtime` first: imported version metadata only, no connection or SQL.
Failed gates block SQL; do not install or substitute tools. Preserve predictions;
capture stdout, stderr and immediate status separately, without `set -e`.
Run the four selectors independently:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/013/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/013/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/013/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/013/lesson.py boundary
printf 'exit=%s\n' "$?"
```

## Predictions — preserved before execution

Each SQL case owns one fresh literal `sqlite3.connect(":memory:")`, sets
`isolation_level = None` before its first SQL, and executes exactly its listed
statements individually. There is no shared fixture, extra probe or imported
state. In the table, **no result set** predicts `columns: None` and
`rows: not fetched (no result set)` for successful DDL/DML. This is distinct
from a successful empty SELECT, which has column metadata and `rows: []`.

| Case / statement | Exact SQL | Predicted columns | Predicted rows / outcome |
|---|---|---|---|
| baseline / 1 | `CREATE TABLE cards(id INTEGER PRIMARY KEY, label TEXT DEFAULT 'blank');` | None | No result set |
| baseline / 2 | `INSERT INTO cards(id) VALUES(7);` | None | No result set |
| baseline / 3 | `SELECT rowid,id,label FROM cards;` | `('id', 'id', 'label')` | `[(7, 7, 'blank')]` |
| baseline / 4 | `SELECT type,name FROM sqlite_schema WHERE name='cards' ORDER BY name;` | `('type', 'name')` | `[('table', 'cards')]` |
| variation / 1 | `CREATE TABLE cards(id INT PRIMARY KEY);` | None | No result set |
| variation / 2 | `INSERT INTO cards(id) VALUES(NULL),(NULL);` | None | No result set |
| variation / 3 | `SELECT rowid,id FROM cards ORDER BY rowid;` | `('rowid', 'id')` | `[(1, None), (2, None)]` |
| variation / 4 | `CREATE TABLE labels(code TEXT PRIMARY KEY);` | None | No result set |
| variation / 5 | `INSERT INTO labels VALUES(NULL),(NULL);` | None | No result set |
| variation / 6 | `SELECT count(*) FROM labels;` | `('count(*)',)` | `[(2,)]` |
| variation / 7 | `CREATE TABLE shadow(rowid TEXT);` | None | No result set |
| variation / 8 | `INSERT INTO shadow VALUES('label');` | None | No result set |
| variation / 9 | `SELECT rowid,_rowid_ FROM shadow;` | `('rowid', 'rowid')` | `[('label', 1)]` |
| boundary / 1 | `CREATE TABLE cards(id INTEGER PRIMARY KEY);` | None | No result set |
| boundary / 2 | `INSERT INTO cards VALUES(7);` | None | No result set |
| boundary / 3 | `INSERT INTO cards VALUES(7);` | Unavailable: execute fails | Duplicate primary-key identity error; no fetched rows |

Column names come from actual `cursor.description`, not SQL-token labels:
rowid resolves to id in baseline; the hidden `_rowid_` is anticipated to be
reported as `rowid` in variation. These are the original column/row predictions;
[actual evidence below](#actual-evidence-and-stop) records their verification.

Runtime, baseline and variation predict empty stderr and host status **0**.
Only boundary statement **3** predicts failure, at
`statement 3: execute (includes prepare)`: anticipated `IntegrityError`, extended
code `1555`, name `'SQLITE_CONSTRAINT_PRIMARYKEY'`, message
`'UNIQUE constraint failed: cards.id'`, and host status **1**. Compare extended
metadata on replay; exact message wording is runtime-specific.
Boundary statements 1 and 2 are setup: their failure is unexpected, not the
required duplicate observation. Connection/configuration or fetch failures also
block acceptance. Status 1 alone cannot establish the expected boundary.

All selectors print `HOST-BINDING FALLBACK`. SQL cases report actual statement
SQL and execute/fetch phase, cursor column names and fetched rows, or error
phase/SQL/class/code/name/message. Execute includes preparation; host phases do
not separately instrument SQLite's internal prepare versus execution stages.
SQL values and engine diagnostics are SQLite evidence; exception wrappers,
Python formatting (`None` for SQL NULL), labels, streams and statuses are host
behavior. Host policy is **0** success, **1** caught SQLite error, **2**
usage/import/version gate or unexpected boundary statement 3 success.

## Actual evidence and stop

Observed independently on 2026-11-17 after source review and preserved predictions.
Runtime reported Python 3.12.7 / SQLite 3.43.2, status 0 and empty stderr.
Successful DDL/DML produced no result sets: two baseline statements, six
variation statements, and the first two boundary statements. All successful
query column labels matched the prediction table, including repeated names.

| Case | Actual query rows, in order | Host status |
|---|---|---|
| baseline | `[(7, 7, 'blank')]`; `[('table', 'cards')]` | 0 |
| variation | `[(1, None), (2, None)]`; `[(2,)]`; `[('label', 1)]` | 0 |
| boundary | No SELECT result; duplicate insert failed | 1 |

Success stderr was empty. Boundary stderr was:

```text
error phase: statement 3: execute (includes prepare)
error SQL: 'INSERT INTO cards VALUES(7);'
error class: IntegrityError
error code: 1555
error name: 'SQLITE_CONSTRAINT_PRIMARYKEY'
error message: 'UNIQUE constraint failed: cards.id'
```

All predictions matched. The extended primary-key code 1555 classifies the
failure even though the diagnostic text says UNIQUE. Exact wording remains
runtime-specific. Source review confirmed explicit `finally` closure; all
processes terminated. Complete learner file/hash inventories were unchanged,
with no database, sidecar or bytecode artifacts. Stop after reviewed comparison
and closure; park unexpected outcomes. **CLI startup/presentation/diagnostics/
status and physical durability remain unverified.**

Sources: SQLite [CREATE TABLE](https://www.sqlite.org/lang_createtable.html)
and [schema table](https://www.sqlite.org/schematab.html) (live documentation;
only the lesson's fixed syntax is in scope).

Continue to [Constraint truth and uniqueness](../014/README.md).

Course chapter · [Schema, identity and constraints](../../course/05-schema-identity-and-constraints.md)
