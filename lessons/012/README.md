# Aggregation and group boundaries

Group `b` has a row, but its reading is NULL. What will each count report, and how will `sum` and `total` describe that group?

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:`. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

## [01-groups-and-aggregate-scope.sql](01-groups-and-aggregate-scope.sql)

Group a has three rows and two non-NULL readings summing to 2. Group b has one row, zero non-NULL readings, NULL sum and total 0.0. An aggregate in WHERE fails. Both grouped summaries follow the diagnostic. The bare label for a can come from any row in a.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/012/setup.sql
.read lessons/012/01-groups-and-aggregate-scope.sql
```

## Summarize each group

```sql
SELECT g,count(*),count(x),sum(x),total(x) FROM readings GROUP BY g ORDER BY g;
```

Expect these two rows, in group order.

| g | count(*) | count(x) | sum(x) | total(x) |
|---|---:|---:|---:|---:|
| a | 3 | 2 | 2 | 2.0 |
| b | 1 | 0 | NULL | 0.0 |

`count(*)` counts all rows. `count(x)` counts non-NULL values, including both occurrences of 1. Both sums ignore NULL inputs. For group `b`, `sum` returns NULL and `total` returns real zero because there are no non-NULL readings.

## Filter groups, filter rows, then look at a bare column

Predict what survives when you filter groups by their count and when you filter the input down to zero rows. In the last query, see whether you can predict the label as well as the count.

```sql
SELECT g,sum(x) FROM readings GROUP BY g HAVING count(x)>0 ORDER BY g;
SELECT count(*),sum(x) FROM readings WHERE 0;
SELECT g,label,count(*) FROM readings GROUP BY g ORDER BY g;
```

- The first query returns **(a, 2)**. `HAVING` filters the summaries after grouping. Group `b` has no non-NULL reading, so it is excluded.
- The second returns **(0, NULL)** in one row. `WHERE 0` discards every input row, and the ungrouped aggregate still produces one summary. With `GROUP BY g` and the same empty input, there would be no groups and therefore zero output rows.
- The third returns counts of **3** and **1** for `a` and `b`. The `label` column is neither grouped nor aggregated. SQLite can return `first`, `middle` or `last` for `a`, and `only` is the sole choice for `b`. `ORDER BY g` sorts the group summaries and leaves the label choice unspecified.

## Use an aggregate where SQLite expects a row condition

The file next tests this statement.

```sql
SELECT x FROM readings WHERE sum(x)>0;
```

Expect an **aggregate misuse** diagnostic naming `sum`. This `WHERE` filters individual input rows, while `sum(x)` needs the rows that survive that filter. The earlier `HAVING` query evaluates its aggregate condition on each group.

The following query in the file checks recovery.

```sql
SELECT g,count(*),count(x),sum(x),total(x) FROM readings GROUP BY g ORDER BY g;
```

Expect the two group summaries from the first table again.

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

[Goal 012](../../goals/012.md) · [Course chapter](../../course/04-subqueries-and-aggregation.md) · [Lesson 013](../013/README.md)
