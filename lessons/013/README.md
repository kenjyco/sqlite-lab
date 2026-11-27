# Schema catalog and row identity

Open the numbered SQL files and compare the declarations `id INTEGER PRIMARY KEY` and `id INT PRIMARY KEY`. Both give `id` INTEGER affinity. Which one makes `id` another name for the rowid, and what happens if you insert NULL twice?

Prerequisites: [Lesson 006](../006/README.md) and [Lesson 008](../008/README.md).

From the clone root, qualify one interactive input route for each numbered file using the [native startup guide](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). For file loading, start a confined non-safe shell without `-bail` and use the literal `.read` commands below. For safe typed input, start the separately qualified safe shell and enter the complete SQL from each indicated file in order. Typed diagnostics can have different line numbers.

Use a fresh literal `:memory:` connection for each numbered file. Start empty. Each file creates its own tables. Set `.mode box`, `.headers on`, `.nullvalue NULL` and `.bail off` on separate lines. Check the settings and memory database name with `.show`. After an intentional error, continue from the next statement.

## [01-integer-primary-key.sql](01-integer-primary-key.sql)

The omitted label takes its default. Expect `(7,7,blank)` and the catalog row `(table,cards)`. INTEGER PRIMARY KEY gives the named column and hidden rowid the same identity.

Run the whole file on the empty connection.

```text
.read lessons/013/01-integer-primary-key.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-primary-key-affinity.sql](02-primary-key-affinity.sql)

INT and TEXT primary keys on these ordinary tables admit repeated NULLs. Expect rowids 1 and 2, count 2, then `(label,1)` where a declared rowid hides that spelling of the implicit key.

Run the whole file on the empty connection.

```text
.read lessons/013/02-primary-key-affinity.sql
```

For the declarations and their interpretation, see [Compare two integer declarations](../../course/05-schema-identity-and-constraints.md#compare-two-integer-declarations).

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-duplicate-rowid.sql](03-duplicate-rowid.sql)

The second insert of 7 violates uniqueness. The ordered readback still contains exactly one 7.

Run the whole file on the empty connection.

```text
.read lessons/013/03-duplicate-rowid.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

In file order, the separate whole-file batch processes exited 0, 0, 1 at EOF. These observations used Linux/ARM64 SQLite 3.49.2. The compatibility target is 3.43.2. Ordinary macOS replay remains unverified.

[Course chapter](../../course/05-schema-identity-and-constraints.md) · [Lesson 014](../014/README.md)
