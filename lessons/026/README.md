# Generated values and schema restrictions

## What determines a generated column's value?

Write the source column `n`, not the generated column `doubled`. Its expression
`n*2` determines the generated value: the baseline reads `(3,6)`, then changing
`n` to 4 makes the next read `(4,8)`. The STORED variation also reads `(4,8)`
after the source-column update. These are predictions of recomputation, not
measurements of physical storage.

Per the official [generated-column documentation](https://www.sqlite.org/gencol.html),
VIRTUAL values are computed when read; STORED values are computed when written
and occupy storage. Omitting VIRTUAL/STORED defaults to **VIRTUAL**, as in the
write-boundary schema. Equal query results do **not** prove storage behavior,
cost or equivalence. There are no timing, size or durability claims here.

Generated columns cannot be directly INSERTed or UPDATEd. Expressions may use
constants, columns of the same row and scalar deterministic functions. They
cannot use subqueries, aggregate/window/table-valued functions or directly
reference ROWID (an INTEGER PRIMARY KEY column can be referenced). Dependencies
on other generated columns must not form direct or indirect cycles. A generated
column cannot have a DEFAULT or be part of a PRIMARY KEY under the documented
restriction; at least one table column must be non-generated. The two boundaries
observe only the specified direct-write and nondeterministic-expression
restrictions, not every documented restriction.

The definition boundary contains the sole deliberately rejected `random()`
schema expression. It is not a random-value query, fixture or probe; no random
value is evaluated as an expectation. No other nondeterministic or external
function is used. **ALTER TABLE cannot ADD a STORED generated column** (a VIRTUAL
one may be added): this is documentary evidence only, with no ALTER SQL test.
The official page is live and may describe syntax newer than the target.

## Runtime and source-review gate

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**

The [Python source](lesson.py) uses the standard-library `sqlite3` binding. Prerequisites: [Constraint truth and uniqueness](../014/README.md) and
[Data changes and surviving rows](../015/README.md). No prior code, database or state is reused.

From the clone root, follow shared [host-binding discovery and
isolation](../../goals/CONVENTIONS.md#host-binding-fallback) to discover a direct,
reviewed Python executable and set `PYTHON_BIN`. Require Python **>=3.11**,
standard-library `sqlite3` and linked SQLite **>=3.43.2**. Generated columns were
introduced in **3.31.0**; that minimum and the **3.43.2** compatibility target are
screens, not behavioral proof. This is **conditional core**, not a reason to
skip the behavior when supported. Park an unsupported runtime or feature without
installing, substituting tools or weakening the gate.

Review exact [source](lesson.py) and preserve predictions before separately
authorized execution. `runtime` reports imported metadata only, with no
connection or SQL; version metadata does not establish compile capabilities.
The listed behavior must still be observed. Capture stdout, stderr, selected
interpreter, linked version and immediate status separately. Use a POSIX shell
without `set -e`; run selectors independently:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/026/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/026/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/026/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/026/lesson.py write-boundary
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/026/lesson.py definition-boundary
printf 'exit=%s\n' "$?"
```

Cleared environment and `-I -S -B` isolate Python startup and suppress bytecode
writes; they are not an OS sandbox. Commands reproduce the cases; measured observations are recorded below.

## Predictions — preserved before execution

The four SQL selectors contain exactly **5 / 4 / 2 / 1 statements**, respectively,
matching the original procedure. Each opens one fresh literal `sqlite3.connect(":memory:")`,
sets `isolation_level = None` before SQL, executes statements individually and
closes explicitly in `finally`. There is no `executescript`, extra SQL, capability
probe, post-error state query or shared fixture.

**No result set** below means `columns: None` and
`rows: not fetched (no result set)`, not a SELECT returning `[]`.

| Case / statement | Exact SQL | Predicted columns | Predicted rows / outcome |
|---|---|---|---|
| baseline / 1 | `CREATE TABLE parcel(n INTEGER, doubled INTEGER GENERATED ALWAYS AS(n*2) VIRTUAL);` | None | No result set |
| baseline / 2 | `INSERT INTO parcel(n) VALUES(3);` | None | No result set |
| baseline / 3 | `SELECT n,doubled FROM parcel;` | `('n', 'doubled')` | `[(3, 6)]` |
| baseline / 4 | `UPDATE parcel SET n=4;` | None | No result set |
| baseline / 5 | `SELECT n,doubled FROM parcel;` | `('n', 'doubled')` | `[(4, 8)]` |
| variation / 1 | `CREATE TABLE parcel(n INTEGER, doubled INTEGER GENERATED ALWAYS AS(n*2) STORED);` | None | No result set |
| variation / 2 | `INSERT INTO parcel(n) VALUES(3);` | None | No result set |
| variation / 3 | `UPDATE parcel SET n=4;` | None | No result set |
| variation / 4 | `SELECT n,doubled FROM parcel;` | `('n', 'doubled')` | `[(4, 8)]` |
| write-boundary / 1 | `CREATE TABLE parcel(n INTEGER,doubled INTEGER AS(n*2));` | None | No result set |
| write-boundary / 2 | `INSERT INTO parcel(n,doubled) VALUES(3,6);` | Unavailable: execute fails | Cannot INSERT generated column; no fetched rows |
| definition-boundary / 1 | `CREATE TABLE parcel(n INTEGER,r INTEGER AS(random()));` | Unavailable: execute fails | Nondeterministic function prohibited; no fetched rows |

Anticipated diagnostics at `execute (includes prepare)`:

| Selector / statement | Category | Exception class | Code | Name | Anticipated message |
|---|---|---|---|---|---|
| write-boundary / 2 | Direct generated-column INSERT rejected | `OperationalError` | 1 | `SQLITE_ERROR` | `cannot INSERT into generated column "doubled"` |
| definition-boundary / 1 | Nondeterministic schema expression rejected | `OperationalError` | 1 | `SQLITE_ERROR` | `non-deterministic functions prohibited in generated columns` |

Incidental message wording is **not a gate**. The reviewer must independently
compare the actual phase, SQL, class/code/name and semantic diagnostic category.
The two errors share metadata: matching `OperationalError` / 1 / `SQLITE_ERROR`
alone cannot distinguish their reasons. The script labels matching boundary
position/metadata only; it does not certify the category from the message.
Earlier setup, host configuration, fetch or wrong-category errors block acceptance.

Runtime, baseline and variation predict empty stderr and host status **0**.
Each boundary predicts diagnostics on stderr and host status **1**, stopping
immediately at its intended error. All SQLite errors stop, including unexpected
ones; there is no post-error continuation. Unexpected boundary-statement success
stops with host gate status **2**. Usage/import/version gates also use **2**.
Status **1** means a caught SQLite error, not automatic acceptance.

All selectors print `HOST-BINDING FALLBACK`. SQL cases print actual SQL and
numbered execute phases, cursor column names, numbered fetch phases and actual
fetched rows, or the explicit no-result-set labels. Errors print actual
phase/SQL/class/code/name/message. No expected values are substituted for results.
Execute includes preparation; this is not separate instrumentation of engine
prepare and VDBE execution. SQLite supplies values and engine diagnostics;
Python supplies exception wrappers, tuple/list formatting, `None` for SQL NULL,
labels, streams and process status. This host evidence cannot verify CLI startup,
presentation, diagnostics or process statuses.

## Actual evidence

Observed independently on 2026-11-17 after source review and preserved predictions.
Runtime reported Python 3.12.7 / SQLite 3.43.2, status 0 and empty stderr.

| Case | Actual fetched rows, in order | Host status |
|---|---|---|
| baseline | `[(3, 6)]`; after UPDATE `[(4, 8)]` | 0 |
| variation | `[(4, 8)]` | 0 |
| write-boundary | None; INSERT rejected | 1 |
| definition-boundary | None; CREATE rejected | 1 |

Every successful result set had columns `('n', 'doubled')`. Baseline and
variation had empty stderr. Successful statements without result sets numbered
3 / 3 / 1 / 0. Both boundaries raised `OperationalError`, code **1**, name
`SQLITE_ERROR`, at their predicted SQL and `execute (includes prepare)` phase:

- Write boundary statement 2: `cannot INSERT into generated column "doubled"`.
- Definition boundary statement 1: `non-deterministic functions prohibited in generated columns`.

Independent review classified those distinct categories, beyond their shared
code. Both stopped at the expected statement with no fetched result. All
predictions matched. Actual behavior establishes
this build's generated-column support. Explicit closure and process termination
were verified, and complete file/hash inventories remained identical, with no
database, sidecar or bytecode artifacts.

The official generated-column source was consulted 2026-11-17. VIRTUAL versus
STORED evaluation/storage and ALTER ADD STORED restrictions remain documentary
claims; the equal result values do not measure storage or cost.

## Resource closure and stop

Only the supplied single-row toy fixture and one in-memory connection per SQL
case are allowed. No persistent database, attachment, extension loading, network,
external resource or arbitrary SQL is needed. `finally` closes each opened
connection on success or a caught error, discarding memory state; replays must independently check closure
and absence of database/sidecar/bytecode artifacts. No durable-file behavior is established by closing memory state.

Independently compare actual stdout/stderr/status with
these preserved predictions and inspect closure/artifacts. Stop when the
recomputation, write boundary, definition boundary and documentary storage
distinctions are explained and reviewed. Park on a failed gate, unexpected
value/error, file, resource growth or permission denial; do not add probes,
install tools or manufacture results. Original CLI contracts remain **NOT RUN**.

Continue to [CTEs and bounded recursion](../027/README.md).

Course chapter · [STRICT and generated columns](../../course/09-strict-and-generated-columns.md)
