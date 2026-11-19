# FTS5 token matching

Full-text MATCH searches tokens, while equality compares the whole stored
value. These tiny FTS5 examples make that difference visible and distinguish
a malformed search expression from a missing module.

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.** Original CLI startup, formatting,
diagnostics and process statuses remain unverified. Read the [shared runtime and evidence conventions](../../goals/CONVENTIONS.md#host-binding-fallback)
and prerequisites [Join cardinality and outer-row filtering](../010/README.md) and [Indexes as access paths and constraints](../032/README.md).
Review [lesson.py](lesson.py) before execution. No prerequisite database is reused.

## Predictions — preserved BEFORE execution

Use an existing reviewed direct Python **>=3.11** executable, standard-library
`sqlite3`, and linked SQLite **>=3.43.2** (compatibility target: 3.43.2).
`runtime` reports imported metadata only, without opening a connection or
executing SQL. Run runtime first, then **run and independently verify baseline
before variation or boundary**. Separate processes store no gate state: this
ordering is a replay requirement, not a persistent marker.

The first statement in every SQL case is exactly:

```sql
CREATE VIRTUAL TABLE notes USING fts5(body,tokenize='unicode61');
```

Its success gates the actual module and tokenizer before any fixture or query.
FTS5 is available since **3.9.0**, commonly enabled with `SQLITE_ENABLE_FTS5`;
neither version nor a compile-option label proves availability in the actual
binding. No compile-option inference or extra probe substitutes for this
bounded CREATE. A missing module parks this elective branch, not an intended
boundary success. A tokenizer failure or any other unexpected failure also
stops acceptance. Do not load extensions, download, install or substitute tooling.

Each case uses a fresh literal `:memory:` connection, sets
`isolation_level = None` before SQL, and executes individual statements rather
than `executescript`. Explicit cursors and the connection close in `finally`,
including on failure. There are exactly **3 / 4 / 3** original SQL statements
in baseline / variation / boundary: no extra SQL, PRAGMAs, aliases or shadow-table
inspection. Only the supplied fixed ASCII fixtures are used.

The table records predictions; [observed results](#actual-evidence-and-independent-acceptance--2026-11-17) appear separately below.

| Selector | Prediction | Host status |
| --- | --- | --- |
| `runtime` | Report versions; pass metadata gate | 0, empty stderr |
| `baseline` | CREATE capability gate; insert two rows; SELECT `[(1,)]`, columns `('rowid',)` | 0, empty stderr |
| `variation` | CREATE and insert; MATCH `blue` gives `[(2,)]`; body equality gives `[]`; both SELECTs have columns `('rowid',)` | 0, empty stderr |
| `boundary` | CREATE succeeds; insert `'green hill'`; statement 3 rejects malformed FTS query at execute, OperationalError / 1 / SQLITE_ERROR; no fetch or later SQL | 1, expected diagnostic on stderr |
| Closure / artifact review | Explicit closure; no persistent database, sidecar or bytecode artifacts | independent review |

The program prints the actual full SQL and numbered
`execute (includes prepare and initial step)` phase. Successful calls print
actual column labels from `cursor.description`. CREATE and INSERT have
`columns: None` and no result set or fetch. Each successful SELECT prints a
numbered `fetchall` phase and all actual rows. Thus `[]` with `('rowid',)` is
an empty result set, **not** an absence of a result set and not a NULL row.
Errors print actual phase, SQL, exception class, SQLite code/name and message
to stderr; failed execute calls do not invent result metadata or rows.

### Independent derivation and boundary

`unicode61` is FTS5's default tokenizer, explicitly selected here rather than
left implicit. These fixed ASCII words tokenize as `green`, `hill` and `blue`,
`lake`. Baseline MATCH `green` selects rowid 1; variation MATCH `blue` selects
rowid 2. Ordinary equality compares the entire stored body: `'blue lake'` is
not `'blue'`, and neither supplied body equals `'blue'`, so equality returns
zero rows. ORDER BY supplies the stated row order. Token MATCH is neither
whole-body equality nor arbitrary substring matching; no substring experiment
or broader tokenizer behavior is claimed.

A virtual table uses a module contract, not ordinary B-tree table DDL semantics.
FTS5 creates internal shadow structures to support its virtual table. Do **not**
query or mutate shadow tables. Module creation is a capability check, not a
query-plan or performance guarantee.

Boundary uses exactly these final two statements after successful CREATE:

```sql
INSERT INTO notes VALUES('green hill');
SELECT rowid FROM notes WHERE notes MATCH '"';
```

The MATCH argument is one literal double-quote character, an unterminated
quoted FTS query. SQL string syntax itself is valid. The expected error is
malformed **FTS query grammar**, not missing FTS5 and not a body equality
failure. The host's `execute` includes preparation and initial stepping; an
exception there does **not** prove native SQL preparation failed. MATCH grammar
processing can fail during initial stepping. No fetch or later SQL follows
this error or unexpected success of boundary statement 3.

Host status **0** means successful checks. **1** means the intended boundary
statement/host phase, prior successful module creation, and
`OperationalError / 1 / SQLITE_ERROR` category matched. The independent reviewer
must verify the actual message means malformed FTS query grammar; generic
SQLITE_ERROR alone is not acceptance. The program makes no exact diagnostic
message assertion. **2** means a failed runtime/capability gate, unexpected
metadata, rows, error or boundary success; stop and park. These are host
statuses, not original CLI statuses.

## Four isolated reproduction commands

From the standalone clone root, follow the shared runtime procedure to discover
and review an existing direct interpreter, not an alias, function, shim or
wrapper. Set `PYTHON_BIN` to its reviewed absolute executable path. No private
workspace path or prerequisite database is required. Use a POSIX shell without
`set -e`; capture stdout, stderr and each immediate status separately, without
writing unowned files. These are future commands, not execution evidence.
Stop on failed runtime or baseline gates before attempting other cases.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/036/lesson.py runtime
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/036/lesson.py baseline
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/036/lesson.py variation
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/036/lesson.py boundary
printf 'exit=%s\n' "$?"
```

## Source and version boundary

Official [FTS5 documentation](https://www.sqlite.org/fts5.html), including
[availability](https://www.sqlite.org/fts5.html#building_fts5_as_part_of_sqlite),
[full-text query syntax](https://www.sqlite.org/fts5.html#full_text_query_syntax),
[unicode61](https://www.sqlite.org/fts5.html#unicode61_tokenizer) and
[shadow tables](https://www.sqlite.org/fts5.html#shadow_tables).
Live documentation may describe newer SQLite versions. Only the stated
CREATE, fixed tokenizer, token queries and malformed query are in scope;
no newer feature is required. The source-review date and observed runtime
are recorded below; repeat those checks for a different build.

## Actual evidence and independent acceptance — 2026-11-17

The predictions above are separate from these measured results. Runs used
Python 3.12.7 linked to SQLite 3.43.2. Runtime and baseline passed before
variation and boundary were attempted. Runtime, baseline and variation
returned host status 0 with empty stderr; boundary returned host status 1.
FTS5 was available on this build.

CREATE of the specified FTS5 table with `unicode61` succeeded in every case.
Each CREATE and INSERT had description `None` and was not fetched. The complete
ordinary results were:

| Case and query | Actual columns | Actual rows |
| --- | --- | --- |
| Baseline MATCH `green` | `('rowid',)` | `[(1,)]` |
| Variation MATCH `blue` | `('rowid',)` | `[(2,)]` |
| Variation `body='blue'` | `('rowid',)` | `[]` |

Independent token reasoning gives those IDs, while neither complete stored
body equals `blue`. The empty equality result retained its rowid metadata;
it was not a no-result statement or NULL row.

Boundary CREATE and INSERT succeeded before statement 3 failed at
**execute (includes prepare and initial step)** with `OperationalError`, code
`1`, name `SQLITE_ERROR`, and actual message `unterminated string`. The SQL
string contains a single double quote, so this diagnostic is the intended
malformed FTS query, not missing module support or invalid SQL quoting.
No result metadata, fetch or later SQL followed. The host phase does not
separately identify native prepare versus step.

Independent review checked exact statements, actual rows and metadata,
capability order, boundary category/meaning and resource closure. All four
processes terminated. Complete repository file/hash inventories, including
ignored and untracked files outside Git metadata, were unchanged after each
case. No persistent database, sidecar or bytecode artifact was observed.
The official FTS5 reference above was consulted on 2026-11-17 for the stated
target-compatible contracts; no shadow table was inspected or mutated.

Review explicit cursor/connection closure and independently inspect for
persistent database, sidecar or bytecode artifacts. Closing a memory connection
discards its state but does not by itself prove a clean artifact inventory or
absence of disk spill. Memory use is bounded to the supplied one/two-row
fixtures, one connection at a time; do not enlarge fixtures, benchmark or add
concurrency. No external database, attachment, file function, extension loading,
network operation or third-party module belongs here. Environment clearing and
`-I -S -B` trust the reviewed interpreter and standard library; they are not an
OS sandbox. No durability, recovery, locking or performance claim follows.
Park this branch on unavailable facilities or unexpected observations.

Next: [R*Tree spatial bounds](../037/README.md).

Course chapter · [JSON, FTS5 and R*Tree](../../course/13-json-fts5-and-rtree.md)
