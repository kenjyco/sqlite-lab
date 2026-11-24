# Savepoint rollback and release

Open the numbered SQL files and locate `inner_work` between the assignments of 5 and 6. Which value should survive `ROLLBACK TO inner_work`?

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:` for each numbered file. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

## [01-rollback-to-savepoint.sql](01-rollback-to-savepoint.sql)

ROLLBACK TO undoes the update after the savepoint and keeps the named marker active for RELEASE. The value is 5 before and after the outer commit.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/018/setup.sql
.read lessons/018/01-rollback-to-savepoint.sql
```

The first SELECT returns **5**. ROLLBACK TO undoes the assignment to 6 and keeps the named savepoint, so RELEASE can still remove it. COMMIT completes the outer transaction and the second SELECT still returns **5**.

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-release-then-rollback.sql](02-release-then-rollback.sql)

RELEASE ends the savepoint. The outer rollback still undoes the change and restores 4.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/018/setup.sql
.read lessons/018/02-release-then-rollback.sql
```

A savepoint used as the outermost transaction has its own commit boundary on RELEASE. Here BEGIN is already active. Another BEGIN inside it would fail because SQLite transactions started with BEGIN cannot nest. Savepoints provide nested rollback positions.

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-released-savepoint-error.sql](03-released-savepoint-error.sql)

ROLLBACK TO the released name fails. The outer rollback succeeds and the readback is 4.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/018/setup.sql
.read lessons/018/03-released-savepoint-error.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

[Goal 018](../../goals/018.md) · [Course chapter](../../course/06-transactions-and-failure-scopes.md) · [Lesson 019](../019/README.md)
