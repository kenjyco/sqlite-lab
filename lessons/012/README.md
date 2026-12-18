# Aggregation and group boundaries

Group `b` has a row, but its reading is NULL. What will each count report, and how will `sum` and `total` describe that group?

Prerequisites: [Lesson 011](../011/README.md) and [Lesson 003](../003/README.md).

From the course folder, [qualify one input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before starting. Type reviewed SQL in safe mode, or use the literal `.read`
commands below in a separately confined non-safe shell. Stay on that route.

Start a fresh `:memory:` connection without `-bail`.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off` directly.
Use `.show` to check the display and `filename: :memory:`.

For safe typing, enter the complete [fixture](setup.sql) once. Wait for the
prompt and stop on any error or unexpected output. Then type the whole
numbered file on that connection.
After a deliberate error, check the recovery result and the returned prompt.

## [01-groups-and-aggregate-scope.sql](01-groups-and-aggregate-scope.sql)

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/012/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/012/01-groups-and-aggregate-scope.sql
```

## Summarize each group

Check both summaries in group order. Group `a` yields counts 3 and 2, sum 2 and total 2.0. Group `b` yields counts 1 and 0, sum NULL and total 0.0. See [Track a row count and a value count](../../course/04-subqueries-and-aggregation.md#track-a-row-count-and-a-value-count) for its prediction and recorded table.

## Filter groups, filter rows, then look at a bare column

These queries are already in the file. See [Filter groups or filter their input](../../course/04-subqueries-and-aggregation.md#filter-groups-or-filter-their-input) and [Ask which parts of a summary are predictable](../../course/04-subqueries-and-aggregation.md#ask-which-parts-of-a-summary-are-predictable). The particular bare label for group a is not a required replay result.

## Use an aggregate where SQLite expects a row condition

Expect aggregate misuse at source line 5, followed by the original two grouped summaries. Both the failing query and its recovery query are inside the numbered file; no additional prompt SQL is required. See [Put a summary where a row condition belongs](../../course/04-subqueries-and-aggregation.md#put-a-summary-where-a-row-condition-belongs) for the exact input and recorded diagnostic.

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

The separate whole-file batch exited 1 at EOF. These observations used Linux/ARM64 SQLite 3.49.2. The compatibility target is 3.43.2. Ordinary macOS replay remains unverified.

[Course chapter](../../course/04-subqueries-and-aggregation.md) · [Lesson 013](../013/README.md)
