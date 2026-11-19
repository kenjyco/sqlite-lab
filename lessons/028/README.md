# Window frames and peers

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**
Original CLI behavior remains NOT RUN. Read the [conventions and shared runtime procedure](../../goals/CONVENTIONS.md#host-binding-fallback)
and prerequisites [Aggregation and group boundaries](../012/README.md) and [Row sources, distinctness and limiting](../008/README.md).
Review [lesson.py](lesson.py) before separately authorized execution.

## How frames and peers change the result

For baseline `ROWS ... UNBOUNDED PRECEDING ... CURRENT ROW`, the window order
is `id`, whose values in this fixture are unique: 1, 2, 3. ROWS is a physical
row-position frame in that window ordering, not table storage/insertion order.
The successive frames contain values `[1]`, `[1,2]`, `[1,2,3]`, so their sums
are 1, 3, 6. No claim of a declared uniqueness constraint is made: these toy
ids happen to be unique.

For variation `RANGE ... UNBOUNDED PRECEDING ... CURRENT ROW`, the window order
is only `k`. Both `k=1` rows are peers, so each current peer's frame includes
both values: `1+2=3`. The `k=2` row's frame includes all three values, yielding
cumulative `1+2+3=6`. Independently, `rank()` with `ORDER BY k` assigns rank 1
to both `k=1` peers; two rows precede `k=2`, so its rank is 3, not 2.
`row_number()` uses the separate `(k,id)` ordering: the unique id tie-breaker
makes its sequence stable at 1, 2, 3. We do not prescribe an internal ordering
between peers for the windows ordered by `k` alone.

Window `ORDER BY` determines a window's frame or ranking, **not** final output
order. The final `ORDER BY id` explicitly determines presentation for both
queries. Window aggregation preserves all three input rows while adding
per-row values. In contrast, the aggregation example's `GROUP BY` collapses input rows into
one result per group; peers here do not collapse into one output row.

## Predictions — preserved BEFORE execution

Each SQL selector owns one fresh literal `:memory:` connection, sets
`isolation_level = None` before any SQL, executes statements individually and
closes in `finally`. Baseline and variation each execute exactly the three SQL
strings in the source; boundary executes exactly its one string. No aliases,
probes, extra queries, external data or `executescript()` are added.

| Selector | Prediction | Host status |
| --- | --- | --- |
| `runtime` | Python and linked SQLite metadata only; no connection or SQL | 0 if gate passes |
| `baseline` | Statements 1–2: no result sets. Statement 3 rows: `[(1, 1), (2, 3), (3, 6)]` | 0, empty stderr |
| `variation` | Statements 1–2: no result sets. Statement 3 rows: `[(1, 3, 1, 1), (2, 3, 1, 2), (3, 6, 3, 3)]` | 0, empty stderr |
| `boundary` | Statement 1 `execute (includes prepare)`: `OperationalError`, code `1`, name `SQLITE_ERROR`; window-function placement misuse in WHERE; no result set or fetch | 1, diagnostic on stderr |
| Closure / artifact review | Connections closed; no persistent database artifacts | independently inspect |

Predicted column-label tuples, retaining the exact unaliased expression text:

Baseline statement 3:

```text
('id', 'sum(v) OVER(ORDER BY id ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)')
```

Variation statement 3:

```text
('id', 'sum(v) OVER(ORDER BY k RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)', 'rank() OVER(ORDER BY k)', 'row_number() OVER(ORDER BY k,id)')
```

These are predictions, not measured metadata. Statements 1–2 are predicted to
have `cursor.description is None`, reported as `columns: None` and explicitly
`no result set; no fetch`, not as an empty SELECT result. The script prints
actual column names from `cursor.description`; it does not supply expected
labels as actual metadata. The boundary is predicted to fail before a cursor
is returned, so no column labels or rows are invented for it. The
[actual evidence](#actual-evidence-and-independent-acceptance) below records
the measured metadata comparison.

### Boundary and source basis

The [SQLite window-function reference](https://www.sqlite.org/windowfunctions.html)
is the documentary basis: window functions may occur only in a SELECT's result
list and ORDER BY clause, not its WHERE clause. The boundary puts
`row_number() OVER(ORDER BY column1)` in WHERE, so placement is invalid; it is
not an empty-result experiment or an ordering/tie error. Python `execute`
combines preparation and execution; this lesson does not separately instrument
SQLite preparation. An independent reviewer must identify window-placement
misuse from the exact SQL, phase and actual diagnostic. Code 1 alone is not
proof. No equality check on incidental diagnostic wording is used.

Basic windows date from SQLite **3.25.0**. The shared executable gate is
Python **3.11+** and linked SQLite **>=3.43.2**, targeting SQLite **3.43.2**.
The live source may describe newer syntax; this lesson uses only the supplied
basic ROWS/RANGE frames and ranking, not newer features. Version screening is
not a substitute for reviewing actual capability failures.

## Four isolated reproduction commands

From the clone root, follow the linked shared runtime discovery procedure:
`command -v python3`, review a direct existing Python 3.11+ executable (not an
alias, function, shim or wrapper), then set `PYTHON_BIN` to its reviewed absolute
path. Do not install or silently substitute tooling. Run `runtime` first; it
reports imported metadata without opening a connection. Stop on a failed gate.

Run selectors separately in a POSIX shell without `set -e`. Preserve stdout,
stderr and each immediate status separately; do not redirect to unowned files.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/028/lesson.py runtime
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/028/lesson.py baseline
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/028/lesson.py variation
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/028/lesson.py boundary
printf 'exit=%s\n' "$?"
```

## Actual evidence and independent acceptance

Observed independently on 2026-11-17 after source review and preservation of
predictions. Expected and measured results are recorded separately.
Runtime reported Python 3.12.7 / SQLite 3.43.2,
status 0 and empty stderr.

| Case | Actual fetched rows | Host status |
|---|---|---|
| baseline | `[(1, 1), (2, 3), (3, 6)]` | 0 |
| variation | `[(1, 3, 1, 1), (2, 3, 1, 2), (3, 6, 3, 3)]` | 0 |
| boundary | No cursor metadata or fetched rows; execute rejected | 1 |

The actual unaliased expression-label tuples matched both complete predictions
above exactly. Baseline and variation each reported two successful statements
without result sets, then the three-row window result; stderr was empty.
Independent computation from the fixture confirmed cumulative ROWS sums 1/3/6,
peer-inclusive RANGE sums 3/3/6, ranks 1/1/3 and `(k,id)` row numbers 1/2/3,
separately from the script's checks. All input rows remained in the result.

Boundary statement 1 failed at `execute (includes prepare)` with
`OperationalError`, code **1**, name `SQLITE_ERROR`, message
`misuse of window function row_number()`. Its exact WHERE placement and actual
diagnostic establish the intended category. No boundary fetch was attempted.
All predictions matched. Processes terminated, explicit
closure was reviewed, and complete file/hash inventories were unchanged, with
no database, sidecar or bytecode artifacts. The linked official window-function
source was consulted 2026-11-17; only target-compatible semantics are used.

The script prints each exact SQL string and numbered execute phase, actual
cursor column labels and fetched rows, and a numbered fetch phase only when a
result set is fetched. SQLite errors report phase, SQL, class, code, name and
message on stderr. Every SQLite error stops the case, with no subsequent SQL.
Expected boundary metadata maps to host status 1, subject to independent
category review; unexpected errors, unexpected boundary success, row mismatches
and failed gates map to 2. Even unexpected boundary success is not fetched.

Independent review must compare captured stdout, stderr and immediate process
status with the preserved predictions, recompute frames/rank ties, check actual
expression labels (not just the script's row checks), establish the boundary's
phase/category and lack of a fetch, and verify explicit closure and absence of
persistent artifacts. Record each outcome separately as NOT RUN, verified,
unexpected or blocked. Stop on a missing capability, unexpected value,
diagnostic, artifact or resource growth; do not retry with extra queries or
expand the fixture. Stop after these distinctions and resource checks are
reviewed.

## Evidence limits

SQLite supplies rows, cursor metadata and engine diagnostics. Python's
`None`, tuple/list formatting, labels, stream routing, transaction configuration
and process statuses are host policy, not CLI presentation. The isolated
invocation trusts the reviewed interpreter and standard library; it is not an
OS sandbox. Original CLI startup isolation, output formatting, diagnostics and
exit statuses remain unverified. Explicit closure discards the memory state;
this proves no durability, crash recovery, concurrency, timing or disk-spill
guarantee. Only tiny toy data are used; no persistent database, private file,
extension, installation or external resource is required.

Continue to [Persistence, pages and the pager boundary](../029/README.md).

Course chapter · [CTEs and window frames](../../course/10-ctes-and-window-frames.md)
