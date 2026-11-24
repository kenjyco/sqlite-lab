# 03 — Rows, sets and joins

[Course index](README.md) · Previous: [Storage, affinity and comparison](02-storage-affinity-and-comparison.md) · Next: [Subqueries and aggregation](04-subqueries-and-aggregation.md)

A query is not simply a lookup that returns “the matching record.” It constructs
a result whose **multiplicity** matters: a value may occur more than once,
several matching pairs may be produced, or no row may survive a predicate.
Before reaching for DISTINCT to repair an unexpected result, account for where
each output row came from.

The previous chapters established predicates and explicit ordering. Here we
combine those ideas with row sources. The derivations describe logical SQL
semantics, not a promise about the engine's physical evaluation or join order.

Try the native left join with `flag=1` first in ON, then in WHERE. The first gives `(1,1)` and `(2,NULL)`. The second keeps only `(1,1)`. Account for blue as an unmatched row before applying the outer filter.

The numbered lesson files were verified with native SQLite 3.49.2 on Linux/ARM64. The detailed tuples and binding error metadata below come from the historical Python 3.12.7 / SQLite 3.43.2 observations.

## Rows are not automatically a mathematical set

The row source example supplies a row source directly with VALUES, without a stored table:

```sql
SELECT column1 AS n FROM (VALUES(2),(1),(2)) ORDER BY n;
```

The source exposes a column named `column1`; projection renames it `n` in the
result. The recorded rows were `[(1,), (2,), (2,)]`. Ordinary SELECT retains
both copies of 2. ORDER BY sorts the result but does not remove duplicates.

The controlled variation is:

```sql
SELECT DISTINCT column1 AS n FROM (VALUES(2),(1),(2)) ORDER BY n LIMIT 1 OFFSET 1;
```

Reason in terms of successive result properties: the projected values are
2, 1, 2; DISTINCT reduces them to the distinct values 1 and 2; explicit ordering
places 1 before 2; OFFSET skips one and LIMIT keeps one. The recorded result
was `[(2,)]`. This is a semantic derivation, not an instrumented pipeline of
internal engine operations. DISTINCT concerns the projected rows: it should
not be added merely because two rows happen to look alike without first asking
whether they represent two meaningful occurrences.

The boundary separates a valid empty slice from invalid name resolution:

```sql
SELECT column1 AS n FROM (VALUES(1)) LIMIT 0;
SELECT column1 AS n, n+1 FROM (VALUES(1));
```

The first returned column `n` and `[]`, successfully. The second failed with
code 1 / `SQLITE_ERROR`, `no such column: n`, and no result. In this SELECT,
`n` is an output alias, not an input column that a sibling output expression
can reference. The baseline's ORDER BY can use that alias; this does not make
aliases available everywhere. The safe habit is to identify each clause's
actual source names rather than assume left-to-right assignment among result
expressions.

## Compound queries make multiplicity an explicit choice

The compound query example constructs the same repeated values from separate SELECTs:

```sql
SELECT 2 AS n UNION ALL SELECT 1 UNION ALL SELECT 2 ORDER BY n;
```

Recorded result: `[(1,), (2,), (2,)]`. UNION ALL combines all occurrences.
Replace it with the source's set-operation variation:

```sql
SELECT 2 AS n UNION SELECT 1 UNION SELECT 2 ORDER BY n;
SELECT 1 AS n UNION SELECT 2 EXCEPT SELECT 1 ORDER BY n;
SELECT 1 AS n INTERSECT SELECT 1 ORDER BY n;
```

These three independent queries returned `[(1,), (2,)]`, then `[(2,)]`, then
`[(1,)]`. UNION removes duplicate rows. EXCEPT retains left-side values not
present on the right; INTERSECT retains common values. These set operations
remove duplicates, unlike UNION ALL.

SQLite groups a chain of compound operators left to right. In the second
statement, first combine 1 and 2 with UNION, then remove 1 with EXCEPT. Do not
import an assumed precedence rule from arithmetic or another SQL dialect.
The final ORDER BY applies to the complete compound result. None of these
observations establishes any intermediate set-operation order, nor should
apparent sorting from deduplication be used in place of a final ORDER BY.

Every arm must supply the same number of output columns. The exact boundary
`SELECT 1 UNION SELECT 1,2;` failed preparation with code 1 / `SQLITE_ERROR`.
The observed message identified SELECTs on the two sides of UNION with different
numbers of result columns. That is an invalid result shape, not an empty set.

A useful design question is therefore: are repeated occurrences meaningful?
If they are, UNION ALL directly expresses that requirement. If the desired
answer is distinct rows, UNION expresses a different requirement. The lesson
measures values and counts, not a speed comparison between the operators.

## A join constructs pairs, not just a flag

The join example uses two tiny relations:

```sql
CREATE TABLE colors(id INTEGER, name TEXT);
CREATE TABLE tags(id INTEGER, flag INTEGER);
INSERT INTO colors VALUES(1,'red'),(2,'blue');
INSERT INTO tags VALUES(1,1);
```

An inner join selects matching pairs:

```sql
SELECT c.id,c.name,t.flag FROM colors AS c JOIN tags AS t ON t.id=c.id ORDER BY c.id;
```

Only red has a matching tag, giving the recorded `[(1, 'red', 1)]`. The aliases
`c` and `t` qualify which input supplies a column. A join does not inherently
return one output row per left row: each matching pair contributes a row.
For example, **unexecuted reasoning**, if two right-hand tag rows matched red,
there would be two matching red/tag pairs. That extra fixture was not run.
Sorting by `c.id` alone would not distinguish two such equal-id output rows;
a meaningful total order would require further keys if their relative order
mattered. The actual fixture has only one tag.

LEFT JOIN changes what happens when there is no matching pair. It preserves
the unmatched left row, filling right-hand columns with SQL NULL. The two
variation queries differ only in the placement of the flag restriction:

```sql
SELECT c.id,t.flag FROM colors AS c LEFT JOIN tags AS t ON t.id=c.id AND t.flag=1 ORDER BY c.id;
SELECT c.id,t.flag FROM colors AS c LEFT JOIN tags AS t ON t.id=c.id WHERE t.flag=1 ORDER BY c.id;
```

The first returned `[(1, 1), (2, None)]`; the second returned `[(1, 1)]`.
Track blue through the logical rules:

1. With the flag predicate in ON, it restricts which right-hand rows can match.
   Blue has none, so LEFT JOIN supplies a NULL-extended output row.
2. With the flag predicate in WHERE, blue is still initially preserved by the
   outer join, but its NULL flag compared with 1 is UNKNOWN.
3. WHERE keeps only true predicates, so that NULL-extended row is removed.

This is the earlier NULL lesson at a larger scale. Moving a predicate from ON
to WHERE is not merely cosmetic for an outer join. Choose whether it defines
an acceptable **match** or filters the **joined result**.

## Equal join keys do not erase ambiguous names

The boundary query is:

```sql
SELECT id FROM colors JOIN tags ON colors.id=tags.id;
```

Both inputs expose `id`, so the unqualified projected name is ambiguous.
The equality in ON does not tell SQLite which column the output expression
names. The recorded `OperationalError`, code 1 / `SQLITE_ERROR`, had message
`ambiguous column name: id`; no query result was produced. Qualifying columns,
as the successful source queries do, makes intent explicit without a custom
query wrapper or inference rule.

## Check cardinality before inspecting display

Trace the actual fixtures on paper, then compare with the source and measured
lesson tables:

- Why are there three baseline rows in both the VALUES and compound SELECT examples, despite only two
  distinct numeric values? Which exact keyword changes that property?
- Why does LIMIT 0 succeed while the sibling-alias expression fails, although
  neither prints a data row?
- In the two LEFT JOIN variations, where does blue cease to have an output
  row? Explain using SQL UNKNOWN rather than Python `None` truthiness.

A correct explanation should account for every row, not merely match the first
printed value. It should also identify the final ORDER BY in each multirow
example. No output order follows from VALUES order, insertion order, a chosen
join plan or an incidental set-operation implementation.

## Replay and source trail

Start each independent branch in a fresh literal `:memory:` session from the [native startup guide](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). Load its fixture once where directed, then run the named file in full. Compare each diagnostic and its recovery with the lesson. Quit and wait before opening a fresh branch.

First compare VALUES, UNION and UNION ALL. In Lesson 010 load the join fixture and recover from the ambiguous `id` by qualifying the two inputs.

- [Row sources and slicing](../lessons/008/README.md) · [01-row-order-and-alias-scope.sql](../lessons/008/01-row-order-and-alias-scope.sql)
- [Compound multiplicity](../lessons/009/README.md) · [01-compound-query-shapes.sql](../lessons/009/01-compound-query-shapes.sql)
- [Joins and predicates](../lessons/010/README.md) · [setup.sql](../lessons/010/setup.sql) · [01-join-predicates.sql](../lessons/010/01-join-predicates.sql)

Official background: SQLite [SELECT](https://www.sqlite.org/lang_select.html)
explains simple and compound results, joins and ordering. It is a live document,
not a frozen 3.43.2 manual; this chapter uses only the fixed lesson syntax and
recorded runtime, with no dependence on newer join or SELECT features.

**Takeaway:** keep duplicates, set operations, matching pairs and NULL-extended
rows conceptually separate. Next, [subqueries and aggregation](04-subqueries-and-aggregation.md)
asks a different question: when do you want all matching pairs, only an answer
about existence, one selected value, or a summary of many rows?
