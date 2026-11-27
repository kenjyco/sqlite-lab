# Join cardinality and outer-row filtering

Where does blue disappear when a condition moves from ON to WHERE?

Prerequisites: [Lesson 008](../008/README.md), [Lesson 003](../003/README.md).

From the clone root, inspect the source and choose one input route **before launching**: type the complete SQL with safe mode retained, or load the reviewed files with `.read` in confined non-safe mode. Qualify the chosen route using the [startup and file-input requirements](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt), then open a fresh `sqlite3` connection to literal `:memory:`. Never switch protection modes mid-session. At each new prompt enter:

```text
.mode box
.headers on
.nullvalue NULL
.bail off
.show
```

Check the settings and `filename: :memory:` at `.show`. Load setup once, then the complete numbered file on this handle. For typing, enter the same fixture and file SQL in that order; omit `.read`. Continue with the marked manual exercise on the same handle.

The whole-file observations used Linux/ARM64 SQLite 3.49.2. Ordinary macOS replay remains unverified. [Recorded teaching and interpretation](../../course/03-rows-sets-and-joins.md)

## [01-join-predicates.sql](01-join-predicates.sql)

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/010/setup.sql
.read lessons/010/01-join-predicates.sql
```

## Count the matching pairs

Check the first result from the file: one row with `1, red, 1`. [Join cardinality](../../course/03-rows-sets-and-joins.md#match-rows-across-two-tables)

## Follow blue through the LEFT JOIN

Check the next two results: `(1, 1)` and `(2, NULL)` in the first, then only `(1, 1)` in the second. The three numbered queries have now finished. Keep this connection, with its `colors` and `tags` tables, open for the manual exercise below. [ON and WHERE comparison](../../course/03-rows-sets-and-joins.md#decide-what-counts-as-a-match-and-what-passes-a-filter)

## Leave a column name unqualified

Both tables have an `id` column. Which one can SQLite infer from the SELECT list? Enter this statement by hand.

```sql
SELECT id FROM colors JOIN tags ON colors.id=tags.id;
```

Expect an **ambiguous column name** diagnostic for `id`. Equating the two ids in `ON` leaves both names in scope. At the next prompt on the same connection, repeat the inner join with qualified names.

```sql
SELECT c.id,c.name,t.flag FROM colors AS c JOIN tags AS t ON t.id=c.id ORDER BY c.id;
```

Expect **1, red, 1** again. This qualified query restores the original three-column projection as well as naming each source explicitly. Both manual statements are outside the numbered file. [Recorded manual error and correction](../../course/03-rows-sets-and-joins.md#name-the-column-you-want)

At the returned prompt, enter `.quit` and wait for exit. The manual error exercise gives this session status 1. Closing the connection discards its memory database.

The separate batch input contains the fixture followed by the complete numbered file, with no manual exercise; it exits 0.

[Course chapter](../../course/03-rows-sets-and-joins.md) · [Lesson 011](../011/README.md)
