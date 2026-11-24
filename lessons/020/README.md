# Foreign-key activation and deferred enforcement

Which branch can insert a child for parent 9 before that parent exists, and what happens at COMMIT if the parent is still missing?

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:` for each numbered file. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

Before loading each file, check foreign-key support on its fresh, empty autocommit connection. Set `PRAGMA foreign_keys=ON;` and query `PRAGMA foreign_keys;` for 1. Set OFF and query for 0, then restore ON and query for 1. Stop before loading the file if any readback is wrong or missing. The file repeats its own setting and readback before DDL.

## [01-valid-parent.sql](01-valid-parent.sql)

With enforcement at 1, inserting a matching parent and child gives `(1,1)`.

Run the whole file on the empty connection.

```text
.read lessons/020/01-valid-parent.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-immediate-orphan.sql](02-immediate-orphan.sql)

With enforcement at 1, the immediate orphan insert fails and the child count is 0.

Run the whole file on the empty connection.

```text
.read lessons/020/02-immediate-orphan.sql
```

Enter `.quit` and wait for status 1 before opening the next connection.

## [03-failed-deferred-commit.sql](03-failed-deferred-commit.sql)

The deferred orphan insert succeeds. COMMIT fails, leaving count 1 inside the active transaction. ROLLBACK succeeds and the count becomes 0.

Run the whole file on the empty connection.

```text
.read lessons/020/03-failed-deferred-commit.sql
```

Enter `.quit` and wait for status 1 before opening the next connection.

## [04-repair-deferred-key.sql](04-repair-deferred-key.sql)

The enforcement readbacks before and inside BEGIN are both 1. Changing the setting inside the transaction has no effect. Adding parent 9 repairs the relationship and the committed child references 9.

Run the whole file on the empty connection.

```text
.read lessons/020/04-repair-deferred-key.sql
```

## Other relationship rules

These rules explain how to reason about relationships beyond the fixture.

- Any NULL component in a composite child key exempts it from matching a parent.
- A parent key names primary-key or collectively unique columns. A supporting unique index must use the parent columns' declared collations. SQLite applies the parent's affinity to the child value and uses the parent's collation for comparison.
- RESTRICT acts immediately even on a deferred constraint. Deferred NO ACTION can leave a violation until COMMIT.

At the returned prompt, enter `.quit` and wait for exit. Expect status 0 for this file. Closing the connection discards its memory database.

[Goal 020](../../goals/020.md) · [Course chapter](../../course/07-foreign-keys-and-upsert.md) · [Lesson 021](../021/README.md)
