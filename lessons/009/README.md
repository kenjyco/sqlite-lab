# Compound query multiplicity

Three SELECTs each supply one row. Predict the number of rows when you combine them with `UNION ALL` and when you combine them with `UNION`.

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:`. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

## [01-compound-query-shapes.sql](01-compound-query-shapes.sql)

UNION ALL keeps both copies of 2. UNION removes the duplicate. A compound with unequal column counts fails preparation. The final ordered UNION ALL returns 1, 2, 2.

Run the whole file on the empty connection.

```text
.read lessons/009/01-compound-query-shapes.sql
```

## Combine every occurrence

```sql
SELECT 2 AS n UNION ALL SELECT 1 UNION ALL SELECT 2 ORDER BY n;
```

Expect **1, 2, 2** under `n`. `UNION ALL` keeps every occurrence from each SELECT. The final `ORDER BY` applies to the whole result and puts the 1 first.

## Combine distinct rows, remove rows, find shared rows

For each query, trace the rows after each operator before applying the final sort.

```sql
SELECT 2 AS n UNION SELECT 1 UNION SELECT 2 ORDER BY n;
SELECT 1 AS n UNION SELECT 2 EXCEPT SELECT 1 ORDER BY n;
SELECT 1 AS n INTERSECT SELECT 1 ORDER BY n;
```

- The first gives **1, 2**. `UNION` eliminates duplicate rows, so the third SELECT adds no new value.
- The second gives **2**. SQLite groups the operators from left to right. `UNION` combines 1 and 2, then `EXCEPT` removes the 1 found on its right.
- The third gives **1**. `INTERSECT` keeps the distinct rows shared by both inputs.

The set operators determine which rows survive. The final `ORDER BY` determines their output order.

## Try incompatible output columns

Count the columns on each side of the failing statement.

```sql
SELECT 1 UNION SELECT 1,2;
```

Expect a diagnostic saying the SELECTs have different numbers of result columns. SQLite requires each arm of the compound to supply the same number. The following query in the file checks recovery.

```sql
SELECT 2 AS n UNION ALL SELECT 1 UNION ALL SELECT 2 ORDER BY n;
```

Expect **1, 2, 2** again.

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

[Goal 009](../../goals/009.md) · [Course chapter](../../course/03-rows-sets-and-joins.md) · [Lesson 010](../010/README.md)
