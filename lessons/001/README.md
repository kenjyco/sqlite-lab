# One SQLite expression and its result

The two statements differ by one number. Which parts of the result will change?

From the course folder, inspect [the two statements](01-select-literals.sql)
and [qualify the shell and route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before launching. Choose safe typing or a separately confined non-safe
`.read` session. Keep that choice throughout.

Open one fresh `:memory:` connection without `-bail`. At the first `sqlite>`
prompt, enter these dot commands once, one line at a time.

```text
.mode box
.headers on
.nullvalue NULL
.bail off
.show
```

Check for box mode, headers on, NULL displayed as `NULL` and
`filename: :memory:`. The recorded build does not show the bail setting.
The corrected row and returned prompt after the typo will tell you
whether the shell kept accepting input.

The whole-file observations used Linux/ARM64 SQLite 3.49.2. Ordinary macOS replay remains unverified. [Recorded teaching and interpretation](../../course/01-expressions-null-and-errors.md)

## [01-select-literals.sql](01-select-literals.sql)

No fixture is needed. In safe mode, type both statements in order.
Only on the file-loading route, enter the following command instead.
Keep this connection open for the manual typo and correction.

```text
.read lessons/001/01-select-literals.sql
```

## Read the first statement

Check the first result from the file: one row containing `1` under `answer`. [Recorded display and explanation](../../course/01-expressions-null-and-errors.md#try-a-literal)

## Change one literal

Check the second result: one row containing `2` under the same heading. These two statements already ran in the file; continue with the manual exercise below. [Recorded comparison](../../course/01-expressions-null-and-errors.md#one-expression-one-row-one-name)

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

The separate whole-file batch exits 0 because it omits the manual error.
[Separate batch cases on Linux/ARM64 SQLite 3.49.2](../../OPERATORS-GUIDE.md#seven-separate-batch-cases)
used one process per case. Selecting `1 + 1` in a separate list-mode process also gave `2` under
`answer`. The typo ran in its own process and exited 1.

[Course chapter](../../course/01-expressions-null-and-errors.md) · [Lesson 002](../002/README.md)
