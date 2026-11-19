# STRICT and WITHOUT ROWID table contracts

## How do STRICT typing and WITHOUT ROWID differ?

Value-type enforcement and row-key organization are independent axes. Ordinary
`INTEGER` affinity does not reject the text `'x'`. Ordinary `ANY` has numeric
affinity, so `'003'` becomes integer `3`. In a STRICT table, `INTEGER` accepts
lossless coercion of `'3'` to integer `3`, but rejects `'x'`; STRICT does not mean
that every input must already have the declared storage class. STRICT `ANY`
preserves `'003'` as text, including its leading zeros. The later count of 1
checks that the failed INSERT did not add a row on that same connection.

STRICT permits the type names **INT, INTEGER, REAL, TEXT, BLOB, ANY** (case
insensitive); `VARCHAR(10)` is not an allowed declaration. This is a type-name
boundary, not a string-length enforcement experiment or ordinary affinity rule.

WITHOUT ROWID instead organizes a table by its declared PRIMARY KEY, without a
hidden rowid. Its PRIMARY KEY columns are NOT NULL: `(NULL,2)` is rejected here.
The valid key `('a',1)` is readable, but `SELECT rowid` fails because this fixture
has neither a hidden rowid nor a declared column named rowid. This table is not
STRICT; WITHOUT ROWID does not itself impose STRICT typing. Neither option is
evidence of a file-size or speed advantage. No benchmark or size claim is made.

## Runtime and source-review gate

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**

The [Python source](lesson.py) uses the standard-library `sqlite3` binding.
Prerequisites: [Constraint truth and uniqueness](../014/README.md) and
[Affinity in comparisons and collations](../007/README.md). No prior code, database or state is reused.

From the clone root, follow shared [host-binding discovery and
isolation](../../goals/CONVENTIONS.md#host-binding-fallback) to set reviewed
`PYTHON_BIN` to an existing direct interpreter executable. Require Python
**>=3.11**, standard-library `sqlite3`, and linked SQLite **>=3.43.2**;
compatibility target is **3.43.2**. STRICT dates from **3.37.0** and WITHOUT ROWID
from **3.8.2**. These minima are screening information, not actual feature proof.

This lesson is **conditional core**, not an optional skip on a capable runtime.
The actual support cases below are required; version metadata alone cannot pass
them. If a capability is genuinely unavailable, park the affected comparison as
a documentary contract, record the blocker, and do not install or substitute
tooling. An unsupported STRICT syntax error is not acceptance of the
`VARCHAR(10)` boundary. Other core work need not be blocked by a parked feature.

Review exact [source](lesson.py) and preserve these predictions **BEFORE SQL**.
`runtime` reports imported version metadata only: no connection or SQL. Failed
gates block SQL. The following commands reproduce the cases; observations are recorded below.
In a shell without `set -e`, run selectors separately, capturing stdout, stderr,
versions and immediate status separately:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/025/lesson.py runtime
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/025/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/025/lesson.py strict
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/025/lesson.py without-rowid
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/025/lesson.py type-boundary
printf 'exit=%s\n' "$?"
```

Cleared environment and `-I -S -B` isolate Python startup and suppress bytecode
writes; they are not an OS sandbox. No native CLI is invoked by this lesson.

## Predictions — preserved BEFORE SQL

Baseline / strict / without-rowid / type-boundary contain exactly **3 / 5 / 5 / 1
SQL statements**. Each owns one fresh literal `sqlite3.connect(":memory:")`,
sets `isolation_level = None` before SQL, executes statements individually and
closes in `finally`. This host setting disables Python's implicit BEGIN, not
SQLite's implicit statement transactions. No extra SQL, probes, `executescript()`,
host commit/rollback, PRAGMAs or shared fixtures are added. The original CLI's
`.bail off` is not SQL: only the precisely guarded expected errors permit host
continuation on the same connection.

Exact numbered inputs (B = baseline, S = strict, W = without-rowid,
T = type-boundary):

| Position | Exact SQL |
|---|---|
| B1 | `CREATE TABLE loose(n INTEGER,a ANY);` |
| B2 | `INSERT INTO loose VALUES('x','003');` |
| B3 | `SELECT n,typeof(n),a,typeof(a) FROM loose;` |
| S1 | `CREATE TABLE tight(n INTEGER,a ANY) STRICT;` |
| S2 | `INSERT INTO tight VALUES('3','003');` |
| S3 | `SELECT n,typeof(n),a,typeof(a) FROM tight;` |
| S4 | `INSERT INTO tight VALUES('x','003');` |
| S5 | `SELECT count(*) FROM tight;` |
| W1 | `CREATE TABLE grid(x TEXT,y INTEGER,PRIMARY KEY(x,y)) WITHOUT ROWID;` |
| W2 | `INSERT INTO grid VALUES('a',1);` |
| W3 | `SELECT x,y FROM grid ORDER BY x,y;` |
| W4 | `INSERT INTO grid VALUES(NULL,2);` |
| W5 | `SELECT rowid FROM grid;` |
| T1 | `CREATE TABLE tight(n VARCHAR(10)) STRICT;` |

All successful CREATE/INSERT statements predict **no result set**:
`columns: None`, `rows: not fetched (no result set)`, distinct from an empty
SELECT (`rows: []`). Failed execute returns no cursor columns or fetched rows.

| Position | Predicted cursor columns | Predicted fetched rows / outcome |
|---|---|---|
| B3 | `('n', 'typeof(n)', 'a', 'typeof(a)')` | `[('x', 'text', 3, 'integer')]` |
| S3 | `('n', 'typeof(n)', 'a', 'typeof(a)')` | `[(3, 'integer', '003', 'text')]` |
| S4 | Unavailable: execute fails | Datatype constraint rejection |
| S5 | `('count(*)',)` | `[(1,)]` on the same connection |
| W3 | `('x', 'y')` | `[('a', 1)]` |
| W4 | Unavailable: execute fails | PRIMARY KEY NOT NULL rejection |
| W5 | Unavailable: execute fails | Missing rowid name |
| T1 | Unavailable: execute fails | Unsupported STRICT datatype declaration |

Each predicted error is at its numbered `execute (includes prepare)` phase,
for exactly the SQL above:

| Position | Exception class | Code | Name | Anticipated message (not an equality assertion) |
|---|---|---|---|---|
| S4 | `IntegrityError` | 3091 | `SQLITE_CONSTRAINT_DATATYPE` | `cannot store TEXT value in INTEGER column tight.n` |
| W4 | `IntegrityError` | 1299 | `SQLITE_CONSTRAINT_NOTNULL` | `NOT NULL constraint failed: grid.x` |
| W5 | `OperationalError` | 1 | `SQLITE_ERROR` | `no such column: rowid` |
| T1 | `OperationalError` | 1 | `SQLITE_ERROR` | `unknown datatype for tight.n: "VARCHAR(10)"` |

Runtime and baseline predict status **0**, empty stderr. Strict predicts only
S4 diagnostics, then a successful S5 count with final status **1**. Without-rowid
predicts **both** W4 and W5 diagnostics with final status **1**; W4 must not stop
the intended W5 attempt. Type-boundary predicts T1 diagnostics and status **1**.

The guard requires the exact selector/statement position, exception class,
code and name before continuation. No incidental message equality is used.
The independent reviewer must separately classify the actual error category,
especially generic `SQLITE_ERROR`: W5 must be missing rowid, T1 unsupported
datatype, not unrelated syntax or setup errors. Position/metadata labels and
nonzero status alone do not establish acceptance. Any other SQLite error,
wrong metadata, connection/configuration or fetch failure stops immediately.
Success at any expected-error position stops immediately with status **2**,
without executing subsequent statements.

All selectors print `HOST-BINDING FALLBACK`. SQL selectors print actual numbered
SQL and execute phases, cursor column names and fetch phases/fetched rows, or
explicit no-result-set labels. Exceptions print actual phase, SQL, class, code,
name and message to stderr, marking unavailable result metadata and unfetched
rows. No predicted rows are substituted for observations. Execute includes
preparation; this does not independently instrument SQLite's internal stages.

SQLite supplies values and engine diagnostics; Python supplies exception
wrappers, tuple/list formatting, labels, streams and statuses (`None` represents
SQL NULL). Host policy: **0** success, **1** caught SQLite error (expected or
unexpected), **2** usage/import/version gate or unexpected expected-error-position
success. These are not native CLI statuses.

## Binding-name correction before re-verification

The first independent run on Python 3.12.7 / SQLite 3.43.2 returned
`IntegrityError`, numeric code **3091**, message
`cannot store TEXT value in INTEGER column tight.n`, but `sqlite_errorname`
was **`unknown`**, rather than the predicted `SQLITE_CONSTRAINT_DATATYPE`.
The strict name guard stopped before S5, so that run did not establish the
surviving count. The original predictions above are preserved unchanged.

SQLite documents 3091 as [SQLITE_CONSTRAINT_DATATYPE](https://www.sqlite.org/rescode.html#constraint_datatype).
This binding's missing symbolic-name mapping does not mean STRICT is unavailable.
The repaired guard still requires strict statement 4, exact `IntegrityError`
and code 3091, accepting either the official name or this observed `unknown`
label only there. It prints the binding's actual name unchanged. All other
error guards and all SQL remain identical. Independent review must still
classify the actual datatype rejection. Before re-running, the revised
prediction is the same rows/count/status as above, with `unknown` accepted
as this binding's actual name. The revised prediction was recorded before the re-run documented below.

## Actual evidence after repair

Observed independently on 2026-11-17 after source review, the binding-name
correction above, and a complete re-run of all selectors. Runtime reported
Python 3.12.7 / SQLite 3.43.2 with status 0 and empty stderr.

| Case | Actual fetched results, in order | Host status |
|---|---|---|
| baseline | `[('x', 'text', 3, 'integer')]` | 0 |
| strict | `[(3, 'integer', '003', 'text')]`; after rejection `[(1,)]` | 1 |
| without-rowid | `[('a', 1)]`; both later statements rejected | 1 |
| type-boundary | No fetched result; CREATE rejected | 1 |

All actual columns matched the original prediction table. Baseline had empty
stderr. Successful statements without result sets numbered 2 / 2 / 2 / 0.
The four actual failures occurred at their predicted SQL and numbered execute
phases, with these actual diagnostics:

| Position | Class | Code | Binding name | Message |
|---|---|---|---|---|
| S4 | IntegrityError | 3091 | `unknown` | `cannot store TEXT value in INTEGER column tight.n` |
| W4 | IntegrityError | 1299 | `SQLITE_CONSTRAINT_NOTNULL` | `NOT NULL constraint failed: grid.x` |
| W5 | OperationalError | 1 | `SQLITE_ERROR` | `no such column: rowid` |
| T1 | OperationalError | 1 | `SQLITE_ERROR` | `unknown datatype for tight.n: "VARCHAR(10)"` |

Independent review classified each category from its actual diagnostic and SQL.
The repaired S4 guard allowed the required same-connection count of 1, retaining
status 1. W4 continued to W5 and captured both distinct failures. All semantic
predictions and revised binding-name expectations matched; the original symbolic
name prediction remains visibly corrected above. Actual support for both table
features was established, so neither was parked. No extra SQL was added.

All processes terminated, explicit closure was reviewed, and complete file/hash
inventories were unchanged during both runs. No database, sidecar or bytecode
artifacts appeared.

Use only the supplied toy rows, one memory connection per case, no external
resources, extension loading, attachments, concurrency or persistent databases.
Do not expand fixtures or add probes. After authorized runs, independently
verify process termination, explicit closure and no persistent database,
sidecar or bytecode artifacts. Closing discards memory state; the S5 count is a
separate same-connection observation, not a reopen test.

Stop after all distinctions and evidence match and closure is verified. Park
unexpected outcomes, missing capabilities, permission denial, unexpected files
or resource growth; do not install, silently skip or manufacture results.
CLI startup/presentation/diagnostics/status remain unverified. No durability,
crash recovery, concurrency, physical size or performance claim follows.

Sources: SQLite [STRICT tables](https://www.sqlite.org/stricttables.html) and
[WITHOUT ROWID](https://www.sqlite.org/withoutrowid.html). Live references may
describe newer syntax; only the lesson's fixed cases are in scope. Sources
consulted 2026-11-17, including the linked error-code definition.

Continue to [Generated values and schema restrictions](../026/README.md).

Course chapter · [STRICT and generated columns](../../course/09-strict-and-generated-columns.md)
