# UPSERT and returned change values

Open the numbered SQL files and find the two uses of RETURNING. When a proposed insert conflicts with an existing `red` key, which quantity comes from the stored row and which comes from the proposal?

This branch requires UPSERT (3.24.0+) and RETURNING (3.35.0+). Each RETURNING statement finishes before the separate read of the stored row.

Prerequisites: [Lesson 019](../019/README.md).

From the course folder, [qualify one input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before starting. Type reviewed SQL in safe mode, or use the literal `.read`
commands below in a separately confined non-safe shell. Stay on that route.

Start a fresh `:memory:` connection without `-bail` for each numbered file.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off` directly.
Use `.show` to check the display and `filename: :memory:`.

For safe typing, enter the complete [fixture](setup.sql) once. Wait for the
prompt and stop on any error or unexpected output. Then type the whole
numbered file on that connection.
After a deliberate error, check the recovery result and the returned prompt.

## [01-insert-returning.sql](01-insert-returning.sql)

The insert returns `(red,1)`. An independent SELECT finds the same stored row.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/021/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/021/01-insert-returning.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-upsert-returning.sql](02-upsert-returning.sql)

The conflicting insert adds the proposed 2 to the stored 1. RETURNING and the SELECT both give `(red,3)`.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/021/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/021/02-upsert-returning.sql
```

Each example returns one row. Check both the RETURNING result and the later SELECT on this connection; neither tests crash durability. See [Update a row when its key already exists](../../course/07-foreign-keys-and-upsert.md#update-a-row-when-its-key-already-exists) for UPSERT versus REPLACE and RETURNING's limits.

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-do-nothing-constraint.sql](03-do-nothing-constraint.sql)

DO NOTHING handles the specified uniqueness conflict. The blue row violates NOT NULL and is rejected. Only `(red,1)` survives.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/021/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/021/03-do-nothing-constraint.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

In file order, the separate whole-file batch processes exited 0, 0, 1 at EOF. These observations used Linux/ARM64 SQLite 3.49.2. The compatibility target is 3.43.2. Ordinary macOS replay remains unverified.

[Course chapter](../../course/07-foreign-keys-and-upsert.md) · [Lesson 022](../022/README.md)
