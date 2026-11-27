# Arithmetic and explicit conversion

What will change when you write the divisor as `2.0` instead of `2`? Predict both the quotient and its storage class.

Prerequisites: [Lesson 003](../003/README.md).

From the clone root, inspect the source and choose one input route **before launching**: type the complete SQL with safe mode retained, or load the reviewed files with `.read` in confined non-safe mode. Qualify the chosen route using the [startup and file-input requirements](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt), then open a fresh `sqlite3` connection to literal `:memory:`. Never switch protection modes mid-session. At each new prompt enter:

```text
.mode box
.headers on
.nullvalue NULL
.bail off
.show
```

Check the settings and `filename: :memory:` at `.show`. No setup fixture is needed. Load the complete numbered file, or type all its statements in order without `.read`. The deliberate error and recovery are inside that file.

The whole-file observations used Linux/ARM64 SQLite 3.49.2. Ordinary macOS replay remains unverified. [Recorded teaching and interpretation](../../course/01-expressions-null-and-errors.md)

## [01-arithmetic-and-overflow.sql](01-arithmetic-and-overflow.sql)

Run the whole file on the empty connection.

```text
.read lessons/004/01-arithmetic-and-overflow.sql
```

## Divide integers and cast text

Check the first result from the file: `2, integer, 12`. [Conversion explanation](../../course/01-expressions-null-and-errors.md#convert-text-to-an-integer)

## Change one operand to real

Check the second result: `2.5, real, real`. [Recorded arithmetic boundary](../../course/01-expressions-null-and-errors.md#step-past-the-integer-range)

## Compare a NULL cell with an overflow error

The rest of the file returns `NULL, 0`, reports **integer overflow** from `abs(-9223372036854775808)`, then returns `NULL, 0` again. The intentional error and recovery are both inside the complete file; enter no separate manual SQL. Check the final row before accepting the run. [Diagnostic and recovery](../../course/01-expressions-null-and-errors.md#take-an-absolute-value)

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 despite the successful final query. Closing the connection discards its memory database.

A separately qualified batch must also continue after the in-file error and check the final readback; the recorded whole-file batch exits 1. [Batch input requirements](../../OPERATORS-GUIDE.md#replay-a-fixed-memory-case)

[Course chapter](../../course/01-expressions-null-and-errors.md) · [Lesson 005](../005/README.md)
