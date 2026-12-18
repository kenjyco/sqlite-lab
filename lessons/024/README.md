# Transactional schema evolution

Prerequisites: [Trace explicit commit, rollback and statement failure](../017/README.md) · [Trace a view back to its base table](../022/README.md) · [Activate foreign keys and locate the enforcement boundary](../020/README.md).

Open the numbered SQL files and locate the ADD, RENAME and DROP operations. Which change should disappear at ROLLBACK, which new name should survive COMMIT, and which column should SQLite refuse to remove?

The table metadata query requires SQLite 3.16.0+, RENAME COLUMN requires 3.25.0+, and DROP COLUMN requires 3.35.0+. Confirm the nonkey drop in file 03 succeeds before interpreting the primary-key error in file 04.

From the course folder, [qualify one input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before starting. Type reviewed SQL in safe mode, or use the literal `.read`
commands below in a separately confined non-safe shell. Stay on that route.

Start a fresh `:memory:` connection without `-bail` for each numbered file.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off` directly.
Use `.show` to check the display and `filename: :memory:`.

File 03 starts empty. Files 01, 02 and 04 each need the [fixture](setup.sql).
For safe typing, enter that fixture once on each of those connections.
Wait for the prompt and stop on any error or unexpected output. Then
type the whole numbered file on that connection.

## [01-rollback-added-column.sql](01-rollback-added-column.sql)

The first query reads the existing row with default 0 in the added column. After rollback, the [column metadata query](../../course/08-views-triggers-and-schema-evolution.md#schema-changes-have-transactional-state-too) lists only `id` and `name` on the same connection. The missing `rank` column shows that rollback restored the earlier table definition.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/024/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/024/01-rollback-added-column.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-commit-column-rename.sql](02-commit-column-rename.sql)

After committing the rename, selecting title returns `(1,north)`.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/024/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/024/02-commit-column-rename.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-drop-nonkey-column.sql](03-drop-nonkey-column.sql)

Dropping the nonkey column on a new probe table leaves only `keep`. This successful branch qualifies DROP COLUMN for the next experiment.

Run the full file on the empty connection. For file loading, use this command.

```text
.read lessons/024/03-drop-nonkey-column.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [04-reject-primary-key-drop.sql](04-reject-primary-key-drop.sql)

Dropping the primary key fails. The original table still returns `(1,north)`.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/024/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/024/04-reject-primary-key-drop.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

[Course chapter](../../course/08-views-triggers-and-schema-evolution.md) · [Lesson 025](../025/README.md)
