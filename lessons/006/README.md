# Storage classes and column affinity

How can inserting `'003'` into two columns produce integer `3` in one and text `003` in the other? Open the numbered SQL files and [setup.sql](setup.sql) and look at the declarations for `n` and `t`.

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:` for each numbered file. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

## [01-literal-storage-classes.sql](01-literal-storage-classes.sql)

Predict the storage class before introducing any column. The five expressions yield `null, integer, real, text, blob`.

Run the whole file on the empty connection.

```text
.read lessons/006/01-literal-storage-classes.sql
```

Quotes make `'3'` text. The literal `x'33'` is one byte in a blob. The word `null` returned by `typeof()` is a text label for the storage class.

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-stored-affinities.sql](02-stored-affinities.sql)

A single `jars` fixture shows both conversions. The first row gives `3, integer, 003, text, 303033, blob`. Inserting nonnumeric text into the same table gives `x, text, text` for the second row.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/006/setup.sql
.read lessons/006/02-stored-affinities.sql
```

INTEGER affinity converts the numeric text to the quantity 3. TEXT affinity preserves the spelling `003`. Each 30 is the ASCII byte for 0 and 33 is the byte for 3. The hex function renders the bytes as text, and the stored value in `b` keeps its blob storage class.

The insert succeeds. INTEGER affinity leaves the nonnumeric text as text, and BLOB affinity leaves the supplied value as text too.

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-type-name-affinity.sql](03-type-name-affinity.sql)

Both declarations produce `integer`. The end of FLOATING POINT matches INT first. STRING falls through to NUMERIC affinity.

Run the whole file on the empty connection.

```text
.read lessons/006/03-type-name-affinity.sql
```

SQLite checks for `INT` before it checks for `FLOA`, and the end of `POINT` contains `INT`. `STRING` matches none of the special substrings, so it gets the fallback NUMERIC affinity. Both affinities convert `'003'` to integer 3 in this ordinary table.

At the returned prompt, enter `.quit` and wait for exit. Expect status 0 for this file. Closing the connection discards its memory database.

[Goal 006](../../goals/006.md) · [Course chapter](../../course/02-storage-affinity-and-comparison.md) · [Lesson 007](../007/README.md)
