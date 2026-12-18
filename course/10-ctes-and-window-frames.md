# 10 — CTEs and window frames

[Course index](README.md) · Previous optional branch: [STRICT and generated columns](09-strict-and-generated-columns.md) · Next: [Persistence, locking and WAL](11-persistence-locking-and-wal.md)

How can a query build a temporary result and calculate over an ordered group without changing stored rows? A CTE names a statement-local row source; a window adds a calculation to each row rather than reducing it to one row per group. These are logical query tools. A named intermediate result does not by itself imply physical materialization.

Use the subqueries and aggregates from [Chapter 04](04-subqueries-and-aggregation.md) and compounds from [Chapter 03](03-rows-sets-and-joins.md). Chapter 09's conditional table features are not required. CTE execution requires 3.8.3+, and these basic window frames and ranking require 3.25.0+.

The result boxes and diagnostics come from separate stdout and stderr captures of SQLite 3.49.2 on Linux/ARM64. Diagnostic line numbers count the complete batch input, including its shell settings and any fixture. The compatibility target is 3.43.2. Ordinary macOS replay remains unverified.

## A CTE names a row source for one statement

A **common table expression**, introduced by WITH, gives a query result a name usable inside that statement. Unlike a view, the name is not a stored schema definition. This is line 1, an exact excerpt from [the complete bounded-recursion file](../lessons/027/01-bounded-recursion.sql):

```sql
WITH small(n) AS (VALUES(1),(2),(3)) SELECT n FROM small ORDER BY n;
```

**Predict.** Where do small's rows come from? What does the final ordering require?

**Recorded observation:** the first result has column n and rows 1, 2, 3 in that order. This establishes the named source's logical result; it does not reveal whether SQLite materializes, flattens or otherwise executes it. A subquery could express a small one-use row source too; WITH makes the name available to organize a larger statement. [WITH contract](https://www.sqlite.org/lang_with.html)

## A recursive member tests the current row before producing the next

A **recursive CTE** combines a starting row (the seed) with a recursive member that reads a current row and emits successors. This bounded example uses UNION ALL to retain occurrences. Line 2 of the same file is:

```sql
WITH RECURSIVE seq(n) AS (VALUES(1) UNION ALL SELECT n+1 FROM seq WHERE n<3) SELECT n FROM seq ORDER BY n;
```

**Predict.** Start at 1. For each current n, test n<3 before computing n+1. Does current 2 generate 3, or does the bound prohibit 3 from appearing?

**Recorded observation:** the second result again has n = 1, 2, 3. The trace explains its boundary:

| Current n | n<3 | Next value |
|---:|:---:|---:|
| 1 | true | 2 |
| 2 | true | 3 |
| 3 | false | none |

The predicate tests the current row, so it permits output 3 from current 2. The outer ORDER BY orders presentation. UNION ALL is not cycle detection or deduplication; this example stops because its explicit predicate prevents another successor.

Line 3 changes the bound on the **same connection**, as the next statement of the complete file:

```sql
WITH RECURSIVE seq(n) AS (VALUES(1) UNION ALL SELECT n+1 FROM seq WHERE n<2) SELECT n FROM seq ORDER BY n;
```

**Predict.** Which current row now fails to generate a successor?

**Recorded observation:** the third result is n = 1, 2. Each CTE builds its own statement-local rows; neither recursive query extends the preceding query's sequence. Keep these explicit bounds. Removing them is not an authorized unbounded traversal.

### Use an aggregate in the recursive member

Lines 4–5 finish the same file:

```sql
WITH RECURSIVE seq(n) AS (VALUES(1) UNION ALL SELECT sum(n) FROM seq WHERE n<3) SELECT n FROM seq;
WITH small(n) AS (VALUES(1),(2),(3)) SELECT n FROM small ORDER BY n;
```

**Predict.** Is an aggregate allowed in the recursive member? If that statement fails preparation, can the later ordinary CTE still return its rows?

**Recorded diagnostic (stderr)**

```text
Parse error near line 6: recursive aggregate queries not supported
```

**Recorded observation:** after the diagnostic, the last CTE returns n = 1, 2, 3. The four successful result groups in this complete file are therefore 1/2/3, 1/2/3, 1/2, and finally 1/2/3. The rejected recursive aggregate produces no partial sequence. The source-backed restriction concerns the recursive member; it does not prohibit ordinary aggregates elsewhere. The shell continues because bail is off, and later success does not erase the error status.

## A window keeps the input rows

A window calculation uses rows related to each current result row. **Partitioning** would divide the input into groups calculated separately; these queries have no PARTITION BY, so each uses one partition containing all three fixture rows. Window ORDER BY establishes order within it, and a **frame** selects which rows contribute to the sum at the current row. [Window contracts](https://www.sqlite.org/windowfunctions.html)

The whole [Lesson 028 fixture](../lessons/028/setup.sql) is loaded once on a new memory connection:

```sql
CREATE TABLE steps(id INTEGER,k INTEGER,v INTEGER);
INSERT INTO steps VALUES(1,1,1),(2,1,2),(3,2,3);
```

Its ids are distinct in this data; the schema declares no uniqueness constraint. Line 1, an exact excerpt from [the complete window file](../lessons/028/01-window-frames-and-placement.sql), is:

```sql
SELECT id,sum(v) OVER(ORDER BY id ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) FROM steps ORDER BY id;
```

**Predict.** In id order, list the v values from the first row through the current position. How many output rows should remain, compared with a single ungrouped SUM?

**Recorded rows**, transcribed from the first native result (the second heading is abbreviated here for reading):

| id | running sum |
|---:|---:|
| 1 | 1 |
| 2 | 3 |
| 3 | 6 |

The frames contain [1], [1,2], then [1,2,3]. OVER preserves the three input rows while adding a value to each. ROWS refers to positions in the window order, not insertion order or disk placement. The SELECT's final ORDER BY id independently specifies presentation.

## RANGE includes the current peer group

**Peers** tie on every expression in a window's ordering. For an unbounded-preceding RANGE frame ending at CURRENT ROW, the current row's peers are included. The next statement, line 2 of the same file on the same fixture, is:

```sql
SELECT id,sum(v) OVER(ORDER BY k RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW),rank() OVER(ORDER BY k),row_number() OVER(ORDER BY k,id) FROM steps ORDER BY id;
```

**Predict.** Which rows tie on k? Sum their v values together. Then calculate rank with its ties and row_number with its own tie-breaker.

Start with current id 1 and write down two sets of contributing ids, one for `ROWS` ordered by `id` and one for `RANGE` ordered by `k`. If the controls are available, select the current row and predict both sets before choosing Reveal. Follow the value paths inside each frame to its sum. Then try id 2 and see which frame endpoint had to move. You can trace the same paths in the figure below the recorded rows.

<!-- interactive:sqlite.window-frames.primary -->

**Recorded rows**, transcribed from the second native result; headings shortened here without changing cells:

| id | RANGE sum | rank | row number |
|---:|---:|---:|---:|
| 1 | 3 | 1 | 1 |
| 2 | 3 | 1 | 2 |
| 3 | 6 | 3 | 3 |

![ROWS ordered by id and RANGE ordered by k reach different endpoints at current id 1 and give sums 1 and 3. Both reach id 2 at current id 2 and id 3 at current id 3, giving sums 3 and 6.](figures/window-frames.svg)

*Follow each frame outline to its endpoint and then along the connector to its sum. The paths explain which values contribute to the recorded sums.*

In the RANGE window, both k=1 peers see v=1 and v=2 in their frames, so both sums are 3. The k=2 row's frame contains all three values and sums to 6. Peer inclusion does not collapse the two output rows.

Rank orders by k alone: the two peers share rank 1, and the next rank is 3 because two rows precede it. Row number uses its own ORDER BY k,id, whose distinct fixture ids break that window's ties. That extra id does not alter sum's or rank's ordering. The final ORDER BY id controls display and does not determine peer membership.

Why does the `RANGE` sum for id 1 already count id 2? Trace that early contribution using `k`, then ask whether changing just the final display order could remove it.

This comparison changes **both ordering and frame type**: ROWS/id versus RANGE/k. It is not an isolated measurement of ROWS against RANGE. As prediction-only reasoning from the documented peer rule, adding id to the RANGE ordering would split these fixture peers and change the frame membership. That query is not part of the executed source.

## Move the window into the filter

WHERE chooses input rows. A window calculates over the resulting rows. Lines 3–4 finish the window file:

```sql
SELECT column1 FROM (VALUES(1),(2)) WHERE row_number() OVER(ORDER BY column1)=1;
SELECT column1 FROM (VALUES(1),(2)) ORDER BY column1;
```

**Predict.** Will the first SELECT return one chosen row or report an invalid placement? Where do the next SELECT's rows come from, and what would a successful read establish after the error?

**Recorded diagnostic (stderr)**

```text
Parse error near line 7: misuse of window function row_number()
  SELECT column1 FROM (VALUES(1),(2)) WHERE row_number() OVER(ORDER BY column1)=
                              error here ---^
```

**Recorded rows from the following SELECT**, copied from the last stdout box:

```text
┌─────────┐
│ column1 │
├─────────┤
│ 1       │
│ 2       │
└─────────┘
```

SQLite permits a window call in the result list or ORDER BY. The call in WHERE is rejected. The next SELECT builds a fresh `VALUES(1),(2)` row source and orders its two rows by `column1`. The result shows that the same connection could execute another statement after the diagnostic. The two rows come entirely from the literals, so this read tells us nothing about the contents of the three-row `steps` fixture after the error.

To filter on a window result, consider calculating it in a named inner query and applying the filter in the outer query. That design is a reading exercise here. The file does not run a replacement query.

## Reasoning checkpoint

Trace current n=2 under n<3 and a current k=1 peer under RANGE. Why does the first produce a new row while the second includes existing rows? Identify the window sum/rank ordering, row-number ordering and final output ordering separately. Explain why changing final presentation alone cannot break rank ties, and why equal ordinary/recursive CTE results establish no identical physical plan.

## Replay and sources

Follow [Lesson 027](../lessons/027/README.md) and [Lesson 028](../lessons/028/README.md), using the [native startup guide](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). Each lesson has one complete numbered file on one fresh literal `:memory:` connection. Lesson 027 starts empty; Lesson 028 loads setup once before its two successful windows, placement error and recovery SELECT. The excerpt labels above identify exact lines for reading; replay the complete linked files in order, not fragments as separate sessions.

Both full-file interactive runs returned to the prompt and exited 1 after `.quit`; their separate batch runs also exited 1. `.bail off` let each run reach its final successful query. No manual recovery was required. CTE scope, window placement and storage-independent reasoning come from [WITH](https://www.sqlite.org/lang_with.html) and [window functions](https://www.sqlite.org/windowfunctions.html); observed rows retain the native version attribution above.

Next, [persistence, locking and WAL](11-persistence-locking-and-wal.md) introduces file-backed state and multiple connections. Its ownership gates and process schedules require a separate procedure; these memory results prove no durable commit or lock behavior.
