# Generated values and schema restrictions

Both generated columns derive `doubled` from `n*2`. Predict the value of `doubled` when `n` goes from 3 to 4.

Generated columns require SQLite 3.31.0+. Check successful creation and readback before interpreting the invalid declarations.

From the clone root, use a fresh literal `:memory:` connection for each numbered file. Set `.mode box`, `.headers on`, `.nullvalue NULL` and `.bail off` on separate lines. Use `.show` to check the display settings and database name. [Startup and confinement checks](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

For typed input, qualify a safe-mode prompt and enter the reviewed SQL directly. Enter the entire numbered file on its empty connection. For file loading, qualify a separate confined non-safe launch and use the literal `.read` commands below. The diagnostic line numbers can differ with the delivery method.

## [01-virtual-generated-column.sql](01-virtual-generated-column.sql)

The virtual expression gives `(3,6)` and then `(4,8)` after the update.

Run the whole file on the empty connection.

```text
.read lessons/026/01-virtual-generated-column.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-stored-generated-column.sql](02-stored-generated-column.sql)

The stored generated column is recomputed when the base value changes. Expect `(4,8)`.

Run the whole file on the empty connection.

```text
.read lessons/026/02-stored-generated-column.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-reject-generated-write.sql](03-reject-generated-write.sql)

A direct write to the generated column fails. The row count remains 0.

Run the whole file on the empty connection.

```text
.read lessons/026/03-reject-generated-write.sql
```

Enter `.quit` and wait for status 1 before opening the next connection.

## [04-reject-nondeterministic-column.sql](04-reject-nondeterministic-column.sql)

A generated expression using random() fails the determinism requirement. The catalog count for parcel remains 0.

Run the whole file on the empty connection.

```text
.read lessons/026/04-reject-nondeterministic-column.sql
```

Expressions can use constants, same-row columns and deterministic scalar functions. Dependencies may include a named INTEGER PRIMARY KEY column, but a direct ROWID reference is forbidden. Subqueries, aggregate, window and table-valued functions are disallowed, and dependencies cannot form a cycle. A generated column cannot have a DEFAULT or be part of the primary key. The table needs at least one ordinary column. On the target version, ALTER TABLE ADD COLUMN allows a VIRTUAL generated column and disallows a STORED one. [Chapter 09 schema restrictions](../../course/09-strict-and-generated-columns.md#restricted-dependencies-keep-the-derivation-a-row-contract)

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

Prerequisites: [Identify constraint truth and rejection](../014/README.md) · [Read the surviving rows after DML](../015/README.md).

[Course chapter](../../course/09-strict-and-generated-columns.md) · [Lesson 027](../027/README.md)
