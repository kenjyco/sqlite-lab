# Foreign-key activation and deferred enforcement

Which branch can insert a child for parent 9 before that parent exists, and what happens at COMMIT if the parent is still missing?

Prerequisites: [Lesson 014](../014/README.md) and [Lesson 017](../017/README.md).

From the clone root, qualify one interactive input route for each numbered file using the [native startup guide](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). For file loading, start a confined non-safe shell without `-bail` and use the literal `.read` commands below. For safe typed input, start the separately qualified safe shell and enter the complete SQL from each indicated file in order. Typed diagnostics can have different line numbers.

Use a fresh literal `:memory:` connection for each numbered file. Run the enforcement check below on the handle that will execute the file. Set `.mode box`, `.headers on`, `.nullvalue NULL` and `.bail off` on separate lines. Check the settings and memory database name with `.show`. After an intentional error, continue from the next statement.

Foreign keys require SQLite 3.6.19 or later and a build with foreign-key and trigger support. Before each numbered file, enter this manual qualification on that file's fresh, empty connection, outside any transaction or savepoint:

```sql
PRAGMA foreign_keys=1;
PRAGMA foreign_keys;
PRAGMA foreign_keys=0;
PRAGMA foreign_keys;
PRAGMA foreign_keys=1;
PRAGMA foreign_keys;
```

Require the three readbacks to be 1, 0 and 1. Stop before loading the file if any is wrong or missing. Keep the same handle for the numbered file; it repeats its own setting and readback before DDL. These six qualification statements are manual inputs, not a separate source file. All deliberate errors and recovery statements below are inside their numbered files.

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

At the returned prompt, enter `.quit` and wait for exit. Expect status 0 for this file. Closing the connection discards its memory database.

## Other relationship rules

The numbered files test activation and timing with a single numeric key. For nullable child keys, parent uniqueness and collation, and RESTRICT versus NO ACTION, see [Read other relationship rules in a schema](../../course/07-foreign-keys-and-upsert.md#read-other-relationship-rules-in-a-schema).

In file order, the separate whole-file batch processes exited 0, 1, 1, 0 at EOF. The batch readbacks document the settings after the run. Check each readback before proceeding in interactive replay. These observations used Linux/ARM64 SQLite 3.49.2. The compatibility target is 3.43.2. Ordinary macOS replay remains unverified.

[Course chapter](../../course/07-foreign-keys-and-upsert.md) · [Lesson 021](../021/README.md)
