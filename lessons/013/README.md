# Schema catalog and row identity

Open the numbered SQL files and compare the declarations `id INTEGER PRIMARY KEY` and `id INT PRIMARY KEY`. Both give `id` INTEGER affinity. Which one makes `id` another name for the rowid, and what happens if you insert NULL twice?

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:` for each numbered file. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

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

- The `INT PRIMARY KEY` table returns **(1, NULL), (2, NULL)**. Its declared key is separate from the hidden integer identity.
- The `TEXT PRIMARY KEY` table returns count **2**. An ordinary rowid table can permit NULL in a declared primary key that does not alias the rowid. Explicit NOT NULL, STRICT and WITHOUT ROWID can impose different rules.
- The final query returns **(label, 1)**. The declared `rowid` column hides that spelling for the hidden identity, while the unshadowed `_rowid_` still reaches it.

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-duplicate-rowid.sql](03-duplicate-rowid.sql)

The second insert of 7 violates uniqueness. The ordered readback still contains exactly one 7.

Run the whole file on the empty connection.

```text
.read lessons/013/03-duplicate-rowid.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

[Goal 013](../../goals/013.md) · [Course chapter](../../course/05-schema-identity-and-constraints.md) · [Lesson 014](../014/README.md)
