# Arithmetic and explicit conversion

What will change when you write the divisor as `2.0` instead of `2`? Predict both the quotient and its storage class.

Prerequisites: [Lesson 003](../003/README.md).

From the course folder, [qualify one input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before starting. Type reviewed SQL in safe mode, or use the literal `.read`
commands below in a separately confined non-safe shell. Stay on that route.

Start a fresh `:memory:` connection without `-bail`.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off` directly.
Use `.show` to check the display and `filename: :memory:`.

No fixture is needed. The numbered file includes the deliberate error and recovery. After the error, check the final row and the returned prompt.

The whole-file observations used Linux/ARM64 SQLite 3.49.2. Ordinary macOS replay remains unverified. [Recorded teaching and interpretation](../../course/01-expressions-null-and-errors.md)

## [01-arithmetic-and-overflow.sql](01-arithmetic-and-overflow.sql)

Run the whole file on the empty connection. Type all statements in order,
or use this command only on the file-loading route.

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
