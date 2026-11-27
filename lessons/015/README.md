# Data changes and surviving rows

Open [setup.sql](setup.sql). Which rows will be left after you add three to quantity 4 and delete the other stock item? Follow the queries in the numbered SQL files to track the values after each branch.

Prerequisites: [Lesson 014](../014/README.md).

From the clone root, qualify one interactive input route for each numbered file using the [native startup guide](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). For file loading, start a confined non-safe shell without `-bail` and use the literal `.read` commands below. For safe typed input, start the separately qualified safe shell and enter the complete SQL from each indicated file in order. Typed diagnostics can have different line numbers.

Use a fresh literal `:memory:` connection for each numbered file. Its fixture and numbered statements share that connection. Set `.mode box`, `.headers on`, `.nullvalue NULL` and `.bail off` on separate lines. Check the settings and memory database name with `.show`. After an intentional error, continue from the next statement.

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

In file order, the separate whole-file batch processes exited 0, 0, 1 at EOF. These observations used Linux/ARM64 SQLite 3.49.2. The compatibility target is 3.43.2. Ordinary macOS replay remains unverified.

[Course chapter](../../course/05-schema-identity-and-constraints.md) · [Lesson 016](../016/README.md)
