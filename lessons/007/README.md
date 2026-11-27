# Affinity in comparisons and collations

In [Lesson 006](../006/README.md), affinity could change a value as it entered a column. What changes when you put a plus sign in front of `n` in a comparison?

Prerequisites: [Lesson 006](../006/README.md), [Lesson 003](../003/README.md).

From the clone root, inspect the source and choose one input route **before launching**: type the complete SQL with safe mode retained, or load the reviewed files with `.read` in confined non-safe mode. Qualify the chosen route using the [startup and file-input requirements](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt), then open a fresh `sqlite3` connection to literal `:memory:`. Never switch protection modes mid-session. At each new prompt enter:

```text
.mode box
.headers on
.nullvalue NULL
.bail off
.show
```

Check the settings and `filename: :memory:` at `.show`. No setup fixture is needed. Load the complete numbered file, or type all its statements in order without `.read`. The deliberate error and recovery are inside that file.

The whole-file observations used Linux/ARM64 SQLite 3.49.2. Ordinary macOS replay remains unverified. [Recorded teaching and interpretation](../../course/02-storage-affinity-and-comparison.md)

## [01-comparisons-and-collations.sql](01-comparisons-and-collations.sql)

Run the whole file on the empty connection.

```text
.read lessons/007/01-comparisons-and-collations.sql
```

## Compare the same integer three ways

Check the first result from the file: `1, 0, 0`. The file creates and populates `measures` itself; do not run a separate fixture or repeat its CREATE. [Comparison rules](../../course/02-storage-affinity-and-comparison.md#compare-a-stored-value-with-text)

## Change the rule for comparing text

Check the next two results: `0, 1`, then `0, blob, text`. This exercise uses built-in BINARY and ASCII NOCASE; it needs no Unicode extension. [Collation explanation](../../course/02-storage-affinity-and-comparison.md#choose-a-rule-for-text-equality)

## Ask for a missing collation

The file next reports **no such collation sequence** for `absent_collation`. Its final query reads the existing `measures` row and returns `1, 0, 0` again. Both the error and recovery are inside the complete file; enter no separate manual SQL. [Recorded diagnostic](../../course/02-storage-affinity-and-comparison.md#ask-for-a-rule-by-name)

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 despite the successful final query. Closing the connection discards its memory database.

A separately qualified batch must also continue after the in-file error and check the final readback; the recorded whole-file batch exits 1. [Batch input requirements](../../OPERATORS-GUIDE.md#replay-a-fixed-memory-case)

[Course chapter](../../course/02-storage-affinity-and-comparison.md) · [Lesson 008](../008/README.md)
