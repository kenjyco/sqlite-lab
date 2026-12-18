# Compound query multiplicity

Three SELECTs each supply one row. Predict the number of rows when you combine them with `UNION ALL` and when you combine them with `UNION`.

Prerequisites: [Lesson 008](../008/README.md).

From the course folder, [qualify one input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before starting. Type reviewed SQL in safe mode, or use the literal `.read`
commands below in a separately confined non-safe shell. Stay on that route.

Start a fresh `:memory:` connection without `-bail`.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off` directly.
Use `.show` to check the display and `filename: :memory:`.

No fixture is needed. The numbered file includes the deliberate error and recovery. After the error, check the final UNION ALL result and the returned prompt.

The whole-file observations used Linux/ARM64 SQLite 3.49.2. Ordinary macOS replay remains unverified. [Recorded teaching and interpretation](../../course/03-rows-sets-and-joins.md)

## [01-compound-query-shapes.sql](01-compound-query-shapes.sql)

Run the whole file on the empty connection. Type all statements in order,
or use this command only on the file-loading route.

```text
.read lessons/009/01-compound-query-shapes.sql
```

## Combine every occurrence

Check the first result from the file: `1, 2, 2` as three rows under `n`. [Compound-query explanation](../../course/03-rows-sets-and-joins.md#combine-results-from-several-selects)

## Combine distinct rows, remove rows, find shared rows

Check the next three results in order: `1, 2`; then `2`; then `1`. [Recorded set comparisons](../../course/03-rows-sets-and-joins.md#remove-rows-or-find-rows-in-common)

## Try incompatible output columns

The file next reports that the SELECTs on the sides of UNION have different numbers of result columns. Its final ordered UNION ALL returns `1, 2, 2` again. The error and recovery are inside the complete file; enter no separate manual SQL. [Diagnostic and recovery](../../course/03-rows-sets-and-joins.md#check-the-shape-of-each-arm)

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 despite the successful final query. Closing the connection discards its memory database.

A separately qualified batch must also continue after the in-file error and check the final readback; the recorded whole-file batch exits 1. [Batch input requirements](../../OPERATORS-GUIDE.md#replay-a-fixed-memory-case)

[Course chapter](../../course/03-rows-sets-and-joins.md) · [Lesson 010](../010/README.md)
