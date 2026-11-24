# Data changes and surviving rows

Open [setup.sql](setup.sql). Which rows will be left after you add three to quantity 4 and delete the other stock item? Follow the queries in the numbered SQL files to track the values after each branch.

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:` for each numbered file. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

## [01-read-stock.sql](01-read-stock.sql)

The ordered stock rows are `(1,4), (2,7)`.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/015/setup.sql
.read lessons/015/01-read-stock.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-update-and-delete.sql](02-update-and-delete.sql)

Updating the first quantity and deleting the second item leaves `(1,7)`.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/015/setup.sql
.read lessons/015/02-update-and-delete.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-rejected-and-unmatched-update.sql](03-rejected-and-unmatched-update.sql)

The NULL update fails. The update to ID 99 succeeds and matches nothing. Both readbacks show the two original rows.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/015/setup.sql
.read lessons/015/03-rejected-and-unmatched-update.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

[Goal 015](../../goals/015.md) · [Course chapter](../../course/05-schema-identity-and-constraints.md) · [Lesson 016](../016/README.md)
