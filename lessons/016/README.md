# Rowid allocation and AUTOINCREMENT

The first two files insert ticket ids 1 and 2, delete 2 and ask SQLite to generate an id. Predict which schema remembers the deleted maximum.

Prerequisites: [Lesson 013](../013/README.md) and [Lesson 015](../015/README.md).

From the clone root, qualify one interactive input route for each numbered file using the [native startup guide](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). For file loading, start a confined non-safe shell without `-bail` and use the literal `.read` commands below. For safe typed input, start the separately qualified safe shell and enter the complete SQL from each indicated file in order. Typed diagnostics can have different line numbers.

Use a fresh literal `:memory:` connection for each numbered file. Start empty. Each file creates its own tables. Set `.mode box`, `.headers on`, `.nullvalue NULL` and `.bail off` on separate lines. Check the settings and memory database name with `.show`. After an intentional error, continue from the next statement.

## [01-reuse-largest-rowid.sql](01-reuse-largest-rowid.sql)

After deleting ID 2, ordinary rowid allocation chooses 2 again. The IDs are 1 and 2.

Run the whole file on the empty connection.

```text
.read lessons/016/01-reuse-largest-rowid.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-autoincrement-sequence.sql](02-autoincrement-sequence.sql)

AUTOINCREMENT remembers the committed maximum. Expect IDs 1 and 3 and a sequence value of 3.

Run the whole file on the empty connection.

```text
.read lessons/016/02-autoincrement-sequence.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-invalid-autoincrement-key.sql](03-invalid-autoincrement-key.sql)

INT PRIMARY KEY AUTOINCREMENT fails during preparation. The catalog count of zero shows that the declaration created no ticket table.

Run the whole file on the empty connection.

```text
.read lessons/016/03-invalid-autoincrement-key.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

In file order, the separate whole-file batch processes exited 0, 0, 1 at EOF. These observations used Linux/ARM64 SQLite 3.49.2. The compatibility target is 3.43.2. Ordinary macOS replay remains unverified.

[Course chapter](../../course/05-schema-identity-and-constraints.md) · [Lesson 017](../017/README.md)
