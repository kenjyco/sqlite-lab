# Rowid allocation and AUTOINCREMENT

The first two files insert ticket ids 1 and 2, delete 2 and ask SQLite to generate an id. Predict which schema remembers the deleted maximum.

Prerequisites: [Lesson 013](../013/README.md) and [Lesson 015](../015/README.md).

From the course folder, [qualify one input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before starting. Type reviewed SQL in safe mode, or use the literal `.read`
commands below in a separately confined non-safe shell. Stay on that route.

Start a fresh `:memory:` connection without `-bail` for each numbered file.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off` directly.
Use `.show` to check the display and `filename: :memory:`.

Run each file in full on an empty connection. It creates its own tables.
After a deliberate error, check the recovery result and the returned prompt.

## [01-reuse-largest-rowid.sql](01-reuse-largest-rowid.sql)

After deleting ID 2, ordinary rowid allocation chooses 2 again. The IDs are 1 and 2.

Run the full file on the empty connection. For file loading, use this command.

```text
.read lessons/016/01-reuse-largest-rowid.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-autoincrement-sequence.sql](02-autoincrement-sequence.sql)

Here the insert finishes and commits before the delete.
`AUTOINCREMENT` remembers the largest id inserted even after that row is gone. Expect IDs 1 and 3 and a sequence value of 3.

Run the full file on the empty connection. For file loading, use this command.

```text
.read lessons/016/02-autoincrement-sequence.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-invalid-autoincrement-key.sql](03-invalid-autoincrement-key.sql)

INT PRIMARY KEY AUTOINCREMENT fails during preparation. The catalog count of zero shows that the declaration created no ticket table.

Run the full file on the empty connection. For file loading, use this command.

```text
.read lessons/016/03-invalid-autoincrement-key.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

In file order, the separate whole-file batch processes exited 0, 0, 1 at EOF. These observations used Linux/ARM64 SQLite 3.49.2. The compatibility target is 3.43.2. Ordinary macOS replay remains unverified.

[Course chapter](../../course/05-schema-identity-and-constraints.md) · [Lesson 017](../017/README.md)
