# UPSERT and returned change values

Open the numbered SQL files and find the two uses of RETURNING. When a proposed insert conflicts with an existing `red` key, which quantity comes from the stored row and which comes from the proposal?

This branch requires UPSERT (3.24.0+) and RETURNING (3.35.0+). Each RETURNING statement finishes before the separate read of the stored row.

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:` for each numbered file. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

## [01-insert-returning.sql](01-insert-returning.sql)

The insert returns `(red,1)`. An independent SELECT finds the same stored row.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/021/setup.sql
.read lessons/021/01-insert-returning.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-upsert-returning.sql](02-upsert-returning.sql)

The conflicting insert adds the proposed 2 to the stored 1. RETURNING and the SELECT both give `(red,3)`.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/021/setup.sql
.read lessons/021/02-upsert-returning.sql
```

RETURNING is output from top-level DML. SQLite does not allow it as a DML subquery. Each example returns just one row, and the follow-up SELECT checks only this connection's stored state.

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-do-nothing-constraint.sql](03-do-nothing-constraint.sql)

DO NOTHING handles the specified uniqueness conflict. The blue row violates NOT NULL and is rejected. Only `(red,1)` survives.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/021/setup.sql
.read lessons/021/03-do-nothing-constraint.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

[Goal 021](../../goals/021.md) · [Course chapter](../../course/07-foreign-keys-and-upsert.md) · [Lesson 022](../022/README.md)
