# Transactional schema evolution

Open the numbered SQL files and locate the ADD, RENAME and DROP operations. Which change should disappear at ROLLBACK, which new name should survive COMMIT, and which column should SQLite refuse to remove?

The table metadata query requires SQLite 3.16.0+, RENAME COLUMN requires 3.25.0+, and DROP COLUMN requires 3.35.0+. Confirm the nonkey drop in file 03 succeeds before interpreting the primary-key error in file 04.

From the clone root, use a fresh literal `:memory:` connection for each numbered file. Set `.mode box`, `.headers on`, `.nullvalue NULL` and `.bail off` on separate lines. Use `.show` to check the display settings and database name. [Startup and confinement checks](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

For typed input, qualify a safe-mode prompt and enter the reviewed SQL directly. Enter the fixture where specified, followed by the entire numbered file on the same connection. For file loading, qualify a separate confined non-safe launch and use the literal `.read` commands below. The diagnostic line numbers can differ with the delivery method.

## [01-rollback-added-column.sql](01-rollback-added-column.sql)

The added column supplies default 0 for the existing row. Rollback restores the column list `id, name`.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/024/setup.sql
.read lessons/024/01-rollback-added-column.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-commit-column-rename.sql](02-commit-column-rename.sql)

After committing the rename, selecting title returns `(1,north)`.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/024/setup.sql
.read lessons/024/02-commit-column-rename.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-drop-nonkey-column.sql](03-drop-nonkey-column.sql)

Dropping the nonkey column on a new probe table leaves only `keep`. This successful branch qualifies DROP COLUMN for the next experiment.

Run the whole file on the empty connection.

```text
.read lessons/024/03-drop-nonkey-column.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [04-reject-primary-key-drop.sql](04-reject-primary-key-drop.sql)

Dropping the primary key fails. The original table still returns `(1,north)`.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/024/setup.sql
.read lessons/024/04-reject-primary-key-drop.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

Prerequisites: [Trace explicit commit, rollback and statement failure](../017/README.md) · [Trace a view back to its base table](../022/README.md) · [Activate foreign keys and locate the enforcement boundary](../020/README.md).

[Course chapter](../../course/08-views-triggers-and-schema-evolution.md) · [Lesson 025](../025/README.md)
