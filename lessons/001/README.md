# One SQLite expression and its result

The two statements differ by one number. Which parts of the result will change?

From the clone root, inspect the source and choose one input route **before launching**: type the complete SQL with safe mode retained, or load the reviewed files with `.read` in confined non-safe mode. Qualify the chosen route using the [startup and file-input requirements](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt), then open a fresh `sqlite3` connection to literal `:memory:`. Never switch protection modes mid-session. At each new prompt enter:

```text
.mode box
.headers on
.nullvalue NULL
.bail off
.show
```

Check the settings and `filename: :memory:` at `.show`. No setup fixture is needed. Load the complete numbered file, or type all its statements in order without `.read`. Continue with the marked manual exercise on the same handle.

The whole-file observations used Linux/ARM64 SQLite 3.49.2. Ordinary macOS replay remains unverified. [Recorded teaching and interpretation](../../course/01-expressions-null-and-errors.md)

## [01-select-literals.sql](01-select-literals.sql)

Run the whole file on the empty connection.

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

The separate positive whole-file batch exits 0; its input omits the manual error exercise. Running each original case in its own batch process remains unverified.

[Course chapter](../../course/01-expressions-null-and-errors.md) · [Lesson 002](../002/README.md)
