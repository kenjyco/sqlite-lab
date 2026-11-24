# Join cardinality and outer-row filtering

Where does blue disappear when a condition moves from ON to WHERE?

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:`. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

## [01-join-predicates.sql](01-join-predicates.sql)

The inner join gives `(1,red,1)`. Blue survives the LEFT JOIN when the condition belongs to ON. Moving the condition to WHERE drops its NULL-extended row.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/010/setup.sql
.read lessons/010/01-join-predicates.sql
```

## Count the matching pairs

Which color has the same `id` as the one tag?

```sql
SELECT c.id,c.name,t.flag FROM colors AS c JOIN tags AS t ON t.id=c.id ORDER BY c.id;
```

Expect one row with **1, red, 1**. The inner join returns one row per matching pair. If there were two tags with `id=1`, each could form a separate pair with red, producing two output rows. The number of pairs follows from the match condition, regardless of the order SQLite visits the inputs.

## Follow blue through the LEFT JOIN

Predict where blue has a row and what its flag will be.

```sql
SELECT c.id,t.flag FROM colors AS c LEFT JOIN tags AS t ON t.id=c.id AND t.flag=1 ORDER BY c.id;
SELECT c.id,t.flag FROM colors AS c LEFT JOIN tags AS t ON t.id=c.id WHERE t.flag=1 ORDER BY c.id;
```

The first query returns **(1, 1)** and **(2, NULL)**. The `ON` condition defines matches. Blue has none, so `LEFT JOIN` supplies its row with a NULL flag.

The second query returns only **(1, 1)**. Its `ON` still leaves blue unmatched and the join supplies a NULL flag. The `WHERE` condition then asks whether that flag equals 1. The result is unknown, so blue fails the filter.

## Leave a column name unqualified

Both tables have an `id` column. Which one can SQLite infer from the SELECT list? Enter this statement by hand.

```sql
SELECT id FROM colors JOIN tags ON colors.id=tags.id;
```

Expect an **ambiguous column name** diagnostic for `id`. Equating the two ids in `ON` leaves both names in scope. At the next prompt on the same connection, repeat the inner join with qualified names.

```sql
SELECT c.id,c.name,t.flag FROM colors AS c JOIN tags AS t ON t.id=c.id ORDER BY c.id;
```

Expect **1, red, 1** again.

At the returned prompt, enter `.quit` and wait for exit. The manual error exercise gives this session status 1. Closing the connection discards its memory database.

[Goal 010](../../goals/010.md) · [Course chapter](../../course/03-rows-sets-and-joins.md) · [Lesson 011](../011/README.md)
