# NULL and three-valued predicates

How does a row containing NULL look different from a query that returns zero rows?

Prerequisites: [Lesson 002](../002/README.md).

From the course folder, [qualify one input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before starting. Type reviewed SQL in safe mode, or use the literal `.read`
commands below in a separately confined non-safe shell. Stay on that route.

Start a fresh `:memory:` connection without `-bail`.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off` directly.
Use `.show` to check the display and `filename: :memory:`.

No fixture is needed. Run the numbered file before the marked manual exercise on the same handle. After the name error, enter the recovery query and check that it returns to the prompt without a box or a new diagnostic.

The whole-file observations used Linux/ARM64 SQLite 3.49.2. Ordinary macOS replay remains unverified. [Recorded teaching and interpretation](../../course/01-expressions-null-and-errors.md)

## [01-null-predicates.sql](01-null-predicates.sql)

Run the whole file on the empty connection. Type all statements in order,
or use this command only on the file-loading route.

```text
.read lessons/003/01-null-predicates.sql
```

## Compare NULL with itself

Check the first result from the file: `NULL, 1, NULL, 0`. [Predicate explanation](../../course/01-expressions-null-and-errors.md#compare-or-test-a-value)

## Ask whether 2 is absent from a list

Check the second result: `NULL, 7, 9`. [Recorded comparison and fallback](../../course/01-expressions-null-and-errors.md#look-for-a-value-in-a-list)

## Replace the unknowns with known values

Check the third result, `1, 0, 1, 0`. Equality with itself is true for
1, which also makes `1 IS NULL` false. The two `AND` expressions now
have known inputs. The fourth result is `1` for `2 NOT IN (1,3)`.
[Which candidates would pass a filter?](../../course/01-expressions-null-and-errors.md#use-two-known-list-members)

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
