# Data changes and surviving rows

Open [setup.sql](setup.sql). Which rows will be left after you add three to quantity 4 and delete the other stock item? Follow the queries in the numbered SQL files to track the values after each branch.

Prerequisites: [Lesson 014](../014/README.md).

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

## [01-read-stock.sql](01-read-stock.sql)

The ordered stock rows are `(1,4), (2,7)`.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/015/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/015/01-read-stock.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-update-and-delete.sql](02-update-and-delete.sql)

Updating the first quantity and deleting the second item leaves `(1,7)`.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/015/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/015/02-update-and-delete.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-rejected-and-unmatched-update.sql](03-rejected-and-unmatched-update.sql)

The NULL update fails. The update to ID 99 succeeds and matches nothing. Both readbacks show the two original rows.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/015/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/015/03-rejected-and-unmatched-update.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

In file order, the separate whole-file batch processes exited 0, 0, 1 at EOF. These observations used Linux/ARM64 SQLite 3.49.2. The compatibility target is 3.43.2. Ordinary macOS replay remains unverified.

[Course chapter](../../course/05-schema-identity-and-constraints.md) · [Lesson 016](../016/README.md)
