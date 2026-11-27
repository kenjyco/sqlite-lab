# Conflict actions and rollback scope

Inspect [setup.sql](setup.sql). Stamp 1 exists before BEGIN. In the first three branches, stamp 2 is inserted after BEGIN and stamp 3 is proposed before stamp 4 repeats the unique code `a`. Which of these three levels of work survives each conflict policy?

Prerequisites: [Lesson 017](../017/README.md) and [Lesson 018](../018/README.md).

From the clone root, qualify one interactive input route for each numbered file using the [native startup guide](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). For file loading, start a confined non-safe shell without `-bail` and use the literal `.read` commands below. For safe typed input, start the separately qualified safe shell and enter the complete SQL from each indicated file in order. Typed diagnostics can have different line numbers.

Use a fresh literal `:memory:` connection for each numbered file. Its fixture and numbered statements share that connection. Set `.mode box`, `.headers on`, `.nullvalue NULL` and `.bail off` on separate lines. Check the settings and memory database name with `.show`. After an intentional error, continue from the next statement.

## [01-abort-conflict.sql](01-abort-conflict.sql)

OR ABORT undoes the failing two-row statement. IDs 1 and 2 survive up to the explicit rollback.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/019/setup.sql
.read lessons/019/01-abort-conflict.sql
```

Enter `.quit` and wait for status 1 before opening the next connection.

## [02-fail-conflict.sql](02-fail-conflict.sql)

OR FAIL preserves the earlier row of the failing statement. IDs 1, 2 and 3 are visible before rollback.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/019/setup.sql
.read lessons/019/02-fail-conflict.sql
```

Enter `.quit` and wait for status 1 before opening the next connection.

## [03-rollback-conflict.sql](03-rollback-conflict.sql)

OR ROLLBACK undoes the transaction, including the earlier separate insert. Only ID 1 survives.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/019/setup.sql
.read lessons/019/03-rollback-conflict.sql
```

Enter `.quit` and wait for status 1 before opening the next connection.

## [04-ignore-and-replace.sql](04-ignore-and-replace.sql)

IGNORE skips the conflicting proposal and leaves ID 1. REPLACE deletes the conflicting row and inserts ID 2. These policies apply here to uniqueness conflicts. Foreign-key violations have separate enforcement rules.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/019/setup.sql
.read lessons/019/04-ignore-and-replace.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 0 for this file. Closing the connection discards its memory database.

In file order, the separate whole-file batch processes exited 1, 1, 1, 0 at EOF. These observations used Linux/ARM64 SQLite 3.49.2. The compatibility target is 3.43.2. Ordinary macOS replay remains unverified.

[Course chapter](../../course/06-transactions-and-failure-scopes.md) · [Lesson 020](../020/README.md)
