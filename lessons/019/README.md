# Conflict actions and rollback scope

Inspect [setup.sql](setup.sql). The fixture stores stamp 1 with code `a` before `BEGIN`. In each of the first three branches, a separate `INSERT` inside the transaction adds stamp 2 with code `b`. One two-row `INSERT` then proposes stamp 3 with code `c` and stamp 4 with the duplicate code `a`. Which ids do you expect to see at the next `SELECT` under each of the three conflict policies (`ABORT`, `FAIL` and `ROLLBACK`)?

Prerequisites: [Lesson 017](../017/README.md) and [Lesson 018](../018/README.md).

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

## [01-abort-conflict.sql](01-abort-conflict.sql)

OR ABORT undoes the failing two-row statement. IDs 1 and 2 survive up to the explicit rollback.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/019/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/019/01-abort-conflict.sql
```

Enter `.quit` and wait for status 1 before opening the next connection.

## [02-fail-conflict.sql](02-fail-conflict.sql)

OR FAIL preserves the earlier row of the failing statement. IDs 1, 2 and 3 are visible before rollback.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/019/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/019/02-fail-conflict.sql
```

Enter `.quit` and wait for status 1 before opening the next connection.

## [03-rollback-conflict.sql](03-rollback-conflict.sql)

OR ROLLBACK undoes the transaction, including the earlier separate insert. Only ID 1 survives.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/019/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/019/03-rollback-conflict.sql
```

Enter `.quit` and wait for status 1 before opening the next connection.

## [04-ignore-and-replace.sql](04-ignore-and-replace.sql)

IGNORE skips the conflicting proposal and leaves ID 1. REPLACE deletes the conflicting row and inserts ID 2. These policies apply here to uniqueness conflicts. Foreign-key violations have separate enforcement rules.

There is no `BEGIN` in this file. SQLite commits each write’s implicit transaction when the statement finishes, so the file needs no explicit `COMMIT`. Each `SELECT` shows which row owns `a` on the same memory connection. These reads do not test durability. See [Skip or replace the conflicting row](../../course/06-transactions-and-failure-scopes.md#skip-or-replace-the-conflicting-row).

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/019/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/019/04-ignore-and-replace.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 0 for this file. Closing the connection discards its memory database.

In file order, the separate whole-file batch processes exited 1, 1, 1, 0 at EOF. These observations used Linux/ARM64 SQLite 3.49.2. The compatibility target is 3.43.2. Ordinary macOS replay remains unverified.

[Course chapter](../../course/06-transactions-and-failure-scopes.md) · [Lesson 020](../020/README.md)
