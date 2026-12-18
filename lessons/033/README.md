# Index eligibility and statistics

Prerequisites: [Separate index eligibility from results and enforcement](../032/README.md).

Read [setup.sql](setup.sql) and the numbered SQL files. The fixture indexes `x+y` and indexes `x` only in active rows. Predict which conditions match those definitions, then compare the actual plans with the ordinary result rows.

Partial indexes require 3.8.0+, expression indexes 3.9.0+, and this trial uses ANALYZE and automatic indexes. A missing STAT4 option alone does not prevent the exercise.

From the course folder, [qualify one input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before starting. Type reviewed SQL in safe mode, or use the literal `.read`
commands below in a separately confined non-safe shell. Stay on that route.

Start a fresh `:memory:` connection without `-bail` for each numbered file.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off` directly.
Enter `.explain off` for raw plan or instruction columns, then use `.show` to check the display and `filename: :memory:`.

For safe typing, enter the complete [fixture](setup.sql) once. Wait for the
prompt and stop on any error or unexpected output. Then type the whole
numbered file on that connection.

Record the actual plan on your build. Continue after an intentional error to the next in-file statement. Check the recovery rows and the returned prompt.

## [01-index-eligibility.sql](01-index-eligibility.sql)

The expression query returns IDs 1 and 2. Compare expression and partial-index eligibility with the observed plan and the two statistics entries after ANALYZE.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/033/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/033/01-index-eligibility.sql
```

`ANALYZE` records planner statistics in this memory database. The final SELECT projects `tbl` and `idx` and should return **(points, points_expr), (points, points_live)**. Those rows identify the indexes with statistics entries. The query leaves the `stat` values unselected.

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-statistics-and-automatic-indexes.sql](02-statistics-and-automatic-indexes.sql)

After the distribution changes, the sum query returns 1, 2, 4, 5. Automatic indexing reads back 0 then 1. Compare the ordered results under OFF and ON. Both joins produce (1,2), (2,1), (2,4), (2,5), (4,2), (5,2). Then read the recorded ON join plan.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/033/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/033/02-statistics-and-automatic-indexes.sql
```

The two earlier plans are for the `y+x=3` and `x=1` queries. Read them with the index definitions in view. SQLite matches indexed expressions as written, allowing minor syntactic differences such as whitespace. `y+x` rearranges the expression. The condition `x=1` alone allows inactive matches and cannot imply `active=1`. Even an eligible index can lose to a scan when the estimated cost favors one.

Only the final plan describes the join, with automatic indexing ON. ON allows SQLite to build a temporary query-time index if the planner estimates it will help. Look for an automatic-index entry in that plan and record what the build actually chose. The equal results tell you nothing about the OFF plan, which the file does not show. The results and the ON plan do not establish a performance difference or isolate an effect of ANALYZE.

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-reject-nondeterministic-index.sql](03-reject-nondeterministic-index.sql)

The nondeterministic index definition fails and the catalog count for impossible is 0.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/033/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/033/03-reject-nondeterministic-index.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

[Course chapter](../../course/12-indexes-query-plans-and-vdbe.md) · [Lesson 034](../034/README.md)
