# Ordering and filtering two rows

How can one table produce two rows, one row and zero rows?

Prerequisites: [Lesson 001](../001/README.md).

From the clone root, inspect the source and choose one input route **before launching**: type the complete SQL with safe mode retained, or load the reviewed files with `.read` in confined non-safe mode. Qualify the chosen route using the [startup and file-input requirements](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt), then open a fresh `sqlite3` connection to literal `:memory:`. Never switch protection modes mid-session. At each new prompt enter:

```text
.mode box
.headers on
.nullvalue NULL
.bail off
.show
```

Check the settings and `filename: :memory:` at `.show`. Load setup once, then the complete numbered file on this handle. For typing, enter the same fixture and file SQL in that order; omit `.read`. Continue with the marked manual exercise on the same handle.

The whole-file observations used Linux/ARM64 SQLite 3.49.2. Ordinary macOS replay remains unverified. [Recorded teaching and interpretation](../../course/01-expressions-null-and-errors.md)

## [01-order-and-filter.sql](01-order-and-filter.sql)

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/002/setup.sql
.read lessons/002/01-order-and-filter.sql
```

## Put the labels in order

Check the first result from the file: `alpha`, then `beta`, under `label`. [Projection and order](../../course/01-expressions-null-and-errors.md#choose-what-to-show-and-how-to-sort-it)

## Keep numbers greater than one

Check the second result: one row, `beta`. [Recorded filter](../../course/01-expressions-null-and-errors.md#filter-the-rows)

## Raise the threshold to two

Check the third result: zero rows, with no box before the returned prompt. All three queries have now run; continue below without reloading the fixture. [Recorded empty result](../../course/01-expressions-null-and-errors.md#raise-the-threshold)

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

The separate positive whole-file batch exits 0; its input omits the manual error exercise. Running each original case in its own batch process remains unverified.

[Course chapter](../../course/01-expressions-null-and-errors.md) · [Lesson 003](../003/README.md)
