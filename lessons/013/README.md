# Schema catalog and row identity

Open the numbered SQL files and compare the declarations `id INTEGER PRIMARY KEY` and `id INT PRIMARY KEY`. Both give `id` INTEGER affinity. Which one makes `id` another name for the rowid, and what happens if you insert NULL twice?

Prerequisites: [Lesson 006](../006/README.md) and [Lesson 008](../008/README.md).

From the course folder, [qualify one input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before starting. Type reviewed SQL in safe mode, or use the literal `.read`
commands below in a separately confined non-safe shell. Stay on that route.

Start a fresh `:memory:` connection without `-bail` for each numbered file.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off` directly.
Use `.show` to check the display and `filename: :memory:`.

Run each file in full on an empty connection. It creates its own tables.
After a deliberate error, check the recovery result and the returned prompt.

## [01-integer-primary-key.sql](01-integer-primary-key.sql)

The omitted label takes its default. Expect `(7,7,blank)` and the catalog row `(table,cards)`. INTEGER PRIMARY KEY gives the named column and hidden rowid the same identity.

Run the full file on the empty connection. For file loading, use this command.

```text
.read lessons/013/01-integer-primary-key.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-primary-key-affinity.sql](02-primary-key-affinity.sql)

INT and TEXT primary keys on these ordinary tables admit repeated NULLs. Expect rowids 1 and 2. The `count(*)` query includes both rows even though their keys are NULL. Finally, expect `(label,1)` where a declared rowid hides that spelling of the implicit key.

Run the full file on the empty connection. For file loading, use this command.

```text
.read lessons/013/02-primary-key-affinity.sql
```

For the declarations and their interpretation, see [Compare two integer declarations](../../course/05-schema-identity-and-constraints.md#compare-two-integer-declarations).

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-duplicate-rowid.sql](03-duplicate-rowid.sql)

The second insert of 7 violates uniqueness. The ordered readback still contains exactly one 7.

Run the full file on the empty connection. For file loading, use this command.

```text
.read lessons/013/03-duplicate-rowid.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

In file order, the separate whole-file batch processes exited 0, 0, 1 at EOF. These observations used Linux/ARM64 SQLite 3.49.2. The compatibility target is 3.43.2. Ordinary macOS replay remains unverified.

[Course chapter](../../course/05-schema-identity-and-constraints.md) · [Lesson 014](../014/README.md)
