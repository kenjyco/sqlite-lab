# CTEs and bounded recursion

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**
Original CLI behavior remains NOT RUN.

Read the [conventions and shared interpreter discovery](../../goals/CONVENTIONS.md#host-binding-fallback)
and prerequisites [Scalar and correlated subqueries](../011/README.md) and [Compound query multiplicity](../009/README.md).
Review [lesson.py](lesson.py) before authorized execution.

## How the rows are produced

Baseline uses a statement-local CTE as a row source. The recursive variation
seeds `1`, then generates `n+1` when the **current** `n<3`: current 2 produces 3,
and current 3 stops. `UNION ALL` does not deduplicate; this bounded fixture has
no duplicates. Final `ORDER BY n` supplies ordering. `shorter` is the spec's
explicitly requested fresh `n<2` variant, yielding two rows. Successful fixtures
produce at most three rows. CTE scope is this statement, not persistent state;
there is no claim of physical materialization.

The boundary replaces the recursive expression with `sum(n)`. Aggregates in the
recursive member are prohibited at preparation by the SQLite contract, before
recursive execution. Python `execute` combines preparation and execution: this
lesson has no separate preparation instrumentation. On the expected failure,
there is no cursor result set to report and no fetch is attempted; no rows or
columns are fabricated. Even unexpected boundary success is not fetched.

## Predictions (preserved before execution)

Compare these with the [measured outcomes](#actual-evidence).

Each SQL selector executes exactly one fixed statement on its own fresh literal
`:memory:` connection, with `isolation_level = None` set before SQL and explicit
closure in `finally`. No setup, probes, extra SQL or external data are used.

| Selector | Predicted columns and fetched rows / error | Host status |
| --- | --- | --- |
| `runtime` | Python and linked SQLite metadata only; no connection or SQL | 0 if gate passes |
| `baseline` | `('n',)`; `[(1,), (2,), (3,)]` | 0, empty stderr |
| `variation` | `('n',)`; `[(1,), (2,), (3,)]` | 0, empty stderr |
| `shorter` | `('n',)`; `[(1,), (2,)]` | 0, empty stderr |
| `boundary` | Statement 1 `execute (includes prepare)`: `OperationalError`, code `1`, name `SQLITE_ERROR`; recursive aggregate prohibition | 1, diagnostic on stderr |
| Resource closure / artifact review | Connections closed; no persistent database artifacts | independently inspect |

## Isolated reproduction commands

From the clone root, follow the linked shared discovery procedure: use
`command -v python3`, review a direct Python 3.11+ executable (not an alias,
function, shim or wrapper), then set `PYTHON_BIN` to its reviewed absolute path.
Do not install or silently substitute tooling. CTEs date from SQLite 3.8.3;
the actual gate here is linked SQLite **>=3.43.2**, the compatibility target.
The metadata selector reports actual versions without opening a connection.
A failed gate blocks SQL execution; stop.

Run each selector separately in a POSIX shell without `set -e`. Preserve stdout,
stderr and the immediate status separately; do not redirect to unowned files.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/027/lesson.py runtime
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/027/lesson.py baseline
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/027/lesson.py variation
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/027/lesson.py shorter
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/027/lesson.py boundary
printf 'exit=%s\n' "$?"
```

## Actual evidence

Observed independently on 2026-11-17 after source review and preservation of
predictions. The table above records expected outcomes; this section records
what was measured.
Runtime reported Python 3.12.7 / SQLite 3.43.2, status 0 and empty stderr.

| Case | Actual fetched rows | Host status |
|---|---|---|
| baseline | `[(1,), (2,), (3,)]` | 0 |
| variation | `[(1,), (2,), (3,)]` | 0 |
| shorter | `[(1,), (2,)]` | 0 |
| boundary | No cursor result or fetch; execute rejected | 1 |

Successful result columns were `('n',)` and stderr was empty. Independent
comparison followed the seed 1 and successive current-row predicates, verifying
three rows for `n<3` and two for `n<2`, separately from the script's own checks.
Boundary statement 1 failed at `execute (includes prepare)` with
`OperationalError`, code **1**, name `SQLITE_ERROR`, message
`recursive aggregate queries not supported`. Its exact recursive SUM statement
and diagnostic identify the required prohibition; code 1 alone would not.
No boundary cursor metadata, rows or fetch phase were reported.

All predictions matched. Processes terminated,
explicit closure was reviewed, and complete before/after file/hash inventories
were unchanged, with no database, sidecar or bytecode artifacts.
The official [WITH documentation](https://www.sqlite.org/lang_with.html),
consulted 2026-11-17, supports the statement scope, recursive-member restriction
and multiplicity explanation. No physical-materialization claim is inferred.

## Evidence, classification and stop

The script prints actual SQL, execute/fetch phases, cursor column names and
fetched rows on success. SQLite errors report phase, SQL, class, code, name and
message. Every SQLite error stops the case; no subsequent SQL is attempted.
Expected boundary metadata maps to host status 1, not an acceptance verdict:
an independent reviewer must establish the recursive-aggregate category from
the statement, phase and diagnostic. No incidental message equality is used.
Unexpected errors, expected-error-position success, result mismatch and gate
failures map to host status 2. Stop and investigate unexpected diagnostics,
values, artifacts, resource growth or missing capabilities rather than retrying
or expanding the fixture.

Independent review must compare captured evidence with these predictions,
including the expected failure position, absence of a boundary fetch and closure
on success/error paths. Record runtime, each case and cleanup separately as
NOT RUN, verified, unexpected or blocked; do not treat the script's own checks
as independent review. Stop when the distinctions and closure are reviewed.

Python tuples/lists, labels, stream routing, isolation configuration and process
statuses are host policy, not SQLite CLI presentation. The isolated invocation
trusts the reviewed interpreter/standard library; it is not an OS sandbox.
Original CLI startup isolation, diagnostics, formatting and exit statuses remain
unverified. Closing the in-memory connection discards its state; this establishes
no persistence, durability, concurrency, timing or disk-spill guarantee. No
files, extensions, private resources or installation are required.

Continue to [Window frames and peers](../028/README.md).

Course chapter · [CTEs and window frames](../../course/10-ctes-and-window-frames.md)
