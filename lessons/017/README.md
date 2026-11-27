# Explicit transactions and statement errors

The stock fixture gives id 1 quantity 4. Inspect the UPDATE in the numbered SQL files. When will the new quantity 8 survive, and does a later failed INSERT undo it?

Prerequisites: [Lesson 015](../015/README.md).

From the clone root, qualify one interactive input route for each numbered file using the [native startup guide](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). For file loading, start a confined non-safe shell without `-bail` and use the literal `.read` commands below. For safe typed input, start the separately qualified safe shell and enter the complete SQL from each indicated file in order. Typed diagnostics can have different line numbers.

Use a fresh literal `:memory:` connection for each numbered file. Its fixture and numbered statements share that connection. Set `.mode box`, `.headers on`, `.nullvalue NULL` and `.bail off` on separate lines. Check the settings and memory database name with `.show`. After an intentional error, continue from the next statement.

## [01-rollback.sql](01-rollback.sql)

ROLLBACK restores the first quantity to 4. The second stays at 7.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/017/setup.sql
.read lessons/017/01-rollback.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-commit.sql](02-commit.sql)

COMMIT retains the change to 8. The second quantity stays at 7.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/017/setup.sql
.read lessons/017/02-commit.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-error-and-recovery.sql](03-error-and-recovery.sql)

The duplicate insert fails after the update. The open transaction sees `(1,8), (2,7)`. ROLLBACK restores `(1,4), (2,7)`.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/017/setup.sql
.read lessons/017/03-error-and-recovery.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

In file order, the separate whole-file batch processes exited 0, 0, 1 at EOF. These observations used Linux/ARM64 SQLite 3.49.2. The compatibility target is 3.43.2. Ordinary macOS replay remains unverified.

[Course chapter](../../course/06-transactions-and-failure-scopes.md) · [Lesson 018](../018/README.md)
