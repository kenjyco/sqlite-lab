# Savepoint rollback and release

Open the numbered SQL files and locate `inner_work` between the assignments of 5 and 6. Which value should survive `ROLLBACK TO inner_work`?

Prerequisites: [Lesson 017](../017/README.md).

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

## [01-rollback-to-savepoint.sql](01-rollback-to-savepoint.sql)

ROLLBACK TO undoes the update after the savepoint and keeps the named marker active for RELEASE. The value is 5 before and after the outer commit.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/018/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/018/01-rollback-to-savepoint.sql
```

See [Put a rollback marker inside a transaction](../../course/06-transactions-and-failure-scopes.md#put-a-rollback-marker-inside-a-transaction) for the two readbacks and the marker lifetime.

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-release-then-rollback.sql](02-release-then-rollback.sql)

RELEASE ends the savepoint. The outer rollback still undoes the change and restores 4.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/018/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/018/02-release-then-rollback.sql
```

See [Release the marker, then undo the outer work](../../course/06-transactions-and-failure-scopes.md#release-the-marker-then-undo-the-outer-work) for the distinction between this nested RELEASE and a transaction-ending RELEASE.

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-released-savepoint-error.sql](03-released-savepoint-error.sql)

ROLLBACK TO the released name fails. The outer rollback succeeds and the readback is 4.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/018/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/018/03-released-savepoint-error.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

In file order, the separate whole-file batch processes exited 0, 0, 1 at EOF. These observations used Linux/ARM64 SQLite 3.49.2. The compatibility target is 3.43.2. Ordinary macOS replay remains unverified.

[Course chapter](../../course/06-transactions-and-failure-scopes.md) · [Lesson 019](../019/README.md)
