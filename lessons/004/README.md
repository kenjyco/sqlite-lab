# Arithmetic and explicit conversion

What will change when you write the divisor as `2.0` instead of `2`? Predict both the quotient and its storage class.

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:`. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

## [01-arithmetic-and-overflow.sql](01-arithmetic-and-overflow.sql)

Integer division gives 2 and changing the divisor to 2.0 gives 2.5. The minimum signed integer overflows in `abs()`. After that diagnostic the final query again returns `NULL, 0`.

Run the whole file on the empty connection.

```text
.read lessons/004/01-arithmetic-and-overflow.sql
```

## Divide integers and cast text

```sql
SELECT 5/2, typeof(5/2), CAST('12x' AS INTEGER);
```

Expect **2, integer, 12**. With two integer operands, division truncates toward zero. The cast reads the numeric prefix of `'12x'`. Its success tells you SQLite could produce an integer from the input. A check for well-formed integer text needs to examine the whole string.

## Change one operand to real

```sql
SELECT 5/2.0, typeof(5/2.0), typeof(9223372036854775807+1);
```

Expect **2.5, real, real**. The divisor `2.0` makes this real division. In the last expression, adding 1 to the largest signed 64-bit integer produces a result outside the integer range, so SQLite uses real arithmetic. The query asks only for its storage class. A real value at this scale can lose integer precision.

## Compare a NULL cell with an overflow error

Predict what happens when the divisor is zero and when a string has no integer prefix.

```sql
SELECT 1/0, CAST('x' AS INTEGER);
```

Expect a successful row with **NULL, 0**. Division by zero yields NULL, and the cast returns 0 when there is no integer prefix.

The file next tests this statement.

```sql
SELECT abs(-9223372036854775808);
```

Expect an **integer overflow** diagnostic. The positive magnitude of the minimum signed 64-bit integer lies outside that range. The following query in the file checks recovery.

```sql
SELECT 1/0, CAST('x' AS INTEGER);
```

Expect **NULL, 0** again. The error interrupted the `abs` statement, and the connection can still evaluate the next statement.

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

[Goal 004](../../goals/004.md) · [Course chapter](../../course/01-expressions-null-and-errors.md) · [Lesson 005](../005/README.md)
