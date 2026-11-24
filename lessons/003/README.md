# NULL and three-valued predicates

How does a row containing NULL look different from a query that returns zero rows?

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:`. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

## [01-null-predicates.sql](01-null-predicates.sql)

Compare a displayed NULL with a false predicate. The first row is `NULL, 1, NULL, 0`. The final filter returns zero rows.

Run the whole file on the empty connection.

```text
.read lessons/003/01-null-predicates.sql
```

## Compare NULL with itself

Which of these expressions can SQLite decide even when an operand is NULL?

```sql
SELECT NULL=NULL, NULL IS NULL, 1 AND NULL, 0 AND NULL;
```

Expect one row with four cells, in order **NULL, 1, NULL, 0**. Equality with NULL gives an unknown result. `IS NULL` tests directly for a NULL value and returns 1 here. For `AND`, the 1 means the answer still depends on the unknown operand. A 0 already makes the conjunction false.

## Ask whether 2 is absent from a list

Can SQLite establish that 2 differs from both list members?

```sql
SELECT 2 NOT IN (1,NULL), coalesce(NULL,7), CASE WHEN NULL THEN 1 ELSE 9 END;
```

Expect **NULL, 7, 9**. The comparison with 1 establishes a difference, while the comparison with NULL is unknown. If you use `NOT IN (1,NULL)` as a `WHERE` filter, a match gives false and a nonmatch leaves the condition unknown. Neither qualifies.

The two expressions on the right show ways to handle NULL. `coalesce` returns the first non-NULL argument. `CASE WHEN` takes the branch whose condition is true. Here it falls through to `ELSE`.

## Replace the unknowns with known values

Predict which cells change. In the list, 3 takes the place of NULL.

```sql
SELECT 1=1, 1 IS NULL, 1 AND 1, 0 AND 1;
SELECT 2 NOT IN (1,3);
```

Expect **1, 0, 1, 0**, then **1**. With two known nonmatching list members, SQLite can establish that 2 is absent.

## Distinguish zero rows from a missing name

Will SQLite return a row containing NULL or skip the row altogether?

```sql
SELECT 8 WHERE NULL;
```

Expect **zero rows**. `WHERE` keeps a row only when its condition is true. Here the query succeeds and the shell returns to the prompt without displaying a data row.

Now enter this statement by hand.

```sql
SELECT missing_column;
```

Expect a diagnostic naming `missing_column`. The statement uses valid SQL syntax, but SQLite cannot resolve the name. At the next prompt on the **same connection**, repeat the working filter.

```sql
SELECT 8 WHERE NULL;
```

Expect a successful empty result again. Compare the NULL cell in the first query, the empty result here, and the diagnostic from the unresolved name.

At the returned prompt, enter `.quit` and wait for exit. The manual error exercise gives this session status 1. Closing the connection discards its memory database.

[Goal 003](../../goals/003.md) · [Course chapter](../../course/01-expressions-null-and-errors.md) · [Lesson 004](../004/README.md)
