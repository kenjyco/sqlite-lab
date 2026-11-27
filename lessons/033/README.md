# Index eligibility and statistics

Open [setup.sql](setup.sql) and the numbered SQL files. The fixture indexes `x+y` and indexes `x` only in active rows. Predict which conditions match those definitions, then compare the actual plans with the ordinary result rows.

Partial indexes require 3.8.0+, expression indexes 3.9.0+, and this trial uses ANALYZE and automatic indexes. A missing STAT4 option alone does not prevent the exercise.

From the clone root, qualify the input route with the [native startup guide](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). For file loading, use a confined non-safe shell without `-bail` and the literal `.read` commands below. For safe typed input, use the separately qualified safe shell and type the complete fixture, when required, followed by the complete numbered file in order; do not type `.read`. Typed diagnostic line numbers may differ.

Use a fresh literal `:memory:` connection for each numbered file. Set `.mode box`, `.headers on` and `.nullvalue NULL` on separate lines. Use `.show` to verify the display settings and literal memory filename (and `.explain off` after setting it below). Set `.bail off` directly; `.show` does not report it. The recovery rows and returned prompt separately verify continuation after an error. Keep the fixture and its numbered file on the same connection. Continue after an intentional error to the next in-file statement.

At each fresh prompt, enter `.explain off` with headers on to see the raw plan or instruction columns. Record the actual plan on your build.

## [01-index-eligibility.sql](01-index-eligibility.sql)

The expression query returns IDs 1 and 2. Compare expression and partial-index eligibility with the observed plan and the two statistics entries after ANALYZE.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/033/setup.sql
.read lessons/033/01-index-eligibility.sql
```

`ANALYZE` records planner statistics in this memory database. The final SELECT projects `tbl` and `idx` and should return **(points, points_expr), (points, points_live)**. Those rows identify the indexes with statistics entries. The query leaves the `stat` values unselected.

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-statistics-and-automatic-indexes.sql](02-statistics-and-automatic-indexes.sql)

After the distribution changes, the sum query returns 1, 2, 4, 5. Automatic indexing reads back 0 then 1. Both joins produce (1,2), (2,1), (2,4), (2,5), (4,2), (5,2). Compare the actual plans independently of row equality.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/033/setup.sql
.read lessons/033/02-statistics-and-automatic-indexes.sql
```

Read the next two plans with the index definitions in view. SQLite matches indexed expressions as written, allowing minor syntactic differences such as whitespace. `y+x` rearranges the expression. The condition `x=1` alone allows inactive matches and cannot imply `active=1`. Even an eligible index can lose to a scan when the estimated cost favors one.

The final plan is for the ON setting. ON allows SQLite to build a temporary query-time index if the planner estimates it will help. Look for an automatic-index entry in that plan and record what the build actually chose. The join rows establish the result under either setting.

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-reject-nondeterministic-index.sql](03-reject-nondeterministic-index.sql)

The nondeterministic index definition fails and the catalog count for impossible is 0.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/033/setup.sql
.read lessons/033/03-reject-nondeterministic-index.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

Prerequisites: [Separate index eligibility from results and enforcement](../032/README.md).

[Course chapter](../../course/12-indexes-query-plans-and-vdbe.md) · [Lesson 034](../034/README.md)
