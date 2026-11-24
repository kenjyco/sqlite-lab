# Scalar and correlated subqueries

One bin has two values and the other is empty. Predict what the empty bin contributes when you ask whether it has contents, then when you ask for its smallest value.

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:`. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

## [01-scalar-subquery-shapes.sql](01-scalar-subquery-shapes.sql)

EXISTS returns 1 for bin 1 and 0 for bin 2. The ordered correlated scalar returns 4 and NULL, respectively. A two-column scalar subquery fails preparation. The final one-column scalar returns 4.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/011/setup.sql
.read lessons/011/01-scalar-subquery-shapes.sql
```

## Ask whether each bin contains anything

```sql
SELECT id,EXISTS(SELECT 1 FROM contents WHERE bin=bins.id) FROM bins ORDER BY id;
```

Expect **(1, 1)** and **(2, 0)**. The inner query refers to the outer `bins.id`, so its answer depends on which bin the outer query is considering. That reference makes it a *correlated subquery*. `EXISTS` returns 1 if there is any inner row and 0 otherwise. The two matches in bin 1 still give one existence flag.

## Choose one value per bin

Bin 1 received 9 first. Which value wins under the inner ordering?

```sql
SELECT id,(SELECT value FROM contents WHERE bin=bins.id ORDER BY value LIMIT 1) FROM bins ORDER BY id;
```

Expect **(1, 4)** and **(2, NULL)**. The inner sort puts 4 before 9 and its limit takes the first row. An empty scalar subquery supplies NULL, so bin 2 still appears in the outer result. The outer sort orders bins by their ids.

## Try multiple rows, then multiple columns

This inner query has two rows and no explicit limit. What value can the scalar expression supply?

```sql
SELECT (SELECT value FROM contents ORDER BY value);
```

Expect one cell with **4**. SQLite uses the first row of a scalar subquery. The explicit ordering makes the choice predictable here.

The file next tests this statement.

```sql
SELECT (SELECT bin,value FROM contents);
```

Expect a diagnostic that the subquery returns two columns where one is required. The expression needs a single column to supply its scalar value. The following query in the file checks recovery.

```sql
SELECT (SELECT value FROM contents ORDER BY value);
```

Expect **4** again.

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

[Goal 011](../../goals/011.md) · [Course chapter](../../course/04-subqueries-and-aggregation.md) · [Lesson 012](../012/README.md)
