# JSON text and SQL values

JSON text and SQL values have different types. Compare extraction operators,
array rows, missing values and malformed input to see where JSON representation
ends and SQLite value semantics begin.

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.** Original CLI startup, formatting,
diagnostics and process statuses remain unverified. Read the [shared runtime and evidence conventions](../../goals/CONVENTIONS.md#host-binding-fallback)
and prerequisites [Scalar and correlated subqueries](../011/README.md), [NULL and three-valued predicates](../003/README.md) and
[Storage classes and column affinity](../006/README.md). Review [lesson.py](lesson.py) before execution.
No prerequisite database is reused.

## Predictions — preserved BEFORE execution

Use an existing reviewed direct Python **>=3.11** executable with the
standard-library `sqlite3` binding and linked SQLite **>=3.43.2**. Compatibility
target: SQLite 3.43.2. `runtime` reports imported metadata only: no connection
or SQL. Run it first, then run **baseline before variation or boundary**.
The baseline's first `json_valid` statement is the authoritative capability
gate: it must return `[(1,)]` before the second statement runs. A missing
`json_valid` function means this conditional branch is unavailable: park it,
do not install, load an extension or substitute tooling. A version number
alone does not establish JSON availability. Other unexpected failures also
stop acceptance; do not reclassify them as missing optional support.

Each SQL selector opens one fresh literal `:memory:` connection and sets
`isolation_level = None` before SQL. Statements execute individually, never
through `executescript`. Explicit cursors and the connection close in `finally`,
including on failure. Baseline, variation and boundary each contain exactly
**2** original SQL statements: no extra probes, PRAGMAs or aliases. Only the
supplied small fixtures are used; no external files, extension loading,
third-party modules or concurrency.

The table records predictions; [observed results](#actual-evidence-and-independent-acceptance--2026-11-17) appear separately below.

| Selector | Prediction | Host status |
| --- | --- | --- |
| `runtime` | Report versions; pass metadata gate | 0, empty stderr |
| `baseline` | 1: `[(1,)]`, capability gate passes; 2: `[(1, 'integer')]` | 0, empty stderr |
| `variation` | 1: `[('2', 'text', 2, 'integer')]`; 2: `[(0, 4), (1, 7)]`, labels `('key', 'value')` | 0, empty stderr |
| `boundary` | 1: `[(None, None, 0)]`; 2: malformed-JSON evaluation error at execute (includes prepare and initial step), OperationalError / 1 / SQLITE_ERROR; no fetch or later SQL | 1, expected diagnostic on stderr |
| Closure / artifact review | Explicit closure; no persistent database, sidecar or bytecode artifacts | independent review |

For each statement the program prints actual SQL, its numbered
`execute (includes prepare and initial step)` phase, and on success the actual
unaliased `cursor.description` column labels. Each successful result set prints
a numbered `fetchall` phase and **all** actual rows using Python `repr`.
Expression column labels are observations, not invented aliases or assumptions
about CLI headers. Only the known `key`/`value` labels are asserted. On failure,
actual phase, SQL, exception class, SQLite code/name and message go to stderr.
No columns or rows are fabricated for failed execute calls.

### Independent derivation

- `{"n":1}` is valid JSON, so `json_valid` returns SQL integer 1. The single
  path `$.n` selects numeric 1; `json_extract` returns SQL integer 1 and
  `typeof` reports `integer`.
- For `{"n":2}`, `->` returns JSON text `'2'`, while `->>` returns SQL integer
  `2`. Identical display characters do not imply identical SQL storage classes:
  `typeof` gives `text` versus `integer`, and Python `repr` distinguishes `'2'`
  from `2`. JSON is **not a sixth SQLite storage class**.
- `json_each('[4,7]')` visits the immediate array elements. Its array keys are
  integers 0 and 1, paired with integer values 4 and 7. The explicit
  `ORDER BY CAST(key AS INTEGER)` supplies deterministic numeric key order;
  do not infer order without it.
- In these **single-path** extractions, JSON null and an absent `$.n` both
  produce SQL NULL, represented as Python `None`. They do not thereby become
  the same JSON input. Malformed text is different again: `json_valid('bad')`
  returns 0, but extracting from `'bad'` raises an engine JSON evaluation error.

The boundary error is surfaced by the host's `cursor.execute`, which includes
native preparation **and initial stepping**. This is not a separately
instrumented native prepare failure. No fetch or later SQL runs after that
error, or after unexpected success of the second boundary statement.

Host status **0** means successful checks; **1** requires the boundary's exact
statement/host phase, `OperationalError`, code `1`, name `SQLITE_ERROR`, and a
malformed-JSON diagnostic (a case-insensitive semantic phrase check, not an
exact full-message assertion). A generic SQLITE_ERROR is **not** accepted as
malformed JSON. Status **2** means an unavailable runtime/branch, unexpected
value, metadata, failure or boundary success; the case stops. An independent
reviewer must still verify actual diagnostic meaning, phase and category rather
than treating the program's status as acceptance. These statuses are host
policy, not original CLI process statuses.

## Four isolated reproduction commands

From the standalone clone root, follow the linked shared runtime procedure to
discover and review an existing direct interpreter, not an alias, function,
shim or wrapper. Set `PYTHON_BIN` to its reviewed absolute executable path;
no personal or workspace path is required. Use a POSIX shell without `set -e`.
Capture stdout, stderr and each immediate status separately without writing
unowned files. These are future commands, not execution evidence. Run runtime,
then baseline; stop on a failed gate or unexpected result before other cases.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/035/lesson.py runtime
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/035/lesson.py baseline
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/035/lesson.py variation
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/035/lesson.py boundary
printf 'exit=%s\n' "$?"
```

## Sources and version boundary

Official [JSON documentation](https://www.sqlite.org/json1.html), including
[availability](https://www.sqlite.org/json1.html#compiling_in_json_support),
[json_extract](https://www.sqlite.org/json1.html#the_json_extract_function),
[arrow operators](https://www.sqlite.org/json1.html#the_and_operators),
[json_valid](https://www.sqlite.org/json1.html#the_json_valid_function) and
[json_each](https://www.sqlite.org/json1.html#the_json_each_and_json_tree_table_valued_functions).
JSON functions are default-on since **3.38.0**, but may be omitted at build time;
`->` and `->>` are available since **3.38.0**. The baseline runtime capability
gate remains authoritative for this procedure.

Live documentation includes later features, not all features of target
3.43.2. Excluded here: JSONB (3.45.0), newer `json_valid` flags, negative-integer
operator indexing, and newer `jsonb_each`/`jsonb_tree`. No extension, loading or
installation is part of this lesson. The source-review date and observed
runtime are recorded below; repeat those checks for a different build.

## Actual evidence and independent acceptance — 2026-11-17

The predictions above are separate from these measured results. Runs used
Python 3.12.7 / SQLite 3.43.2. Runtime, baseline and variation returned host
status 0 with empty stderr. The JSON capability gate passed before variation
and boundary were run. Boundary returned host status 1.
Complete actual result metadata and rows follow, in statement order:

baseline:

```text
SQL: SELECT json_valid('{"n":1}');
columns: ('json_valid(\'{"n":1}\')',)
rows: [(1,)]
SQL: SELECT json_extract('{"n":1}','$.n'),typeof(json_extract('{"n":1}','$.n'));
columns: ('json_extract(\'{"n":1}\',\'$.n\')', 'typeof(json_extract(\'{"n":1}\',\'$.n\'))')
rows: [(1, 'integer')]
```

variation:

```text
SQL: SELECT '{"n":2}' -> '$.n', typeof('{"n":2}' -> '$.n'), '{"n":2}' ->> '$.n', typeof('{"n":2}' ->> '$.n');
columns: ('\'{"n":2}\' -> \'$.n\'', 'typeof(\'{"n":2}\' -> \'$.n\')', '\'{"n":2}\' ->> \'$.n\'', 'typeof(\'{"n":2}\' ->> \'$.n\')')
rows: [('2', 'text', 2, 'integer')]
SQL: SELECT key,value FROM json_each('[4,7]') ORDER BY CAST(key AS INTEGER);
columns: ('key', 'value')
rows: [(0, 4), (1, 7)]
```

boundary:

```text
SQL: SELECT json_extract('{"n":null}','$.n'),json_extract('{}','$.n'),json_valid('bad');
columns: ('json_extract(\'{"n":null}\',\'$.n\')', "json_extract('{}','$.n')", "json_valid('bad')")
rows: [(None, None, 0)]
SQL: SELECT json_extract('bad','$.n');
```

The final boundary statement returned no result metadata and was not fetched.
Its actual diagnostic was `malformed JSON`, with `OperationalError`, code `1`,
name `SQLITE_ERROR`, at statement 2 **execute (includes prepare and initial
step)**. This confirms the intended JSON evaluation error; it does not isolate
a native prepare call. No later SQL ran.

Independent review derived each result from the supplied JSON and checked
all unaliased expression labels, key/value metadata, actual Python value
types, SQL typeof results and boundary phase/category/meaning. The capability
result, extraction, both operator results, array rows and NULL/invalid results
all match the predictions. No optional feature was parked on this build.

All four processes terminated. Explicit cursor/connection closure was reviewed,
and complete repository file/hash inventories were unchanged after every case,
including ignored/untracked files outside Git metadata. No persistent database,
sidecar or bytecode artifact was observed. The official JSON reference above
was consulted on 2026-11-17 for these target-compatible contracts; newer features
remain excluded.

A fresh memory connection and explicit closure do not themselves prove a
no-artifacts observation. Even an observed clean artifact inventory does not
prove durability or absence of disk spill. No disk persistence, recovery,
locking, performance or crash behavior is exercised. Environment clearing and
`-I -S -B` trust the reviewed interpreter and standard library; they are not an
OS sandbox. Original CLI behavior remains unverified. Park this branch on unavailable facilities or unexpected observations.

Next: [FTS5 token matching](../036/README.md).

Course chapter · [JSON, FTS5 and R*Tree](../../course/13-json-fts5-and-rtree.md)
