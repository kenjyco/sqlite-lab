# Conflict actions and rollback scope

Inspect [setup.sql](setup.sql). Stamp 1 exists before BEGIN. In the first three branches, stamp 2 is inserted after BEGIN and stamp 3 is proposed before stamp 4 repeats the unique code `a`. Which of these three levels of work survives each conflict policy?

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:` for each numbered file. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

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

[Goal 019](../../goals/019.md) · [Course chapter](../../course/06-transactions-and-failure-scopes.md) · [Lesson 020](../020/README.md)
