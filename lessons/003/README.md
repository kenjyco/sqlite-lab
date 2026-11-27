# NULL and three-valued predicates

How does a row containing NULL look different from a query that returns zero rows?

Prerequisites: [Lesson 002](../002/README.md).

From the clone root, inspect the source and choose one input route **before launching**: type the complete SQL with safe mode retained, or load the reviewed files with `.read` in confined non-safe mode. Qualify the chosen route using the [startup and file-input requirements](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt), then open a fresh `sqlite3` connection to literal `:memory:`. Never switch protection modes mid-session. At each new prompt enter:

```text
.mode box
.headers on
.nullvalue NULL
.bail off
.show
```

Check the settings and `filename: :memory:` at `.show`. No setup fixture is needed. Load the complete numbered file, or type all its statements in order without `.read`. Continue with the marked manual exercise on the same handle.

The whole-file observations used Linux/ARM64 SQLite 3.49.2. Ordinary macOS replay remains unverified. [Recorded teaching and interpretation](../../course/01-expressions-null-and-errors.md)

## [01-null-predicates.sql](01-null-predicates.sql)

Run the whole file on the empty connection.

```text
.read lessons/003/01-null-predicates.sql
```

## Compare NULL with itself

Check the first result from the file: `NULL, 1, NULL, 0`. [Predicate explanation](../../course/01-expressions-null-and-errors.md#compare-or-test-a-value)

## Ask whether 2 is absent from a list

Check the second result: `NULL, 7, 9`. [Recorded comparison and fallback](../../course/01-expressions-null-and-errors.md#look-for-a-value-in-a-list)

## Replace the unknowns with known values

Check the next two results: `1, 0, 1, 0`, then `1`. [Known list members](../../course/01-expressions-null-and-errors.md#use-two-known-list-members)

## Distinguish zero rows from a missing name

The final statement in the file, `SELECT 8 WHERE NULL;`, succeeds with zero rows. After the file returns to the prompt, enter this statement **by hand**.

```sql
SELECT missing_column;
```

Expect a **no such column** diagnostic naming `missing_column`. At the next prompt on the **same connection**, enter the working filter manually.

```sql
SELECT 8 WHERE NULL;
```

Expect a successful empty result and a returned prompt. [NULL, empty results and name errors](../../course/01-expressions-null-and-errors.md#ask-for-a-name)

At the returned prompt, enter `.quit` and wait for exit. The manual error exercise gives this session status 1. Closing the connection discards its memory database.

The separate batch input contains the complete numbered file with no fixture or manual exercise; it exits 0.

[Course chapter](../../course/01-expressions-null-and-errors.md) · [Lesson 004](../004/README.md)
