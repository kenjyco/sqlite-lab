# R*Tree spatial bounds

An R*Tree stores bounding coordinates. Test whether a point lies inside each
box, move a box, and examine rejection of reversed bounds. Module availability
and the documented rounding rules are separate from these observed results.

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**
Original CLI startup, formatting, diagnostics and process statuses remain
unverified. Read the [shared runtime and evidence conventions](../../goals/CONVENTIONS.md#host-binding-fallback)
and prerequisites [Join cardinality and outer-row filtering](../010/README.md) and [Indexes as access paths and constraints](../032/README.md).
Review [lesson.py](lesson.py) before execution. No prerequisite database is reused.

## Predictions — preserved BEFORE execution

Use an existing reviewed direct Python **>=3.11** executable, standard-library
`sqlite3`, and linked SQLite **>=3.43.2** (compatibility target: 3.43.2).
`runtime` reports imported metadata only, without opening a connection or
executing SQL. Run runtime first, then **run and independently verify baseline
before variation or boundary**. Separate processes store no gate state; this
ordering is a replay requirement, not a persistent marker.

The first statement in every SQL case is exactly:

```sql
CREATE VIRTUAL TABLE boxes USING rtree(id,minx,maxx,miny,maxy);
```

Successful CREATE is the actual R*Tree capability gate. R*Tree is conditional,
commonly enabled with `SQLITE_ENABLE_RTREE` or equivalently registered as a
built-in module. Neither the version nor a compile-option label alone proves
availability. No extra probe substitutes for CREATE. Missing support parks this
elective lesson, not an intended boundary success. Any other unexpected failure
also stops acceptance. Do not install software, load extensions or substitute tools.

Each case uses a fresh literal `:memory:` connection, sets
`isolation_level = None` before SQL, and executes statements individually, not
with `executescript`. Explicit cursors and the connection close in `finally`,
including on failure. There are exactly **3 / 4 / 2** original SQL statements
in baseline / variation / boundary: no added PRAGMAs, aliases, state queries or
shadow-table inspection. The supplied fixtures are the only inputs.

The table records predictions; [observed results](#actual-evidence-and-independent-acceptance--2026-11-17) appear separately below.

| Selector | Prediction | Host status |
| --- | --- | --- |
| `runtime` | Report versions; pass metadata gate | 0, empty stderr |
| `baseline` | CREATE capability gate; insert two boxes; SELECT `[(1,)]`, columns `('id',)` | 0, empty stderr |
| `variation` | CREATE and insert; move box 1 to 3..4 on both axes; SELECT `[]`, columns `('id',)` | 0, empty stderr |
| `boundary` | CREATE succeeds; statement 2 rejects minx 2 > maxx 1 at execute; IntegrityError, primary SQLITE_CONSTRAINT (19); actual extended code/name to be recorded | 1, expected diagnostic on stderr |
| Closure / artifact review | Explicit closure; no persistent database, sidecar or bytecode artifacts | independent review |

The program prints actual full SQL and numbered
`execute (includes prepare and initial step)` phases. Successful calls print
actual column labels from `cursor.description`. CREATE, INSERT and UPDATE have
`columns: None` and no result set or fetch. Each successful SELECT prints its
numbered `fetchall` phase and all actual rows. `[]` with `('id',)` is a
zero-row result set, not an absent result set or a NULL row. Errors print actual
phase, SQL, exception class, SQLite code/name and message to stderr. Failed
execute calls do not invent result metadata or rows.

### Independent derivation and boundary

The four closed inequalities test whether the point **(1,1)** lies within a
box: its x coordinate must be at least minx and at most maxx, and likewise for
y. This is a degenerate point-overlap test, including boundary contact, not a
general containment experiment. Initially box 1 spans 0..2 on both axes, so
it contains the point; box 2 spans 5..6 and does not. Thus baseline returns ID 1.
After box 1 moves to 3..4 on both axes, neither box contains (1,1), so variation
returns no rows while retaining the `id` result metadata. ORDER BY supplies
the specified row order.

Boundary executes only CREATE followed by:

```sql
INSERT INTO boxes VALUES(1,2,1,0,1);
```

Its x lower bound 2 exceeds its x upper bound 1, violating the R*Tree min/max
constraint. Expect `sqlite3.IntegrityError` with primary SQLite constraint code
**19**. The program derives the primary code from the actual code's low byte;
it prints, but does not predeclare, the actual extended code and name. The
independent reviewer must record those values and confirm the diagnostic means
invalid min/max bounds, not some unrelated constraint failure. No exact error
message is asserted.

The rejection is expected during `execute`, which includes preparation and
initial stepping. This host phase does not separately identify native prepare
versus step. No fetch or later SQL follows an error, nor an unexpected success
of this boundary INSERT. The observation is **rejected INSERT**; there is no
independent post-error SELECT or row readback in the original specification,
and none is added here.

Host status **0** means successful checks. **1** means the intended boundary
statement/host phase, prior successful module creation, IntegrityError and
primary constraint category matched; diagnostic meaning still needs independent
review. **2** means a failed runtime/capability gate, unexpected metadata, rows,
error or boundary success: stop and park. These are host statuses, not original
CLI statuses.

## Four isolated reproduction commands

From the standalone clone root, follow the shared runtime procedure to discover
and review an existing direct interpreter, not an alias, function, shim or
wrapper. Set `PYTHON_BIN` to its reviewed absolute executable path. No private
workspace path or prerequisite database is required. Use a POSIX shell without
`set -e`; capture stdout, stderr and each immediate status separately, without
writing unowned files. These are future commands, not execution evidence.
Stop on failed runtime or baseline gates before attempting other cases.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/037/lesson.py runtime
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/037/lesson.py baseline
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/037/lesson.py variation
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/037/lesson.py boundary
printf 'exit=%s\n' "$?"
```

## Source contracts and version boundary

Official [R*Tree documentation](https://www.sqlite.org/rtree.html), including
[roundoff](https://www.sqlite.org/rtree.html#roundoff_error),
[read/write considerations](https://www.sqlite.org/rtree.html#reading_and_writing_at_the_same_time),
and [integer coordinates](https://www.sqlite.org/rtree.html#integer_valued_r_trees).
These are source contracts applicable to the SQLite **3.43.2** target; live
pages can describe newer versions. The source-review date and observed runtime
are recorded below; repeat those checks for a different build.

* `rtree` uses signed **64-bit integer IDs** and **32-bit floating-point
  coordinates**. Lower bounds round downward and upper bounds round upward
  when needed. This is a spatial bounding representation, not an assertion
  of ordinary exact real-valued or arbitrary floating-point storage.
* The tiny integer coordinates **0 through 6** used here are exactly
  representable, deliberately avoiding roundoff. This is not a measured
  rounding experiment. Outward rounding can add overlap candidates;
  containment queries may need expanded query bounds to avoid excluding
  entries because of rounding. This lesson does not execute such a query
  or measure a tolerance.
* `rtree_i32` is the documentary alternative using signed **32-bit integer
  coordinates**. It is neither created, probed nor used here.
* Updating an R*Tree while a query cursor is still live can produce
  `SQLITE_LOCKED`. Every cursor here is closed before a subsequent statement,
  including before variation's UPDATE. No live-cursor conflict or concurrency
  behavior is demonstrated.
* The virtual table has internal shadow tables. Never inspect or mutate them
  in this lesson. CREATE success is not a query-plan or speed guarantee.

## Actual evidence and independent acceptance — 2026-11-17

The predictions above are separate from these measured results. Runs used
Python 3.12.7 / SQLite 3.43.2. Runtime and baseline passed before variation
and boundary ran. Runtime, baseline and variation returned host status 0 with
empty stderr; boundary returned host status 1. No correction was needed and
no optional module was parked on this build.

The exact R*Tree CREATE succeeded in all three cases. Baseline's SELECT had
columns `('id',)` and rows `[(1,)]`; variation's SELECT had the same columns
and rows `[]`. Every successful CREATE, INSERT and UPDATE had description
`None` and was not fetched. Independent evaluation of the four inequalities
confirms box 1 alone initially includes (1,1), and neither box includes it
after the specified update.

Boundary statement 2 failed at **execute (includes prepare and initial step)**
with `IntegrityError`, actual code `19`, actual name `SQLITE_CONSTRAINT`,
and actual message `rtree constraint failed: boxes.(minx<=maxx)`. This build
reported the primary code with no more-specific extended category. The diagnostic
identifies the intended invalid x bounds. No result metadata, fetch or later
SQL followed. Evidence is the rejected INSERT; no post-error SELECT is claimed.

Independent review checked exact inputs, metadata, point-overlap results,
capability order and error phase/category/meaning. All four processes terminated;
explicit cursor/connection closure was reviewed. Complete repository file/hash
inventories, including ignored and untracked files outside Git metadata, were
unchanged after each case. No persistent database, sidecar or bytecode artifact
was observed. The official R*Tree source above was consulted on 2026-11-17.
Outward rounding, containment tolerances, rtree_i32 and live-cursor update
restrictions remain documentary contracts, not additional executed experiments.

Review explicit cursor/connection closure and independently inspect for
persistent database, sidecar or bytecode artifacts. Closing a memory connection
discards its state but does not itself prove a clean artifact inventory or an
absence of disk spill. Memory use is bounded to supplied one/two-row fixtures,
one connection at a time. Do not enlarge fixtures, benchmark or add concurrency.
No external database, attachment, file function, extension loading, network
operation or third-party module belongs here. Environment clearing and
`-I -S -B` trust the reviewed interpreter and standard library; they are not an
OS sandbox. No measured speed, durability, recovery or locking claim follows.
Park this branch on unavailable facilities or unexpected observations.

Next: [Prepared statements and native API lifetime](../038/README.md).

Course chapter · [JSON, FTS5 and R*Tree](../../course/13-json-fts5-and-rtree.md)
