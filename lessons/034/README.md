# VDBE programs and engine layers

EXPLAIN shows a virtual-machine program; an ordinary statement supplies the
query result or performs the update. Compare both to understand where SQL
preparation ends and execution begins, without treating a listing as a trace.

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.** Original
CLI startup, formatting, diagnostics and process statuses remain unverified.
Read the [shared runtime and evidence conventions](../../goals/CONVENTIONS.md#host-binding-fallback)
and prerequisites [Explicit transactions and statement errors](../017/README.md), [Persistence, pages and the pager boundary](../029/README.md) and
[Indexes as access paths and constraints](../032/README.md). Review [lesson.py](lesson.py) before execution.
No prerequisite database is reused.

## Predictions — preserved BEFORE execution

Require an existing reviewed direct Python **>=3.11** executable with the
standard-library `sqlite3` binding and linked SQLite **>=3.43.2**. Compatibility
target: SQLite 3.43.2. `runtime` reports imported version metadata only: no
connection and no SQL. Missing tooling or a failed gate blocks execution;
do not install or substitute tooling.

Each SQL selector opens one fresh literal `:memory:` connection and sets
`isolation_level = None` before its first SQL. Statements execute individually,
not through `executescript`. Explicit cursors and the connection close in
`finally`, including on failure. There are no other-lesson imports, framework,
added PRAGMAs, capability probes, external files, extensions or concurrency.
Baseline executes exactly **2** statements, variation **7**, and boundary
attempts **1**. All original SQL is preserved exactly in the source.

The table records predictions; [observed results](#actual-evidence-and-independent-acceptance--2026-11-17) appear separately below.

| Selector | Prediction | Host status |
| --- | --- | --- |
| `runtime` | Report versions and pass metadata gate | 0, empty stderr |
| `baseline` | 1 records EXPLAIN program; 2 returns label `('n',)` and rows `[(3,)]` | 0, empty stderr |
| `variation` | 1–3 have no result set; 4 records EXPLAIN SELECT; 5 returns `('id',)` / `[(2,)]`; 6 records EXPLAIN UPDATE; 7 returns `('n',)` / `[(7,)]` | 0, empty stderr |
| `boundary` | 1 fails at execute (includes prepare), OperationalError / 1 / SQLITE_ERROR for unresolved `missing_name`; no fetch or later SQL | 1, expected diagnostic on stderr |
| Closure / artifact review | All cursors and connections closed; no persistent database, sidecar or bytecode artifacts | independent review |

For every statement the program prints the full actual SQL and numbered
`execute (includes prepare)` phase. Successful statements print actual
`cursor.description` column labels; each result set prints its numbered
`fetchall` phase and **all** actual rows. No-result statements print
`columns: None` and `no result set; no fetch`, not a fabricated empty SELECT.
EXPLAIN labels, opcode names, sequence, row counts and access-path choice are
observations, never assertions. Ordinary results are checked independently:
1+2 is 3; only id 2 has n=9; id 1 started at n=7 and remains 7 because the
UPDATE was explained, not ordinarily executed.

### Preparation and execution are different evidence

`EXPLAIN SELECT 1+2 AS n;` returns a program description, not the ordinary
SELECT's row `(3,)`. The second baseline statement separately supplies that
ordinary result. Likewise the variation's EXPLAIN SELECT describes a possible
execution program; only its ordinary SELECT supplies id 2. EXPLAIN UPDATE
predicts the update program without performing that update. The final ordinary
read, not the listing alone, checks that n is still 7.

The [EXPLAIN contract](https://www.sqlite.org/lang_explain.html) distinguishes
runtime behavior from preparation. EXPLAIN changes execution behavior; it does
**not** suppress every possible preparation-time side effect. PRAGMA handling
is an important exception because some PRAGMAs act during preparation. There
are **no PRAGMAs** in this lesson; do not generalize this example into a safety
wrapper for arbitrary SQL.

Boundary SQL is exactly `EXPLAIN SELECT missing_name;`. Name resolution must
reject the missing name during preparation; no program for that query is
accepted for execution. Python's `cursor.execute` includes native preparation,
so the visible phase is **execute (includes prepare)**, not separately
instrumented C prepare/step calls. Python does not expose all native phases;
even a successful execute may already advance a statement before fetch.
Expect `OperationalError`, code `1`, name `SQLITE_ERROR`. The program prints
actual error phase, SQL, class, code, name and message. It does not assert exact
message text. An independent reviewer must check that the actual diagnostic
means unresolved `missing_name`, not merely an unrelated SQLITE_ERROR.
There is no fetch or later SQL after the rejection (or unexpected boundary
success).

Status **0** means successful host checks; **1** means the expected boundary
phase/class/code/name; **2** means an unexpected value, metadata, failure,
boundary success or unavailable runtime. Unexpected observations stop the
case without later SQL. These are host policy, not original CLI statuses and
not independent acceptance.

## Conceptual engine map — not a trace of every query

```text
SQL parser / name resolver
          -> planner / code generator
          -> VDBE
          -> B-tree
          -> pager
          -> OS / VFS
```

The [architecture reference](https://www.sqlite.org/arch.html) separates
preparing SQL into a virtual-machine program from running it. Parsing and name
resolution establish a meaningful statement; planning/code generation chooses
an implementation. The VDBE executes instructions, including expression work
and access through B-tree interfaces. The pager handles page caching and
transactional page management; the VFS abstracts operating-system file and
locking services. This is an architectural orientation, **not** a claim that
every instruction or query traverses every layer. Constant arithmetic need
not read a user table; this private memory database does not demonstrate disk
I/O or OS locking.

The [file-format contract](https://www.sqlite.org/fileformat2.html) distinguishes
**table B-trees**, whose keys are integer rowids and whose payloads hold row
records, from **index B-trees**, whose keys are encoded records. `bits` is a
rowid table: `id INTEGER PRIMARY KEY` aliases the rowid. Its secondary index
`bits_n` has indexed n followed by the rowid tie-breaker in its index record
key, rather than using n as the table's integer rowid key. **WITHOUT ROWID**
tables are an exception: they use index B-tree organization keyed by the
primary key, not an ordinary table B-tree with a hidden rowid. This fixture
does not create one.

The architecture/file-format sources describe journaling as protecting page
changes: rollback journaling preserves original page contents needed to undo
an incomplete transaction, while WAL records changed pages in the log before
checkpointing them to the database. Those are source contracts, not observations
of disk or crash durability here. No journal mode, disk file, recovery,
checkpoint or crash is exercised by these memory cases.

### Version-matched opcode interpretation

At the recorded **2026-11-17** source review, the live
[opcode reference](https://www.sqlite.org/opcode.html) documented **3.54.1**,
not target **3.43.2**. Do not apply its instruction details
uncritically. For opcode-level claims at the target, use the official SQLite
GitHub mirror's exact-tag
[`version-3.43.2/src/vdbe.c`](https://raw.githubusercontent.com/sqlite/sqlite/version-3.43.2/src/vdbe.c).
If the actual linked version differs, obtain matching source before interpreting
its instruction details; the runtime minimum alone does not make 3.43.2 opcode
claims applicable to a newer build.

Conditionally, **if present in actual target-version listings**, the matching
source comments support these limited classifications:

- `Add` performs register addition: expression work.
- `ResultRow` yields a row and returns `SQLITE_ROW`: result delivery.
- `OpenRead` opens a read cursor for a table or index B-tree: data-access setup.
- `OpenWrite` opens a read/write cursor: write-access setup, not proof that the
  explained update occurred.

These are interpretation aids, not predictions that any particular opcode must
appear. Classify observed expression work versus data access using matching
source. Do not assert an exact instruction count, required index choice,
physical page access count, timing or performance guarantee. A listing is not
an executed-instruction trace, and the EXPLAIN UPDATE listing proves no write.
No C build, source fork or custom VFS is required or authorized.

## Four isolated reproduction commands

From the standalone clone root, follow the linked shared runtime procedure:
discover and review an existing direct interpreter, not an alias, shim,
function or wrapper, and set `PYTHON_BIN` to its reviewed absolute executable
path. No personal or workspace path is a prerequisite. Run `runtime` first;
stop if its gate fails. Use a POSIX shell without `set -e`. Capture stdout,
stderr and each immediate status separately without writing unowned files.
These are future commands, not evidence of execution.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/034/lesson.py runtime
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/034/lesson.py baseline
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/034/lesson.py variation
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/034/lesson.py boundary
printf 'exit=%s\n' "$?"
```

## Actual evidence and independent acceptance — 2026-11-17

The predictions above are separate from these measured results. Runs used
Python 3.12.7 linked to SQLite 3.43.2. Runtime, baseline and variation returned
host status 0 with empty stderr; boundary returned host status 1 with its
expected diagnostic. No source correction was needed.

Baseline's ordinary result was `('n',)` / `[(3,)]`. Variation's two ordinary
results were `('id',)` / `[(2,)]` and `('n',)` / `[(7,)]`. Independent fixture
reasoning confirms each: 1+2=3, only row 2 has n=9, and explaining the update
left row 1 at n=7. The three setup statements had description `None` and
were not fetched.

All three actual EXPLAIN listings had columns
`('addr', 'opcode', 'p1', 'p2', 'p3', 'p4', 'p5', 'comment')`.
Complete observed rows follow; these are version/build observations, not
asserted sequences or executed-instruction traces.

`EXPLAIN SELECT 1+2 AS n;`

```text
(0, 'Init', 0, 5, 0, None, 0, None)
(1, 'Explain', 1, 0, 0, 'SCAN CONSTANT ROW', 0, None)
(2, 'Add', 3, 2, 1, None, 0, None)
(3, 'ResultRow', 1, 1, 0, None, 0, None)
(4, 'Halt', 0, 0, 0, None, 0, None)
(5, 'Integer', 1, 2, 0, None, 0, None)
(6, 'Integer', 2, 3, 0, None, 0, None)
(7, 'Goto', 0, 1, 0, None, 0, None)
```

`EXPLAIN SELECT id FROM bits WHERE n=9;`

```text
(0, 'Init', 0, 10, 0, None, 0, None)
(1, 'OpenRead', 1, 3, 0, 'k(2,,)', 2, None)
(2, 'Explain', 2, 0, 0, 'SEARCH bits USING COVERING INDEX bits_n (n=?)', 0, None)
(3, 'Integer', 9, 1, 0, None, 0, None)
(4, 'SeekGE', 1, 9, 1, '1', 0, None)
(5, 'IdxGT', 1, 9, 1, '1', 0, None)
(6, 'IdxRowid', 1, 2, 0, None, 0, None)
(7, 'ResultRow', 2, 1, 0, None, 0, None)
(8, 'Next', 1, 5, 1, None, 0, None)
(9, 'Halt', 0, 0, 0, None, 0, None)
(10, 'Transaction', 0, 0, 2, '0', 1, None)
(11, 'Goto', 0, 1, 0, None, 0, None)
```

`EXPLAIN UPDATE bits SET n=8 WHERE id=1;`

```text
(0, 'Init', 0, 24, 0, None, 0, None)
(1, 'Null', 0, 4, 5, None, 0, None)
(2, 'Noop', 2, 0, 4, None, 0, None)
(3, 'OpenWrite', 0, 2, 0, '2', 0, None)
(4, 'Explain', 4, 0, 0, 'SEARCH bits USING INTEGER PRIMARY KEY (rowid=?)', 0, None)
(5, 'Integer', 1, 8, 0, None, 0, None)
(6, 'SeekRowid', 0, 8, 8, None, 0, None)
(7, 'Rowid', 0, 5, 0, None, 0, None)
(8, 'OpenWrite', 1, 3, 0, 'k(2,,)', 0, None)
(9, 'IsNull', 5, 23, 0, None, 0, None)
(10, 'Null', 0, 6, 0, None, 0, None)
(11, 'Integer', 8, 7, 0, None, 0, None)
(12, 'Affinity', 6, 2, 0, 'DD', 0, None)
(13, 'SCopy', 7, 2, 0, None, 0, None)
(14, 'IntCopy', 5, 3, 0, None, 0, None)
(15, 'MakeRecord', 2, 2, 1, None, 0, None)
(16, 'MakeRecord', 6, 2, 4, None, 0, None)
(17, 'Column', 0, 1, 9, None, 0, None)
(18, 'Rowid', 0, 10, 0, None, 0, None)
(19, 'IdxDelete', 1, 9, 2, None, 1, None)
(20, 'Delete', 0, 68, 5, 'bits', 0, None)
(21, 'IdxInsert', 1, 1, 2, '2', 0, None)
(22, 'Insert', 0, 4, 5, 'bits', 5, None)
(23, 'Halt', 0, 0, 0, None, 0, None)
(24, 'Transaction', 0, 1, 2, '0', 1, None)
(25, 'Goto', 0, 1, 0, None, 0, None)
```

The baseline contains `Add` for expression work and `ResultRow` for result
delivery. The lookup contains `OpenRead` for B-tree access setup; its listing
reports a covering `bits_n` search. The explained update contains `OpenWrite`.
Those classifications use the linked **3.43.2** source comments. The observed
choice does not establish a required index, execution count, I/O or speedup.
The final ordinary read supplies the unchanged-state evidence.

Boundary failed at statement 1 execute (includes prepare), with
`OperationalError`, code `1`, name `SQLITE_ERROR`, and actual message
`no such column: missing_name`. No columns or program rows were returned,
and no fetch or later SQL ran. The diagnostic confirms name-resolution
rejection; the host call does not separately instrument native preparation.

Independent review checked actual values, metadata, all program rows,
error meaning and phase against the exact fixed procedure. All four processes
terminated; explicit cursor/connection closure was reviewed. Complete file/hash
inventories, including ignored and untracked files outside Git metadata, were
unchanged after every case. No persistent database, sidecar or bytecode artifact
was observed. Official architecture, file-format, EXPLAIN and opcode pages,
and the exact 3.43.2 source above, were consulted on 2026-11-17.

Review explicit cursor/connection closure and independently inventory artifacts.
No persistent database is intentionally opened; closing discards memory state.
This source design alone is not an observed no-artifacts guarantee, and memory
closure does not prove absence of all possible host filesystem activity.
Cleared environment and `-I -S -B` trust the reviewed interpreter and standard
library; they are not an OS sandbox. No personal database, extension, external
attachment, installation, file experiment, concurrency, durability test or
speed claim belongs here. Original CLI startup/presentation/diagnostics/status
remain unverified.

Next: [JSON text and SQL values](../035/README.md). To skip the elective modules, continue to [prepared statements](../038/README.md).

Course chapter · [Indexes, query plans and VDBE](../../course/12-indexes-query-plans-and-vdbe.md)
