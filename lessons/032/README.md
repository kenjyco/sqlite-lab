# Indexes as access paths and constraints

An index can change how SQLite finds rows, while a UNIQUE index also changes
which data it accepts. Compare ordinary query results, observed access paths
and constraint failures as three separate pieces of evidence.

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.** Original CLI behavior
remains unverified. Read the [shared runtime and evidence conventions](../../goals/CONVENTIONS.md#host-binding-fallback)
and prerequisites [Join cardinality and outer-row filtering](../010/README.md), [Constraint truth and uniqueness](../014/README.md) and
[Persistence, pages and the pager boundary](../029/README.md). Review [lesson.py](lesson.py) before execution.
No prerequisite database is reused.

## Predictions — preserved BEFORE execution

Require an existing reviewed Python **>=3.11** with standard-library `sqlite3`
and linked SQLite **>=3.43.2**; compatibility target: SQLite 3.43.2. `runtime`
uses imported metadata only, with no connection or SQL. Each SQL selector owns
one fresh literal `:memory:` connection and sets `isolation_level = None` before
its first SQL. Baseline/variation/boundary execute exactly **5/11/6** fixed SQL
statements, respectively, removing only the CLI `.bail off` directive. Each
statement is executed individually, each returned cursor explicitly closed,
and the connection closed in `finally`. `PRAGMA temp_store=MEMORY;` remains
first. No probes, additional SQL, external inputs or other lessons are loaded.

The table records predictions; [observed results](#actual-evidence-and-independent-acceptance) appear separately below.

| Selector | Prediction | Host status |
| --- | --- | --- |
| `runtime` | Report Python and linked SQLite versions; pass shared gate | 0, empty stderr |
| `baseline` | Statements 1–3 have no result set; 4 returns `[('red', 1), ('red', 2)]`; 5 records actual EQP | 0, empty stderr |
| `variation` | Statements 1–4, 7–8 have no result set; both ordinary SELECTs (5, 9) return `[('red', 1), ('red', 2)]`; 6 and 10 record actual EQP; 11 records index metadata | 0, empty stderr |
| `boundary` | Statements 1–4 have no result set; statement 5 fails at execute with `IntegrityError`, code `2067`, name `SQLITE_CONSTRAINT_UNIQUE`; only then statement 6 returns `[(1,), (2,), (3,)]` | 1 after successful state check; expected diagnostic on stderr |
| Closure / artifact review | All cursors and connections closed; no persistent database or bytecode artifacts | independent review |

For successful statements without a result set, predicted description is
`None`: report `columns: None` and `no result set; no fetch`, not an empty
SELECT. Ordinary SELECT labels are predicted as `('color', 'n')`; boundary's
final SELECT labels as `('id',)`. The rejected INSERT is predicted to return
no cursor; do not fabricate rows or metadata for it.

### Results independently of access paths

The fixture has red at id 1 with n=2 and id 3 with n=1. Filtering red and
ordering by `(n,id)` therefore gives `('red',1)` then `('red',2)`, regardless
of index selection. Check this separately for baseline and **both** variation
SELECTs, not merely by comparing those SELECTs with each other.

Baseline has no secondary index: a table scan and sorting are plausible.
The simple color index is eligible for the equality filter but does not itself
order the red rows by n; sorting may still be required. The composite index is
eligible for filtering and ordering and may be covering, potentially avoiding
a separate sort. These are qualitative, conditional predictions, **not**
required plan choices. Tiny fixtures may favor scans. Optional planner choices
are not failures; no exact plan text, node IDs, speedup or timing is asserted.
For each EQP, preserve all actual rows and actual column labels. Expected EQP
labels are `('id', 'parent', 'notused', 'detail')`; compare actual metadata
independently without treating plan contents as stable output.

### Index metadata prediction (not measured output)

Statement 11 of variation is exactly `PRAGMA index_xinfo(chips_color_n);`.
Expected labels: `('seqno', 'cid', 'name', 'desc', 'coll', 'key')`.

| seqno | cid | name | desc | coll | key |
| --- | --- | --- | --- | --- | --- |
| 0 | 1 | color | 0 | BINARY | 1 |
| 1 | 2 | n | 0 | BINARY | 1 |
| 2 | -1 | SQL NULL (Python `None`) | 0 | BINARY | 0 |

`cid` numbers identify table columns (id=0, color=1, n=2); they are not index
positions. `seqno` is the position within the index record. `desc=0` indicates
ascending order. `key=1` marks the declared index keys color and n; `key=0`
marks the auxiliary rowid, represented by `cid=-1` and NULL name. The script
prints the actual metadata and rows before comparing them to this prediction;
this table is never substituted for observed output.

### Source-backed interpretation

The official [query planner reference](https://www.sqlite.org/queryplanner.html)
(sections on multi-column indexes, covering indexes, and searching/sorting)
explains that a multi-column index is ordered by its leftmost column, then the
next column, with rowid resolving ties. Thus `(color,n)` supports the leftmost
color equality lookup; it is not a general guarantee of an efficient lookup
by n alone. Here `id INTEGER PRIMARY KEY` aliases rowid. Within fixed color,
the index's `(n,rowid)` ordering matches `ORDER BY n,id`, including n ties
although this tiny red fixture does not exercise an n tie. Both selected
columns are index keys, so a covering access path is possible. Eligibility
is not a promise that the cost-based planner will choose it.

The [CREATE INDEX reference](https://www.sqlite.org/lang_createindex.html)
sections on collations and sorting order describe index comparison rules.
No COLLATE clause is supplied here, so color and its index key use default
BINARY, matching the query's equality comparison. An index's collation must
match the relevant comparison/ordering to supply that access path; a different
collation cannot simply be assumed interchangeable.

Use the [EQP reference](https://www.sqlite.org/eqp.html) to interpret actual
scan/search, covering-index and temporary sorting observations. EQP is a
diagnostic interface whose output can change. Report what each actual plan
shows about sorting work, without inferring timings or treating the presence
of an eligible index as evidence that it was used. The
[index_xinfo reference](https://www.sqlite.org/pragma.html#pragma_index_xinfo)
defines all six metadata fields, including auxiliary columns and rowid's -1
identifier. These are target-compatible core features; live documentation may
describe newer versions. The source-review date and measured runtime are
recorded in the actual-evidence section below.

### Unique constraint boundary

CREATE UNIQUE INDEX enforces uniqueness of the `(color,n)` pair independently
of whether a later SELECT chooses that index. `(red,1)` already belongs to
id 3, so statement 5's attempted id 4 duplicates the pair. The default conflict
behavior rejects that statement, retaining ids 1/2/3. This is a semantic
constraint guarantee, not a planner cost estimate. Nullable-key exceptions
from the constraint lesson are irrelevant to these non-NULL inputs.

Only the expected statement-5 execute error class/code/name permits the final
state SELECT. Record actual phase, class, extended code, name and message;
independently establish duplicate-pair rejection from the exact input and
diagnostic. No incidental message equality is required. Python `execute`
includes preparation; this does not separately instrument native prepare.
Unexpected errors, values or boundary success stop immediately with host status
2 and no later SQL. Status 1 means the expected rejection **and** the successful
surviving-state check; successful nonnegative cases use status 0. These are
host policies, not CLI statuses or automatic independent acceptance verdicts.

## Four isolated reproduction commands

From the clone root, follow the linked shared runtime procedure to review an
existing direct interpreter and set `PYTHON_BIN` to its absolute path. Do not
install or silently substitute tooling. Run `runtime` first and stop on a
failed gate. Use a POSIX shell without `set -e`; preserve stdout, stderr and
each immediate status separately, without redirecting to unowned files.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/032/lesson.py runtime
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/032/lesson.py baseline
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/032/lesson.py variation
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/032/lesson.py boundary
printf 'exit=%s\n' "$?"
```

## Actual evidence and independent acceptance

Observed independently on 2026-11-17 after full source review and preservation
of predictions. The predictions above remain separate from these observations.
Runtime reported Python 3.12.7 / SQLite 3.43.2; runtime, baseline and variation
had status 0 and empty stderr. Boundary status was 1 after its surviving-state
check. All actual cursor labels matched the predictions.

All three ordinary SELECTs independently returned `[('red', 1), ('red', 2)]`.
Observed EQP rows, recorded as this build's diagnostics rather than assertions:

```text
baseline:
[(3, 0, 0, 'SCAN chips'), (13, 0, 0, 'USE TEMP B-TREE FOR ORDER BY')]
simple color index:
[(4, 0, 0, 'SEARCH chips USING INDEX chips_color (color=?)'), (15, 0, 0, 'USE TEMP B-TREE FOR ORDER BY')]
composite color,n index:
[(3, 0, 0, 'SEARCH chips USING COVERING INDEX chips_color_n (color=?)')]
```

The first two plans reported separate ordering work; the composite plan reported
a covering search without an additional sort node. This is observed machinery,
not a measured speedup or portable required choice. The ordinary results were
checked separately from every plan. Actual index_xinfo rows exactly matched the
three-row prediction: declared color/n keys and auxiliary rowid, all ascending
with BINARY collation.

Boundary statement 5 failed at execute (includes prepare) with `IntegrityError`,
code `2067`, `SQLITE_CONSTRAINT_UNIQUE`, message
`UNIQUE constraint failed: chips.color, chips.n`. Statement 6 returned
`[(1,), (2,), (3,)]`. The input duplicates `(red,1)` from id 3; the diagnostic
and unchanged IDs establish the intended unique-pair rejection.

All processes terminated, explicit cursor/connection closure was reviewed, and
complete file/hash inventories were unchanged after each case: no database,
sidecar or bytecode artifacts. Official
query-planner, EQP, CREATE INDEX and index_xinfo references were consulted
2026-11-17; the described core contracts apply to SQLite 3.43.2.

An independent reviewer must recompute ordinary rows and remaining IDs from
the fixture, compare actual metadata with the prediction, interpret each plan
without requiring an index choice, and verify the exact boundary phase/category
and permitted continuation. Review explicit cursor/connection closure and
artifact inventories, not just the script's internal checks. Record each case
as verified, unexpected or blocked only from actual evidence. Stop on any
unexpected value, diagnostic, artifact, capability failure or resource growth;
do not add probes or enlarge the fixture to force a plan.

Stop after the closed-memory/no-artifacts review. No file database, sidecars,
extensions, network access, installations or concurrency are part of this example.
Python formatting, `None`, stream labels and statuses are host presentation.
Cleared environment and `-I -S -B` trust the reviewed interpreter and standard
library; they are not an OS sandbox. Original CLI startup, formatting,
diagnostics and exit behavior remain unverified. Closed memory proves no
file durability, crash recovery, performance or disk-spill guarantee.

Next: [Index eligibility and statistics](../033/README.md).

Course chapter · [Indexes, query plans and VDBE](../../course/12-indexes-query-plans-and-vdbe.md)
