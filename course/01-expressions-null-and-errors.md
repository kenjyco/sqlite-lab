# 01 — Expressions, NULL and errors

[Course index](README.md) · [How the shell was started](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

At the `sqlite>` prompt, enter one SQL statement. The semicolon finishes it.

```sql
SELECT 1 AS answer;
```

```text
┌────────┐
│ answer │
├────────┤
│ 1      │
└────────┘
```

Read the box from the top down. **Did the statement succeed? How many rows did it return? What values are inside those rows?** Here the heading is `answer` and the only data row contains `1`. The boxes and diagnostics in this session come from the native SQLite 3.49.2 shell on Linux/ARM64. You can follow the whole session on this page.

## One expression, one row, one name

Change the first number and keep everything else the same. Which part of the display should change?

```sql
SELECT 2 AS answer;
```

```text
┌────────┐
│ answer │
├────────┤
│ 2      │
└────────┘
```

`SELECT` evaluates the expression, even without a table. `AS answer` names the result column. Changing the literal changed its value and kept the name and row count.

What if the expression itself has a missing value?

```sql
SELECT NULL AS answer;
```

```text
┌────────┐
│ answer │
├────────┤
│ NULL   │
└────────┘
```

There is still one row. The shell was configured to print the word `NULL` inside its cell. Now put the unknown value in a condition.

```sql
SELECT 8 WHERE NULL;
```

`WHERE` keeps a row only when its condition is true. Here zero rows qualify. Watch where the next prompt appears in this terminal excerpt.

```text
sqlite> SELECT 8 WHERE NULL;
sqlite>
```

### Make an error and recover

Misspell `SELECT` by one letter.

```sql
SELEC 1 AS answer;
```

```text
Parse error: near "SELEC": syntax error
  SELEC 1 AS answer;
  ^--- error here
```

The caret points at the word SQLite could not parse. The shell returned to the prompt. Enter the corrected statement in the same session.

```sql
SELECT 1 AS answer;
```

```text
┌────────┐
│ answer │
├────────┤
│ 1      │
└────────┘
```

A name can fail even when the statement has valid SQL syntax. Try a column name that has no source.

```sql
SELECT missing_column;
```

```text
Parse error: no such column: missing_column
  SELECT missing_column;
         ^--- error here
```

SQLite could parse the statement but could not resolve the name. Compare the diagnostic with the successful NULL cell and the silent, successful empty result above.

## Numbers have kinds, and conversion is not validation

Predict both columns. The first expression divides two integers. The second asks SQLite for the storage class of that result.

```sql
SELECT 5/2 AS quotient,
       typeof(5/2) AS kind;
```

```text
┌──────────┬─────────┐
│ quotient │  kind   │
├──────────┼─────────┤
│ 2        │ integer │
└──────────┴─────────┘
```

The comma leaves another expression to come. After the first line the shell showed `   ...>` and waited for the rest of the statement. Enter only the SQL in the block. With integer operands the quotient truncates toward zero. Now change the divisor in both expressions.

```sql
SELECT 5/2.0 AS quotient, typeof(5/2.0) AS kind;
```

```text
┌──────────┬──────┐
│ quotient │ kind │
├──────────┼──────┤
│ 2.5      │ real │
└──────────┴──────┘
```

The real operand `2.0` changes the arithmetic itself. The two values in the row tell us both the new quotient and its kind.

## Functions transform values; availability is a separate question

What day follows February 28 in a leap year? This build includes the date functions. Use a fixed date so the answer is independent of the day you read this.

```sql
SELECT date('2020-02-28','+1 day') AS day;
```

```text
┌────────────┐
│    day     │
├────────────┤
│ 2020-02-29 │
└────────────┘
```

```sql
SELECT date('2020-02-28','+2 days') AS day;
```

```text
┌────────────┐
│    day     │
├────────────┤
│ 2020-03-01 │
└────────────┘
```

The second increment crosses into March. SQLite's `date()` produces text. Dates have no separate SQLite storage class. Other builds can omit date functions.

Exit with the shell command `.quit` on its own line. The recorded shell exited with status 1 after the two deliberate errors. Its successful queries after each error are visible above. The status describes the whole process.

## A row source separates projection, selection and order

Open a fresh literal `:memory:` connection for Lesson 002. The verified Linux/ARM64 SQLite 3.49.2 session loaded its fixture once, returned to the prompt, and showed two rows, one row, then a direct return to the prompt for zero rows. A separate interactive path entered the setup and recovered from a rejected insert on the same connection.

Create `sample` and insert two rows, `beta` first and `alpha` second. The [setup source](../lessons/002/setup.sql) does both. The three queries are in [01-order-and-filter.sql](../lessons/002/01-order-and-filter.sql). Which label will `ORDER BY n` put first?

```sql
CREATE TABLE sample(n INTEGER NOT NULL, label TEXT NOT NULL);
INSERT INTO sample VALUES (2,'beta'),(1,'alpha');
```

| SQL entered at the native prompt | Values under the heading `label` |
|---|---|
| `SELECT label FROM sample ORDER BY n;` | Two rows, alpha then beta |
| `SELECT label FROM sample WHERE n > 1 ORDER BY n;` | One row, beta |
| `SELECT label FROM sample WHERE n > 2 ORDER BY n;` | Zero rows |

`SELECT label` chooses the output column (projection). `WHERE` chooses the rows. `ORDER BY n` puts alpha first, although beta was inserted first. A result can retain its column name when no rows qualify.

The native manual exercise then tried `INSERT INTO sample VALUES (NULL,'bad');`. The explicit NOT NULL constraint on `n` rejected the row. A subsequent ordered read on the same memory connection still returned alpha and beta. That read checks what survived the failed statement.

## NULL changes predicates, not just display

In the Lesson 003 native exercise, `NULL=NULL` returned NULL because the equality is unknown. `NULL IS NULL` returned 1 because it asks explicitly whether the value is NULL. SQLite also returned NULL for `1 AND NULL` and 0 for `0 AND NULL`. A conjunction with a known false operand must be false. With a true operand, its answer still depends on the unknown one.

The expression `2 NOT IN (1,NULL)` returned NULL. SQLite can establish that 2 differs from 1, but the comparison with the other list member is unknown. Using `2 NOT IN (1,3)` returned 1. In `CASE WHEN NULL THEN 1 ELSE 9 END`, the condition is never true, so the answer was 9. Lesson 003 also observed `coalesce(NULL,7)` returning 7, the first non-NULL argument.

### Three more boundaries from the companions

Lesson 004 covers conversion and arithmetic. Lesson 005 covers scalar functions. Their native exercises distinguish a successful SQL NULL from evaluation errors and missing-function preparation errors. The historical Python 3.12.7 / SQLite 3.43.2 binding exposed those errors through a call that combined preparation and the initial step.

- **Conversion.** `CAST('12x' AS INTEGER)` returned 12. SQLite consumed the numeric prefix. `CAST('x' AS INTEGER)` returned 0. Both conversions succeeded, so a successful cast alone cannot validate the original text.
- **Arithmetic.** `1/0` returned NULL. Adding one to the largest signed 64-bit integer gave a result whose `typeof()` was `real`. The companion inspected only its kind. Promotion to real can lose precision for large integers. By contrast, `abs(-9223372036854775808)` raised an integer-overflow error because the positive magnitude exceeds the integer range.
- **Functions.** `length('map')`, `substr('planet',2,3)` and `lower('ABC')` returned 3, `lan` and `abc`. The substring starts at position 2 when counting from 1. The case conversion here covers ASCII. The date function returned NULL for `date('not-a-date')`. An unknown function name in `missing_scalar(1)` caused a preparation error.

## Check your model against the source

Classify each statement before looking back. Which returns zero rows, which returns one row containing NULL, which returns a row containing both NULL and zero, and which fails?

- `SELECT 8 WHERE NULL;`
- `SELECT date('not-a-date');`
- `SELECT 1/0, CAST('x' AS INTEGER);`
- `SELECT missing_column;`

Explain why changing `5/2` to `5/2.0` changes the value and its storage class. What would changing only the alias do?

## Replay and deeper reading

Run the numbered file in full on its specified connection. If you make the marked typo in Lesson 001, correct it at the returned prompt. For Lesson 002 enter setup once, then rerun its ordered SELECT after the attempted NULL insert. Close before starting the next lesson or repeating the fixture.

- [One expression and its result](../lessons/001/README.md) · [01-select-literals.sql](../lessons/001/01-select-literals.sql)
- [Ordering and filtering two rows](../lessons/002/README.md) · [setup.sql](../lessons/002/setup.sql) · [01-order-and-filter.sql](../lessons/002/01-order-and-filter.sql)

- [NULL and three-valued logic](../lessons/003/README.md) · [01-null-predicates.sql](../lessons/003/01-null-predicates.sql)
- [Numbers and conversion](../lessons/004/README.md) · [01-arithmetic-and-overflow.sql](../lessons/004/01-arithmetic-and-overflow.sql)
- [Scalar functions and availability](../lessons/005/README.md) · [01-scalar-functions-and-errors.sql](../lessons/005/01-scalar-functions-and-errors.sql)

The Linux pilot also ran the exact successful SQL bytes in batch. The original 001 variation evaluated `1 + 1`; the native teaching variation uses literal `2`. See the [native startup and input routes](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt).

SQLite documents [expressions](https://www.sqlite.org/lang_expr.html), [SELECT](https://www.sqlite.org/lang_select.html), [core functions](https://www.sqlite.org/lang_corefunc.html) and [date functions](https://www.sqlite.org/lang_datefunc.html).

Continue to [Chapter 02, Storage, affinity and comparison](02-storage-affinity-and-comparison.md), to see how the kind of a value interacts with a column declaration.
