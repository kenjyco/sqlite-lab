# Conflict actions and rollback scope

## How far does a conflict action reach?

The conflict action chooses the scope of undo in this UNIQUE fixture:

- **ABORT** undoes the failed statement: neither `(3,'c')` nor `(4,'a')`
  survives, but the earlier transaction insert `(2,'b')` remains pending.
- **FAIL** stops the statement without undoing its earlier successful rows:
  `(3,'c')` survives alongside `(1,'a')` and `(2,'b')`. This is partial-statement
  survival, not statement atomicity or a transaction commit.
- **OR ROLLBACK** undoes the whole explicit transaction, including `(2,'b')`;
  only the pre-BEGIN `(1,'a')` survives. The transaction is already ended:
  **never issue a second ROLLBACK** in this case.
- **IGNORE** skips the conflicting row, leaving `(1,'a')`.
- **REPLACE** deletes the conflicting row before inserting the new row,
  leaving `(2,'a')`. This is not proof of UPDATE semantics, trigger behavior
  or change-count behavior.

ABORT and FAIL inspect survivors **before** their final explicit ROLLBACK.
That ROLLBACK then discards pending changes; there is no extra post-rollback
probe. Do not generalize these uniqueness results to foreign-key failures:
foreign keys do not inherit all these conflict behaviors.

## Runtime and source-review gate

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**

The [Python source](lesson.py) uses the standard-library `sqlite3` binding.
Prerequisites: [Explicit transactions and statement errors](../017/README.md) and
[Savepoint rollback and release](../018/README.md). No earlier code or database state is reused.

From the clone root, follow shared [host-binding discovery and
isolation](../../goals/CONVENTIONS.md#host-binding-fallback) to set reviewed
`PYTHON_BIN`. Require Python **>=3.11**, standard-library `sqlite3` and linked
SQLite **>=3.43.2**. Review exact [source](lesson.py) and preserve predictions
before authorized execution. `runtime` reports imported metadata only, with no
connection or SQL. Failed gates block SQL; do not install or substitute tools.
In a shell without `set -e`, run these five selectors independently and capture
stdout, stderr, versions and each immediate status separately:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/019/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/019/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/019/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/019/lesson.py rollback
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/019/lesson.py boundary
printf 'exit=%s\n' "$?"
```

Cleared environment and `-I -S -B` isolate Python startup and suppress bytecode
writes; they are not an OS sandbox.

## Predictions — preserved before execution

Baseline / variation / rollback / boundary contain exactly **7 / 7 / 6 / 6 SQL
statements** in the original procedure. Each SQL case opens a fresh literal
`sqlite3.connect(":memory:")`, sets `isolation_level = None` before SQL,
executes individually and closes in `finally`. This disables the binding's
implicit BEGIN, not SQLite's implicit statement transactions. CREATE and the
initial INSERT finish before explicit BEGIN. There is no framework, extra SQL
probe, `executescript()` or host commit/rollback call. `.bail off` is a CLI
instruction, **not SQL**; exception handling implements only the requested
continuation, not CLI behavior.

Below, **NR** means columns `None`, rows **not fetched (no result set)**,
including transaction control. It is not an empty SELECT (`rows: []`). All
SELECTs predict actual column labels `('id', 'code')`.

| Case / statement | Exact SQL | Predicted rows / outcome |
|---|---|---|
| baseline, variation, rollback / 1 | `CREATE TABLE stamps(id INTEGER PRIMARY KEY,code TEXT UNIQUE);` | NR |
| baseline, variation, rollback / 2 | `INSERT INTO stamps VALUES(1,'a');` | NR |
| baseline, variation, rollback / 3 | `BEGIN;` | NR |
| baseline, variation, rollback / 4 | `INSERT INTO stamps VALUES(2,'b');` | NR |
| baseline / 5 | `INSERT OR ABORT INTO stamps VALUES(3,'c'),(4,'a');` | UNIQUE error; columns unavailable, no fetched rows |
| baseline / 6 | `SELECT id,code FROM stamps ORDER BY id;` | `[(1, 'a'), (2, 'b')]` |
| baseline / 7 | `ROLLBACK;` | NR |
| variation / 5 | `INSERT OR FAIL INTO stamps VALUES(3,'c'),(4,'a');` | UNIQUE error; columns unavailable, no fetched rows |
| variation / 6 | `SELECT id,code FROM stamps ORDER BY id;` | `[(1, 'a'), (2, 'b'), (3, 'c')]` |
| variation / 7 | `ROLLBACK;` | NR |
| rollback / 5 | `INSERT OR ROLLBACK INTO stamps VALUES(3,'c'),(4,'a');` | UNIQUE error; columns unavailable, no fetched rows |
| rollback / 6 | `SELECT id,code FROM stamps ORDER BY id;` | `[(1, 'a')]`; no second ROLLBACK |
| boundary / 1 | `CREATE TABLE stamps(id INTEGER PRIMARY KEY,code TEXT UNIQUE);` | NR |
| boundary / 2 | `INSERT INTO stamps VALUES(1,'a');` | NR |
| boundary / 3 | `INSERT OR IGNORE INTO stamps VALUES(2,'a');` | NR; conflicting row skipped |
| boundary / 4 | `SELECT id,code FROM stamps ORDER BY id;` | `[(1, 'a')]` |
| boundary / 5 | `INSERT OR REPLACE INTO stamps VALUES(2,'a');` | NR; conflicting row deleted, new row inserted |
| boundary / 6 | `SELECT id,code FROM stamps ORDER BY id;` | `[(2, 'a')]` |

Anticipated diagnostic for baseline, variation and rollback, **not actual evidence**:

| Statement / phase | Category | Class | Code | Name | Anticipated message |
|---|---|---|---|---|---|
| 5 / execute (includes prepare) | Duplicate UNIQUE code | `IntegrityError` | 2067 | `SQLITE_CONSTRAINT_UNIQUE` | `UNIQUE constraint failed: stamps.code` |

Only statement 5 of those three cases with that class/code/name permits
continuation on the **same connection** through the exact remaining statements.
Later successes retain host status **1**. Any other SQLite error, including a
fetch failure, stops immediately with diagnostics. Unexpected success of an
expected-error statement 5 stops with gate status **2**, before SELECT or any
remaining ROLLBACK. Exact error wording is runtime-specific; the independent
reviewer must still verify the actual diagnostic identifies the predicted UNIQUE
failure. A nonzero status or host label alone is not acceptance.

Runtime and boundary predict status **0** and empty stderr; boundary expects no
errors at all. Baseline, variation and rollback predict status **1** and only
the expected statement-5 diagnostics on stderr. All selectors print
`HOST-BINDING FALLBACK`. SQL cases print actual SQL, numbered execute phases,
and either no-result-set labels or actual cursor columns, fetch phase and
fetched rows. Errors print actual phase, SQL, class, code, name and message.
Execute includes preparation; this does not separately instrument engine
prepare and execution stages.

SQLite supplies values and engine diagnostics. Python supplies exception
wrappers, tuple/list formatting, labels, streams and process control. Host
policy is **0** success, **1** caught SQLite error (including intentional
errors), **2** usage/import/version gate or unexpected expected-error-statement
success. These are not SQLite CLI statuses. Explicit `finally` closure discards
memory state; it neither replaces the specified ROLLBACK nor proves durability.

## Actual evidence and stop

Observed independently on 2026-11-17 after source review and preserved predictions.
Runtime reported Python 3.12.7 / SQLite 3.43.2, status 0 and empty stderr.
Every SELECT reported columns `('id', 'code')`. Successful statements without
result sets numbered 5 / 5 / 4 / 4 for the four SQL cases.

| Selector / action | Actual SELECT results, in order | Host status |
|---|---|---|
| baseline / ABORT | `[(1, 'a'), (2, 'b')]` | 1 |
| variation / FAIL | `[(1, 'a'), (2, 'b'), (3, 'c')]` | 1 |
| rollback / OR ROLLBACK | `[(1, 'a')]` | 1 |
| boundary / IGNORE then REPLACE | `[(1, 'a')]`, then `[(2, 'a')]` | 0 |

Each of the first three cases reported only its intended statement-5 error;
the actual failing SQL matched that case's INSERT in the prediction table.
Their common diagnostic fields were:

```text
error position: expected UNIQUE failure; continuing same connection
error phase: statement 5: execute (includes prepare)
error class: IntegrityError
error code: 2067
error name: 'SQLITE_CONSTRAINT_UNIQUE'
error message: 'UNIQUE constraint failed: stamps.code'
```

Independent review confirmed the category; exact wording is runtime-specific.
Each SELECT inspected survivors on the same connection after its error, retaining
host status 1. ABORT and FAIL's final ROLLBACK succeeded. OR ROLLBACK issued no
second ROLLBACK. The boundary had empty stderr and no errors.
All predictions matched. Source review confirmed explicit `finally` closure and
all processes terminated. Complete learner file/hash inventories were unchanged,
with no database, sidecar or bytecode artifacts. Stop after reviewed comparison
and closure; park unexpected outcomes. **CLI startup/presentation/diagnostics/
status and physical durability remain unverified.**

Source: SQLite [conflict handling](https://www.sqlite.org/lang_conflict.html);
only the lesson's fixed syntax and toy uniqueness fixture are in scope.

Continue to [Foreign-key activation and deferred enforcement](../020/README.md).

Course chapter · [Transactions and failure scopes](../../course/06-transactions-and-failure-scopes.md)
