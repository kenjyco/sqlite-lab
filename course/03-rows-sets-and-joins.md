# 03 — Rows, sets and joins

[Course index](README.md) · [Previous chapter](02-storage-affinity-and-comparison.md) · [Next chapter](04-subqueries-and-aggregation.md)

A table can store a row once and a query can return it several times, once for each match in another table. A query can also start with several rows and return none. To account for a result, first ask where its **input rows** come from. A stored table is one possible source. SQL can also supply rows directly or form pairs from two sources.

**Projection** chooses the values to show in each result row. A filter keeps rows whose condition is true. Two input rows can yield identical projected rows, so it matters whether a query keeps repeated occurrences. An explicit `ORDER BY` gives you a rule for reading the result in order. These are ways to reason about the answer. SQLite can choose its own physical order for the work. [How SQLite processes a SELECT](https://www.sqlite.org/lang_select.html#simple_select_processing)

## Count rows from a written list

The [Lesson 008 file](../lessons/008/01-row-order-and-alias-scope.sql) starts with an empty in-memory database. In its first query, each parenthesized value in `VALUES` supplies a row. SQLite gives the input column the name `column1`. The name after `AS` labels the projected column. Here `ORDER BY` uses that result name for sorting.

```sql
SELECT column1 AS n FROM (VALUES(2),(1),(2)) ORDER BY n;
```

**Predict.** What heading will appear? Count the data rows you expect under it and put them in display order.

**Recorded observation**

```text
┌───┐
│ n │
├───┤
│ 1 │
│ 2 │
│ 2 │
└───┘
```

There are three rows under `n`. Sorting moves the 1 ahead of the two occurrences of 2. Each occurrence still contributes a row. Without an applicable `ORDER BY`, the written order of the values gives no guarantee about the display.

### Take a slice

`DISTINCT` keeps one copy of each distinct projected row. For an ordered result, `OFFSET` tells you how many rows to skip from the beginning and `LIMIT` caps how many to take.

```sql
SELECT DISTINCT column1 AS n FROM (VALUES(2),(1),(2)) ORDER BY n LIMIT 1 OFFSET 1;
```

**Predict.** Cross out the repeat in your first result. After you skip one row, which row can the query still return?

**Recorded observation**

```text
┌───┐
│ n │
├───┤
│ 2 │
└───┘
```

The distinct rows in order are 1 and 2. The offset skips 1, leaving 2 for the one-row slice. This source changes both duplicate handling and the slice. Counting the rows at each step explains why this box is shorter.

### Check the slice and the name

The last three statements share the connection. The first and third take a slice of a one-row source. The middle query tries to use its output name inside a second expression in the same list. The shell command `.echo on` makes the statements visible as the shell reads the file.

```sql
SELECT column1 AS n FROM (VALUES(1)) LIMIT 0;
SELECT column1 AS n, n+1 FROM (VALUES(1));
SELECT column1 AS n FROM (VALUES(1)) LIMIT 0;
```

**Predict.** For each statement, ask whether SQLite can resolve its names and, if it can, how many rows it returns. Does an alias available to `ORDER BY` also supply an input to its sibling expression?

**Recorded observation**

```text
SELECT column1 AS n FROM (VALUES(1)) LIMIT 0;
SELECT column1 AS n, n+1 FROM (VALUES(1));
Parse error near line 4: no such column: n
  SELECT column1 AS n, n+1 FROM (VALUES(1));
                       ^--- error here
SELECT column1 AS n FROM (VALUES(1)) LIMIT 0;
sqlite>
```

After the first echoed statement comes the next statement, with no box in between. The source supplied one row and the limit allowed zero. The middle statement failed while SQLite was looking up `n` in `n+1`. The source supplies only `column1`. Naming a result expression does not assign a variable for the next expression. After the caret, you can see the final query run and the prompt return with no intervening box. That is a second successful empty result on this connection.

## Combine results from several SELECTs

A **compound query** combines the rows of two or more SELECTs. Think of each SELECT as an arm supplying rows of its own. `UNION ALL` collects every occurrence. `UNION` keeps one copy of each distinct result row. In the [Lesson 009 file](../lessons/009/01-compound-query-shapes.sql), the first two statements give you the same inputs to compare on a fresh connection. [Compound SELECT statements](https://www.sqlite.org/lang_select.html#compound_select_statements)

```sql
SELECT 2 AS n UNION ALL SELECT 1 UNION ALL SELECT 2 ORDER BY n;
SELECT 2 AS n UNION SELECT 1 UNION SELECT 2 ORDER BY n;
```

**Predict.** Trace the 2 supplied by the last arm. For each query, count the rows and then apply the final ordering.

**Recorded observation**

```text
┌───┐
│ n │
├───┤
│ 1 │
│ 2 │
│ 2 │
└───┘
┌───┐
│ n │
├───┤
│ 1 │
│ 2 │
└───┘
```

The first box includes both occurrences of 2. In the second, the last arm supplies a row already represented in the result. The final `ORDER BY n` sorts the entire compound in each case. It tells you nothing about the order SQLite visited the arms. In Lesson 008, `DISTINCT` acted on the projection of one SELECT. Here the operator determines how rows from separate SELECTs combine.

### Remove rows or find rows in common

`EXCEPT` keeps distinct left-side rows absent from the right. `INTERSECT` keeps distinct rows present on both sides. SQLite groups a chain of compound operators from left to right. In these examples every arm supplies an integer. For duplicate comparisons in compound SELECTs, SQLite applies no affinity transformations to the values. [Compound comparison rules](https://www.sqlite.org/lang_select.html#compound_select_statements)

```sql
SELECT 1 AS n UNION SELECT 2 EXCEPT SELECT 1 ORDER BY n;
SELECT 1 AS n INTERSECT SELECT 1 ORDER BY n;
```

**Predict.** In the first query, which rows are available on the left when you reach `EXCEPT`? In the second, which row do both arms supply?

**Recorded observation**

```text
┌───┐
│ n │
├───┤
│ 2 │
└───┘
┌───┐
│ n │
├───┤
│ 1 │
└───┘
```

The `UNION` supplies 1 and 2. Removing the 1 found on the right of `EXCEPT` leaves 2. In the next query both arms supply 1, so the intersection contains 1. Membership determines what can appear in each box. Ordering only arranges the surviving rows.

### Check the shape of each arm

A compound result has a fixed number of columns. Compare the widths of the two arms in the next statement. Then read the final statement in the file.

```sql
SELECT 1 UNION SELECT 1,2;
SELECT 2 AS n UNION ALL SELECT 1 UNION ALL SELECT 2 ORDER BY n;
```

**Predict.** Can SQLite prepare the first compound? If the shell continues with the second, what should appear under `n`?

**Recorded observation**

```text
Parse error near line 5: SELECTs to the left and right of UNION do not have the same number of result columns
┌───┐
│ n │
├───┤
│ 1 │
│ 2 │
│ 2 │
└───┘
```

The first arm of the failing statement supplied one column and the second supplied two. SQLite could not form a result of that shape. The last statement repeated the ordered `UNION ALL` on the same connection and returned all three rows.

## Match rows across two tables

Compounds combine results vertically. A **join** pairs rows from its inputs so one result row can draw columns from both. Lesson 010 starts on a fresh connection with its own [whole fixture](../lessons/010/setup.sql), loaded once.

```sql
CREATE TABLE colors(id INTEGER, name TEXT);
CREATE TABLE tags(id INTEGER, flag INTEGER);
INSERT INTO colors VALUES(1,'red'),(2,'blue');
INSERT INTO tags VALUES(1,1);
```

There are two colors, red with id 1 and blue with id 2. The only tag has id 1 and flag 1. The [numbered join file](../lessons/010/01-join-predicates.sql) starts with an inner join. The aliases `c` and `t` let you name the source of each column. Each pair for which `ON` is true contributes a row.

```sql
SELECT c.id,c.name,t.flag FROM colors AS c JOIN tags AS t ON t.id=c.id ORDER BY c.id;
```

**Predict.** Try each color against the tag. How many pairs satisfy the condition, and which table supplies each of the three displayed values?

**Recorded observation**

```text
┌────┬──────┬──────┐
│ id │ name │ flag │
├────┼──────┼──────┤
│ 1  │ red  │ 1    │
└────┴──────┴──────┘
```

Red supplies its id and name, and its matching tag supplies the flag. Blue has no matching tag. The count follows from matching pairs. If a second tag matched red, it would make another pair even with the same color. That is a prediction about a changed fixture.

### Decide what counts as a match and what passes a filter

A `LEFT JOIN` first accounts for the matches allowed by `ON`. For a left row with no match it supplies one row with NULL in the right-side columns. A `WHERE` condition then applies to the joined rows. Recall from Chapter 01 that equality with NULL is unknown and a filter keeps only true conditions. [Join and WHERE processing](https://www.sqlite.org/lang_select.html#whereclause)

```sql
SELECT c.id,t.flag FROM colors AS c LEFT JOIN tags AS t ON t.id=c.id AND t.flag=1 ORDER BY c.id;
SELECT c.id,t.flag FROM colors AS c LEFT JOIN tags AS t ON t.id=c.id WHERE t.flag=1 ORDER BY c.id;
```

**Predict.** Follow blue through each query. Where does the query test the flag, and what value is available when it does? Count the rows in each result.

Start by comparing blue’s `c.id = 2` with the only stored tag’s `t.id = 1`. Treat them as a candidate pair and apply each query’s `ON` condition.

If the controls are available, start with **In ON** and answer **Will blue reach the result?** Your first prediction draws the candidate pairs. Follow both dashed links to the stored tag. Use **Next** to test for matches and trace the remaining stages. **Back** lets you revisit even the stored rows. You can revise your prediction at any step and check it at the ordered result.

Switch **Flag condition** to **In WHERE** to start again with the same rows and a fresh prediction. **Reset** returns to **In ON**.

Without the controls, sketch blue’s path in each query and check it against the figure below.

<!-- interactive:sqlite.outer-join.primary -->

**Recorded observation**

```text
┌────┬──────┐
│ id │ flag │
├────┼──────┤
│ 1  │ 1    │
│ 2  │ NULL │
└────┴──────┘
┌────┬──────┐
│ id │ flag │
├────┼──────┤
│ 1  │ 1    │
└────┴──────┘
```

![Red and blue are candidates for the same stored tag. Both ON tests match red. Each left join then supplies tag NULLs for blue. The WHERE filter tests the generated flag and stops blue.](figures/outer-join.svg)

*Find blue’s two dashed cells in each branch. Follow blue’s row to the ordered result in the first query. In the second, trace the dashed `t.flag` cell to the test marked unknown.*

In the first box, the condition on the flag helped decide which tags could match. Blue had no partner, so the join supplied its id with a NULL flag. You can tell where that NULL came from by checking the fixture. The only stored flag is 1. The join supplies NULL for both `t.id` and `t.flag` on the blue row. The projection shows only `c.id` and `t.flag`, so the generated `t.id` is out of view.

In the second query the id match still leaves blue without a tag. This time the joined row must also pass `WHERE t.flag=1`. Its NULL flag makes the test unknown, so only red reaches the display. Both queries read the same tables. Moving one condition changed which result rows survived. The arrows explain the logical result without showing how the engine physically runs either query.

**Try the reasoning again.** If you also displayed `t.id` in the first query, what would appear beside blue’s `c.id` of 2? Which stage supplies that value?

### Name the column you want

The three statements in the numbered file have finished. At the returned prompt the learner entered this query **by hand**, on the connection that still held both tables.

```sql
SELECT id FROM colors JOIN tags ON colors.id=tags.id;
```

**Predict.** Both ids appear in the match condition. Can SQLite tell which one the bare `id` in the SELECT list names?

**Recorded observation**

```text
Parse error: ambiguous column name: id
  SELECT id FROM colors JOIN tags ON colors.id=tags.id;
         ^--- error here
```

The equality requires the two values to match. It still leaves two input columns named `id`, and the caret points at the unqualified reference in the projection. For recovery the learner manually repeated the first inner join from the file.

```sql
SELECT c.id,c.name,t.flag FROM colors AS c JOIN tags AS t ON t.id=c.id ORDER BY c.id;
```

**Predict.** Which input does each output expression now name? What result should the same fixture give you?

**Recorded observation**

```text
┌────┬──────┬──────┐
│ id │ name │ flag │
├────┼──────┼──────┤
│ 1  │ red  │ 1    │
└────┴──────┴──────┘
```

The qualified query again returned the red pair. It also restored the original three-column projection, so it does more than add a qualifier to the failing query.

## Replay and source trail

These are excerpts from whole-file loads and the two manual entries on the qualified Linux/ARM64 SQLite 3.49.2 shell. Each lesson uses its own fresh, confined non-safe `:memory:` process, box mode, headers, visible NULL and `.bail off`. The lesson READMEs give the operating sequence. [Native startup guide](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

- [Lesson 008](../lessons/008/README.md) enables echo before loading its file. [Lesson 009](../lessons/009/README.md) loads its compound queries without a fixture. Each file includes its deliberate failure and the statement that follows. Both interactive shells exited 1 after `.quit`, and the separate whole-file batch runs also exited 1.
- [Lesson 010](../lessons/010/README.md) loads the colors/tags fixture before the three joins. Its separate batch process ran the fixture and file and exited 0. The interactive session also included the two manual queries. It exited 1 after `.quit` despite the successful recovery.

You can account for every row a join produces. What if you need only to know whether any partner exists, or want one count for a whole group of matches? Continue to [Subqueries and aggregation](04-subqueries-and-aggregation.md).
