# 12 — Indexes, query plans and VDBE

[Course index](README.md) · Previous: [Persistence, locking and WAL](11-persistence-locking-and-wal.md) · Next: [JSON, FTS5 and R*Tree](13-json-fts5-and-rtree.md)

How can we distinguish the rows a query means from the access path SQLite
chooses and the program it generates? An **index** keeps an ordered set of
keys. For example, an index on color can group the red entries together.
SQLite can search those keys and use their rowids to find the matching
table rows. A UNIQUE index also enforces a data rule. Whether an index
speeds up a particular query is a separate question.

Bring [joins](03-rows-sets-and-joins.md), [constraints](05-schema-identity-and-constraints.md),
[transactions](06-transactions-and-failure-scopes.md) and the
[page/pager distinction](11-persistence-locking-and-wal.md). WAL execution and
the optional STRICT/generated branch are not additional prerequisites here.

The recorded observations below are native **SQLite 3.49.2 on Linux/ARM64**.
Plans and opcode listings describe that build and fixture, not a stable output
interface or a benchmark. The compatibility target remains 3.43.2; historical
Python 3.12.7 / SQLite 3.43.2 results are separate evidence, not these shell rows.
Ordinary macOS replay remains unverified.

Each numbered file starts in a **fresh literal `:memory:` connection**. Where a separate fixture is supplied, load it once on that handle, then execute
the whole numbered file; otherwise start with the empty connection. Use box mode,
headers, visible NULL, `.bail off` and `.explain off`; the latter exposes raw
plan/program columns. The [native startup guide](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
and lesson READMEs supply the qualified non-safe file-loading and safe typed-input
routes. Excerpts below are reading windows into complete files, not extra commands
to run after them. Quit and wait before opening the next branch.

## Start with the answer, before asking how SQLite finds it

[Lesson 032](../lessons/032/README.md) gives each branch this complete
[setup.sql](../lessons/032/setup.sql):

```sql
PRAGMA temp_store=MEMORY;
CREATE TABLE chips(id INTEGER PRIMARY KEY,color TEXT,n INTEGER);
INSERT INTO chips VALUES(1,'red',2),(2,'blue',1),(3,'red',1);
```

File [01-scan-and-sort.sql](../lessons/032/01-scan-and-sort.sql) contains exactly:

```sql
SELECT color,n FROM chips WHERE color='red' ORDER BY n,id;
EXPLAIN QUERY PLAN SELECT color,n FROM chips WHERE color='red' ORDER BY n,id;
```

**Predict.** Which two rows should the ordinary SELECT return, and in what order?
Does the later `EXPLAIN QUERY PLAN` (EQP) return chip rows too? Where might SQLite need
separate ordering work?

**Recorded observation.** The complete native output was:

```text
┌───────┬───┐
│ color │ n │
├───────┼───┤
│ red   │ 1 │
│ red   │ 2 │
└───────┴───┘
┌────┬────────┬─────────┬──────────────────────────────┐
│ id │ parent │ notused │            detail            │
├────┼────────┼─────────┼──────────────────────────────┤
│ 3  │ 0      │ 216     │ SCAN chips                   │
│ 13 │ 0      │ 0       │ USE TEMP B-TREE FOR ORDER BY │
└────┴────────┴─────────┴──────────────────────────────┘
```

Filtering and `ORDER BY n,id` establish the first result. EQP's `SCAN` describes
traversal and its temporary B-tree describes separate sorting work. Those are
plan rows, not a second data result or an executed-operation trace.
See [EQP's scan and sorting descriptions](https://www.sqlite.org/eqp.html).

The next fresh branch loads the same fixture, then runs the complete
[02-compare-indexes.sql](../lessons/032/02-compare-indexes.sql):

```sql
CREATE INDEX chips_color ON chips(color);
SELECT color,n FROM chips WHERE color='red' ORDER BY n,id;
EXPLAIN QUERY PLAN SELECT color,n FROM chips WHERE color='red' ORDER BY n,id;
DROP INDEX chips_color;
CREATE INDEX chips_color_n ON chips(color,n);
SELECT color,n FROM chips WHERE color='red' ORDER BY n,id;
EXPLAIN QUERY PLAN SELECT color,n FROM chips WHERE color='red' ORDER BY n,id;
PRAGMA index_xinfo(chips_color_n);
```

**Predict.** Does either index change which red rows qualify? Which index can
supply both selected columns and the requested order? What might the last
metadata query reveal beyond the two declared index keys?

**Recorded observation.** Both ordinary SELECTs again returned `(red,1)`,
`(red,2)`. The first plan's detail fields were
`SEARCH chips USING INDEX chips_color (color=?)` and
`USE TEMP B-TREE FOR ORDER BY`. After the drop and composite creation, the sole
detail was `SEARCH chips USING COVERING INDEX chips_color_n (color=?)`.
The following section examines the final metadata result from this same file.

The composite key fixes `color` first, then orders by `n`, with rowid resolving
ties. Here `id INTEGER PRIMARY KEY` aliases rowid, so that order fits `n,id`.
Both projected values are available in the index: that is what covering means.
The fixture does not test equal-`n` ties; the tie explanation follows the index
contract. The query and keys use BINARY collation. An arbitrary replacement
collation or lookup by `n` alone would require separate reasoning.

## Index metadata describes keys, not runtime cost

**Reconsider your prediction.** In the final `PRAGMA index_xinfo` from file 02,
which fields identify declared keys, and which identify the auxiliary rowid?

**Recorded observation.** The final native table was:

```text
┌───────┬─────┬───────┬──────┬────────┬─────┐
│ seqno │ cid │ name  │ desc │  coll  │ key │
├───────┼─────┼───────┼──────┼────────┼─────┤
│ 0     │ 1   │ color │ 0    │ BINARY │ 1   │
│ 1     │ 2   │ n     │ 0    │ BINARY │ 1   │
│ 2     │ -1  │ NULL  │ 0    │ BINARY │ 0   │
└───────┴─────┴───────┴──────┴────────┴─────┘
```

**Trace the red rows.** Start with id 1 and id 3. On each route, find where
`color='red'` narrows the answer and where `ORDER BY n,id` gets its order.
Carry the ids until the last pair of arrows, then cross them out to match
`SELECT color,n`.

![Scan, color search and covering search lead to the same two ordered red rows](figures/covering-order.svg)

*Both of the first two plans name a separate sort. In the covering plan, the index order already fits.*

`seqno` gives index position; `cid` gives table-column identity. `cid=-1` with
NULL name identifies rowid; `key=0` distinguishes this auxiliary field from
the declared keys. `desc=0` means ascending and `coll` names the comparison rule.
[These metadata fields](https://www.sqlite.org/pragma.html#pragma_index_xinfo)
do not count page reads or prove use by a particular SELECT.

Follow the two routes that merge before the temporary B-tree. The scan in file
01 reads the values from `chips`. In file 02, `chips_color` narrows the search to
red, and the corresponding table rows supply `n`. Both recorded plans show a
separate sort.

After file 02 drops `chips_color`, the covering search gets both selected
columns from `chips_color_n`. With `color` fixed at red under BINARY collation,
the index orders entries by `n` and then by auxiliary rowid, which `id` aliases
in this table. That order fits `ORDER BY n,id` without a separate sort here.
All three SELECTs put id 3 with `n=1`
ahead of id 1 with `n=2`, then display only `(red,1)` and `(red,2)`. The arrows model
those relationships. The EQP output does not trace row or page visits or
measure elapsed time.

**Carry the reasoning forward.** Which term of `ORDER BY n,id` decides the
order of these two chips? Under the index contract, when would you need the
auxiliary field to decide the order within red? The fixture has no equal-`n`
red pair to test that case.

A third fresh fixture tests enforcement, with complete [03-unique-index-conflict.sql](../lessons/032/03-unique-index-conflict.sql):

```sql
CREATE UNIQUE INDEX chips_unique ON chips(color,n);
INSERT INTO chips VALUES(4,'red',1);
SELECT id FROM chips ORDER BY id;
```

**Predict.** Which existing row conflicts with the proposed insertion? Does
rejecting it prevent the following SELECT from running with `.bail off`?

**Recorded observation.** The shell printed
`UNIQUE constraint failed: chips.color, chips.n (19)`, then the in-file SELECT
returned IDs **1, 2, 3**. The interactive session and batch each exited **1**:
successful readback did not erase the earlier diagnostic. The shell's `(19)` is
the primary constraint code. Historical binding evidence reported extended
2067 / SQLITE_CONSTRAINT_UNIQUE; that is separate from what this shell printed.

The invalid id 4 was not added. This enforcement obligation does not depend on
whether a SELECT planner chooses the unique index.

## Expression matching is not algebraic simplification

[Lesson 033](../lessons/033/README.md) needs partial indexes (3.8.0+) and
expression indexes (3.9.0+); STAT4 is not required. Each branch loads this entire
[setup.sql](../lessons/033/setup.sql):

```sql
PRAGMA temp_store=MEMORY;
CREATE TABLE points(id INTEGER PRIMARY KEY,x INTEGER,y INTEGER,active INTEGER);
INSERT INTO points VALUES(1,1,2,1),(2,2,1,0),(3,4,5,1);
CREATE INDEX points_expr ON points(x+y);
CREATE INDEX points_live ON points(x) WHERE active=1;
```

The complete [01-index-eligibility.sql](../lessons/033/01-index-eligibility.sql) is:

```sql
SELECT id FROM points WHERE x+y=3 ORDER BY id;
EXPLAIN QUERY PLAN SELECT id FROM points WHERE x+y=3 ORDER BY id;
EXPLAIN QUERY PLAN SELECT id FROM points WHERE active=1 AND x=1;
ANALYZE;
SELECT tbl,idx FROM sqlite_stat1 ORDER BY tbl,idx;
```

**Predict.** Derive the ordinary result IDs. Which predicate matches the indexed
expression and which supplies the partial-index restriction? What information
will the final query expose, and what column does it deliberately omit?

**Recorded observation.** The ordinary SELECT returned **1, 2**. Native EQP
reported `SEARCH points USING COVERING INDEX points_expr (<expr>=?)`, then
`SEARCH points USING COVERING INDEX points_live (x=?)`. After ANALYZE, the final
rows were `(points,points_expr)` and `(points,points_live)` under `tbl,idx`.
They show statistics entries, not their unselected `stat` values.

Expression matching follows the written expression, allowing minor syntactic
differences such as whitespace. Mathematical equivalence does not establish
index eligibility. [Expression-index rules](https://www.sqlite.org/expridx.html)
explain this distinction; a cost decision comes after eligibility.

On a fresh fixture, the first six lines of [02-statistics-and-automatic-indexes.sql](../lessons/033/02-statistics-and-automatic-indexes.sql) are exactly:

```sql
INSERT INTO points VALUES(4,1,2,1),(5,1,2,1);
ANALYZE;
SELECT id FROM points WHERE x+y=3 ORDER BY id;
EXPLAIN QUERY PLAN SELECT id FROM points WHERE y+x=3 ORDER BY id;
EXPLAIN QUERY PLAN SELECT id FROM points WHERE x=1;
PRAGMA automatic_index=OFF;
```

**Predict.** Derive the changed ordinary result. Would reversing the addition
match `points_expr`? Does `x=1` alone establish membership in `points_live`?
Keep hypothetical data answers separate from the two explained queries.

**Recorded observation.** The sum SELECT returned **1, 2, 4, 5**. Both subsequent
EQPs reported `SCAN points`. There is **no ordinary `y+x` SELECT** in this file:
the reversed expression's data result was not executed.

## A partial index cannot stand in for rows it omits

`points_live` omits inactive rows. Its matching predicate in file 01 explicitly
requires `active=1`; the second EQP in file 02 omits that restriction. Even
though every present `x=1` row happens to be active, present contents do not
prove a query predicate implies the partial-index predicate. SQLite uses
[limited implication rules](https://www.sqlite.org/partialindex.html), not a
search for accidental agreement in five toy rows. That partial-predicate query
is also EQP only; no ordinary result was measured for it.

ANALYZE **writes** statistics tables. Here both invocations belong to their
isolated memory connection. The second branch analyzes its changed distribution;
it does not continue file 01's connection. Eligible indexes can still lose to
scans under estimated cost. These observations establish no timing benefit,
STAT4 requirement or disk-spill behavior.

## Enabled is not the same as constructed

The two earlier EQPs are followed by `PRAGMA automatic_index=OFF`. The remaining
six lines of [02-statistics-and-automatic-indexes.sql](../lessons/033/02-statistics-and-automatic-indexes.sql)
continue on that same connection, starting with the readback of the setting.

```sql
PRAGMA automatic_index;
SELECT a.id,b.id FROM points a JOIN points b ON a.y=b.x ORDER BY a.id,b.id;
PRAGMA automatic_index=ON;
PRAGMA automatic_index;
SELECT a.id,b.id FROM points a JOIN points b ON a.y=b.x ORDER BY a.id,b.id;
EXPLAIN QUERY PLAN SELECT a.id,b.id FROM points a JOIN points b ON a.y=b.x ORDER BY a.id,b.id;
```

**Predict.** Should changing this planner permission change which pairs satisfy
`a.y=b.x`? Does an ON readback prove that SQLite actually built an automatic
index? Which setting receives a join EQP in this file?

Start with `a.id=1` and predict its match count. If you have controls, choose
that count and select **Reveal**. Follow the links to each matching `b.id`, or
check why none match. Revise the count to check it immediately against the
same links. Clearing the count hides the result for a fresh prediction.

On paper, list the five `b.id` and `b.x` values from the
fixture and the insert. Compare the chosen `a.y` with each `b.x`, then write a
pair for each match and check your count.

Make a fresh prediction for each of the other four rows and check them one at
a time. Once you have checked all five, compare the pairs in `ORDER BY a.id,b.id`
order with the recorded OFF and ON results, then read the ON plan.

<!-- interactive:sqlite.join-loops.primary -->

**Recorded observation.** The PRAGMA readbacks were **0**, then **1**. Both
ordinary joins returned the same ordered positional pairs under the two `id`
headings: `(1,2), (2,1), (2,4), (2,5), (4,2), (5,2)`.
The final native EQP rows were:

```text
┌────┬────────┬─────────┬────────┐
│ id │ parent │ notused │ detail │
├────┼────────┼─────────┼────────┤
│ 4  │ 0      │ 39      │ SCAN a │
│ 6  │ 0      │ 39      │ SCAN b │
└────┴────────┴─────────┴────────┘
```

ON permits a transient query-time index. The recorded ON plan chose none.
Read its entries in order. `SCAN a` is the outer loop, so each current row
of `a` supplies a value of `a.y`. `SCAN b` is the inner loop, which scans
`b` and checks `b.x` against that value. A `SEARCH b` using `x=?` could
instead narrow the inner lookup to matching keys, as the covering `SEARCH`
in Lesson 032 narrowed its lookup to `color=?`. The recorded inner entry
here is `SCAN b`. [How EQP shows nested loops](https://www.sqlite.org/eqp.html#table_and_index_scans)

![For a.y=b.x, outer a.id 2 matches b.id 1, 4 and 5. Outer a.id 3 matches none. The ON plan reads SCAN a then SCAN b.](figures/join-loops.svg)

*The links explain equality for each outer row. The six pairs below them show the recorded order shared by OFF and ON.*

Follow the links from the outer rows on the left. These rows include ids 4
and 5, added in one statement. Row 1 supplies `y=2`, so only `b.id=2` matches
and yields `(1,2)`. Row 2 supplies `y=1`, which matches three rows with `x=1`
and yields `(2,1)`, `(2,4)` and
`(2,5)`. Row 3 supplies `y=5`. No row has `x=5`, so it contributes no pair.
Rows 4 and 5 each supply `y=2` and match `b.id=2`, yielding `(4,2)` and
`(5,2)`. The final `ORDER BY a.id,b.id` specifies how those six pairs are
presented.

SQLite can reorder ordinary inner joins. Outer joins constrain reordering
because swapping their sides or regrouping them can change which unmatched
rows survive. With `CROSS JOIN`, SQLite keeps the left operand in an outer
loop relative to the right operand. That restriction is relative to those
operands and does not fix the whole order in a larger join.
[SQLite's join-order rules](https://www.sqlite.org/optoverview.html#joins)

**Check your reasoning.** Which entry is the outer loop? Why do outer rows
2 and 3 produce three matches and zero matches, respectively? Would swapping
the FROM operands of this inner join guarantee reversed nesting? What orders
the output pairs? SQLite's [reversed-FROM example](https://www.sqlite.org/eqp.html#table_and_index_scans)
shows the same nesting after a swap. Read it as documentation. No swapped
query was run here. If a different plan did put `b` on the outside, which
column would supply the value to compare with every candidate on the inside?

There is no OFF join EQP in this file. Equal results under OFF and ON do not
establish equal plans. The ON listing supports the nested-loop explanation. This run did not
measure loop counts, row visits, I/O, elapsed time or actual cost.

On a fresh fixture, read the complete [third index file](../lessons/033/03-reject-nondeterministic-index.sql):

```sql
CREATE INDEX impossible ON points(random());
SELECT count(*) FROM sqlite_schema WHERE name='impossible';
```

**Predict.** Does SQLite sample random keys, reject their definition, or create
an unusable index? What should the subsequent catalog count establish?

**Recorded observation.** The diagnostic was
`non-deterministic functions prohibited in index expressions`; the following
count returned **0**. Both waited statuses were **1**. The definition was
rejected; the catalog read verifies that `impossible` was not installed.
The deterministic-expression contract concerns persistent key correctness,
not a promise that arbitrary host functions are safe.

## EXPLAIN returns a program, not an instruction trace

SQLite's **Virtual Database Engine (VDBE)** is its virtual machine: it executes
the instruction program generated from prepared SQL. An **opcode** names the
operation an instruction performs; its other fields supply operands and related
information. Reading those instructions differs from running the SQL they describe.

[Lesson 034](../lessons/034/README.md) has no separate fixtures. On an empty
fresh connection, complete [01-explain-arithmetic.sql](../lessons/034/01-explain-arithmetic.sql) is:

```sql
EXPLAIN SELECT 1+2 AS n;
SELECT 1+2 AS n;
```

**Predict.** Which statement returns instruction rows, and which returns a
number? Can an instruction address tell you how many times it ran?

**Recorded observation.** The native listing contained these exact selected
rows; this is an excerpt, not the whole program:

```text
│ 1    │ Add       │ 3  │ 2  │ 1  │ NULL │ 0  │ NULL    │
│ 2    │ ResultRow │ 1  │ 1  │ 0  │ NULL │ 0  │ NULL    │
```

Their columns are `addr,opcode,p1,p2,p3,p4,p5,comment`. The following ordinary
SELECT separately returned **3** under `n`. `Add` and `ResultRow` describe
computation and result delivery in the represented program. Listing order and
addresses are not execution counts. For operand-level interpretation use the
[matching 3.49.2 VDBE source](https://raw.githubusercontent.com/sqlite/sqlite/version-3.49.2/src/vdbe.c),
not an opcode manual for a different release.

The next fresh connection executes complete [02-explain-lookup-and-update.sql](../lessons/034/02-explain-lookup-and-update.sql):

```sql
CREATE TABLE bits(id INTEGER PRIMARY KEY,n INTEGER);
INSERT INTO bits VALUES(1,7),(2,9);
CREATE INDEX bits_n ON bits(n);
EXPLAIN SELECT id FROM bits WHERE n=9;
SELECT id FROM bits WHERE n=9 ORDER BY id;
EXPLAIN UPDATE bits SET n=8 WHERE id=1;
SELECT n FROM bits WHERE id=1;
```

**Predict.** What ID should the ordinary lookup return? After explaining the
UPDATE, what should the final ordinary read return? Would an `OpenWrite` in the
listing itself establish that a write occurred?

**Recorded observation.** The ordinary lookup returned **2**. Its listing
included `OpenRead` and `SeekGE`; the UPDATE listing included `OpenWrite`.
The final ordinary read returned **7** under `n`. Explaining this UPDATE did
not execute it. The readback, rather than an inferred effect of an opcode,
checks surviving data.

On another fresh empty connection, complete [03-explain-unresolved-name.sql](../lessons/034/03-explain-unresolved-name.sql) is:

```sql
EXPLAIN SELECT missing_name;
SELECT 1+2 AS n;
```

**Predict.** Can SQLite explain a statement whose names do not resolve? Which
later statement can still succeed?

**Recorded observation.** The shell reported `no such column: missing_name`
during preparation. The following in-file SELECT returned **3** under `n`.
Both waited statuses were **1**. EXPLAIN still requires name resolution.
The [EXPLAIN contract](https://www.sqlite.org/lang_explain.html) also warns
that some preparation-time actions, notably certain PRAGMAs, are not suppressed.
These fixed files contain none of those PRAGMAs; EXPLAIN is not a general safety
wrapper for arbitrary input.

## Relating the layers without inventing a disk trace

The conceptual route is parser/name resolver → planner/code generator → VDBE →
B-tree → pager → OS/VFS. Preparation resolves names and emits a program;
execution runs it. Arithmetic need not read a user table, and individual
instructions need not traverse every layer.

In `bits`, the table B-tree holds rows under integer rowid keys; `bits_n` holds
index records including `n` and rowid. VDBE cursors access these structures.
WITHOUT ROWID uses primary-key index B-tree organization instead, but this
fixture creates no such table. The pager manages lower-level pages and
transactions. Rollback journals protect needed original pages; WAL records
changed pages before checkpoint transfer. The VFS supplies host services.
These are [architectural contracts](https://www.sqlite.org/arch.html), connected
to Chapter 11's file observations. Memory plans and programs do not measure
physical I/O, locks, elapsed time, crash recovery or power-loss survival.

## Reasoning checkpoint

For each conclusion, identify its supporting input and observation: the two
ordered red rows, auxiliary rowid, enabled automatic indexing without an
automatic index in the final plan, rejected random-expression definition,
and unchanged value after EXPLAIN UPDATE. Then explain why the unexecuted
reversed-expression data result must stay a deduction.

A scan can be a valid cost choice. A real access requirement may justify an
index; these tiny fixtures do not establish a performance case. Native indexes,
metadata and EXPLAIN already supply the distinctions being studied.

## Replay and sources

[Lesson 032](../lessons/032/README.md), [Lesson 033](../lessons/033/README.md) and
[Lesson 034](../lessons/034/README.md) own exact replay, fresh connections and
file order. Success-only files exited **0** in both native routes. Each lesson's
third file exited **1** after its intended error and successful in-file recovery.
No manual SQL additions belong to these recordings. Closing each connection
discarded its memory database. No file-backed or crash test occurred here.

Additional official references: [query planner](https://www.sqlite.org/queryplanner.html),
[CREATE INDEX](https://www.sqlite.org/lang_createindex.html),
[ANALYZE](https://www.sqlite.org/lang_analyze.html) and
[file format](https://www.sqlite.org/fileformat2.html).
Live references may describe newer releases; plan and opcode details remain
qualified to the observed build.

Next, [JSON, FTS5 and R*Tree](13-json-fts5-and-rtree.md) explores conditional
capabilities. That optional branch does not gate
[API and storage-boundary study](14-prepared-statements-extensions-and-vfs.md).
