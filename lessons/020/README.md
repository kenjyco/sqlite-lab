# Foreign-key activation and deferred enforcement

Which branch can insert a child for parent 9 before that parent exists, and what happens at COMMIT if the parent is still missing?

Prerequisites: [Lesson 014](../014/README.md) and [Lesson 017](../017/README.md).

From the supplied course folder, use the [native startup guide](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt) to choose one interactive route and qualify its executable and exact launch before starting. Qualify a safe shell for typed SQL or a separately confined non-safe shell for the exact reviewed literal `.read` inputs below. Stay with your chosen route for the session.

For each numbered file, launch the qualified shell with the literal `:memory:` argument and without `-bail` to open a fresh connection. No fixture is needed. At the prompt, set `.mode box`, `.headers on`, `.nullvalue NULL` and `.bail off` on separate lines. On the recorded SQLite 3.49.2 build, check the display settings and `filename: :memory:` with `.show`. It does not report `.bail`. After a deliberate error, continue with the next statement and check the recovery results and returned prompt.

Foreign keys require SQLite 3.6.19 or later and a build with foreign-key and trigger support. After checking the display, manually enter the following six statements on each numbered file's fresh, empty connection, outside any transaction or savepoint.

```sql
PRAGMA foreign_keys=1;
PRAGMA foreign_keys;
PRAGMA foreign_keys=0;
PRAGMA foreign_keys;
PRAGMA foreign_keys=1;
PRAGMA foreign_keys;
```

Require the three readbacks to be 1, 0 and 1. Stop if any is wrong or missing. These six manual statements are separate from the numbered file's own setting and readback before DDL.

Only after all three readbacks match, use the indicated numbered file on that same connection. For typed input, enter its complete SQL in order without `.read`. Typed diagnostics can have different line numbers. If you chose file loading, use only the matching literal `.read` command below instead. All deliberate errors and recovery statements below are inside their numbered files.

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
