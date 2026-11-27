# Aggregation and group boundaries

Group `b` has a row, but its reading is NULL. What will each count report, and how will `sum` and `total` describe that group?

Prerequisites: [Lesson 011](../011/README.md) and [Lesson 003](../003/README.md).

From the clone root, qualify one interactive input route for the numbered file using the [native startup guide](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). For file loading, start a confined non-safe shell without `-bail` and use the literal `.read` commands below. For safe typed input, start the separately qualified safe shell and enter the complete SQL from each indicated file in order. Typed diagnostics can have different line numbers.

Use a fresh literal `:memory:` connection for the numbered file. Its fixture and numbered statements share that connection. Set `.mode box`, `.headers on`, `.nullvalue NULL` and `.bail off` on separate lines. Check the settings and memory database name with `.show`. After an intentional error, continue from the next statement.

## [01-groups-and-aggregate-scope.sql](01-groups-and-aggregate-scope.sql)

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/012/setup.sql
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
