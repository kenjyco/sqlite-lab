# 04 — Subqueries and aggregation

[Course index](README.md) · Previous: [Rows, sets and joins](03-rows-sets-and-joins.md) · Next: [Schema, identity and constraints](05-schema-identity-and-constraints.md)

A join can produce a row for every matching pair. What if you need to know only whether any partner exists, choose one value, or summarize a whole group? In each case, start by asking what one result row represents. Keep track of which rows the query has to work with and where an explicit sort takes effect.

## Ask one question per bin

[Lesson 011](../lessons/011/README.md) starts on a fresh in-memory connection. Its [fixture](../lessons/011/setup.sql) creates two bins and loads their contents in this order.

```sql
CREATE TABLE bins(id INTEGER);
CREATE TABLE contents(bin INTEGER, value INTEGER);
INSERT INTO bins VALUES(1),(2);
INSERT INTO contents VALUES(1,9),(1,4);
```

### Test for a match

The first statement in [01-scalar-subquery-shapes.sql](../lessons/011/01-scalar-subquery-shapes.sql) places an inner query inside the outer SELECT list. Watch which bin the inner WHERE condition refers to.

```sql
SELECT id,EXISTS(SELECT 1 FROM contents WHERE bin=bins.id) FROM bins ORDER BY id;
```

**Predict.** Bin 1 has two matches and bin 2 has none. How many result rows will you see, and what will the second column report for each bin?

**Recorded observation**

```text
┌────┬──────────────────────────────────────────────────┐
│ id │ EXISTS(SELECT 1 FROM contents WHERE bin=bins.id) │
├────┼──────────────────────────────────────────────────┤
│ 1  │ 1                                                │
│ 2  │ 0                                                │
└────┴──────────────────────────────────────────────────┘
```

Each outer bin contributes one row. `EXISTS` yields integer 1 if the inner query has any rows and 0 if it has none. The value in the inner SELECT list is immaterial to that test. A join could expose both matching contents rows for bin 1. The existence flag answers the same yes-or-no question however many matches there are.

The inner reference to `bins.id` makes this a **correlated subquery**. Its answer depends on the current outer row. The two flags show what that dependency means for this fixture.

### Choose a value

The next statement asks each bin to supply one content value. Both SELECTs have an ORDER BY. Follow each sort on its own inputs.

```sql
SELECT id,(SELECT value FROM contents WHERE bin=bins.id ORDER BY value LIMIT 1) FROM bins ORDER BY id;
```

**Predict.** The fixture inserted 9 before 4. Which value should bin 1 supply? How will you tell whether bin 2 contributes a row?

**Recorded observation**

```text
┌────┬──────────────────────────────────────────────────────────────┐
│ id │ (SELECT value FROM contents WHERE bin=bins.id ORDER BY value │
├────┼──────────────────────────────────────────────────────────────┤
│ 1  │ 4                                                            │
│ 2  │ NULL                                                         │
└────┴──────────────────────────────────────────────────────────────┘
```

The inner `ORDER BY value LIMIT 1` chooses 4. The outer `ORDER BY id` orders the bins in the result. The shell shortens the long heading in box mode. That entire second column displays the scalar expression.

For bin 2, the inner query finds zero rows. In a scalar expression SQLite supplies SQL NULL in that case, so the outer result still contains the row for bin 2. Compare the visible NULL cell with Chapter 01's `SELECT 8 WHERE NULL;`, which returned zero rows. A scalar value alone also leaves open whether the inner query found no row or selected a row whose value was NULL. The existence test can answer that separate question. [SQLite subquery expressions](https://www.sqlite.org/lang_expr.html)

### Count rows and columns separately

This inner query has no reference to an outer row. It is **uncorrelated**, and it matches both contents rows without an explicit LIMIT.

```sql
SELECT (SELECT value FROM contents ORDER BY value);
```

**Predict.** How many values can the outer SELECT display? What does the inner order put first?

**Recorded observation**

```text
┌─────────────────────────────────────────────┐
│ (SELECT value FROM contents ORDER BY value) │
├─────────────────────────────────────────────┤
│ 4                                           │
└─────────────────────────────────────────────┘
```

SQLite takes the value from the first inner row in this scalar context, so the ordering gives 4. Without an inner ORDER BY, the query would leave the choice of first row unspecified.

The file now changes the shape of the inner SELECT list and then repeats the prior query on the same connection.

```sql
SELECT (SELECT bin,value FROM contents);
SELECT (SELECT value FROM contents ORDER BY value);
```

**Predict.** Could the first statement still supply a scalar if only one inner row matched? What should the repeated statement display after that attempt?

**Recorded observation**

```text
Parse error near line 4: sub-select returns 2 columns - expected 1
┌─────────────────────────────────────────────┐
│ (SELECT value FROM contents ORDER BY value) │
├─────────────────────────────────────────────┤
│ 4                                           │
└─────────────────────────────────────────────┘
```

SQLite rejects the first statement during preparation. A scalar expression here needs a single column. Several inner rows can supply a first row. Two columns would supply two values from that row. With `.bail off`, the shell continued to the in-file recovery query and displayed 4 again.

## Summarize rows in groups

[Lesson 012](../lessons/012/README.md) starts on a separate fresh connection with its own [readings fixture](../lessons/012/setup.sql).

```sql
CREATE TABLE readings(g TEXT,x INTEGER,label TEXT);
INSERT INTO readings VALUES('a',1,'first'),('a',NULL,'middle'),('a',1,'last'),('b',NULL,'only');
```

### Track a row count and a value count

The first statement in [01-groups-and-aggregate-scope.sql](../lessons/012/01-groups-and-aggregate-scope.sql) uses `GROUP BY g` so readings with the same `g` contribute to one group. Each aggregate then sees the rows in that group.

```sql
SELECT g,count(*),count(x),sum(x),total(x) FROM readings GROUP BY g ORDER BY g;
```

**Predict.** Count the rows and then the readings with a value in each group. What will the two sum functions have to work with for group b?

**Recorded observation**

```text
┌───┬──────────┬──────────┬────────┬──────────┐
│ g │ count(*) │ count(x) │ sum(x) │ total(x) │
├───┼──────────┼──────────┼────────┼──────────┤
│ a │ 3        │ 2        │ 2      │ 2.0      │
│ b │ 1        │ 0        │ NULL   │ 0.0      │
└───┴──────────┴──────────┴────────┴──────────┘
```

Find `first`, `middle`, `last` and `only` in the diagram. Start at each reading and follow its routes to the counts. Which routes stop, and which reach an aggregate?

![Four readings in groups a and b, with paths from every row to its row count and only non-NULL readings to the value aggregates](figures/group-inputs.svg)

*Each outline holds one group, and each reading has its own path to the row count.*

In group a, all three paths reach `count(*)`. The two paths from `first` and `last` also reach the value aggregates, so both occurrences of 1 contribute. The path down from `middle` stops at its NULL. Those paths explain the recorded `count(x)` of 2, integer sum 2 and real total 2.0. In group b, the `only` reading still reaches `count(*)`, giving 1. Its NULL leaves `count(x)` with no values to count, so it returns 0. Both sum functions skip NULL inputs. With no non-NULL inputs, `sum(x)` returns NULL and `total(x)` returns real zero. The box records one result row for each group. [SQLite aggregate functions](https://www.sqlite.org/lang_aggfunc.html)

### Filter groups or filter their input

The next two statements place the filter at different steps. In the first, `HAVING` tests a summary of each group. In the second, `WHERE` applies to the input readings and the query has no GROUP BY.

```sql
SELECT g,sum(x) FROM readings GROUP BY g HAVING count(x)>0 ORDER BY g;
SELECT count(*),sum(x) FROM readings WHERE 0;
```

**Predict.** Use the `count(x)` paths to decide which group satisfies `count(x)>0`. Now imagine removing all four readings before counting, as `WHERE 0` does. With no GROUP BY in that second query, will it display a result row? What would it contain?

**Recorded observation**

```text
┌───┬────────┐
│ g │ sum(x) │
├───┼────────┤
│ a │ 2      │
└───┴────────┘
┌──────────┬────────┐
│ count(*) │ sum(x) │
├──────────┼────────┤
│ 0        │ NULL   │
└──────────┴────────┘
```

The HAVING query keeps group a because it has non-NULL readings. The second query has zero input rows and still produces one summary row, with count 0 and a NULL sum. With `GROUP BY g` over that same empty input, there would be zero groups and therefore zero result rows. That last comparison follows from the grouping rule. The numbered file runs only the ungrouped empty-input case. [SQLite SELECT processing](https://www.sqlite.org/lang_select.html)

### Ask which parts of a summary are predictable

The third column of the next result comes from counting group members. Look at how the query gets the second column.

```sql
SELECT g,label,count(*) FROM readings GROUP BY g ORDER BY g;
```

**Predict.** Which labels could appear for a and for b? Does `ORDER BY g` give SQLite a rule for choosing among the labels in one group?

**Recorded observation**

```text
┌───┬───────┬──────────┐
│ g │ label │ count(*) │
├───┼───────┼──────────┤
│ a │ first │ 3        │
│ b │ only  │ 1        │
└───┴───────┴──────────┘
```

Here the count for a is fixed at 3, and this run displays `first` as its label. A **bare column** like `label` appears in the result without being grouped or aggregated. For this query SQLite can take it from any member of the group. Group a could also supply `middle` or `last`. Group b has only one member, so its sole possible label is `only`. The outer ORDER BY sorts the finished groups by `g`. Choosing a particular reading takes a separate selection rule, like the inner order in the bin query.

### Put a summary where a row condition belongs

The last two statements return to the distinction between row filtering and group summaries. The first tries to use `sum(x)` in a WHERE condition on the readings. The final statement repeats the original grouped summary on the same connection.

```sql
SELECT x FROM readings WHERE sum(x)>0;
SELECT g,count(*),count(x),sum(x),total(x) FROM readings GROUP BY g ORDER BY g;
```

**Predict.** When WHERE is deciding whether to keep one reading, which group sum could it use? What should the final statement display?

**Recorded observation**

```text
Parse error near line 5: misuse of aggregate function sum()
  SELECT x FROM readings WHERE sum(x)>0;
                 error here ---^
┌───┬──────────┬──────────┬────────┬──────────┐
│ g │ count(*) │ count(x) │ sum(x) │ total(x) │
├───┼──────────┼──────────┼────────┼──────────┤
│ a │ 3        │ 2        │ 2      │ 2.0      │
│ b │ 1        │ 0        │ NULL   │ 0.0      │
└───┴──────────┴──────────┴────────┴──────────┘
```

SQLite rejects the first statement during preparation. The caret points to `sum(x)`. In this WHERE clause, SQLite is still determining which rows enter the aggregate. The earlier HAVING clause evaluates its condition once the rows have been grouped. The last statement runs successfully and shows the original two group rows again.

## Replay and source trail

The displays are excerpts from whole-file loads on the qualified Linux/ARM64 SQLite 3.49.2 shell, with headers, box mode, visible NULL and `.bail off`. Each lesson loads its own fixture once on a fresh, confined non-safe `:memory:` connection, then loads its numbered file there. The intentional failures and successful readbacks are part of the files. Both interactive runs returned to the prompt and exited 1 after `.quit`. The separate whole-file batch runs also exited 1. The status records the error even when a later statement succeeds. [Native startup guide](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

A result row can carry an existence flag, a selected value or a summary. In each case you can explain where the row came from, even when one of its cells is NULL. The queries relied on whatever rows the fixtures supplied. What determines which rows a table can hold in the first place? Continue to [Schema, identity and constraints](05-schema-identity-and-constraints.md).
