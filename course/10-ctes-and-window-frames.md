# 10 — CTEs and window frames

[Course index](README.md) · Previous optional branch: [STRICT and generated columns](09-strict-and-generated-columns.md) · Next: [Persistence, locking and WAL](11-persistence-locking-and-wal.md)

A query can name an intermediate row source without creating a schema object.
It can also add a summary to each input row without collapsing those rows into
groups. CTEs and windows supply these two forms of composition directly in SQL.
Their value is clearer when we separate logical meaning from physical execution:
a named CTE is not necessarily a materialized table, and a window ordering is
not a promise about the final result's order.

This chapter returns to the relational branch. CTEs need subqueries and compound
queries. Windows need aggregation and row sources. The conditional table options in Chapter 09 are **not prerequisites**.
Readers may come directly from [Chapter 04](04-subqueries-and-aggregation.md),
with the [compound-query discussion](03-rows-sets-and-joins.md) in mind.

In the native recursion exercise the current row controls whether a successor is emitted. In the window exercise the two rows with `k=1` both see sum 3 under RANGE and share rank 1. Trace the window order separately from the final output order.

The numbered lesson files were verified with native SQLite 3.49.2 on Linux/ARM64. The detailed tuples and binding error metadata below come from the historical Python 3.12.7 / SQLite 3.43.2 observations.

## A CTE names a row source for one statement

The CTE example begins with:

```sql
WITH small(n) AS (VALUES(1),(2),(3)) SELECT n FROM small ORDER BY n;
```

The fetched rows were `[(1,), (2,), (3,)]`, with column `n`. WITH gives the
row source a name and its column a name; SELECT then uses it much like another
query source. Unlike a view, small is not a persistent schema definition.
Its scope belongs to this statement. Unlike an application-side temporary list,
it remains part of SQLite's query semantics.

The result proves the named source supplies those rows. It does not establish
whether SQLite stored all the CTE rows somewhere, flattened the expression, or
used another implementation. Naming and materialization are separate questions.
For a small nonrecursive query, a subquery can be the simpler native alternative;
WITH is useful when the name makes a larger statement easier to understand.

## A recursive member tests the current row before producing the next

The recursive variation generates the same values rather than enumerating them:

```sql
WITH RECURSIVE seq(n) AS (VALUES(1) UNION ALL SELECT n+1 FROM seq WHERE n<3) SELECT n FROM seq ORDER BY n;
```

The seed is 1. The recursive member reads a current n and supplies n+1 only
when that current n satisfies the predicate. Follow the tiny expansion:

| Current n | Does n<3 hold? | Next generated value |
|---|---|---|
| 1 | Yes | 2 |
| 2 | Yes | 3 |
| 3 | No | None |

The result was again `[(1,), (2,), (3,)]`. The predicate does **not** exclude
output 3: current 2 passes and generates it. UNION ALL retains occurrences;
it supplies no deduplication or automatic cycle protection. This fixture has
no duplicates and stops because the explicit bound prevents further expansion.
The outer ORDER BY n, not an assumed recursive processing order, orders output.

The separate shorter case is exactly:

```sql
WITH RECURSIVE seq(n) AS (VALUES(1) UNION ALL SELECT n+1 FROM seq WHERE n<2) SELECT n FROM seq ORDER BY n;
```

It returned `[(1,), (2,)]`. Only the bound changes, and current 2 now stops.
These cases deliberately generate at most three rows. They are not permission
to remove the stopping rule, traverse an unbounded graph, or rely on LIMIT to
repair an unsafe recursive design.

Not every ordinary SELECT operation is legal in the recursive member:

```sql
WITH RECURSIVE seq(n) AS (VALUES(1) UNION ALL SELECT sum(n) FROM seq WHERE n<3) SELECT n FROM seq;
```

This failed with `OperationalError`, code 1 / `SQLITE_ERROR`, and
`recursive aggregate queries not supported`. The recursive-member aggregate
is prohibited; SQLite does not return a partial sequence or a NULL sum.
No cursor metadata or fetch followed the rejection. The documentary contract
locates the restriction at preparation; the observed Python phase was
`execute (includes prepare)`, not separately instrumented C preparation.

## A window keeps the input rows

Aggregation previously changed the unit of output to one row per group. The window example instead adds values to each of three input rows:

```sql
CREATE TABLE steps(id INTEGER,k INTEGER,v INTEGER);
INSERT INTO steps VALUES(1,1,1),(2,1,2),(3,2,3);
SELECT id,sum(v) OVER(ORDER BY id ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) FROM steps ORDER BY id;
```

The result was `[(1, 1), (2, 3), (3, 6)]`. OVER makes sum a window calculation.
The frame starts at the first row of the window order and ends at the current
row position. In this fixture id happens to be unique, so the ordered frames
contain v values `[1]`, `[1,2]`, then `[1,2,3]`. Their sums are **1, 3, 6**.
ROWS means positions in the window order, not insertion order or disk placement.
The schema declares no uniqueness constraint on these ids; the fixed data
supply the tie-free order used in this example.

The final ORDER BY id separately orders the output. A window's ORDER BY tells
SQLite how to calculate that window, not how to present the complete result.
This distinction becomes essential when one SELECT has windows with different
orderings.

## RANGE includes the current peer group

The variation recreates the same fixture and uses this exact query:

```sql
SELECT id,sum(v) OVER(ORDER BY k RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW),rank() OVER(ORDER BY k),row_number() OVER(ORDER BY k,id) FROM steps ORDER BY id;
```

Recorded rows, in column order id, sum, rank, row number, were:

```text
[(1, 3, 1, 1), (2, 3, 1, 2), (3, 6, 3, 3)]
```

The two k=1 rows are peers for windows ordered by k alone. With this RANGE
frame, CURRENT ROW includes those peers. Both of their frames therefore include
v=1 and v=2, giving **3, 3**, not 1, 3. The k=2 frame includes all three values,
so the last sum is 6. Peer inclusion does not collapse the two rows into one.
All three input rows still have output rows.

Rank and row number answer different questions. `rank() OVER(ORDER BY k)` gives
both k=1 peers rank 1. Two rows precede k=2, so its rank is 3, leaving a gap.
`row_number() OVER(ORDER BY k,id)` instead numbers individual rows using a
separate, tie-broken ordering. With these unique fixture ids, it yields 1,2,3.
The id tie-breaker belongs only to that window; it does not secretly change the
sum's peers or rank's ties.

The comparison changes **both** frame type and ordering: ROWS uses id, RANGE
uses k. Do not conclude that every RANGE calculation must differ from every
ROWS calculation. As unexecuted reasoning from the documented peer rule,
adding id to the RANGE ordering would split these peers because the fixture
ids differ. It would change the question, not merely stabilize presentation.
The measured comparison remains exactly ROWS/id sums 1/3/6 versus RANGE/k
sums 3/3/6.

## A window result cannot filter its own input in WHERE

The placement boundary is:

```sql
SELECT column1 FROM (VALUES(1),(2)) WHERE row_number() OVER(ORDER BY column1)=1;
```

It failed at `execute (includes prepare)` with `OperationalError`, code 1 /
`SQLITE_ERROR`, message `misuse of window function row_number()`. This is a
placement error, not an empty slice or a tie-order problem. The documented
window contract permits window functions in a SELECT's result list and ORDER
BY, not WHERE. Logically, WHERE decides which rows enter the window calculation;
it cannot use that same calculation as though it were already an input column.

A separate outer query over a named inner result is the native composition
idea to consider when filtering calculated values. That is design reasoning
connecting subqueries/CTEs to windows, not another executed replacement query.
The lesson stops at rejection and manufactures no boundary result rows.

## Reasoning checkpoint

Explain why current n=2 produces output 3 under n<3, but current k=1 produces
sum 3 for **both** peers. The former generates a next row; the latter determines
which existing rows belong to a frame. Then locate three independent orderings
in the window variation: the sum/rank ordering, the row-number ordering and the
final output ordering. Why would putting id in the final ORDER BY alone not
break rank ties? Why does equal baseline output from VALUES and recursion say
nothing about identical physical execution?

## Replay and sources

Start each independent branch in a fresh literal `:memory:` session from the [native startup guide](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). Load its fixture once where directed, then run the named file in full. Compare each diagnostic and its recovery with the lesson. Quit and wait before opening a fresh branch.

In Lesson 028 both successful window queries share one fixture. The window file follows its deliberate WHERE error with the ordered input readback. Close to start a new run. Lesson 027 builds its CTE rows within the statement.

- [CTE scope and bounded recursion](../lessons/027/README.md) · [01-bounded-recursion.sql](../lessons/027/01-bounded-recursion.sql)
- [Frames, peers and placement](../lessons/028/README.md) · [setup.sql](../lessons/028/setup.sql) · [01-window-frames-and-placement.sql](../lessons/028/01-window-frames-and-placement.sql)

Official background: [WITH](https://www.sqlite.org/lang_with.html) and
[window functions](https://www.sqlite.org/windowfunctions.html). These live
references may include later features; the discussion uses the fixed 3.43.2
syntax and observations above.

**Takeaway:** name intermediate results, bound recursive expansion, and specify
window membership independently of output order. Next,
[persistence, locking and WAL](11-persistence-locking-and-wal.md) moves from
one connection's logical results to stored pages and multiple connections'
views of committed state.
