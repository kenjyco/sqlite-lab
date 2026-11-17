# 01 — Expressions, NULL and errors

[Course index](README.md) · Next: [Storage, affinity and comparison](02-storage-affinity-and-comparison.md)

Before a database has tables, SQLite can evaluate an expression. That small
starting point lets us separate three questions that remain important in much
larger queries: **Did the statement succeed? How many rows did it return? What
values are inside those rows?** A missing value, a missing row and a failed
statement are different answers.

The observations here come from the linked lessons, run through Python 3.12.7's
standard-library `sqlite3` binding linked to SQLite 3.43.2. Python prints rows as
lists of tuples and represents returned SQL NULL with `None`. SQLite, not Python,
evaluates these SQL expressions. CLI startup, formatting, diagnostics and exit
behavior remain unverified. The SQL blocks below are exact statements from the
lesson sources; they are reading excerpts, not a replacement replay procedure.

## One expression, one row, one name

Goal 001 begins with:

```sql
SELECT 1 AS answer;
```

The recorded cursor columns were `('answer',)` and its fetched rows `[(1,)]`.
The outer list contains one row; that row's tuple contains one integer. `AS`
gives the output column a name. It does not create a table or save the value.
Without a FROM clause, this SELECT can still produce a row of expressions.

The controlled variation changes the expression, not the shape of the result:

```sql
SELECT 1 + 1 AS answer;
```

It returned `[(2,)]` under the same column name. In contrast, the malformed
`SELEC 1 AS answer;` failed with `OperationalError`, code 1 / `SQLITE_ERROR`,
and the observed message `near "SELEC": syntax error`. There were no cursor
columns or fetched rows for that statement. SQLite could not prepare the
statement; it did not successfully evaluate an expression to NULL.

The lesson's Python program chooses process status 0 for success and 1 for a
caught SQLite error, after closing the connection. These statuses are host
policy, not SQLite SQL values. Python's `execute` includes preparation and
execution: its error location is not a trace of separate internal engine stages.

## A row source separates projection, selection and order

Goal 002 introduces a tiny table so that choosing rows and choosing columns
become visibly different operations. Its exact setup is:

```sql
CREATE TABLE sample(n INTEGER NOT NULL, label TEXT NOT NULL);
INSERT INTO sample VALUES (2,'beta'),(1,'alpha');
```

Read `SELECT label` as a projection: it asks for the label column, not the whole
stored row. Read WHERE as a row-selection condition. ORDER BY specifies the
output order independently of which columns are projected:

| Exact source query after setup | Recorded fetched rows |
|---|---|
| `SELECT label FROM sample ORDER BY n;` | `[('alpha',), ('beta',)]` |
| `SELECT label FROM sample WHERE n > 1 ORDER BY n;` | `[('beta',)]` |
| `SELECT label FROM sample WHERE n > 2 ORDER BY n;` | `[]` |

Although beta was inserted first, `ORDER BY n` puts alpha first. Insertion
sequence is not a substitute for ORDER BY. The third query succeeds and still
has a column named `label`, but has no data rows. It has not produced a NULL
label.

The negative case attempts `INSERT INTO sample VALUES (NULL,'bad');`.
Explicit NOT NULL is a rule on accepted data, so this is rejected with
`IntegrityError`, extended code 1299 / `SQLITE_CONSTRAINT_NOTNULL`. The source
then runs the baseline ordered SELECT **in the same connection** and observes
both original labels, with no bad row. Checking surviving state tells us more
than a nonzero status alone. This does not establish persistence or a general
transaction-recovery rule; the connection is memory-only.

## NULL changes predicates, not just display

SQL NULL stands for missing or unknown information. Equality cannot establish
that two unknown values are equal. Goal 003 makes the difference between an
unknown comparison and an explicit NULL test concrete:

```sql
SELECT NULL=NULL, NULL IS NULL, 1 AND NULL, 0 AND NULL;
SELECT 2 NOT IN (1,NULL), coalesce(NULL,7), CASE WHEN NULL THEN 1 ELSE 9 END;
```

The first statement returned `[(None, 1, None, 0)]`; the second returned
`[(None, 7, 9)]`. Here integer 1 and 0 are SQLite's true and false predicate
results; `None` represents SQL NULL, often called UNKNOWN when discussing truth.

Why can false AND unknown be false while true AND unknown remains unknown?
For the conjunction to be true, both operands must be true. A known false
operand rules that out; a known true operand leaves the answer dependent on
the unknown one. This is SQL three-valued reasoning, not Python truth testing.

Similarly, 2 differs from the known list member 1, but comparison to the NULL
list member is unknown. The whole `2 NOT IN (1,NULL)` is therefore unknown,
not true. The variation `SELECT 2 NOT IN (1,3);` returned `[(1,)]`.
The other variation, `SELECT 1=1, 1 IS NULL, 1 AND 1, 0 AND 1;`, returned
`[(1, 0, 1, 0)]`. Replacing unknown inputs with known values lets each predicate
resolve without changing SQL's truth rules.

WHERE retains only rows for which its predicate is true; false and unknown
both fail to retain a row. Likewise, CASE WHEN takes its THEN branch only for
a true condition. That explains the observed 9 in the CASE expression, while
`coalesce(NULL,7)` explicitly supplies the first non-NULL value, 7.

The boundary compares two source statements:

```sql
SELECT 8 WHERE NULL;
SELECT missing_column;
```

The first succeeded with column `8` and rows `[]`. The second failed name
resolution with code 1 / `SQLITE_ERROR` and `no such column: missing_column`.
Unknown **data** is permitted; an unresolved SQL name is not a missing-data
value.

## Numbers have kinds, and conversion is not validation

Even before column declarations matter, the kinds of expression operands
matter. Goal 004 pairs a value with `typeof()` so we can inspect both:

```sql
SELECT 5/2, typeof(5/2), CAST('12x' AS INTEGER);
```

Recorded rows: `[(2, 'integer', 12)]`. With integer operands, division truncates
toward zero. The CAST result is more surprising: SQLite's integer conversion
uses the numeric prefix of this text. It is a conversion rule, not evidence
that the whole string was a valid integer representation.

The variation is:

```sql
SELECT 5/2.0, typeof(5/2.0), typeof(9223372036854775807+1);
```

It returned `[(2.5, 'real', 'real')]`. A real operand changes division to real
arithmetic. Addition overflowing the signed 64-bit integer range promotes to
real here. Only the overflowing result's **type** was selected; no exact printed
real value was measured by this query, and promotion is not a promise of exact
large-integer precision.

The boundary keeps successful unusual values separate from an actual error:

```sql
SELECT 1/0, CAST('x' AS INTEGER);
SELECT abs(-9223372036854775808);
```

The first returned `[(None, 0)]`: division by zero gives SQL NULL, while the text
with no integer prefix converts to 0. The second failed with code 1 /
`SQLITE_ERROR` and `integer overflow`. The positive magnitude of the minimum
signed 64-bit integer does not fit an integer result for `abs`. Do not generalize
addition's real promotion into a rule that every integer operation promotes.

## Functions transform values; availability is a separate question

Goal 005 extends expressions without introducing another row source:

```sql
SELECT length('map'), substr('planet',2,3), lower('ABC');
SELECT date('2020-02-28','+1 day'), typeof(date('2020-02-28'));
```

The recorded rows were `[(3, 'lan', 'abc')]`, then
`[('2020-02-29', 'text')]`. Substring positions are 1-based: starting at the
second character and taking three gives `lan`. Built-in `lower` handles the
ASCII letters in this example; it is not a promise of general Unicode case
conversion.

The date statement crosses a leap-day boundary using fixed input rather than
the current clock. The variation
`SELECT date('2020-02-28','+2 days'), strftime('%Y','2020-02-28');`
returned `[('2020-03-01', '2020')]`. Notice both the text year and the reported
text type of `date`: date functions do not establish a separate date storage
class.

Finally, `SELECT date('not-a-date');` returned `[(None,)]`, one row containing
SQL NULL. `SELECT missing_scalar(1);` then failed with code 1 / `SQLITE_ERROR`
and `no such function: missing_scalar`. This particular invalid date input is
accepted and converted to NULL; an unavailable function prevents evaluation.
Date/time support was present on the recorded build but may be omitted from
other builds. A missing `date` function would be a capability gap, not the
intended `missing_scalar` boundary.

## Check your model against the source

Without running additional SQL, classify these already recorded cases:

- `SELECT 8 WHERE NULL;`
- `SELECT date('not-a-date');`
- `SELECT 1/0, CAST('x' AS INTEGER);`
- `SELECT missing_column;`

The distinctions to find are zero rows, one NULL-containing row, a row containing
both NULL and integer zero, and a failed statement with no result. Inspect the
lesson sources' `fetchall()` and exception paths to check that classification.
Then explain why changing `5/2` to `5/2.0` changes a value's kind, whereas changing
`AS answer` would only rename a column (the latter is reasoning, not another
recorded experiment).

## Replay and deeper reading

Use the complete lesson procedures below, together with the shared
[host-binding runtime and isolation instructions](../goals/CONVENTIONS.md#host-binding-fallback)
and [resource limits](../goals/CONVENTIONS.md#resource-and-trust-limits).
They require a reviewed existing Python 3.11+ executable and linked SQLite
>=3.43.2, source review, a connection-free runtime gate and separate fixed
selectors. Each SQL invocation closes a fresh literal `:memory:` connection;
no state carries between lessons. The excerpts above do not replace setup,
error capture or closure. These observations are historical, not new replays.

| Study | Complete lesson and replay | Exact source | Original specification |
|---|---|---|---|
| 001 — expression and preparation | [Lesson](../lessons/001/README.md) | [lesson.py](../lessons/001/lesson.py) | [Goal 001](../goals/001.md) |
| 002 — projection and filtering | [Lesson](../lessons/002/README.md) | [lesson.py](../lessons/002/lesson.py) | [Goal 002](../goals/002.md) |
| 003 — three-valued predicates | [Lesson](../lessons/003/README.md) | [lesson.py](../lessons/003/lesson.py) | [Goal 003](../goals/003.md) |
| 004 — arithmetic and conversion | [Lesson](../lessons/004/README.md) | [lesson.py](../lessons/004/lesson.py) | [Goal 004](../goals/004.md) |
| 005 — scalar functions | [Lesson](../lessons/005/README.md) | [lesson.py](../lessons/005/lesson.py) | [Goal 005](../goals/005.md) |

Official background: SQLite's [expressions](https://www.sqlite.org/lang_expr.html),
[SELECT](https://www.sqlite.org/lang_select.html),
[core functions](https://www.sqlite.org/lang_corefunc.html) and
[date/time functions](https://www.sqlite.org/lang_datefunc.html). These are live
pages and may describe functionality newer than 3.43.2; the fixed syntax and
observations discussed here are limited to the lesson sources and that recorded
runtime, not every function or format now listed there.

**Takeaway:** first count rows, then inspect values and their kinds, and keep
errors separate from both. Next, [storage and affinity](02-storage-affinity-and-comparison.md)
explain why declaring a column INTEGER does not simply make every value an
integer—and why comparisons can depend on more than the displayed operands.
