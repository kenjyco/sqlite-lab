# Foreign-key activation and deferred enforcement

## When does SQLite check a foreign key?

`REFERENCES` declares a relationship; it does not establish that enforcement is
active. Enable foreign keys **per connection, outside a transaction**, then
require the actual readback `[(1,)]`. Readback alone is not independent proof of
rejected data: variation must reject the missing parent, and boundary must reject
the deferred violation at COMMIT, with the specified surviving state.

The ordinary constraint rejects variation's INSERT immediately. `DEFERRABLE
INITIALLY DEFERRED` permits boundary's INSERT but checks the violation at COMMIT.
A failed COMMIT leaves the transaction active: the same connection still sees
count 1; explicit ROLLBACK then gives count 0. Repair supplies parent 9 before
COMMIT, so COMMIT succeeds and SELECT returns child 9. Attempting
`PRAGMA foreign_keys=OFF` inside BEGIN is a **no-op**, not a way around enforcement:
repair's statement 6 must still read back 1. These are FK observations, not a
generalization of uniqueness conflict behavior.

## Runtime and source-review gate

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**

The [Python source](lesson.py) uses the standard-library `sqlite3` binding.
Prerequisites: [Constraint truth and uniqueness](../014/README.md) and
[Explicit transactions and statement errors](../017/README.md). No prior code, database or state is reused.

From the clone root, follow shared [host-binding discovery and
isolation](../../goals/CONVENTIONS.md#host-binding-fallback) to set reviewed
`PYTHON_BIN`. Require Python **>=3.11**, standard-library `sqlite3` and linked
SQLite **>=3.43.2** (compatibility target 3.43.2). Foreign keys require SQLite
3.6.19+ without the `SQLITE_OMIT_FOREIGN_KEY` or `SQLITE_OMIT_TRIGGER` build options;
version alone does not prove support. No compile-option probes are added.
Every listed readback must actually fetch `[(1,)]`, otherwise gate status 2
stops the case before further SQL, including repair statement 6.

Review exact [source](lesson.py) and preserve predictions before authorized
execution. `runtime` reports imported version metadata only, no connection or
SQL. Do not install or substitute tools. In a shell without `set -e`, run the
five selectors independently; capture stdout, stderr, versions and immediate
status separately:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/020/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/020/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/020/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/020/lesson.py boundary
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/020/lesson.py repair
printf 'exit=%s\n' "$?"
```

Cleared environment and `-I -S -B` isolate Python startup and suppress bytecode
writes; they are not an OS sandbox.

## Predictions — preserved before execution

The four SQL selectors map to the original procedure's four blocks, with exactly **7 / 7 /
10 / 10 SQL statements**. Each uses a fresh literal
`sqlite3.connect(":memory:")`, sets `isolation_level = None` before the first
SQL (so activation is outside a transaction), executes individually and closes
in `finally`. There is no extra SQL, readback, fixture, `executescript()` or
host commit/rollback. `.bail off` is a CLI instruction, **not SQL**; the host
only implements the required expected-error continuation, not CLI behavior.

Exact numbered inputs (B = baseline, V = variation, D = boundary, R = repair):

| Positions | Exact SQL |
|---|---|
| B1, V1, D1, R1 | `PRAGMA foreign_keys=ON;` |
| B2, V2, D2, R6 | `PRAGMA foreign_keys;` |
| B3, V3, D3, R2 | `CREATE TABLE parent(id INTEGER PRIMARY KEY);` |
| B4, V4 | `CREATE TABLE child(id INTEGER PRIMARY KEY,pid INTEGER REFERENCES parent(id));` |
| D4, R3 | `CREATE TABLE child(pid INTEGER REFERENCES parent(id) DEFERRABLE INITIALLY DEFERRED);` |
| B5, V5 | `INSERT INTO parent VALUES(1);` |
| B6 | `INSERT INTO child VALUES(1,1);` |
| B7 | `SELECT id,pid FROM child ORDER BY id;` |
| V6 | `INSERT INTO child VALUES(1,9);` |
| V7, D8, D10 | `SELECT count(*) FROM child;` |
| D5, R4 | `BEGIN;` |
| D6, R7 | `INSERT INTO child VALUES(9);` |
| D7, R9 | `COMMIT;` |
| D9 | `ROLLBACK;` |
| R5 | `PRAGMA foreign_keys=OFF;` |
| R8 | `INSERT INTO parent VALUES(9);` |
| R10 | `SELECT pid FROM child;` |

Successful PRAGMA assignments, DDL, DML and transaction control have **no result
set**: `columns: None`, `rows: not fetched (no result set)`. This is not an
empty SELECT (`rows: []`). All successful statements not listed below have that
no-result-set prediction. Failed execute statements have no returned columns
or fetched rows.

| Case / statement | Predicted columns | Predicted fetched rows / outcome |
|---|---|---|
| B2, V2, D2, R6 | `('foreign_keys',)` | `[(1,)]`, mandatory gate |
| B7 | `('id', 'pid')` | `[(1, 1)]` |
| V6 | Unavailable: execute fails | Immediate FK rejection |
| V7 | `('count(*)',)` | `[(0,)]`, same connection after rejection |
| D6 | None | INSERT succeeds without result set |
| D7 | Unavailable: execute fails | Deferred FK rejection at COMMIT |
| D8 | `('count(*)',)` | `[(1,)]`, pending row in active transaction |
| D9 | None | ROLLBACK succeeds without result set |
| D10 | `('count(*)',)` | `[(0,)]`, rollback removed pending row |
| R9 | None | Repaired relationship commits successfully |
| R10 | `('pid',)` | `[(9,)]` |

V6 and D7 predict `IntegrityError`, extended code **787**, name
`SQLITE_CONSTRAINT_FOREIGNKEY`, anticipated message `FOREIGN KEY constraint
failed`, at `statement 6: execute (includes prepare)` and
`statement 7: execute (includes prepare)` respectively, for the exact SQL above.
Wording is runtime-specific. Only these positions with that class/code/name
permit continuation on the **same connection**; later successes retain status
**1**. All other errors, wrong categories and fetch errors stop immediately.
Unexpected success at either expected-error position stops with status **2**.

Runtime, baseline and repair predict status **0**, empty stderr. Variation and
boundary predict status **1**, only the expected error diagnostics on stderr.
All selectors print `HOST-BINDING FALLBACK`. SQL cases print actual numbered
execute/fetch phases and SQL, cursor columns and fetched rows (not substituted
predictions); errors print phase, SQL, class, code, name and message. Execute
includes preparation, not separately instrumented internal engine phases.

SQLite supplies values and engine diagnostics. Python supplies exception
wrappers, tuple/list formatting, labels, streams and process statuses. Host
policy: **0** success, **1** caught SQLite error (including intended errors),
**2** usage/import/version/readback gate or unexpected expected-error success.
These are not CLI statuses; status 1 alone is not acceptance.

## Source contract — reasoning, NOT executed

Per SQLite [foreign keys](https://www.sqlite.org/foreignkeys.html) and
[PRAGMA foreign_keys](https://www.sqlite.org/pragma.html#pragma_foreign_keys):

- A nullable child key needs no parent when NULL (for a composite key, any NULL
  child-key component removes the matching-parent requirement).
- The referenced parent key must be named columns forming a PRIMARY KEY or
  collectively UNIQUE columns, not the anonymous rowid. A supporting UNIQUE
  index must use those parent columns' declared collations. This does **not**
  require child-column collations to match: comparisons use the parent's
  collation (and parent affinity is applied to child values).
- `RESTRICT` acts immediately even for a deferred constraint; `NO ACTION` on a
  deferred constraint may leave the violation to be checked at COMMIT.
- Changing foreign-key activation inside a transaction is a no-op.

These are documentary distinctions, not additional fixtures or tested FK
actions. These sources were consulted on 2026-11-17; only the lesson's fixed
syntax is in runtime scope, not newer features described by live documentation.

## Actual evidence and stop

Observed independently on 2026-11-17 after source review and preserved predictions.
Runtime reported Python 3.12.7 / SQLite 3.43.2, status 0 and empty stderr.
All four required readbacks returned `[(1,)]` with columns `('foreign_keys',)`.
The expected rejections below establish enforcement in this build as well as
activation; no compile-option list was queried. Successful result columns
matched the prediction table.

| Case | Actual fetched results, in order (readback first) | Host status |
|---|---|---|
| baseline | `[(1,)]`; `[(1, 1)]` | 0 |
| variation | `[(1,)]`; `[(0,)]` after rejected INSERT | 1 |
| boundary | `[(1,)]`; `[(1,)]` after failed COMMIT; `[(0,)]` after ROLLBACK | 1 |
| repair | `[(1,)]` after the in-transaction OFF attempt; `[(9,)]` after COMMIT | 0 |

Baseline and repair had empty stderr. Variation failed at statement 6,
`INSERT INTO child VALUES(1,9);`; boundary failed at statement 7, `COMMIT;`.
Both were at `execute (includes prepare)` and reported:

```text
error position: expected FK failure; continuing same connection
error class: IntegrityError
error code: 787
error name: 'SQLITE_CONSTRAINT_FOREIGNKEY'
error message: 'FOREIGN KEY constraint failed'
```

The actual SQL and numbered phases matched those respective failure positions.
Independent review confirmed the FK category; exact wording is runtime-specific.
Successful statements without result sets numbered 5 / 4 / 6 / 8 across the
four cases. Boundary's INSERT and later ROLLBACK succeeded; repair's COMMIT
succeeded. Expected errors retained host status 1 through subsequent statements.
All predictions matched. Source review confirmed explicit `finally` closure
and all processes terminated. Complete learner file/hash inventories were
unchanged, with no database, sidecar or bytecode artifacts. Stop after reviewed
comparison and closure; park unexpected outcomes. **CLI startup/presentation/
diagnostics/status and physical durability remain unverified.**

Continue to [UPSERT and returned change values](../021/README.md).

Course chapter · [Foreign keys and UPSERT](../../course/07-foreign-keys-and-upsert.md)
