# Constraint truth and uniqueness

## Which constraints admit NULL?

`CHECK(x>0)` rejects a false (zero) result: inserting x=0 fails. For x=NULL,
`x>0` is NULL, and a NULL CHECK result **passes**, unlike WHERE's requirement
for true. CHECK alone therefore does not enforce presence. `UNIQUE` permits
multiple NULLs but rejects duplicate non-NULL tags such as `'a'`. Explicit
`NOT NULL` enforces presence by rejecting NULL; it does not itself require a
positive value or uniqueness. The variation inserts two rows with both values
NULL, so its count is 2. Each negative selector owns a fresh fixture: its
failure cannot be explained by another selector's state.

## Runtime and source-review gate

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**

The [Python source](lesson.py) uses the standard-library `sqlite3` binding.
Prerequisites: [Schema catalog and row identity](../013/README.md) and
[NULL and three-valued predicates](../003/README.md). No prior code, database or state is reused.

From the clone root, follow shared [host-binding discovery and
isolation](../../goals/CONVENTIONS.md#host-binding-fallback) to set reviewed
`PYTHON_BIN`. Require Python **>=3.11**, standard-library `sqlite3` and linked
SQLite **>=3.43.2**. Review exact [source](lesson.py) and preserve predictions
before authorized execution. `runtime` reports imported version metadata only:
no connection or SQL. Failed gates block SQL; do not install or substitute tools.
Capture stdout, stderr, versions and immediate status separately. Use a shell without
`set -e`; run the six selectors independently:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/014/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/014/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/014/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/014/lesson.py check
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/014/lesson.py not-null
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/014/lesson.py unique
printf 'exit=%s\n' "$?"
```

The cleared environment and `-I -S -B` isolate Python startup and suppress
bytecode writes; they are not an OS sandbox.

## Predictions — preserved before execution

The five SQL selectors correspond exactly to the original procedure's five SQL blocks. Each
uses a fresh literal `sqlite3.connect(":memory:")`, sets `isolation_level = None`
before SQL, executes statements individually and closes in `finally`. No extra
SQL, probes, state queries or shared fixtures are added.

In this table, **no result set** means `columns: None` and
`rows: not fetched (no result set)`, not an empty SELECT (`rows: []`).

| Case / statement | Exact SQL | Predicted columns | Predicted rows / outcome |
|---|---|---|---|
| baseline / 1 | `CREATE TABLE score(x INTEGER CHECK(x>0), tag TEXT UNIQUE);` | None | No result set |
| baseline / 2 | `INSERT INTO score VALUES(1,'a');` | None | No result set |
| baseline / 3 | `SELECT x,tag FROM score;` | `('x', 'tag')` | `[(1, 'a')]` |
| variation / 1 | `CREATE TABLE score(x INTEGER CHECK(x>0), tag TEXT UNIQUE);` | None | No result set |
| variation / 2 | `INSERT INTO score VALUES(NULL,NULL),(NULL,NULL);` | None | No result set |
| variation / 3 | `SELECT count(*) FROM score;` | `('count(*)',)` | `[(2,)]` |
| check / 1 | `CREATE TABLE score(x INTEGER CHECK(x>0));` | None | No result set |
| check / 2 | `INSERT INTO score VALUES(0);` | Unavailable: execute fails | CHECK rejection; no fetched rows |
| not-null / 1 | `CREATE TABLE score(x INTEGER NOT NULL);` | None | No result set |
| not-null / 2 | `INSERT INTO score VALUES(NULL);` | Unavailable: execute fails | NOT NULL rejection; no fetched rows |
| unique / 1 | `CREATE TABLE score(tag TEXT UNIQUE);` | None | No result set |
| unique / 2 | `INSERT INTO score VALUES('a');` | None | No result set |
| unique / 3 | `INSERT INTO score VALUES('a');` | Unavailable: execute fails | UNIQUE rejection; no fetched rows |

Anticipated errors, separately classified (all at the listed statement's
`execute (includes prepare)` phase):

| Selector / statement | Category | Exception class | Extended code | Extended name | Anticipated message |
|---|---|---|---|---|---|
| check / 2 | False CHECK | `IntegrityError` | 275 | `SQLITE_CONSTRAINT_CHECK` | `CHECK constraint failed: x>0` |
| not-null / 2 | Missing required value | `IntegrityError` | 1299 | `SQLITE_CONSTRAINT_NOTNULL` | `NOT NULL constraint failed: score.x` |
| unique / 3 | Duplicate non-NULL value | `IntegrityError` | 2067 | `SQLITE_CONSTRAINT_UNIQUE` | `UNIQUE constraint failed: score.tag` |

Exact message wording is runtime-specific; the reviewer must compare actual
class/code/name/category and failing SQL, not merely nonzero status. Only these
INSERT positions are intended failures. Earlier statements are setup; a setup,
connection/configuration or fetch failure is unexpected and blocks acceptance.
The error-position label identifies a candidate position, not a verified category.

Runtime, baseline and variation predict empty stderr and host status **0**.
Each negative predicts host status **1** and the corresponding diagnostics above.
All selectors print `HOST-BINDING FALLBACK`. SQL cases report actual numbered
execute/fetch phases and SQL, cursor column names and fetched rows, or error
phase/SQL/class/code/name/message. Failed statements have no reported result set.
Execute includes preparation; this does not separately instrument SQLite's
internal prepare and execution stages.

SQLite evaluates constraints and returns values/diagnostics. Python exception
wrappers, `None` for SQL NULL, formatting, stream labels and process statuses
are host behavior. Host policy: **0** success, **1** caught SQLite error,
**2** usage/import/version gate or unexpected negative success. Status 1 alone
never establishes an intended constraint failure.

## Actual evidence and stop

Observed independently on 2026-11-17 after source review and preserved predictions.
Runtime reported Python 3.12.7 / SQLite 3.43.2, status 0 and empty stderr.
All setup statements succeeded without result sets. Baseline columns were
`('x', 'tag')`; variation columns were `('count(*)',)`.

| Selector | Actual result or error | Host status |
|---|---|---|
| baseline | `[(1, 'a')]` | 0 |
| variation | `[(2,)]` | 0 |
| check | Statement 2: `IntegrityError`, 275, `SQLITE_CONSTRAINT_CHECK` | 1 |
| not-null | Statement 2: `IntegrityError`, 1299, `SQLITE_CONSTRAINT_NOTNULL` | 1 |
| unique | Statement 3: `IntegrityError`, 2067, `SQLITE_CONSTRAINT_UNIQUE` | 1 |

Success stderr was empty. Each negative failed at `execute (includes prepare)`
for exactly its predicted INSERT, with no returned columns or rows. Stderr's
position label was `intended negative INSERT; verify category independently`;
independent checks confirmed the three distinct categories above. Actual messages:

```text
CHECK constraint failed: x>0
NOT NULL constraint failed: score.x
UNIQUE constraint failed: score.tag
```

All predictions matched, including the extended metadata. Exact wording is
runtime-specific. Source review confirmed explicit `finally` closure and all
processes terminated. Complete learner file/hash inventories were unchanged,
with no database, sidecar or bytecode artifacts. Stop after reviewed comparison
and closure; park unexpected outcomes. **CLI startup/presentation/diagnostics/
status and physical durability remain unverified.**

Source: SQLite [CREATE TABLE](https://www.sqlite.org/lang_createtable.html)
(live documentation; only the lesson's fixed syntax is in scope).

Continue to [Data changes and surviving rows](../015/README.md).

Course chapter · [Schema, identity and constraints](../../course/05-schema-identity-and-constraints.md)
