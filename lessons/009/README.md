# Compound query multiplicity

Three SELECTs each supply one row. Predict the number of rows when you combine them with `UNION ALL` and when you combine them with `UNION`.

Prerequisites: [Lesson 008](../008/README.md).

From the clone root, inspect the source and choose one input route **before launching**: type the complete SQL with safe mode retained, or load the reviewed files with `.read` in confined non-safe mode. Qualify the chosen route using the [startup and file-input requirements](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt), then open a fresh `sqlite3` connection to literal `:memory:`. Never switch protection modes mid-session. At each new prompt enter:

```text
.mode box
.headers on
.nullvalue NULL
.bail off
.show
```

Check the settings and `filename: :memory:` at `.show`. No setup fixture is needed. Load the complete numbered file, or type all its statements in order without `.read`. The deliberate error and recovery are inside that file.

The whole-file observations used Linux/ARM64 SQLite 3.49.2. Ordinary macOS replay remains unverified. [Recorded teaching and interpretation](../../course/03-rows-sets-and-joins.md)

## [01-compound-query-shapes.sql](01-compound-query-shapes.sql)

Run the whole file on the empty connection.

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
