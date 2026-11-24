# One SQLite expression and its result

The two statements differ by one number. Which parts of the result will change?

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:`. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

## [01-select-literals.sql](01-select-literals.sql)

Predict the heading and both values. Each SELECT returns one row under `answer`, first 1 and then 2.

Run the whole file on the empty connection.

```text
.read lessons/001/01-select-literals.sql
```

## Read the first statement

```sql
SELECT 1 AS answer;
```

`SELECT` can evaluate a number without reading a table. It returns one row containing `1`. The words `AS answer` give the result column its name. Find the heading and the data row in the [recorded Chapter 01 display](../../course/01-expressions-null-and-errors.md).

## Change one literal

Before looking at the second result, predict the column name, the number of rows and the value in the row.

```sql
SELECT 2 AS answer;
```

The recorded Linux/ARM64 SQLite 3.49.2 session displayed one row under `answer` both times. Only the value changed, from `1` to `2`. Compare all three features if you repeat the example. [Recorded literal change](../../course/01-expressions-null-and-errors.md#one-expression-one-row-one-name)

## Make a typo and recover

After the numbered file returns, enter this typo by hand.

```sql
SELEC 1 AS answer;
```

The recorded shell reported a syntax error and returned to its prompt. At that prompt, correct the spelling.

```sql
SELECT 1 AS answer;
```

The corrected statement produced one row containing `1` in the same session. [Recorded diagnostic and recovery](../../course/01-expressions-null-and-errors.md#make-an-error-and-recover)

At the returned prompt, enter `.quit` and wait for exit. The manual error exercise gives this session status 1. Closing the connection discards its memory database.

[Goal 001](../../goals/001.md) · [Course chapter](../../course/01-expressions-null-and-errors.md) · [Lesson 002](../002/README.md)
