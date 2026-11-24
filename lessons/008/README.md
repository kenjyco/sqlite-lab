# Row sources, distinctness and limiting

The first two queries read the same three rows. Which keeps both copies of 2, and which returns only one row?

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:`. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

## [01-row-order-and-alias-scope.sql](01-row-order-and-alias-scope.sql)

Sorting returns 1, 2, 2. DISTINCT with the offset returns 2. LIMIT 0 succeeds with an empty result. Referencing the alias in the same projection fails name resolution. The final LIMIT 0 runs and returns zero rows.

Enable statement echo for this run. After the diagnostic, look for the final LIMIT 0 input and the returned prompt.

```text
.echo on
.read lessons/008/01-row-order-and-alias-scope.sql
```

## Keep the repeated row

```sql
SELECT column1 AS n FROM (VALUES(2),(1),(2)) ORDER BY n;
```

`VALUES` supplies the rows directly. SQLite names the input column `column1`. The result column gets the alias `n`, which `ORDER BY` uses to sort the output. Expect **1, 2, 2** as three rows under `n`. Both copies of 2 survive.

## Remove duplicates, then take a slice

After deduplicating and sorting, which row is second?

```sql
SELECT DISTINCT column1 AS n FROM (VALUES(2),(1),(2)) ORDER BY n LIMIT 1 OFFSET 1;
```

`DISTINCT` leaves one row per distinct projected value. In ascending order those rows are 1 and 2. The offset skips the first row and the limit keeps at most one of the rest. Expect a single row with **2**.

## Compare an empty slice with an out-of-scope name

```sql
SELECT column1 AS n FROM (VALUES(1)) LIMIT 0;
```

Expect **zero rows**. The source supplies a row, and the limit leaves an empty result. The file tests this input next.

```sql
SELECT column1 AS n, n+1 FROM (VALUES(1));
```

Expect a **no such column** diagnostic naming `n`. The input column is `column1`. The alias `n` can name an output column for `ORDER BY`, as in the first query. It is out of scope for the sibling expression `n+1` in this SELECT list.

The following query in the file checks recovery.

```sql
SELECT column1 AS n FROM (VALUES(1)) LIMIT 0;
```

Expect a successful empty result again.

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

[Goal 008](../../goals/008.md) · [Course chapter](../../course/03-rows-sets-and-joins.md) · [Lesson 009](../009/README.md)
