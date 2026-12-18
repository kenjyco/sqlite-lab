# Ordering and filtering two rows

How can one table produce two rows, one row and zero rows?

Prerequisites: [Lesson 001](../001/README.md).

From the course folder, [qualify one input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before starting. Type reviewed SQL in safe mode, or use the literal `.read`
commands below in a separately confined non-safe shell. Stay on that route.

Start a fresh `:memory:` connection without `-bail`.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off` directly.
Use `.show` to check the display and `filename: :memory:`.

Load setup once and keep the same connection for all three queries,
the manual insert and the recovery check.

The whole-file observations used Linux/ARM64 SQLite 3.49.2. Ordinary macOS replay remains unverified. [Recorded teaching and interpretation](../../course/01-expressions-null-and-errors.md)

## [01-order-and-filter.sql](01-order-and-filter.sql)

On the qualified `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/002/setup.sql
```

Wait for the prompt to return and check that there was no unexpected diagnostic or result. The setup creates the table and inserts the rows without displaying a result. If setup did not succeed, stop here. Only after successful setup, run the whole numbered file on the same connection.

```text
.read lessons/002/01-order-and-filter.sql
```

On the safe typing route, type the complete fixture SQL without `.read` and make the same prompt and output check. Only after successful setup, type the complete numbered file's SQL on the same connection without `.read`.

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

The separate whole-file batch exits 0 because it omits the manual error.
[Separate batch cases on Linux/ARM64 SQLite 3.49.2](../../OPERATORS-GUIDE.md#seven-separate-batch-cases)
used one process per case. The separate list-mode run of the zero-row query printed nothing,
even with headers enabled, and exited 0. The rejected insert ran in its
own process and exited 1.

[Course chapter](../../course/01-expressions-null-and-errors.md) · [Lesson 003](../003/README.md)
