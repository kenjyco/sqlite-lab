# Scalar functions and fixed date inputs

What day follows February 28, 2020? Predict the results when you advance one day and two days, and predict the storage class of a date result.

Prerequisites: [Lesson 004](../004/README.md).

This exercise requires the built-in text and date functions. Confirm the valid leap-day results on the selected build.

From the course folder, [qualify one input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before starting. Type reviewed SQL in safe mode, or use the literal `.read`
commands below in a separately confined non-safe shell. Stay on that route.

Start a fresh `:memory:` connection without `-bail`.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off` directly.
Use `.show` to check the display and `filename: :memory:`.

No fixture is needed. The numbered file includes the deliberate error and recovery. After the error, check the one-cell NULL result and the returned prompt.

The whole-file observations used Linux/ARM64 SQLite 3.49.2. Ordinary macOS replay remains unverified. [Recorded teaching and interpretation](../../course/01-expressions-null-and-errors.md)

## [01-scalar-functions-and-errors.sql](01-scalar-functions-and-errors.sql)

Run the whole file on the empty connection. Type all statements in order,
or use this command only on the file-loading route.

```text
.read lessons/005/01-scalar-functions-and-errors.sql
```

## Transform three pieces of text

Check the first result from the file: `3, lan, abc`. [Function explanation](../../course/01-expressions-null-and-errors.md#work-with-text)

## Walk across leap day

Check that the next two rows are `2020-02-29, text` and `2020-03-01, 2020`, in that order. In the first row, the date advances by one day and `typeof(date('2020-02-28'))` reports `text` for the unshifted date result. In the second row, the date advances by two days and `strftime('%Y','2020-02-28')` formats the original date’s year as text. If either valid call reports a missing function, the complete file is unqualified on that build. Read the recorded results instead; do not install an extension for this exercise. [Date context](../../course/01-expressions-null-and-errors.md#functions-transform-values-availability-is-a-separate-question)

## Compare invalid input with a missing function

The rest of the file returns a one-cell NULL result for the invalid date, reports **no such function** for `missing_scalar`, then returns the one-cell NULL result again. These statements, including the deliberate failure and recovery, are inside the complete file. Enter no separate manual SQL. [Recorded diagnostic and readback](../../course/01-expressions-null-and-errors.md#give-the-date-function-a-different-input)

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 despite the successful final query. Closing the connection discards its memory database.

A separately qualified batch must also continue after the in-file error and check the final readback; the recorded whole-file batch exits 1. [Batch input requirements](../../OPERATORS-GUIDE.md#replay-a-fixed-memory-case)

[Course chapter](../../course/01-expressions-null-and-errors.md) · [Lesson 006](../006/README.md)
