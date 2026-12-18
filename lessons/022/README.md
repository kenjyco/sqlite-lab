# Views as stored queries

Prerequisites: [Predict scalar and correlated subquery results](../011/README.md) · [Read the surviving rows after DML](../015/README.md).

Open [setup.sql](setup.sql). The `palette` view names a query of `paint`. What will the same query return after the shade in `paint` changes?

From the course folder, [qualify one input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before starting. Type reviewed SQL in safe mode, or use the literal `.read`
commands below in a separately confined non-safe shell. Stay on that route.

Start a fresh `:memory:` connection without `-bail` for each numbered file.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off` directly.
Use `.show` to check the display and `filename: :memory:`.

For safe typing, enter the complete [fixture](setup.sql) once. Wait for the
prompt and stop on any error or unexpected output. Then type the whole
numbered file on that connection.

## [01-read-view.sql](01-read-view.sql)

The stored view reads `(1,ochre)` from its base table.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/022/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/022/01-read-view.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-update-base-table.sql](02-update-base-table.sql)

Updating paint changes the view result to `(1,teal)`.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/022/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/022/02-update-base-table.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-rejected-view-update.sql](03-rejected-view-update.sql)

The direct view update fails. Reading the base table still gives `(1,ochre)`.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/022/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/022/03-rejected-view-update.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

[Course chapter](../../course/08-views-triggers-and-schema-evolution.md) · [Lesson 023](../023/README.md)
