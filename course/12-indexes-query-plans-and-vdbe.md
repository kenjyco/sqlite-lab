# 12 — Indexes, query plans and VDBE

[Course index](README.md) · Previous: [Persistence, locking and WAL](11-persistence-locking-and-wal.md) · Next: [JSON, FTS5 and R*Tree](13-json-fts5-and-rtree.md)

SQL specifies which rows to return or change. An index offers an access path;
the planner chooses an implementation; the virtual machine runs a generated
program. These are related, but none can substitute for checking the ordinary
result. An eligible index is not necessarily chosen, and a chosen index is not
a measured speedup. A UNIQUE index adds a separate semantic responsibility:
it rejects conflicting data whether or not a SELECT uses it.

Start with [joins](03-rows-sets-and-joins.md), [constraints](05-schema-identity-and-constraints.md) and [database pages](11-persistence-locking-and-wal.md) for index access paths, then study index eligibility. VDBE orientation also draws on [transactions](06-transactions-and-failure-scopes.md). Neither WAL execution nor the optional STRICT/generated
branch is an additional prerequisite for these memory examples. Detailed engine
source study is elective; distinguishing a program listing from execution is
core reasoning.

The native Linux/ARM64 SQLite 3.49.2 plans and program listings are build-specific. First predict the ordinary query result, then use `.explain off` to inspect raw plan or opcode rows. Compare what the engine planned with what the successful query actually returned.

The numbered lesson files were verified with native SQLite 3.49.2 on Linux/ARM64. The detailed tuples and binding error metadata below come from the historical Python 3.12.7 / SQLite 3.43.2 observations.

## Start with the answer, before asking how SQLite finds it

The index example begins each case with `PRAGMA temp_store=MEMORY;` and this fixture:

```sql
CREATE TABLE chips(id INTEGER PRIMARY KEY,color TEXT,n INTEGER);
INSERT INTO chips VALUES(1,'red',2),(2,'blue',1),(3,'red',1);
SELECT color,n FROM chips WHERE color='red' ORDER BY n,id;
EXPLAIN QUERY PLAN SELECT color,n FROM chips WHERE color='red' ORDER BY n,id;
```

The ordinary SELECT returned `[('red', 1), ('red', 2)]`: id 3 precedes id 1
because n=1 precedes n=2. This answer follows from filtering and explicit
ordering, not from a particular index. EXPLAIN QUERY PLAN (EQP) instead returns
plan-description rows. The baseline's recorded details were `SCAN chips` and
`USE TEMP B-TREE FOR ORDER BY`. These describe planned scanning and separate
sorting work, not additional chip rows or an executed-operation trace.

The variation first adds `CREATE INDEX chips_color ON chips(color);`, repeats
the ordinary query and EQP, then executes:

```sql
DROP INDEX chips_color;
CREATE INDEX chips_color_n ON chips(color,n);
SELECT color,n FROM chips WHERE color='red' ORDER BY n,id;
EXPLAIN QUERY PLAN SELECT color,n FROM chips WHERE color='red' ORDER BY n,id;
PRAGMA index_xinfo(chips_color_n);
```

Each ordinary SELECT independently returns the same two rows. The simple color
index's plan reported `SEARCH chips USING INDEX chips_color (color=?)` plus a
temporary ordering B-tree. The composite plan reported
`SEARCH chips USING COVERING INDEX chips_color_n (color=?)` with no additional
sort node. These are excerpts of the recorded detail fields; the lesson retains
complete EQP tuples, including diagnostic node IDs. Neither IDs nor wording are
a stable application interface.

A composite index orders first by its leftmost key, then the next key, with
rowid resolving ties in this rowid-table case. Fixing color to red leaves n
then rowid order, matching ORDER BY n,id because id aliases rowid. Both selected
values are in the index, making a covering path possible without separately
fetching table payloads for them. The tiny fixture does not exercise an n tie,
but the rowid ordering contract explains that case. An index beginning with
color does not promise efficient lookup by n alone. Its comparison collation
must also suit the query: these keys and the query use default BINARY, not an
interchangeable arbitrary text rule.

## Index metadata describes keys, not runtime cost

The actual `index_xinfo` columns were seqno, cid, name, desc, coll, key:

```text
[(0, 1, 'color', 0, 'BINARY', 1),
 (1, 2, 'n', 0, 'BINARY', 1),
 (2, -1, None, 0, 'BINARY', 0)]
```

seqno is the index-record position; cid identifies a table column, not that
position. Color is table column 1, n is column 2. The final cid=-1 and SQL NULL
name identify the auxiliary rowid. `key=1` marks declared keys; `key=0` marks
that auxiliary field. `desc=0` means ascending, and coll names the comparison
rule. This metadata supports the explanation of filtering, ordering and
coverage. It does not count page reads or prove that an ordinary query used
the index.

The separate boundary creates `CREATE UNIQUE INDEX chips_unique ON chips(color,n);`
and attempts `INSERT INTO chips VALUES(4,'red',1);`. That pair already belongs
to id 3. The INSERT fails with `IntegrityError`, extended **2067 /
SQLITE_CONSTRAINT_UNIQUE**, message `UNIQUE constraint failed: chips.color, chips.n`.
Only after that expected rejection does the source run
`SELECT id FROM chips ORDER BY id;`, returning `[(1,), (2,), (3,)]`.
Uniqueness enforcement is a data contract, not a cost-based choice. The result
check establishes that the invalid id 4 was not added; host status remains 1.

## Expression matching is not algebraic simplification

The planner example uses a different fresh fixture, again preceded by temp_store=MEMORY:

```sql
CREATE TABLE points(id INTEGER PRIMARY KEY,x INTEGER,y INTEGER,active INTEGER);
INSERT INTO points VALUES(1,1,2,1),(2,2,1,0),(3,4,5,1);
CREATE INDEX points_expr ON points(x+y);
CREATE INDEX points_live ON points(x) WHERE active=1;
SELECT id FROM points WHERE x+y=3 ORDER BY id;
EXPLAIN QUERY PLAN SELECT id FROM points WHERE x+y=3 ORDER BY id;
EXPLAIN QUERY PLAN SELECT id FROM points WHERE active=1 AND x=1;
ANALYZE;
SELECT tbl,idx FROM sqlite_stat1 ORDER BY tbl,idx;
```

The ordinary sum query returns ids 1 and 2; id 3 has sum 9. The first EQP
selects points_expr; the second selects points_live. Expression-index matching
requires the query expression to match essentially as written, allowing minor
syntactic differences such as whitespace. SQLite does not use algebra to match
y+x to an index on x+y.

The variation adds `INSERT INTO points VALUES(4,1,2,1),(5,1,2,1);`, then runs
ANALYZE before its ordinary sum SELECT. That SELECT returns
`[(1,), (2,), (4,), (5,)]`. Its subsequent
`EXPLAIN QUERY PLAN SELECT id FROM points WHERE y+x=3 ORDER BY id;` reports a
scan. For these fixed small integers, x+y and y+x are mathematically equivalent,
but the expression-index eligibility rule is different from that semantic
reasoning. **No ordinary reversed-expression SELECT was executed.** EQP did
not return its hypothetical data rows.

## A partial index cannot stand in for rows it omits

points_live contains only rows satisfying active=1. The query predicate
`active=1 AND x=1` explicitly supplies that restriction and permits the relevant
partial-index reasoning. The variation instead explains
`EXPLAIN QUERY PLAN SELECT id FROM points WHERE x=1;`, which reports a scan.

Every current x=1 row happens to be active, including the two added rows. That
incidental data fact does not make the unrestricted query eligible to use an
index that omits inactive rows. The documented condition is that the query
predicate implies the index predicate under SQLite's limited implication rules,
not that a learner can find no counterexample in three or five current rows.
The partial-predicate query too is EQP only in this procedure, not a measured
ordinary SELECT result.

ANALYZE collects planner statistics and **writes** internal statistics tables;
it is not a harmless read-only inspection operation. Here its writes are inside
the private memory database. Baseline's sqlite_stat1 query returns
`[('points', 'points_expr'), ('points', 'points_live')]`. It establishes entries
for the indexes, not exact distributions: the query does not even select stat.
Variation analyzes its changed fixture separately. Tiny data and cost estimates
may favor scans even when an access path is eligible. STAT4 is not required,
and modern PRAGMA optimize behavior from 3.46.0 onward is not imported into the
3.43.2 target.

## Enabled is not the same as constructed

The rest of the variation executes these exact statements:

```sql
PRAGMA automatic_index=OFF;
PRAGMA automatic_index;
SELECT a.id,b.id FROM points a JOIN points b ON a.y=b.x ORDER BY a.id,b.id;
PRAGMA automatic_index=ON;
PRAGMA automatic_index;
SELECT a.id,b.id FROM points a JOIN points b ON a.y=b.x ORDER BY a.id,b.id;
EXPLAIN QUERY PLAN SELECT a.id,b.id FROM points a JOIN points b ON a.y=b.x ORDER BY a.id,b.id;
```

The readbacks return `[(0,)]` then `[(1,)]`, both with column automatic_index.
They establish actual control state rather than mere assignment success.
Each ordinary join returns:

```text
[(1, 2), (2, 1), (2, 4), (2, 5), (4, 2), (5, 2)]
```

The two projected columns both have label id; their positions identify a and b.
The join condition determines which pairs qualify. The final `ORDER BY a.id,b.id`
specifies their displayed order.

Automatic indexes are transient query-time access structures the planner may
choose when enabled. ON permits construction; it does not require it. The final
ON EQP reported `[(4, 0, 0, 'SCAN a'), (6, 0, 0, 'SCAN b')]`, with no automatic
index. There is no OFF EQP in this sequence, so there is no measured OFF/ON
plan comparison to invent.
Equal correct join results and different control states are already meaningful
without a benchmark or a larger fixture forced to produce a preferred plan.

Read the two access entries in order. The first, `SCAN a`, places `a` in the
outer loop. The second, `SCAN b`, places `b` in the inner loop. For the current
`a` row, the plan scans `b` for rows satisfying `a.y=b.x`. When `a.id=2`,
its y is 1, so the matching b ids are 1, 4 and 5. When `a.id=3`, its y is 5
and no b row has that x. This is an inner join, so the unmatched row contributes
no pair even though it belongs to the outer loop. Each remaining a row (ids 1,
4 and 5) has y=2 and pairs with b id 2.

An inner `SEARCH` could narrow the candidates for the current outer row.
Both entries here say `SCAN`. The `chips_color_n` example above shows
what a covering search looks like. EQP describes the chosen access paths.
It supplies no measurements of loop iterations, row visits, time or storage I/O.

SQLite's published example reverses the two tables in `FROM` and still places
`t1` in the outer loop both times. That example was not run in this project.
SQLite can reorder inner joins. Outer joins limit reordering, and SQLite keeps
the left operand of a `CROSS JOIN` in an outer loop relative to its right operand.
See [Table and Index Scans](https://www.sqlite.org/eqp.html#table_and_index_scans)
and the [optimizer's join rules](https://www.sqlite.org/optoverview.html#joins).

**Check your reading.** Which entry tells you that `a` is outer here? Why does
`a.id=2` yield three pairs and `a.id=3` none? Would reversing the tables in
`FROM` guarantee reversed nesting? Which clause orders the six displayed pairs?

The definition boundary is exact:
`CREATE INDEX impossible ON points(random());`. It fails with
`OperationalError`, code 1 / `SQLITE_ERROR`, message
`non-deterministic functions prohibited in index expressions`. An index key
must obey the deterministic-expression contract. No random result was sampled;
the definition was rejected, with no fetch or later state query.

## EXPLAIN returns a program, not an instruction trace

The bytecode example starts with two distinct statements:

```sql
EXPLAIN SELECT 1+2 AS n;
SELECT 1+2 AS n;
```

EXPLAIN returns rows describing a VDBE program, with columns addr, opcode, p1,
p2, p3, p4, p5, comment. The ordinary SELECT separately returns column n and
`[(3,)]`. Two exact rows excerpted from the recorded 3.43.2 listing are:

```text
(2, 'Add', 3, 2, 1, None, 0, None)
(3, 'ResultRow', 1, 1, 0, None, 0, None)
```

These are selected listing rows, not the complete program. Matching 3.43.2
source comments classify Add as register addition and ResultRow as result
delivery. Address is not a measured execution count; listing order is not a
record of which branches ran. The live opcode reference described a later
version at the historical review, so instruction-level interpretation uses the
[exact version-3.43.2 VDBE source](https://raw.githubusercontent.com/sqlite/sqlite/version-3.43.2/src/vdbe.c).
A newer linked library needs its own matching source, even if it passes the
lesson's minimum version gate.

The variation makes the nonexecution boundary observable:

```sql
CREATE TABLE bits(id INTEGER PRIMARY KEY,n INTEGER);
INSERT INTO bits VALUES(1,7),(2,9);
CREATE INDEX bits_n ON bits(n);
EXPLAIN SELECT id FROM bits WHERE n=9;
SELECT id FROM bits WHERE n=9 ORDER BY id;
EXPLAIN UPDATE bits SET n=8 WHERE id=1;
SELECT n FROM bits WHERE id=1;
```

The lookup's ordinary result is `[(2,)]`. The final ordinary read is `[(7,)]`,
not 8: explaining the UPDATE did not perform it. Its listing contains OpenWrite
instructions, but those describe write-access setup in the represented program,
not observed writes. The lookup listing contains OpenRead and describes a
covering bits_n search. Matching source identifies the former as B-tree cursor
setup; neither listing establishes physical page traffic or elapsed time.
The independent ordinary reads provide result and unchanged-state evidence.

EXPLAIN still needs a meaningful statement to describe. The boundary
`EXPLAIN SELECT missing_name;` fails with code 1 / `SQLITE_ERROR` and
`no such column: missing_name`, without program rows or a fetch. Name resolution
is not skipped. The documentary EXPLAIN contract also warns that EXPLAIN does
not suppress every preparation-time effect, notably for some PRAGMAs. This
lesson has none. Do not use EXPLAIN as a general safety wrapper for arbitrary
SQL. Python's visible `execute (includes prepare)` phase does not separate
native prepare/step calls; even successful execute can already advance work
before fetch.

## Relating the layers without inventing a disk trace

The conceptual path is parser/name resolver → planner/code generator → VDBE →
B-tree → pager → OS/VFS. Preparation resolves names and generates a program;
execution runs that program. VDBE instructions may do expression work, yield
rows or access B-trees. A constant arithmetic query need not read a user table,
and not every instruction traverses every layer.

For bits, the table B-tree uses integer rowid keys; bits_n uses encoded index
records including n and rowid. WITHOUT ROWID uses index B-tree organization
keyed by the primary key instead, but is not created in this fixture. Below
these structures, the pager manages pages and transactional changes; rollback
journals retain old page contents for undo, while WAL logs changed pages before
checkpointing. Those are documentary architectural contracts, connected to the
previous chapter's file observations—not disk, locking or crash tests performed
by these memory examples.

## Reasoning checkpoint

For each claim, identify the evidence that can actually support it:

- The red query returns two correctly ordered rows: derive the fixture and
  inspect the ordinary SELECT, not just EQP.
- chips_color_n contains an auxiliary rowid: inspect index_xinfo and the table's
  rowid contract, not a speed measurement.
- automatic_index is ON: inspect its readback. Why does that not prove construction?
- id 1 remains 7 after EXPLAIN UPDATE: inspect the final ordinary SELECT.
- y+x does not match the expression index by algebra: use the eligibility
  contract, while keeping the reversed query's data result unmeasured.

SQLite's native indexes and explain facilities suffice for these questions.
No ORM, plan-string parser or custom execution engine is needed. A scan can
be a valid cost-based choice, and the simpler design may be no additional index
until a real access requirement justifies one. That is design reasoning, not a
performance conclusion from these tiny fixtures.

## Replay and sources

Start each independent branch in a fresh literal `:memory:` session from the [native startup guide](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). Load its fixture once where directed, then run the named file in full. Compare each diagnostic and its recovery with the lesson. Quit and wait before opening a fresh branch.

Lesson 032 returned the same ordered red rows `(red,1)`, `(red,2)` for the scan plus sorting, the simple-index search plus sorting, and the covering `chips_color_n` search. Lesson 033 chose searches using `points_expr` and `points_live` for matching predicates and scans for the reversed expression and the predicate missing `active=1`. Both join settings gave the same six pairs. Lesson 034 listed `Add` and `ResultRow` for arithmetic, `SeekGE` for the lookup and `OpenWrite` for the proposed update. The ordinary post-EXPLAIN read still returned 7.

- [Access paths and constraints](../lessons/032/README.md) · [setup.sql](../lessons/032/setup.sql) · [01-scan-and-sort.sql](../lessons/032/01-scan-and-sort.sql) · [02-compare-indexes.sql](../lessons/032/02-compare-indexes.sql) · [03-unique-index-conflict.sql](../lessons/032/03-unique-index-conflict.sql)
- [Eligibility, statistics and controls](../lessons/033/README.md) · [setup.sql](../lessons/033/setup.sql) · [01-index-eligibility.sql](../lessons/033/01-index-eligibility.sql) · [02-statistics-and-automatic-indexes.sql](../lessons/033/02-statistics-and-automatic-indexes.sql) · [03-reject-nondeterministic-index.sql](../lessons/033/03-reject-nondeterministic-index.sql)
- [VDBE and engine layers](../lessons/034/README.md) · [01-explain-arithmetic.sql](../lessons/034/01-explain-arithmetic.sql) · [02-explain-lookup-and-update.sql](../lessons/034/02-explain-lookup-and-update.sql) · [03-explain-unresolved-name.sql](../lessons/034/03-explain-unresolved-name.sql)

Official background: [query planner](https://www.sqlite.org/queryplanner.html),
[EQP](https://www.sqlite.org/eqp.html),
[CREATE INDEX](https://www.sqlite.org/lang_createindex.html),
[index_xinfo](https://www.sqlite.org/pragma.html#pragma_index_xinfo),
[expression indexes](https://www.sqlite.org/expridx.html),
[partial indexes](https://www.sqlite.org/partialindex.html),
[ANALYZE](https://www.sqlite.org/lang_analyze.html),
[optimizer overview](https://www.sqlite.org/optoverview.html),
[EXPLAIN](https://www.sqlite.org/lang_explain.html),
[architecture](https://www.sqlite.org/arch.html) and
[file format](https://www.sqlite.org/fileformat2.html).
Live pages may describe newer behavior; only contracts applicable to the fixed
3.43.2 examples are used. No exact plan choice, opcode sequence, I/O count,
speedup, disk-spill or durability promise follows.

**Takeaway:** keep eligibility, chosen implementation, actual results and
constraint enforcement separate. Next, [JSON, FTS5 and R*Tree](13-json-fts5-and-rtree.md)
explores conditional capabilities. Those modules do not gate essential
[API and storage-boundary study](14-prepared-statements-extensions-and-vfs.md);
the [course index](README.md) offers prerequisite-aware routes onward.
