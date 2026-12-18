# Join cardinality and outer-row filtering

Where does blue disappear when a condition moves from ON to WHERE?

Prerequisites: [Lesson 008](../008/README.md), [Lesson 003](../003/README.md).

From the course folder, [qualify one input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before starting. Type reviewed SQL in safe mode, or use the literal `.read`
commands below in a separately confined non-safe shell. Stay on that route.

Start a fresh `:memory:` connection without `-bail`.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off` directly.
Use `.show` to check the display and `filename: :memory:`.

For safe typing, enter the complete [fixture](setup.sql) once. Wait for the
prompt and stop on any error or unexpected output. Then type the whole
numbered file on that connection.
Keep it open for the manual ambiguity error and the corrected query.

The whole-file observations used Linux/ARM64 SQLite 3.49.2. Ordinary macOS replay remains unverified. [Recorded teaching and interpretation](../../course/03-rows-sets-and-joins.md)

## [01-join-predicates.sql](01-join-predicates.sql)

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/010/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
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
