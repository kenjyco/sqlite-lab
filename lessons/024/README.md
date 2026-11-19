# Transactional schema evolution

## What happens to a schema change on rollback?

ALTER TABLE changes a schema/data contract, not just a displayed heading.
Baseline adds `rank INTEGER NOT NULL DEFAULT 0`: the existing row reads as
`(1, 'north', 0)` inside the explicit transaction. Explicit ROLLBACK removes
that schema change; the ordered schema-column query then returns only `id`,
`name`. The default/read result does not establish a physical row-rewrite claim.
Variation renames `name` to `title`, preserving the row's value. Explicit COMMIT
makes the new name available to the following SELECT **in this connection**;
there is no file, reopen or durability proof.

The boundary cannot drop `id`, a PRIMARY KEY column. Its rejected alteration
leaves `id,name` readable with `(1, 'north')` on the same connection. Supported
ALTER operations have restrictions: arbitrary constraint or structural changes
beyond them need SQLite's documented table-reconstruction procedure, with
careful preservation of data and dependent schema objects. That is reasoning
only here: no reconstruction, generalized migration, catalog editing or
`writable_schema` is implemented. Views and foreign keys explain why dependent
schema contracts matter; this fixture does not add dependency experiments.

## Runtime and source-review gate

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**

The [Python source](lesson.py) uses the standard-library `sqlite3` binding.
Prerequisites: [Explicit transactions and statement errors](../017/README.md),
[Views as stored queries](../022/README.md), [Foreign-key activation and deferred enforcement](../020/README.md).
No prior code, connection or state is reused.

From the clone root, follow shared [host-binding discovery and
isolation](../../goals/CONVENTIONS.md#host-binding-fallback) to set reviewed
`PYTHON_BIN`. Require Python **>=3.11**, standard-library `sqlite3`, linked
SQLite **>=3.43.2** (compatibility target **3.43.2**). Feature minima are
**3.16.0** for table-valued PRAGMAs, **3.25.0** for RENAME COLUMN and **3.35.0**
for DROP COLUMN. Version metadata alone is insufficient: the actual feature
cases and diagnostic category below must pass. An unsupported DROP syntax
error is not acceptance of the primary-key restriction. No extra SQL probes.

Review exact [source](lesson.py) and preserve these predictions before authorized
execution. `runtime` reports imported version metadata only, without a connection
or SQL. Failed gates block SQL; do not install or substitute tools. In a shell
without `set -e`, run each selector independently and capture stdout, stderr,
versions and immediate status separately:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/024/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/024/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/024/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/024/lesson.py boundary
printf 'exit=%s\n' "$?"
```

Cleared environment and `-I -S -B` isolate startup and suppress bytecode writes;
they are not an OS sandbox.

## Predictions — preserve before execution

Baseline / variation / boundary contain exactly **7 / 6 / 4 SQL statements**.
Each owns a fresh literal `sqlite3.connect(":memory:")`, sets
`isolation_level = None` before SQL, executes individually and closes in
`finally`. That host setting disables Python's implicit BEGIN, not SQLite's
implicit statement transactions. Only the specified SQL controls explicit
BEGIN/COMMIT/ROLLBACK. No extra SQL, `executescript()` or host commit/rollback.
`.bail off` is a CLI instruction, not SQL; the host implements only the intended
expected-error continuation, not CLI behavior.

Exact numbered inputs (B = baseline, V = variation, D = boundary):

| Positions | Exact SQL |
|---|---|
| B1, V1, D1 | `CREATE TABLE labels(id INTEGER PRIMARY KEY,name TEXT);` |
| B2, V2, D2 | `INSERT INTO labels VALUES(1,'north');` |
| B3, V3 | `BEGIN;` |
| B4 | `ALTER TABLE labels ADD COLUMN rank INTEGER NOT NULL DEFAULT 0;` |
| B5 | `SELECT id,name,rank FROM labels ORDER BY id;` |
| B6 | `ROLLBACK;` |
| B7 | `SELECT name FROM pragma_table_info('labels') ORDER BY cid;` |
| V4 | `ALTER TABLE labels RENAME COLUMN name TO title;` |
| V5 | `COMMIT;` |
| V6 | `SELECT id,title FROM labels ORDER BY id;` |
| D3 | `ALTER TABLE labels DROP COLUMN id;` |
| D4 | `SELECT id,name FROM labels ORDER BY id;` |

All successful DDL, DML and transaction statements predict **no result set**:
`columns: None`, `rows: not fetched (no result set)`. This is distinct from an
empty SELECT (`rows: []`). Failed execute has no returned columns/fetched rows.

| Case / statement | Predicted cursor columns | Predicted fetched rows / outcome |
|---|---|---|
| B5 | `('id', 'name', 'rank')` | `[(1, 'north', 0)]` inside transaction |
| B7 | `('name',)` | `[('id',), ('name',)]` after explicit ROLLBACK |
| V6 | `('id', 'title')` | `[(1, 'north')]` after explicit COMMIT |
| D3 | Unavailable: execute fails | Cannot drop PRIMARY KEY column |
| D4 | `('id', 'name')` | `[(1, 'north')]` after rejected ALTER |

Runtime, baseline and variation predict status **0**, empty stderr. Boundary
predicts only statement-3 diagnostics on stderr and final status **1**:
`OperationalError`, code **1**, name **`SQLITE_ERROR`**, at
`statement 3: execute (includes prepare)` for the exact DROP SQL above.
Anticipated message: `cannot drop PRIMARY KEY column: "id"`; incidental wording
is not asserted.

Only that boundary position/class/code/name allows continuation on the **same
connection**. Statement 4 success retains status 1. Because SQLITE_ERROR is
generic, the guard is not acceptance: the independent reviewer must classify the
actual diagnostic as **cannot drop a PRIMARY KEY column**, not an unrelated
operational or syntax error, and compare surviving state. Other SQLite errors,
wrong metadata and fetch failures stop immediately. Unexpected success at D3
stops before SELECT with status **2**.

All selectors print `HOST-BINDING FALLBACK`. SQL cases print actual SQL and
numbered execute phases, actual cursor column names, fetch phases and fetched
rows, or explicit no-result-set labels. Exceptions report actual phase, SQL,
class, code, name and message. Execute includes preparation; it does not
separately instrument internal SQLite stages. SQLite supplies values and engine
diagnostics; Python supplies exception wrappers, tuple/list formatting, labels,
streams and process statuses (`None` represents SQL NULL). Host policy is
**0** success, **1** caught SQLite error including the intended boundary,
**2** usage/import/version gate or unexpected boundary success. These are not
CLI statuses, and status alone never establishes acceptance.

## Actual evidence and stop

Observed independently on 2026-11-17 after exact source review and preserved
predictions. Runtime reported Python 3.12.7 / SQLite 3.43.2, status 0,
empty stderr.

| Case | Actual fetched rows, in order | Host status |
|---|---|---|
| baseline | `[(1, 'north', 0)]`; after ROLLBACK `[('id',), ('name',)]` | 0 |
| variation | `[(1, 'north')]` using `title` after COMMIT | 0 |
| boundary | `[(1, 'north')]` using `id,name` after rejected DROP | 1 |

Actual result columns matched the prediction table. Baseline and variation had
empty stderr. Boundary statement 3, `ALTER TABLE labels DROP COLUMN id;`, failed
at `execute (includes prepare)` with `OperationalError`, code **1**, name
`SQLITE_ERROR`, message `cannot drop PRIMARY KEY column: "id"`.
Independent review confirmed a primary-key restriction, not unsupported syntax.
The later SELECT succeeded on the same connection with final host status 1.
Successful statements without result sets numbered 5 / 5 / 2, including the
baseline's explicit ROLLBACK and variation's COMMIT. All predictions matched.

Explicit closure and process termination were verified. Complete before/after
file and hash inventories were identical, with no database, sidecar or bytecode
artifacts. Closure discards memory state; the earlier schema query separately
established rollback. Stop after comparison and closure; park unexpected
outcomes. CLI startup/presentation/diagnostics/status, file migration/reopen,
physical durability, concurrency, crash recovery and timing remain unverified.

Sources: SQLite [ALTER TABLE](https://www.sqlite.org/lang_altertable.html)
(including documented reconstruction) and [PRAGMA](https://www.sqlite.org/pragma.html).
Sources consulted 2026-11-17. Reconstruction is documentary reasoning only.
Live references may describe newer syntax; only the lesson's fixed 3.43.2 cases
are in scope.

Continue to [STRICT and WITHOUT ROWID table contracts](../025/README.md). You can also return to query composition with [CTEs and bounded recursion](../027/README.md).

Course chapter · [Views, triggers and schema evolution](../../course/08-views-triggers-and-schema-evolution.md)
