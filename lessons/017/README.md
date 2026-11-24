# Explicit transactions and statement errors

The stock fixture gives id 1 quantity 4. Inspect the UPDATE in the numbered SQL files. When will the new quantity 8 survive, and does a later failed INSERT undo it?

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:` for each numbered file. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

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

[Goal 017](../../goals/017.md) · [Course chapter](../../course/06-transactions-and-failure-scopes.md) · [Lesson 018](../018/README.md)
