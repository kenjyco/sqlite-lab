# Affinity in comparisons and collations

In [Lesson 006](../006/README.md), affinity could change a value as it entered a column. What changes when you put a plus sign in front of `n` in a comparison?

Prerequisites: [Lesson 006](../006/README.md), [Lesson 003](../003/README.md).

From the course folder, [qualify one input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before starting. Type reviewed SQL in safe mode, or use the literal `.read`
commands below in a separately confined non-safe shell. Stay on that route.

Start a fresh `:memory:` connection without `-bail`.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off` directly.
Use `.show` to check the display and `filename: :memory:`.

No fixture is needed. The numbered file includes the deliberate error and recovery. After the error, check the final comparison row and the returned prompt.

The whole-file observations used Linux/ARM64 SQLite 3.49.2. Ordinary macOS replay remains unverified. [Recorded teaching and interpretation](../../course/02-storage-affinity-and-comparison.md)

## [01-comparisons-and-collations.sql](01-comparisons-and-collations.sql)

Run the whole file on the empty connection. Type all statements in order,
or use this command only on the file-loading route.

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
