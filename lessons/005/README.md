# Scalar functions and fixed date inputs

What day follows February 28, 2020? Predict the results when you advance one day and two days, and predict the storage class of a date result.

Prerequisites: [Lesson 004](../004/README.md).

This exercise requires the built-in text and date functions. Confirm the valid leap-day results on the selected build.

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

## [01-scalar-functions-and-errors.sql](01-scalar-functions-and-errors.sql)

Run the whole file on the empty connection.

```text
.read lessons/005/01-scalar-functions-and-errors.sql
```

## Transform three pieces of text

Check the first result from the file: `3, lan, abc`. [Function explanation](../../course/01-expressions-null-and-errors.md#work-with-text)

## Walk across leap day

Check the next two results: `2020-02-29, text`, then `2020-03-01, 2020`. If either valid call reports a missing function, the complete file is unqualified on that build. Read the recorded results instead; do not install an extension for this exercise. [Date context](../../course/01-expressions-null-and-errors.md#functions-transform-values-availability-is-a-separate-question)

## Compare invalid input with a missing function

The rest of the file returns a one-cell NULL result for the invalid date, reports **no such function** for `missing_scalar`, then returns the one-cell NULL result again. These statements, including the deliberate failure and recovery, are inside the complete file. Enter no separate manual SQL. [Recorded diagnostic and readback](../../course/01-expressions-null-and-errors.md#give-the-date-function-a-different-input)

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 despite the successful final query. Closing the connection discards its memory database.

A separately qualified batch must also continue after the in-file error and check the final readback; the recorded whole-file batch exits 1. [Batch input requirements](../../OPERATORS-GUIDE.md#replay-a-fixed-memory-case)

[Course chapter](../../course/01-expressions-null-and-errors.md) · [Lesson 006](../006/README.md)
