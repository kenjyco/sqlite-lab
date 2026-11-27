# Views as stored queries

Open [setup.sql](setup.sql). The `palette` view names a query of `paint`. What will the same query return after the shade in `paint` changes?

From the clone root, use a fresh literal `:memory:` connection for each numbered file. Set `.mode box`, `.headers on`, `.nullvalue NULL` and `.bail off` on separate lines. Use `.show` to check the display settings and database name. [Startup and confinement checks](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

For typed input, qualify a safe-mode prompt and enter the reviewed SQL directly. Enter the fixture where specified, followed by the entire numbered file on the same connection. For file loading, qualify a separate confined non-safe launch and use the literal `.read` commands below. The diagnostic line numbers can differ with the delivery method.

## [01-read-view.sql](01-read-view.sql)

The stored view reads `(1,ochre)` from its base table.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/022/setup.sql
.read lessons/022/01-read-view.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-update-base-table.sql](02-update-base-table.sql)

Updating paint changes the view result to `(1,teal)`.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/022/setup.sql
.read lessons/022/02-update-base-table.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-rejected-view-update.sql](03-rejected-view-update.sql)

The direct view update fails. Reading the base table still gives `(1,ochre)`.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/022/setup.sql
.read lessons/022/03-rejected-view-update.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

Prerequisites: [Predict scalar and correlated subquery results](../011/README.md) · [Read the surviving rows after DML](../015/README.md).

[Course chapter](../../course/08-views-triggers-and-schema-evolution.md) · [Lesson 023](../023/README.md)
