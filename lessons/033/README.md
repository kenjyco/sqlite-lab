# Index eligibility and statistics

An eligible index need not be the chosen plan. Expression matching, partial
predicates and statistics influence access paths; the ordinary query results
must still be correct. This lesson checks those distinctions on a tiny fixture.

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.** Original
CLI behavior remains unverified. Read the [shared runtime and evidence conventions](../../goals/CONVENTIONS.md#host-binding-fallback)
and prerequisite [indexes as access paths and constraints](../032/README.md). Review [lesson.py](lesson.py) before
execution. No prerequisite database is reused.

## Predictions — preserved BEFORE execution

Require an existing reviewed Python **>=3.11** with standard-library `sqlite3`
and linked SQLite **>=3.43.2**; compatibility target: SQLite 3.43.2. `runtime`
reports imported version metadata without opening a connection or executing SQL.
Partial indexes date from 3.8.0 and expression indexes from 3.9.0; these minima
are not proof that the actual build supports the facilities. Successful original
CREATE INDEX statements gate partial/expression support; successful ANALYZE and
the required sqlite_stat1 entries gate statistics support. STAT4 is not required.

Each SQL selector uses one fresh literal `:memory:` connection, with
`isolation_level = None` set before the first SQL. Statements execute
individually; each explicitly created cursor closes in `finally`, including
on execute failure, and the connection closes in `finally`. No framework,
other-lesson imports, external files, extension loading or extra probes are used.

Baseline executes exactly **10** SQL statements; variation **17**; boundary
attempts **6**. All original SQL and fixed fixtures are preserved. The only
approved adaptation adds **two** `PRAGMA automatic_index;` readbacks immediately
after variation's specified OFF and ON assignments: 15 original statements + 2
readbacks = 17. An unknown PRAGMA can silently do nothing; require actual label
`automatic_index` and actual `[(0,)]` / `[(1,)]` to establish that control's
availability. This does not require an automatic index to be constructed.
`PRAGMA temp_store=MEMORY;` remains first in every case.

The table records predictions; [observed results](#actual-evidence-and-independent-acceptance--2026-11-17) appear separately below.

| Selector | Prediction | Host status |
| --- | --- | --- |
| `runtime` | Report Python and linked SQLite versions; pass version gate | 0, empty stderr |
| `baseline` | 1–5 and 9 have no result set; 6 returns IDs 1,2; 7–8 record actual EQP; 10 includes both named index statistics entries | 0, empty stderr |
| `variation` | 1–7, 11 and 14 have no result set; 8 returns IDs 1,2,4,5; 9–10 and 17 record actual EQP; 12 reads OFF; 13 joins; 15 reads ON; 16 joins | 0, empty stderr |
| `boundary` | 1–5 have no result set; 6 fails at execute with OperationalError / 1 / SQLITE_ERROR for a non-deterministic index definition; no fetch or later SQL | 1, expected diagnostic on stderr |
| Closure / artifact review | All cursors and connections closed; no persistent database or bytecode artifacts | independent review |

For successful statements without a result set, predicted description is
`None`: print `columns: None` and `no result set; no fetch`, not an empty
SELECT. Ordinary sum SELECTs have label `('id',)` and rows `[(1,), (2,)]`
(baseline) or `[(1,), (2,), (4,), (5,)]` (variation). Both join SELECTs have
labels `('id', 'id')` and independently must return:

```text
[(1, 2), (2, 1), (2, 4), (2, 5), (4, 2), (5, 2)]
```

Statistics labels are `('tbl', 'idx')`; rows must include
`('points', 'points_expr')` and `('points', 'points_live')`. Preserve all actual
rows, including any additional statistics entries; do not require exactly two
rows or exact statistics/cost estimates. The specified query does not select
stat values. Readback labels are `('automatic_index',)` and rows exactly
`[(0,)]` at statement 12 and `[(1,)]` at statement 15.

For each EQP, print all actual column labels and all actual rows. Typical labels
are `('id', 'parent', 'notused', 'detail')`, but neither those labels nor node
IDs, detail text, index choice or timing are script assertions. Plans are
observations, not ordinary query results or speedup guarantees.

### Ordinary results derived independently

Baseline ids 1 and 2 have x+y=3; id 3 has 4+5=9 and is excluded. Variation adds
ids 4 and 5 with 1+2=3, so its ordered sum result is 1,2,4,5. For the join,
a=1,4,5 each has y=2 and matches only b=2 (x=2). a=2 has y=1 and matches
b=1,4,5 (x=1). a=3 has y=5 and matches no b. Sorting by `(a.id,b.id)` yields
the six rows above independently for **each** OFF/ON run. Do not merely compare
the two runs against each other.

Variation's `y+x=3` appears only in EQP: there is **no ordinary reversed-expression
SELECT** in this procedure. Commutativity for these fixed small integers explains
its semantic equivalence by source-backed algebraic reasoning; it is not a
measured reversed-query result. Do not invent rows from the EQP.

### Source-backed interpretation and version relevance

The official [expression-index reference](https://www.sqlite.org/expridx.html)
explains that query expressions must match indexed expressions essentially as
written (with minor syntactic differences such as whitespace). SQLite does not
do algebra to match `y+x` to the index on `x+y`. This restriction differs from
the mathematical equivalence of the fixed expressions. Eligible expression
matching still does not promise cost-based selection.

The official [partial-index reference](https://www.sqlite.org/partialindex.html)
explains that a query predicate W must imply index predicate X, using SQLite's
limited implication rules. `active=1 AND x=1` supplies the `active=1` term of
`points_live`. In contrast `WHERE x=1` omits it: do not infer eligibility from
the incidental fact that every current x=1 row is active. Index validity and
query reasoning must apply beyond this fixture. Partial-index and expression-
index contracts predate the 3.43.2 target; successful execution on the actual
build remains necessary.

The official [ANALYZE reference](https://www.sqlite.org/lang_analyze.html)
explains that ANALYZE gathers statistics for planner use and writes internal
statistics tables. Here those writes occur in the private in-memory database;
ANALYZE is not a read-only plan-inspection operation. Baseline analyzes its
three-row fixture; variation analyzes after adding ids 4 and 5. Tiny tables,
statistics and build choices can favor scans. The sqlite_stat1 query verifies
required entries, not exact distribution estimates or a promised plan. STAT4
is optional and no dependency is introduced. Live documentation discusses
**PRAGMA optimize behavior from 3.46.0 onward**; do not import that modern
behavior into the 3.43.2 target or add optimize SQL here.

The official [optimizer overview](https://www.sqlite.org/optoverview.html),
particularly automatic query-time indexes, describes a cost-based choice to
construct transient indexes. OFF/ON readbacks establish the control state, not
construction. The final EQP is only an ON plan observation; there is no OFF EQP
in the specified sequence. A tiny join may scan in either mode. Distinguish
**eligibility**, **chosen plan**, and **ordinary result correctness**; none of
these observations supplies a performance measurement.

### Non-deterministic index boundary

Statement 6 is exactly `CREATE INDEX impossible ON points(random());`.
Expression indexes require deterministic functions, so this definition must
fail: no random data is evaluated or manufactured. Expect `OperationalError`,
code `1`, name `SQLITE_ERROR` at statement 6 **execute (includes prepare)**.
The host call includes native preparation; this is not separate native-prepare
instrumentation. Print actual SQL, phase, exception class, code, name and message.
No incidental diagnostic text equality is asserted. An independent reviewer must
confirm the actual diagnostic establishes non-deterministic index rejection,
not merely that some SQLITE_ERROR occurred. Do not fetch or issue extra state
queries after the rejection.

Successful runtime/baseline/variation use host status 0. Only the expected
boundary phase/class/code/name yields status 1; unexpected errors, missing
capabilities, values or boundary success stop with status 2 and no later SQL.
These statuses are host policy, not CLI statuses or independent acceptance.
A feature gap blocks the affected case; do not install, substitute output,
add probes or enlarge fixtures to force an index.

## Four isolated reproduction commands

From the clone root, follow the linked shared runtime procedure to review an
existing direct interpreter and set `PYTHON_BIN` to its absolute path. Run
`runtime` first and stop on a failed gate. Use a POSIX shell without `set -e`;
preserve stdout, stderr and each immediate status separately, without redirecting
to unowned files. These are future commands, not evidence of execution.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/033/lesson.py runtime
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/033/lesson.py baseline
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/033/lesson.py variation
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/033/lesson.py boundary
printf 'exit=%s\n' "$?"
```

## Actual evidence and independent acceptance — 2026-11-17

The predictions above are separate from these measured results. All four
commands were run with the reviewed isolated interpreter:
Python 3.12.7, linked SQLite 3.43.2. Runtime, baseline and variation returned
host status 0 with empty stderr. Boundary returned host status 1 with the
expected diagnostic.

Baseline's ordinary sum query returned `[(1,), (2,)]`; variation's returned
`[(1,), (2,), (4,), (5,)]`, both with `('id',)` labels. Each OFF/ON join
independently returned the six predicted pairs, with `('id', 'id')` labels.
Statistics labels were `('tbl', 'idx')` and the complete rows were
`[('points', 'points_expr'), ('points', 'points_live')]`. Both control
readbacks had `('automatic_index',)` labels and returned `[(0,)]` then
`[(1,)]`. Successful statements without results had description `None`
and were not fetched.

All observed EQP columns were `('id', 'parent', 'notused', 'detail')`.
Complete actual rows, in procedure order:

```text
baseline x+y=3:
[(4, 0, 0, 'SEARCH points USING INDEX points_expr (<expr>=?)')]
baseline active=1 AND x=1:
[(3, 0, 0, 'SEARCH points USING INDEX points_live (x=?)')]
variation y+x=3:
[(3, 0, 0, 'SCAN points')]
variation x=1:
[(2, 0, 0, 'SCAN points')]
variation ON join:
[(4, 0, 0, 'SCAN a'), (6, 0, 0, 'SCAN b')]
```

The first two plans selected the eligible named indexes. The variation plans
scanned; the final ON plan constructed no automatic index. These are actual
choices for this fixture/build, not required choices or speed measurements.
Neither the reversed-expression query nor the partial-predicate query was
executed as an ordinary SELECT in this specified procedure.

Boundary statement 6 failed at execute (includes prepare), before fetch,
with `OperationalError`, code `1`, name `SQLITE_ERROR`, and actual message
`non-deterministic functions prohibited in index expressions`. No later SQL
ran. The diagnostic confirms the intended definition restriction; generic
SQLITE_ERROR alone would not establish it.

Independent review recomputed all ordinary results from the fixture and
checked actual metadata, statistics, readbacks and error phase/category.
All four processes terminated. Explicit cursor and connection closure was
reviewed, and complete repository file/hash inventories were unchanged after
every case, including ignored and untracked files outside Git metadata.
No persistent database, sidecar or bytecode artifact was observed. The four
official references above were consulted on 2026-11-17; the explanations use
contracts applicable to 3.43.2, not newer PRAGMA optimize behavior.

Stop after the closed-memory/no-artifacts review. No file database, sidecars,
external files, extensions, installations, concurrency or benchmarking are part of this example. Python formatting and statuses are host presentation;
cleared environment and `-I -S -B` trust the reviewed interpreter and standard
library, not an OS sandbox. Original CLI startup, formatting, diagnostics and
exit behavior remain unverified. Closed memory establishes no disk-spill,
performance, durability or crash-recovery guarantee.

Next: [VDBE programs and engine layers](../034/README.md).

Course chapter · [Indexes, query plans and VDBE](../../course/12-indexes-query-plans-and-vdbe.md)
