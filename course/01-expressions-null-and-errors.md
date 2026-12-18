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

SQL uses `NULL` for a missing or unknown value. At the same prompt, replace the literal with `NULL` and keep the column name. This is a teaching example entered by hand.

```sql
SELECT NULL AS answer;
```

**Predict.** Will there be a row? If so, what belongs under its heading?

**Recorded observation**

```text
┌────────┐
│ answer │
├────────┤
│ NULL   │
└────────┘
```

There is one row. Its cell holds SQL NULL. The shell command `.nullvalue NULL` chose the letters you see in that cell. Quoting those letters in SQL as `'NULL'` would give an ordinary text value.

### Put NULL in a condition

A `WHERE` clause tests whether to keep a row. It keeps the row only if the condition is true. This manually entered query also appears at the end of the [Lesson 003 SQL file](../lessons/003/01-null-predicates.sql).

```sql
SELECT 8 WHERE NULL;
```

**Predict.** Will a data row appear before the next prompt?

**Recorded observation**

```text
sqlite> SELECT 8 WHERE NULL;
sqlite>
```

The next prompt follows the statement immediately. The query succeeded. Its condition was unknown, so zero rows qualified. In the previous query NULL occupied a cell. Here the filter left no cell to display.

### Make an error and recover

The next two entries were typed by hand, outside the numbered file.

```sql
SELEC 1 AS answer;
```

**Predict.** Compare the opening word with your first query. Where would you expect the diagnostic to point? How would you distinguish it from the empty result above?

**Recorded observation**

```text
Parse error: near "SELEC": syntax error
  SELEC 1 AS answer;
  ^--- error here
```

The caret points to `SELEC`, which is missing the final `T`. SQLite could not parse the instruction. These three lines are a diagnostic. There is no successful result to count.

### Try the spelling again

The shell was set to continue after an error with `.bail off`. At the next prompt the learner restored the missing letter.

```sql
SELECT 1 AS answer;
```

**Predict.** With just that letter restored, what should happen on this connection?

**Recorded observation**

```text
┌────────┐
│ answer │
├────────┤
│ 1      │
└────────┘
```

On the same connection, the corrected statement returned one row containing `1` under `answer`.

### Ask for a name

An unquoted name in an expression can refer to a column. This manual query names one without supplying a table.

```sql
SELECT missing_column;
```

**Predict.** Compare this with the typo. Which part of the statement would SQLite need to identify?

**Recorded observation**

```text
Parse error: no such column: missing_column
  SELECT missing_column;
         ^--- error here
```

Both messages begin with `Parse error`. This time the syntax is valid. SQLite looked for a column named `missing_column` while preparing the statement and could not find it. The next entry in this recording was a division query.

## Numbers have kinds, and conversion is not validation

SQLite calls the kind of a value its *storage class*. A function takes arguments and computes a value. Here `typeof()` takes the quotient and reports its class. The comma separates two expressions in the same result row. The shell showed its continuation prompt `   ...>` after the comma and waited for the second line.

```sql
SELECT 5/2 AS quotient,
       typeof(5/2) AS kind;
```

**Predict.** Both operands are integers. What quotient and storage class do you expect?

**Recorded observation**

```text
┌──────────┬─────────┐
│ quotient │  kind   │
├──────────┼─────────┤
│ 2        │ integer │
└──────────┴─────────┘
```

Integer division truncates toward zero, giving the integer `2`. This row also shows that the shell continued after the missing-column error.

### Change the divisor

In both expressions, replace `2` with `2.0`, a real (floating-point) value.

```sql
SELECT 5/2.0 AS quotient, typeof(5/2.0) AS kind;
```

**Predict.** Which entries in the row will change? What about the headings?

**Recorded observation**

```text
┌──────────┬──────┐
│ quotient │ kind │
├──────────┼──────┤
│ 2.5      │ real │
└──────────┴──────┘
```

The real divisor makes the quotient real and retains the fractional half. The column names stay fixed. These two manually typed queries isolate the division expressions. The [Lesson 004 file](../lessons/004/01-arithmetic-and-overflow.sql) uses those expressions alongside other calculations.

## Functions transform values; availability is a separate question

On this build, `date()` accepts a starting date and an offset in days. The quoted date fixes the starting point. The year 2020 was a leap year.

```sql
SELECT date('2020-02-28','+1 day') AS day;
```

**Predict.** Starting on February 28, what date is one day later?

**Recorded observation**

```text
┌────────────┐
│    day     │
├────────────┤
│ 2020-02-29 │
└────────────┘
```

February has a 29th day that year. The shell displays the date under the name `day`.

### Change the offset

Keep the same starting date and change only the offset.

```sql
SELECT date('2020-02-28','+2 days') AS day;
```

**Predict.** Where will two days take you, counting from the original date?

**Recorded observation**

```text
┌────────────┐
│    day     │
├────────────┤
│ 2020-03-01 │
└────────────┘
```

Changing `'+1 day'` to `'+2 days'` crosses into March. These manually entered queries show one column each. The [Lesson 005 file](../lessons/005/01-scalar-functions-and-errors.sql) pairs the date expressions with additional columns. A separate check in that file identifies the date result as text. SQLite has no separate date storage class, and a build can omit date functions. [Date and time functions](https://www.sqlite.org/lang_datefunc.html)

The shell command `.quit` ended the teaching session. Its final status was 1 after the two deliberate errors. That status belongs to the whole process. The successful correction, divisions and dates each returned their own rows.

## A row source separates projection, selection and order

So far, SQLite has computed values without a table. The Lesson 002 recording starts in a fresh in-memory database on the same Linux/ARM64 build. First the learner entered both statements from the [setup fixture](../lessons/002/setup.sql). `CREATE TABLE` defines two columns and requires a value in each with `NOT NULL`. `INSERT` supplies two rows in the order shown.

```sql
CREATE TABLE sample(n INTEGER NOT NULL, label TEXT NOT NULL);
INSERT INTO sample VALUES (2,'beta'),(1,'alpha');
```

The next three statements, in sequence, make up [the Lesson 002 query file](../lessons/002/01-order-and-filter.sql). Each reads the table created on this connection.

### Choose what to show and how to sort it

`FROM sample` supplies the rows. Choosing the columns to display is called *projection*. `ORDER BY n` sorts by the number, smallest first.

```sql
SELECT label FROM sample ORDER BY n;
```

**Predict.** Which column will you see, and which row will come first?

**Recorded observation**

```text
┌───────┐
│ label │
├───────┤
│ alpha │
│ beta  │
└───────┘
```

Only `label` appears. Alpha has the smaller number, so it comes first even though beta was inserted first. Without an explicit order, SQLite makes no promise about which row comes first.

### Filter the rows

```sql
SELECT label FROM sample WHERE n > 1 ORDER BY n;
```

**Predict.** What changes when you add `WHERE n > 1` and keep the same projection and ordering?

**Recorded observation**

```text
┌───────┐
│ label │
├───────┤
│ beta  │
└───────┘
```

Only beta, with `n` equal to 2, passes the filter.

### Raise the threshold

```sql
SELECT label FROM sample WHERE n > 2 ORDER BY n;
```

**Predict.** Does the surviving row also pass `n > 2`? What should the shell display?

**Recorded observation**

```text
sqlite> SELECT label FROM sample WHERE n > 2 ORDER BY n;
sqlite>
```

Two equals the new threshold. The result still has a column named `label`, but the shell printed no box. Filtering leaves the table itself untouched.

### Try adding a row

After the three queries the learner typed this insert by hand.

```sql
INSERT INTO sample VALUES (NULL,'bad');
```

**Predict.** Does this row meet the rule that the fixture set for `n`?

**Recorded observation**

```text
Runtime error: NOT NULL constraint failed: sample.n (19)
```

The insert failed because the value for `sample.n` was NULL. The final manual query checks what the table contains.

### Read the table again

```sql
SELECT label FROM sample ORDER BY n;
```

**Predict.** With the filter removed, which labels should the same connection return?

**Recorded observation**

```text
┌───────┐
│ label │
├───────┤
│ alpha │
│ beta  │
└───────┘
```

Both original labels are still there. The filter excluded rows from a result, and the failed insert added no row to the table.

## NULL changes predicates, not just display

The remaining examples are excerpts from separate whole-file recordings on Linux/ARM64 SQLite 3.49.2. Each lesson began on its own fresh `:memory:` connection. The shell command `.read` ran the entire numbered file on a separately qualified, confined non-safe launch. Lessons 003–005 need no setup fixture.

### Compare or test a value

A *predicate* is a condition. In the [Lesson 003 file](../lessons/003/01-null-predicates.sql), `=` compares values, `IS NULL` tests for a missing value, and `AND` requires both conditions to be true. Here 1 stands for true and 0 for false.

```sql
SELECT NULL=NULL, NULL IS NULL, 1 AND NULL, 0 AND NULL;
```

**Predict.** Which conditions can you settle even with an unknown value?

**Recorded observation**

```text
┌───────────┬──────────────┬────────────┬────────────┐
│ NULL=NULL │ NULL IS NULL │ 1 AND NULL │ 0 AND NULL │
├───────────┼──────────────┼────────────┼────────────┤
│ NULL      │ 1            │ NULL       │ 0          │
└───────────┴──────────────┴────────────┴────────────┘
```

Equality with NULL is unknown. The direct test for NULL is true. For `AND`, a true left side leaves the answer dependent on the unknown right side. A false left side already settles the answer.

### Look for a value in a list

`NOT IN` asks whether a value differs from every list member. `coalesce()` returns its first non-NULL argument, and `CASE WHEN` takes its first true branch or falls through to `ELSE`.

```sql
SELECT 2 NOT IN (1,NULL), coalesce(NULL,7), CASE WHEN NULL THEN 1 ELSE 9 END;
```

**Predict.** Can SQLite establish that 2 is absent? Which values will the other two expressions choose?

**Recorded observation**

```text
┌───────────────────┬──────────────────┬──────────────────────────────────┐
│ 2 NOT IN (1,NULL) │ coalesce(NULL,7) │ CASE WHEN NULL THEN 1 ELSE 9 END │
├───────────────────┼──────────────────┼──────────────────────────────────┤
│ NULL              │ 7                │ 9                                │
└───────────────────┴──────────────────┴──────────────────────────────────┘
```

The unknown list member could be 2, so the first cell holds NULL. The fallback in the second cell supplies 7. In the third cell the unknown condition takes the `ELSE` branch.

### Use two known list members

Compare this later statement in the file with just the first expression above.

```sql
SELECT 2 NOT IN (1,3);
```

**Predict.** What difference does replacing NULL with 3 make to the membership test?

**Recorded observation**

```text
┌────────────────┐
│ 2 NOT IN (1,3) │
├────────────────┤
│ 1              │
└────────────────┘
```

Now both comparisons are known. Neither member equals 2, so the answer is true.

**Try the predicate as a filter on paper.** Suppose the candidate values of
`n` are 1 and 2. How many would pass `WHERE n NOT IN (1,NULL)`?

For 1, the known match makes `NOT IN` false. For 2, the unknown list
member leaves the result unknown, just as in the first box. `WHERE`
keeps only true, so **neither row passes**. Replacing NULL with 3 lets
2 through. This deduction uses the [membership rules](https://www.sqlite.org/lang_expr.html#the_in_and_not_in_operators)
and the earlier [filter on NULL](#put-null-in-a-condition).

## Three more boundaries from the companions

The division and date examples used short queries to show one change at a time. The next two files put familiar expressions beside new ones. Read across each row in the order the expressions appear.

### Convert text to an integer

In the [Lesson 004 file](../lessons/004/01-arithmetic-and-overflow.sql), `CAST` requests a conversion. The quotes around `'12x'` make it text.

```sql
SELECT 5/2, typeof(5/2), CAST('12x' AS INTEGER);
```

**Predict.** You know the first two cells. What can SQLite use from the text to produce the third?

**Recorded observation**

```text
┌─────┬─────────────┬────────────────────────┐
│ 5/2 │ typeof(5/2) │ CAST('12x' AS INTEGER) │
├─────┼─────────────┼────────────────────────┤
│ 2   │ integer     │ 12                     │
└─────┴─────────────┴────────────────────────┘
```

The cast consumed the integer prefix and returned 12. A successful conversion alone tells you little about whether the entire string was a well-formed integer.

### Step past the integer range

The largest signed 64-bit integer is 9223372036854775807. Read the last expression carefully to see what the query asks about the sum.

```sql
SELECT 5/2.0, typeof(5/2.0), typeof(9223372036854775807+1);
```

**Predict.** Will the sum have the same storage class as its integer operands?

**Recorded observation**

```text
┌───────┬───────────────┬───────────────────────────────┐
│ 5/2.0 │ typeof(5/2.0) │ typeof(9223372036854775807+1) │
├───────┼───────────────┼───────────────────────────────┤
│ 2.5   │ real          │ real                          │
└───────┴───────────────┴───────────────────────────────┘
```

The first two cells repeat the real-division result. The last cell gives only the class of the sum. SQLite used real arithmetic when the sum exceeded the integer range. A real value at this scale can lose integer precision.

### Remove the numeric prefix

```sql
SELECT 1/0, CAST('x' AS INTEGER);
```

**Predict.** Will division by zero or casting text with no integer prefix prevent the row from being returned?

**Recorded observation**

```text
┌──────┬──────────────────────┐
│ 1/0  │ CAST('x' AS INTEGER) │
├──────┼──────────────────────┤
│ NULL │ 0                    │
└──────┴──────────────────────┘
```

Both expressions succeeded. Division by zero produced SQL NULL, and the integer cast produced 0. The difference is visible within a single row.

### Take an absolute value

`abs()` asks for the magnitude of a number. The smallest signed 64-bit integer is one unit farther from zero than the largest positive integer.

```sql
SELECT abs(-9223372036854775808);
```

**Predict.** Can the function return the magnitude as an integer? Would you expect a value or a diagnostic?

**Recorded observation**

```text
Runtime error near line 4: integer overflow
```

The function reported overflow during evaluation. Addition could switch to real arithmetic when its integer sum was too large.

### Check the next statement

The file now repeats its third statement on this connection.

```sql
SELECT 1/0, CAST('x' AS INTEGER);
```

**Predict.** Did the overflow prevent the shell from evaluating this statement?

**Recorded observation**

```text
┌──────┬──────────────────────┐
│ 1/0  │ CAST('x' AS INTEGER) │
├──────┼──────────────────────┤
│ NULL │ 0                    │
└──────┴──────────────────────┘
```

The row returned again. The diagnostic belonged to the call to `abs()`.

### Work with text

The [Lesson 005 file](../lessons/005/01-scalar-functions-and-errors.sql) starts on a fresh connection. Its first query counts characters, takes three characters starting at position 2 (counting from 1), and converts ASCII letters to lowercase. [Built-in scalar functions](https://www.sqlite.org/lang_corefunc.html)

```sql
SELECT length('map'), substr('planet',2,3), lower('ABC');
```

**Predict.** What value will each function return?

**Recorded observation**

```text
┌───────────────┬──────────────────────┬──────────────┐
│ length('map') │ substr('planet',2,3) │ lower('ABC') │
├───────────────┼──────────────────────┼──────────────┤
│ 3             │ lan                  │ abc          │
└───────────────┴──────────────────────┴──────────────┘
```

The middle cell begins with the second character of `planet`, the letter `l`. Each function contributed one cell to the same row.

### Give the date function a different input

After the two fixed-date checks, the file passes text that describes no date.

```sql
SELECT date('not-a-date');
```

**Predict.** On this build, will the call return a value, skip the row or report an error?

**Recorded observation**

```text
┌────────────────────┐
│ date('not-a-date') │
├────────────────────┤
│ NULL               │
└────────────────────┘
```

The available function accepted the call and returned a row with one NULL cell.

### Ask for another function

SQLite must find a function by name before it can pass it an argument.

```sql
SELECT missing_scalar(1);
```

**Predict.** At what point does the name matter? Will there be a cell to display?

**Recorded observation**

```text
Parse error near line 5: no such function: missing_scalar
  SELECT missing_scalar(1);
         ^--- error here
```

SQLite could not resolve the function name while preparing the statement. Compare that diagnostic with the successful call to `date()` on unrecognized text.

### Call the date function again

```sql
SELECT date('not-a-date');
```

**Predict.** What will the final statement in the file do on this same connection?

**Recorded observation**

```text
┌────────────────────┐
│ date('not-a-date') │
├────────────────────┤
│ NULL               │
└────────────────────┘
```

The one-cell row appeared again after the preparation error.

## Check your model against the source

Classify each statement before looking back. Which returns zero rows, which returns one row containing NULL, which returns a row containing both NULL and zero, and which fails?

- `SELECT 8 WHERE NULL;`
- `SELECT date('not-a-date');`
- `SELECT 1/0, CAST('x' AS INTEGER);`
- `SELECT missing_column;`

Explain why changing `5/2` to `5/2.0` changes the value and its storage class. What would change if you kept the expression and changed only the name after `AS`?

## Replay and deeper reading

For the five memory lessons below, choose a [qualified input route](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt) before launching. Type the complete reviewed SQL at a safe prompt, or use `.read` to load each whole file in a separately qualified, confined non-safe shell. Start each lesson on a fresh `:memory:` connection. Keep its setup, numbered file and recovery on the same handle as directed. On the recorded build, `.show` reports the display settings and filename. Set `.bail off` directly and check for the recovery result and returned prompt.

- [Lesson 001](../lessons/001/README.md) loads the literal pair, then asks you to type the typo and correction.
- [Lesson 002](../lessons/002/README.md) loads the setup once, then the three queries. Try the manual insert and repeat the ordered read on that same connection.
- [Lesson 003](../lessons/003/README.md) follows its manual missing-column error with the working filter. In the original typed teaching session, the next query was division.
- [Lesson 004](../lessons/004/README.md) and [Lesson 005](../lessons/005/README.md) include the deliberate error and the query after it inside each numbered file.

These observations came from the native shell. In the earlier Python 3.12.7 binding with SQLite 3.43.2, one host call handled both preparation and the start of evaluation. [Historical binding evidence](../OPERATORS-GUIDE.md#historical-binding-evidence)

The two boxed whole-file batches on Linux/ARM64 SQLite 3.49.2 omitted
the manual errors and exited 0. In [seven separate list-mode cases](../OPERATORS-GUIDE.md#seven-separate-batch-cases)
on that build, `1 + 1` gave the same result as the literal `2`. The empty
query printed no heading and exited 0. Each deliberate error printed a
diagnostic and exited 1. Ordinary macOS replay remains unverified.

Continue to [Chapter 02, Storage, affinity and comparison](02-storage-affinity-and-comparison.md), to see how the kind of a value interacts with a column declaration.
