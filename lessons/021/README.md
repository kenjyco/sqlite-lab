# UPSERT and returned change values

Open the numbered SQL files and find the two uses of RETURNING. When a proposed insert conflicts with an existing `red` key, which quantity comes from the stored row and which comes from the proposal?

This branch requires UPSERT (3.24.0+) and RETURNING (3.35.0+). Each RETURNING statement finishes before the separate read of the stored row.

Prerequisites: [Lesson 019](../019/README.md).

From the clone root, qualify one interactive input route for each numbered file using the [native startup guide](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). For file loading, start a confined non-safe shell without `-bail` and use the literal `.read` commands below. For safe typed input, start the separately qualified safe shell and enter the complete SQL from each indicated file in order. Typed diagnostics can have different line numbers.

Use a fresh literal `:memory:` connection for each numbered file. Its fixture and numbered statements share that connection. Set `.mode box`, `.headers on`, `.nullvalue NULL` and `.bail off` on separate lines. Check the settings and memory database name with `.show`. After an intentional error, continue from the next statement.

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

Each example returns one row. Check both the RETURNING result and the later SELECT on this connection; neither tests crash durability. See [Update a row when its key already exists](../../course/07-foreign-keys-and-upsert.md#update-a-row-when-its-key-already-exists) for UPSERT versus REPLACE and RETURNING's limits.

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-do-nothing-constraint.sql](03-do-nothing-constraint.sql)

DO NOTHING handles the specified uniqueness conflict. The blue row violates NOT NULL and is rejected. Only `(red,1)` survives.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/021/setup.sql
.read lessons/021/03-do-nothing-constraint.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

In file order, the separate whole-file batch processes exited 0, 0, 1 at EOF. These observations used Linux/ARM64 SQLite 3.49.2. The compatibility target is 3.43.2. Ordinary macOS replay remains unverified.

[Course chapter](../../course/07-foreign-keys-and-upsert.md) · [Lesson 022](../022/README.md)
