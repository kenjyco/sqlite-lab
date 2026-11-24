# Ordering and filtering two rows

How can one table produce two rows, one row and zero rows?

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:`. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

## [01-order-and-filter.sql](01-order-and-filter.sql)

The insert lists beta first. Sorting by `n` returns alpha then beta. The filters return beta alone and then zero rows.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/002/setup.sql
.read lessons/002/01-order-and-filter.sql
```

## Put the labels in order

Which label should come first when you sort by `n`?

```sql
SELECT label FROM sample ORDER BY n;
```

`SELECT label` chooses the column you see. That choice is called *projection*. Both rows contribute a label. `ORDER BY n` puts the smaller number first, so expect **alpha, then beta**, even though beta was inserted first. A column can determine the order without appearing in the result. Without an explicit order, SQLite makes no promise about which label comes first.

## Keep numbers greater than one

The first query used both rows. Which label survives this new condition?

```sql
SELECT label FROM sample WHERE n > 1 ORDER BY n;
```

`WHERE` keeps each row for which the condition is true. Alpha has 1, and beta has 2. Only 2 is greater than 1, so expect **one row, beta**. The column and ordering rule are the same as before.

## Raise the threshold to two

Beta passed the last filter. Does its 2 pass this one?

```sql
SELECT label FROM sample WHERE n > 2 ORDER BY n;
```

Two equals the threshold. Neither row exceeds it, so expect **zero rows**. The query succeeds with an empty result. Both rows are still in the table. As a check, predict their order if you lower the threshold to 0.

## Try a rejected row

The setup declared `n INTEGER NOT NULL`. What happens if you try to add a label with a missing number? Enter this statement manually after the three queries.

```sql
INSERT INTO sample VALUES (NULL,'bad');
```

Expect SQLite to reject the insert because `n` requires a value. On the **same connection**, repeat the first query to see which rows survived.

```sql
SELECT label FROM sample ORDER BY n;
```

Expect **alpha, then beta** again. The filter selected zero rows from the table. The failed insert added zero rows to it.

At the returned prompt, enter `.quit` and wait for exit. The manual error exercise gives this session status 1. Closing the connection discards its memory database.

[Goal 002](../../goals/002.md) · [Course chapter](../../course/01-expressions-null-and-errors.md) · [Lesson 003](../003/README.md)
