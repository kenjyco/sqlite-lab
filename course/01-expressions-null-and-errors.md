# 01 — Expressions, NULL and errors

[Course index](README.md) · [How the shell was started](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

SQLite is the database engine. The `sqlite3` shell is the program you use to talk to it. In this recording, the prompt `sqlite>` means the shell is ready. You type a SQL statement after the prompt to give the engine an instruction. A semicolon ends the statement. [The shell and the SQLite library](https://www.sqlite.org/cli.html#sqlite_command_line_program_versus_the_sqlite_library)

`SELECT` asks SQLite for values. An *expression* represents or computes a value. A *literal* is a value written directly in SQL, such as a number. SQLite can evaluate it without a table. `AS` gives a column in the result a name. [How a simple SELECT works](https://www.sqlite.org/lang_select.html#simple_select_processing)

The shell chooses how to display the result. In the recording it draws a box, with column names across the top and a line of values for each data row below. Read each observation with three questions in mind. [Shell output formats](https://www.sqlite.org/cli.html#output_formats)

1. Did the statement succeed?
2. If it succeeded, how many rows came back? Count only the data rows.
3. What values are in those rows?

## Try a literal

**SQL input**

```sql
SELECT 1 AS answer;
```

**Predict.** What heading will the shell display? How many data rows do you expect, and what value will you see?

**Recorded observation**

```text
┌────────┐
│ answer │
├────────┤
│ 1      │
└────────┘
```

**Interpretation.** The statement succeeded. SQLite evaluated the literal once and returned one row containing `1`. The heading `answer` names the result column for this query. No table was created.

## Change the literal

**SQL input**

```sql
SELECT 2 AS answer;
```

**Predict.** Compare the column name, the row count and the value with your first result. Which will change and which will stay the same?

**Recorded observation**

```text
┌────────┐
│ answer │
├────────┤
│ 2      │
└────────┘
```

### One expression, one row, one name

**Interpretation.** The second statement also succeeded. The column is still named `answer` and there is still one row. Changing the literal changed only the value, from `1` to `2`.

These are the two statements in [the Lesson 001 SQL file](../lessons/001/01-select-literals.sql). In the recorded teaching session, both were entered at the prompt of the Linux/ARM64 SQLite 3.49.2 shell, in safe mode on a fresh in-memory database (`:memory:`). The next examples continue at that same prompt.

## A missing value or a missing row?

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

The statement succeeded and returned one row. Its value is SQL NULL, which represents a missing or unknown value. The shell was configured to print `NULL` in that cell. What happens if you use NULL to decide whether to keep the row?

```sql
SELECT 8 WHERE NULL;
```

`WHERE` keeps a row only when its condition is true. Watch where the next prompt appears.

```text
sqlite> SELECT 8 WHERE NULL;
sqlite>
```

The statement succeeded. Its condition was unknown, so zero rows qualified. There is no cell to display.

### Make an error and recover

At the prompt, the learner entered a typo by hand. `SELEC` is missing the final `T`. Both this entry and the correction below were manual steps outside the numbered file.

```sql
SELEC 1 AS answer;
```

```text
Parse error: near "SELEC": syntax error
  SELEC 1 AS answer;
  ^--- error here
```

The statement failed. The caret points to the word SQLite could not parse. The message explains the failure, so there are no result rows to count. At the next prompt the learner typed the correction.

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

The corrected statement succeeded on the same connection and returned one row containing `1`. A name can also fail even when the statement has valid SQL syntax. Try a column name that has no source.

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

The shell command `.quit` ended this teaching session. Its exit status was 1 because the shell had encountered the two deliberate errors. That status describes the whole process. The corrected query and the queries after the missing-column error still succeeded.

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

Explain why changing `5/2` to `5/2.0` changes the value and its storage class. What would change if you kept the expression and changed only the name after `AS`?

## Replay and deeper reading

For the memory-based lessons linked below, begin each independent file-practice lesson on a fresh `:memory:` connection. Loading a numbered file with the shell command `.read` requires the separately qualified, confined non-safe startup. The safe teaching session above used typed SQL. In Lesson 001 load the file in full, then enter the typo and correction by hand. Close the connection. In Lesson 002 load setup once, then the queries. After the rejected insert, repeat the ordered SELECT on that same connection.

- [One expression and its result](../lessons/001/README.md) · [01-select-literals.sql](../lessons/001/01-select-literals.sql)
- [Ordering and filtering two rows](../lessons/002/README.md) · [setup.sql](../lessons/002/setup.sql) · [01-order-and-filter.sql](../lessons/002/01-order-and-filter.sql)

- [NULL and three-valued logic](../lessons/003/README.md) · [01-null-predicates.sql](../lessons/003/01-null-predicates.sql)
- [Numbers and conversion](../lessons/004/README.md) · [01-arithmetic-and-overflow.sql](../lessons/004/01-arithmetic-and-overflow.sql)
- [Scalar functions and availability](../lessons/005/README.md) · [01-scalar-functions-and-errors.sql](../lessons/005/01-scalar-functions-and-errors.sql)

The Linux pilot also ran the exact successful SQL bytes in batch. The original Goal 001 variation uses `1 + 1`. The numbered source uses literal `2`. The original Goals 001–002 checks for separate batch invocations remain open, as does ordinary macOS replay. See the [native startup and input routes](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt).

SQLite documents [expressions](https://www.sqlite.org/lang_expr.html), [core functions](https://www.sqlite.org/lang_corefunc.html) and [date functions](https://www.sqlite.org/lang_datefunc.html).

Continue to [Chapter 02, Storage, affinity and comparison](02-storage-affinity-and-comparison.md), to see how the kind of a value interacts with a column declaration.
