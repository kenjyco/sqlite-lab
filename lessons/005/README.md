# Scalar functions and fixed date inputs

What day follows February 28, 2020? Predict the results when you advance one day and two days, and predict the storage class of a date result.

This exercise requires the built-in text and date functions. Confirm the valid leap-day results on the selected build.

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:`. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

## [01-scalar-functions-and-errors.sql](01-scalar-functions-and-errors.sql)

Fixed calendar inputs cross leap day. The invalid date yields NULL. The missing scalar produces a preparation error, then the invalid date yields NULL again.

Run the whole file on the empty connection.

```text
.read lessons/005/01-scalar-functions-and-errors.sql
```

## Transform three pieces of text

Which characters does `substr` return when it starts in position 2?

```sql
SELECT length('map'), substr('planet',2,3), lower('ABC');
```

Expect **3, lan, abc**. SQLite numbers the characters from 1, so position 2 is the `l`. The `lower` call here converts ASCII uppercase letters.

## Walk across leap day

Check the two valid dates before interpreting the invalid input. The first query checks `date()`, and the second also checks `strftime()`.

```sql
SELECT date('2020-02-28','+1 day'), typeof(date('2020-02-28'));
SELECT date('2020-02-28','+2 days'), strftime('%Y','2020-02-28');
```

Expect **2020-02-29, text**, then **2020-03-01, 2020**. The second increment passes leap day and crosses into March. `strftime('%Y',...)` gives the four-digit year as text. Dates use ordinary SQLite storage classes. The fixed input keeps the result independent of today’s date.

A build can omit date/time functions. If either valid call reports a missing function, the complete file is unqualified on that build. Use the predictions here.

## Compare invalid input with a missing function

The next string has no valid date representation.

```sql
SELECT date('not-a-date');
```

Expect one row containing **NULL**. The function accepts the call and produces a NULL result. The file next tests this statement.

```sql
SELECT missing_scalar(1);
```

Expect a **no such function** diagnostic. SQLite cannot resolve the name while preparing the statement. The following query in the file checks recovery.

```sql
SELECT date('not-a-date');
```

Expect the one-cell NULL result again.

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

[Goal 005](../../goals/005.md) · [Course chapter](../../course/01-expressions-null-and-errors.md) · [Lesson 006](../006/README.md)
