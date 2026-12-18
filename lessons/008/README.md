# Row sources, distinctness and limiting

The first two queries read the same three rows. Which keeps both copies of 2, and which returns only one row?

Prerequisites: [Lesson 002](../002/README.md), [Lesson 007](../007/README.md).

From the course folder, [qualify one input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before starting. Type reviewed SQL in safe mode, or use the literal `.read`
commands below in a separately confined non-safe shell. Stay on that route.

Start a fresh `:memory:` connection without `-bail`.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off` directly.
Use `.show` to check the display and `filename: :memory:`.

No fixture is needed. The numbered file includes the deliberate error and recovery. With `.echo on` as shown below, check for the final `LIMIT 0` query after the diagnostic, then the returned prompt without a result box.

The whole-file observations used Linux/ARM64 SQLite 3.49.2. Ordinary macOS replay remains unverified. [Recorded teaching and interpretation](../../course/03-rows-sets-and-joins.md)

## [01-row-order-and-alias-scope.sql](01-row-order-and-alias-scope.sql)

For safe typing, enter `.echo on` once and type the complete numbered SQL
in order. For file loading, use the two lines below instead.

```text
.echo on
.read lessons/008/01-row-order-and-alias-scope.sql
```

## Keep the repeated row

Check the first result from the file: three rows under `n`, in order `1, 2, 2`. [Row-source explanation](../../course/03-rows-sets-and-joins.md#count-rows-from-a-written-list)

## Remove duplicates, then take a slice

Check the second result: one row containing `2`. [Recorded slice](../../course/03-rows-sets-and-joins.md#take-a-slice)

## Compare an empty slice with an out-of-scope name

The rest of the file runs LIMIT 0, reports **no such column** for `n` in the next SELECT, then runs LIMIT 0 again. With `.echo on`, check that the final query text appears after the diagnostic and is followed by the returned prompt without a box. All three statements belong to the numbered file; enter no separate manual recovery. [Recorded echo and diagnostic](../../course/03-rows-sets-and-joins.md#check-the-slice-and-the-name)

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 despite the successful final empty result. Closing the connection discards its memory database.

The recorded whole-file batch exits 1. Its final LIMIT 0 produces no data row; batch stdout alone does not distinguish that successful empty result from a skipped statement. Use the interactive echo and returned prompt above to observe recovery. A separate batch replay must qualify input delivery, continuation and EOF. [Batch input requirements](../../OPERATORS-GUIDE.md#replay-a-fixed-memory-case)

[Course chapter](../../course/03-rows-sets-and-joins.md) · [Lesson 009](../009/README.md)
