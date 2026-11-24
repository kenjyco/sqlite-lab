# Rowid allocation and AUTOINCREMENT

The first two files insert ticket ids 1 and 2, delete 2 and ask SQLite to generate an id. Predict which schema remembers the deleted maximum.

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:` for each numbered file. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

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

[Goal 016](../../goals/016.md) · [Course chapter](../../course/05-schema-identity-and-constraints.md) · [Lesson 017](../017/README.md)
