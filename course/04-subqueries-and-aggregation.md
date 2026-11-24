# 04 — Subqueries and aggregation

[Course index](README.md) · Previous: [Rows, sets and joins](03-rows-sets-and-joins.md) · Next: [Schema, identity and constraints](05-schema-identity-and-constraints.md)

A join exposes matching pairs. Often that is more information than the question
requires. Perhaps you need to know whether any match exists, select one value,
or summarize all the matches. Those are different operations with different
rules for zero, one and many input rows.

Keep the previous chapter's cardinality accounting and the first chapter's
NULL rules close at hand. Both ideas matter when you ask one question per bin or per group.

In the native exercises, bin 2 gets an existence flag of 0 and a scalar result of NULL. An ungrouped aggregate over no input still emits one row, with count 0 and sum NULL. Predict the output unit before running each case.

The numbered lesson files were verified with native SQLite 3.49.2 on Linux/ARM64. The detailed tuples and binding error metadata below come from the historical Python 3.12.7 / SQLite 3.43.2 observations.

## Existence asks for a truth value, not a matching value

The subquery example creates two bins, with two contents rows for bin 1 and none for bin 2:

```sql
CREATE TABLE bins(id INTEGER);
CREATE TABLE contents(bin INTEGER, value INTEGER);
INSERT INTO bins VALUES(1),(2);
INSERT INTO contents VALUES(1,9),(1,4);
```

The baseline asks whether each bin has contents:

```sql
SELECT id,EXISTS(SELECT 1 FROM contents WHERE bin=bins.id) FROM bins ORDER BY id;
```

The recorded result was `[(1, 1), (2, 0)]`. EXISTS turns the presence or absence
of inner rows into integer 1 or 0. It does not return 9 or 4, and two matches
do not multiply the outer bin into two output rows.

The inner condition refers to `bins.id` from the outer query. That reference
makes it a **correlated subquery**: its logical answer depends on the current
outer bin. This describes meaning, not proof of a particular physical loop,
number of internal evaluations or query plan. The `SELECT 1` supplies an inner
projection, but EXISTS asks whether there are rows, not what values they project.
When existence is the actual question, express it directly rather than joining
all matches and then trying to remove the extra rows.

## A scalar subquery supplies one value, including NULL

The controlled variation keeps the outer bins but asks for a value:

```sql
SELECT id,(SELECT value FROM contents WHERE bin=bins.id ORDER BY value LIMIT 1) FROM bins ORDER BY id;
```

The recorded result was `[(1, 4), (2, None)]`. There are two distinct ordering
requirements here:

- The inner `ORDER BY value LIMIT 1` selects the smallest content value for
  each bin in this fixture: 4 precedes 9.
- The outer `ORDER BY id` orders the output bins. It does not decide which
  content value the inner query supplies.

For bin 2 the inner query has zero rows. In a scalar-expression context,
SQLite supplies SQL NULL for that empty subquery. The outer bin still exists,
so the whole SELECT has a row `(2, None)`. This is not a zero-row outer result,
and it differs from EXISTS returning 0. An empty scalar subquery also cannot,
by itself, distinguish “no matching row” from a matching row whose selected
value is NULL; that is a consequence of the scalar contract, not an extra
measured fixture here.

SQLite's scalar rule is permissive about **rows**, but not about **columns**.
The boundary demonstrates both parts:

```sql
SELECT (SELECT value FROM contents ORDER BY value);
SELECT (SELECT bin,value FROM contents);
```

The first returned `[(4,)]`, even though the inner query had two rows and no
explicit LIMIT. SQLite uses the first row of a scalar subquery. Its ORDER BY
makes the selected value meaningful here; without ordering, a particular first
value is not promised. This is SQLite behavior, not a claim that every SQL
engine accepts a multirow scalar subquery.

The second failed preparation with `OperationalError`, code 1 / `SQLITE_ERROR`,
and observed message `sub-select returns 2 columns - expected 1`. Two rows can
supply a first row; two columns cannot supply one scalar value in this context.
The failed statement produced no result metadata or rows. The source checks
that the successful first query returned 4 before attempting the second, so a
nonzero final status alone is not the evidence for both boundaries.

## Aggregates answer a question about a group

The aggregation example starts afresh with a different fixture:

```sql
CREATE TABLE readings(g TEXT,x INTEGER,label TEXT);
INSERT INTO readings VALUES('a',1,'first'),('a',NULL,'middle'),('a',1,'last'),('b',NULL,'only');
```

There are three rows in group a and one in group b. Now summarize them:

```sql
SELECT g,count(*),count(x),sum(x),total(x) FROM readings GROUP BY g ORDER BY g;
```

Recorded rows were:

```text
[('a', 3, 2, 2, 2.0), ('b', 1, 0, None, 0.0)]
```

This is a fetched-row excerpt, not the entire program output. Read the columns
in source order:

- `count(*)` counts rows, including rows whose x is NULL.
- `count(x)` counts non-NULL x values, not distinct values. Both occurrences
  of 1 in a contribute, so its count is 2, not 1.
- `sum(x)` ignores NULL inputs. For a, the two integer inputs sum to integer 2.
  For b, there is no non-NULL input and sum returns SQL NULL, not zero.
- `total(x)` also ignores NULL inputs but returns a real result: 2.0 for a,
  0.0 for b. It gives a different empty-input convention from sum.

Thus b's row count 1, value count 0, NULL sum and real zero total are all
consistent. The functions answer different questions. Replacing NULL with zero
just to simplify display would erase a meaningful distinction between absence
of non-NULL measurements and a numeric sum of zero.

GROUP BY changes the result's unit: one row describes a group, not one input
reading. ORDER BY g then orders those output groups. Neither grouping nor the
original INSERT sequence is a general output-order guarantee.

## Filtering rows and filtering groups are different questions

The first variation asks which groups contain any non-NULL x:

```sql
SELECT g,sum(x) FROM readings GROUP BY g HAVING count(x)>0 ORDER BY g;
```

It returned `[('a', 2)]`. HAVING evaluates a condition on groups; b fails because
its `count(x)` is 0. WHERE, by contrast, filters input rows before aggregation
in the logical query semantics. An aggregate of the very input being filtered
cannot be used there as though it were a property of each individual row.
The exact negative query is:

```sql
SELECT x FROM readings WHERE sum(x)>0;
```

It failed with code 1 / `SQLITE_ERROR` and observed message
`misuse of aggregate function sum()`. That failure is not an empty result.
Moving to a group-level question, as the HAVING variation does, is a semantic
choice rather than an error-suppression trick.

The second variation makes empty input especially clear:

```sql
SELECT count(*),sum(x) FROM readings WHERE 0;
```

WHERE 0 admits no input rows, yet the **ungrouped aggregate query** returned
one row: `[(0, None)]`. Count summarizes the empty input as zero; sum summarizes
it as NULL. The output is neither `[]` nor a single zero value.

Contrast this with a grouped query over empty input: with no groups, there
would be no output group rows. That comparison is a semantic deduction, not
an additional executed query in this lesson. The lesson measured the ungrouped
case above, not a new grouped-empty-input probe.

## A bare column is not a representative-row policy

The third variation is legal SQLite SQL:

```sql
SELECT g,label,count(*) FROM readings GROUP BY g ORDER BY g;
```

It recorded `[('a', 'first', 3), ('b', 'only', 1)]`. But `label` is neither a
group key nor an aggregate. It is a **bare column**. The query has not specified
which of a's three labels should represent that group. The observed `first`
is a member of a, not a stable promise to pick the earliest inserted row.
For b only one member label exists, so `only` is unambiguous in this fixture.

In particular, ORDER BY g sorts the already constructed output groups. It
cannot choose a's label. Do not turn one observed result into a rule such as
“GROUP BY keeps the first row.” To request a selected value, state a selection
rule explicitly—as the ordered scalar subquery did—or ask only for group keys
and aggregates when a summary is sufficient. This lesson does not execute a
replacement representative-row query or prescribe one without knowing the
intended rule.

## Check the four meanings of “nothing”

Inspect the exact sources and lesson results before answering:

| Case | What the recorded result says |
|---|---|
| Bin 2 under EXISTS | A bin output row whose existence flag is integer 0 |
| Bin 2 under scalar selection | A bin output row whose selected value is SQL NULL |
| Group b under the baseline aggregate | One group row, one input row, zero non-NULL x values |
| Ungrouped aggregate over WHERE 0 | One summary row, zero input rows, NULL sum |

Why do all four have an output row, while the first chapter's
`SELECT 8 WHERE NULL;` has none? Find the operation that constructs each output:
outer projection, scalar expression, grouping or ungrouped aggregation. Then
explain why a's count 3 is prescribed while its bare label `first` is only an
observation. This reasoning can be checked entirely by reading; no added SQL
experiment is needed.

## Replay and further study

Start each independent branch in a fresh literal `:memory:` session from the [native startup guide](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). Load its fixture once where directed, then run the named file in full. Compare each diagnostic and its recovery with the lesson. Quit and wait before opening a fresh branch.

Use the two fixtures separately. After the two-column scalar and aggregate-placement errors, rerun the indicated valid query to confirm that the connection is still usable.

- [Existence and scalar selection](../lessons/011/README.md) · [setup.sql](../lessons/011/setup.sql) · [01-scalar-subquery-shapes.sql](../lessons/011/01-scalar-subquery-shapes.sql)
- [Groups and aggregates](../lessons/012/README.md) · [setup.sql](../lessons/012/setup.sql) · [01-groups-and-aggregate-scope.sql](../lessons/012/01-groups-and-aggregate-scope.sql)

Official background: SQLite [expressions and subqueries](https://www.sqlite.org/lang_expr.html),
[aggregate functions](https://www.sqlite.org/lang_aggfunc.html) and
[SELECT, grouping and bare columns](https://www.sqlite.org/lang_select.html).
These are live documents and may describe post-3.43.2 additions. Only the fixed
lesson syntax and the recorded 3.43.2 behaviors above are used here; later
aggregate syntax is not required.

**Takeaway:** choose the output unit before writing the query: matching pair,
existence flag, selected scalar or group summary. Next,
[Schema, identity and constraints](05-schema-identity-and-constraints.md) moves
from asking questions of toy rows to defining which rows a table may contain
and how their identities behave. For another relational branch, continue to [CTEs and window frames](10-ctes-and-window-frames.md).
