# Trigger side effects and rejection

## Which trigger effects survive a rejected statement?

`OLD` and `NEW` refer to the row before and after the proposed UPDATE.
A successful UPDATE of `gauge` also fires `log_gauge`: its AFTER trigger inserts
`NEW.id`, `OLD.n`, and `NEW.n` into `changes` within the invoking statement.
Baseline predicts gauge `1|3` and log `1|2|3`; variation changes only the UPDATE
value, predicting gauge `1|4` and log `1|2|4`.

The boundary's BEFORE guard rejects the proposed negative value using
`RAISE(ABORT,'negative gauge')`. This prevents the negative update and the AFTER
log action: the original gauge `1|2` remains and log count is `0`. This is **not**
an observation of a log row inserted and then rolled back. The two supplied
triggers have different timing and do not recurse. No same-timing ordering,
recursion, callback or INSTEAD OF trigger experiment is included. The RAISE
argument is an intentional custom **string-literal contract**, compatible with
SQLite 3.43.2, not the expression feature introduced in 3.47.

## Runtime and source-review gate

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**

The [Python source](lesson.py) uses the standard-library `sqlite3` binding.
Prerequisites: [Views as stored queries](../022/README.md) and
[Conflict actions and rollback scope](../019/README.md). No prior code or state is reused.

From the clone root, follow shared [host-binding discovery and
isolation](../../goals/CONVENTIONS.md#host-binding-fallback) to set reviewed
`PYTHON_BIN`. Require Python **>=3.11**, standard-library `sqlite3` and linked
SQLite **>=3.43.2**. Review exact [source](lesson.py) and preserve predictions
before authorized execution. Run `runtime` first: imported metadata only, no
connection or SQL. Failed gates block SQL; do not install or substitute tools.
Capture stdout, stderr, versions and immediate status separately in a shell
without `set -e`. Run these four selectors independently:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/023/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/023/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/023/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/023/lesson.py boundary
printf 'exit=%s\n' "$?"
```

Cleared environment and `-I -S -B` isolate startup and suppress bytecode writes;
they are not an OS sandbox.

## Predictions — preserved before execution

Each SQL case executes exactly **9 top-level statements** on one fresh literal
`sqlite3.connect(":memory:")`, sets `isolation_level = None` before SQL, executes
individually and closes in `finally`. This disables Python's implicit BEGIN,
not SQLite's implicit statement transactions. No `executescript`, statement
splitting, host commit/rollback, extra probe or PRAGMA readback is used.
`.bail off` is a CLI instruction, not SQL sent to the engine.

All cases start with these exact six statements. Each predicts success with
columns `None` and rows **not fetched (no result set)**, not an empty SELECT.
Each CREATE TRIGGER, including BEGIN/body/END and internal semicolons, is **one**
`execute` call.

```sql
PRAGMA recursive_triggers=OFF;
CREATE TABLE gauge(id INTEGER PRIMARY KEY,n INTEGER);
CREATE TABLE changes(id INTEGER,old_n INTEGER,new_n INTEGER);
INSERT INTO gauge VALUES(1,2);
CREATE TRIGGER log_gauge AFTER UPDATE ON gauge BEGIN
 INSERT INTO changes VALUES(NEW.id,OLD.n,NEW.n);
END;
CREATE TRIGGER guard_gauge BEFORE UPDATE ON gauge WHEN NEW.n<0 BEGIN
 SELECT RAISE(ABORT,'negative gauge');
END;
```

| Case / statement | Exact SQL | Predicted columns | Predicted rows / outcome |
|---|---|---|---|
| baseline / 7 | `UPDATE gauge SET n=3 WHERE id=1;` | None | No result set |
| baseline / 8 | `SELECT id,n FROM gauge ORDER BY id;` | `('id', 'n')` | `[(1, 3)]` |
| baseline / 9 | `SELECT id,old_n,new_n FROM changes ORDER BY id;` | `('id', 'old_n', 'new_n')` | `[(1, 2, 3)]` |
| variation / 7 | `UPDATE gauge SET n=4 WHERE id=1;` | None | No result set |
| variation / 8 | `SELECT id,n FROM gauge ORDER BY id;` | `('id', 'n')` | `[(1, 4)]` |
| variation / 9 | `SELECT id,old_n,new_n FROM changes ORDER BY id;` | `('id', 'old_n', 'new_n')` | `[(1, 2, 4)]` |
| boundary / 7 | `UPDATE gauge SET n=-1 WHERE id=1;` | Unavailable: execute fails | Trigger rejection; no fetched rows |
| boundary / 8 | `SELECT id,n FROM gauge ORDER BY id;` | `('id', 'n')` | `[(1, 2)]` |
| boundary / 9 | `SELECT count(*) FROM changes;` | `('count(*)',)` | `[(0,)]` |

Runtime, baseline and variation predict status **0**, empty stderr. Boundary
predicts status **1**, with only the following anticipated diagnostics on stderr
(**not actual evidence**):

| Statement / phase | Category | Class | Code | Name | Message |
|---|---|---|---|---|---|
| 7 / execute (includes prepare) | Custom negative-gauge trigger rejection | `IntegrityError` | 1811 | `SQLITE_CONSTRAINT_TRIGGER` | `negative gauge` |

Only boundary statement 7 at execute with that class/code/name permits
continuation through statements 8 and 9 on the **same connection**. Later
success retains host status **1**. Other SQLite errors, including fetch errors,
stop immediately. Unexpected success of statement 7 stops before SELECT with
gate status **2**. This guard is not acceptance: the independent reviewer must
verify the actual message identifies the custom negative-gauge rejection and
compare both surviving tables. The RAISE literal is deliberate contract text,
not incidental engine-generated wording; code/name or status alone is insufficient.

All selectors print `HOST-BINDING FALLBACK`. SQL cases print actual numbered
SQL/execute phases, explicit no-result-set labels, or actual cursor columns,
fetch phases and fetched rows. Errors print actual phase, SQL, exception class,
code, name and message. Execute includes preparation; no separate engine-stage
instrumentation is claimed. SQLite supplies values and engine diagnostics;
Python supplies exception wrappers, formatting, labels, streams and statuses.
`None` represents SQL NULL; `[]` would mean zero rows. Host policy: **0** success,
**1** caught SQLite error, **2** usage/import/version gate or unexpected
expected-error-statement success. These are not CLI statuses.

## Actual evidence and stop

Observed independently on 2026-11-17 after exact source review and preserved
predictions. Runtime reported Python 3.12.7 / SQLite 3.43.2, status 0 with
empty stderr.

| Case | Actual gauge rows | Actual log rows or count | Host status |
|---|---|---|---|
| baseline | `[(1, 3)]` | `[(1, 2, 3)]` | 0 |
| variation | `[(1, 4)]` | `[(1, 2, 4)]` | 0 |
| boundary | `[(1, 2)]` | `[(0,)]` count | 1 |

Actual result columns matched the prediction table. Baseline and variation had
empty stderr. Boundary statement 7, `UPDATE gauge SET n=-1 WHERE id=1;`, failed
at `execute (includes prepare)` with `IntegrityError`, code **1811**, name
`SQLITE_CONSTRAINT_TRIGGER`, and the deliberate RAISE message `negative gauge`.
Both following SELECTs succeeded on the same connection; host status remained 1.
The BEFORE guard prevented the update and AFTER logging. Successful statements
without result sets numbered 7 / 7 / 6. Each complete trigger definition was
executed once, including its internal semicolons. All predictions matched.

Independent review confirmed explicit closure and terminated processes.
Complete before/after file and hash inventories were identical; no database,
sidecar or bytecode artifacts appeared. Stop after comparison and closure;
park unexpected outcomes. Memory closure discards state. CLI startup/
presentation/diagnostics/status, physical durability, concurrency, timing and
crash recovery remain unverified.

Source: SQLite [CREATE TRIGGER](https://www.sqlite.org/lang_createtrigger.html).
Live documentation may include newer syntax; only the lesson's fixed syntax is
in scope. Source consulted 2026-11-17.

Continue to [Transactional schema evolution](../024/README.md).

Course chapter · [Views, triggers and schema evolution](../../course/08-views-triggers-and-schema-evolution.md)
