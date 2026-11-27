# Savepoint rollback and release

Open the numbered SQL files and locate `inner_work` between the assignments of 5 and 6. Which value should survive `ROLLBACK TO inner_work`?

Prerequisites: [Lesson 017](../017/README.md).

From the clone root, qualify one interactive input route for each numbered file using the [native startup guide](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). For file loading, start a confined non-safe shell without `-bail` and use the literal `.read` commands below. For safe typed input, start the separately qualified safe shell and enter the complete SQL from each indicated file in order. Typed diagnostics can have different line numbers.

Use a fresh literal `:memory:` connection for each numbered file. Its fixture and numbered statements share that connection. Set `.mode box`, `.headers on`, `.nullvalue NULL` and `.bail off` on separate lines. Check the settings and memory database name with `.show`. After an intentional error, continue from the next statement.

## [01-rollback-to-savepoint.sql](01-rollback-to-savepoint.sql)

ROLLBACK TO undoes the update after the savepoint and keeps the named marker active for RELEASE. The value is 5 before and after the outer commit.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/018/setup.sql
.read lessons/018/01-rollback-to-savepoint.sql
```

See [Put a rollback marker inside a transaction](../../course/06-transactions-and-failure-scopes.md#put-a-rollback-marker-inside-a-transaction) for the two readbacks and the marker lifetime.

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-release-then-rollback.sql](02-release-then-rollback.sql)

RELEASE ends the savepoint. The outer rollback still undoes the change and restores 4.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/018/setup.sql
.read lessons/018/02-release-then-rollback.sql
```

See [Release the marker, then undo the outer work](../../course/06-transactions-and-failure-scopes.md#release-the-marker-then-undo-the-outer-work) for the distinction between this nested RELEASE and a transaction-ending RELEASE.

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-released-savepoint-error.sql](03-released-savepoint-error.sql)

ROLLBACK TO the released name fails. The outer rollback succeeds and the readback is 4.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/018/setup.sql
.read lessons/018/03-released-savepoint-error.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

In file order, the separate whole-file batch processes exited 0, 0, 1 at EOF. These observations used Linux/ARM64 SQLite 3.49.2. The compatibility target is 3.43.2. Ordinary macOS replay remains unverified.

[Course chapter](../../course/06-transactions-and-failure-scopes.md) · [Lesson 019](../019/README.md)
