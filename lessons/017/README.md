# Explicit transactions and statement errors

The stock fixture gives id 1 quantity 4. Inspect the UPDATE in the numbered SQL files. When will the new quantity 8 survive, and does a later failed INSERT undo it?

Prerequisites: [Lesson 015](../015/README.md).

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

## [01-rollback.sql](01-rollback.sql)

ROLLBACK restores the first quantity to 4. The second stays at 7.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/017/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/017/01-rollback.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-commit.sql](02-commit.sql)

COMMIT retains the change to 8. The second quantity stays at 7.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/017/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/017/02-commit.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-error-and-recovery.sql](03-error-and-recovery.sql)

The duplicate insert fails after the update. The open transaction sees `(1,8), (2,7)`. ROLLBACK restores `(1,4), (2,7)`.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/017/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/017/03-error-and-recovery.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

In file order, the separate whole-file batch processes exited 0, 0, 1 at EOF. These observations used Linux/ARM64 SQLite 3.49.2. The compatibility target is 3.43.2. Ordinary macOS replay remains unverified.

[Course chapter](../../course/06-transactions-and-failure-scopes.md) · [Lesson 018](../018/README.md)
