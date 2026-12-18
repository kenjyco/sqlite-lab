# 02 — Storage, affinity and comparison

[Course index](README.md) · [Previous chapter](01-expressions-null-and-errors.md) · [Next chapter](03-rows-sets-and-joins.md)

If a label on a jar reads `003`, the two zeros might matter to you. If you're counting jars, the same spelling represents a quantity. What happens to those zeros when you put the value into SQLite?

Start with the value. Its **storage class** tells you what kind of value SQLite has. A column's **declared type** gives the column an **affinity**, a preference SQLite uses when storing values in an ordinary table. Such a column can hold values of several classes. When you compare two operands, a separate set of rules decides whether to convert either value for that comparison. If both are text, a **collation** supplies the rule for comparing their characters. [SQLite datatypes](https://www.sqlite.org/datatype3.html)

## Ask a value for its storage class

Chapter 01 used `typeof()` to inspect the result of division. Here its argument is a literal each time. A quoted string supplies text, and the `x'…'` spelling supplies bytes written in hexadecimal. This is the entire [first file in Lesson 006](../lessons/006/01-literal-storage-classes.sql), loaded on an empty in-memory connection.

```sql
SELECT typeof(NULL),typeof(3),typeof(3.5),typeof('3'),typeof(x'33');
```

**Predict.** What class name will appear under each heading? In particular, what will distinguish the three ways the last three arguments are written?

**Recorded observation**

```text
┌──────────────┬───────────┬─────────────┬─────────────┬───────────────┐
│ typeof(NULL) │ typeof(3) │ typeof(3.5) │ typeof('3') │ typeof(x'33') │
├──────────────┼───────────┼─────────────┼─────────────┼───────────────┤
│ null         │ integer   │ real        │ text        │ blob          │
└──────────────┴───────────┴─────────────┴─────────────┴───────────────┘
```

The five cells are text labels. The first says `null` because its argument was SQL NULL. The unquoted numbers give integer and real values. Quotes preserve the character in `'3'` as text. The blob contains one byte, hexadecimal 33, which can encode that same character. You can tell them apart even without a column declaration.

## Store a spelling in jars

The literal session closed. On a fresh connection the shell loaded this [whole fixture](../lessons/006/setup.sql) once. Read the declarations alongside the first row's values.

```sql
CREATE TABLE jars(id INTEGER, n INTEGER, t TEXT, b BLOB);
INSERT INTO jars VALUES(1,'003','003',x'303033');
```

The [stored-affinities file](../lessons/006/02-stored-affinities.sql) begins by reading that row. INTEGER affinity can turn well-formed numeric text into a number. TEXT affinity can preserve the spelling. The last two expressions ask different questions about `b`: `hex()` renders the bytes as pairs of digits, and `typeof()` inspects the stored value.

```sql
SELECT n,typeof(n),t,typeof(t),hex(b),typeof(b) FROM jars ORDER BY id;
```

**Predict.** Which column lets you recover the leading zeros as text? Read the last two headings together. What do you expect each to show?

**Recorded observation**

```text
┌───┬───────────┬─────┬───────────┬────────┬───────────┐
│ n │ typeof(n) │  t  │ typeof(t) │ hex(b) │ typeof(b) │
├───┼───────────┼─────┼───────────┼────────┼───────────┤
│ 3 │ integer   │ 003 │ text      │ 303033 │ blob      │
└───┴───────────┴─────┴───────────┴────────┴───────────┘
```

Both `n` and `t` received `'003'`. The integer in `n` preserves the quantity 3. The text in `t` preserves all three characters. The blob holds three bytes, 30, 30 and 33 in hexadecimal. Rendering them gives the text `303033`; the final cell confirms that the stored value is a blob.

### Give the same columns a letter

The rest of the file uses the same table on the same connection. This time even the value supplied to `b` is quoted text.

```sql
INSERT INTO jars VALUES(2,'x','x','x');
SELECT n,typeof(n),typeof(b) FROM jars WHERE id=2;
```

**Predict.** Can the table accept this row? If it can, what will the two calls to `typeof()` report?

**Recorded observation**

```text
┌───┬───────────┬───────────┐
│ n │ typeof(n) │ typeof(b) │
├───┼───────────┼───────────┤
│ x │ text      │ text      │
└───┴───────────┴───────────┘
```

The read found row 2. There was no numeric quantity to extract from `'x'`, so `n` retained text. BLOB affinity applies no conversion and `b` also retained text. Compare this insert with the rejected NULL in Chapter 01. There the table had an explicit constraint on what it could accept.

### Read an unfamiliar declaration

The jars session closed. The [third file](../lessons/006/03-type-name-affinity.sql), shown in full, creates its own table on another empty connection. To derive an ordinary column's affinity, scan its declared type for these case-insensitive matches **in rule order**. Stop at the first applicable rule. [Determining column affinity](https://www.sqlite.org/datatype3.html#determination_of_column_affinity)

1. `INT` gives INTEGER affinity.
2. `CHAR`, `CLOB` or `TEXT` gives TEXT affinity.
3. `BLOB` or an absent type gives BLOB affinity.
4. `REAL`, `FLOA` or `DOUB` gives REAL affinity.
5. Otherwise the affinity is NUMERIC. Like INTEGER affinity, it can store numeric text as an integer when the value fits.

```sql
CREATE TABLE odd(a FLOATING POINT, b STRING);
INSERT INTO odd VALUES('003','003');
SELECT typeof(a),typeof(b) FROM odd;
```

**Predict.** Which rule wins for each declaration? Now predict the classes of the two stored values.

**Recorded observation**

```text
┌───────────┬───────────┐
│ typeof(a) │ typeof(b) │
├───────────┼───────────┤
│ integer   │ integer   │
└───────────┴───────────┘
```

Look at the end of `POINT`. Its `INT` wins before SQLite considers the `FLOA` at the beginning. The column has INTEGER affinity. `STRING` misses all the matches and takes NUMERIC affinity. Both stored this particular input as an integer. The row tells you the classes of these values. Applying the rules to the declarations tells you why two different affinities produced them.

## Compare a stored value with text

[Lesson 007's file](../lessons/007/01-comparisons-and-collations.sql) runs on a new, empty connection and supplies its own table. A bare column reference carries the column's affinity into a comparison. Applying unary `+` keeps the operand's value but makes an expression with no affinity. A numeric literal and a quoted text literal also lack expression affinity. When one side supplies numeric affinity and the other has none, SQLite tries to convert well-formed numeric text on the other side to a number for comparison. Without such a conversion, an integer and a text value compare unequal. [Affinity of expressions](https://www.sqlite.org/datatype3.html#affinity_of_expressions)

```sql
CREATE TABLE measures(n INTEGER);
INSERT INTO measures VALUES(3);
SELECT n='3', +n='3', 3='3' FROM measures;
```

**Predict.** Which left operand can cause the text on the right to undergo numeric conversion? Read across the three comparisons using 1 for true and 0 for false.

**Recorded observation**

```text
┌───────┬────────┬───────┐
│ n='3' │ +n='3' │ 3='3' │
├───────┼────────┼───────┤
│ 1     │ 0      │ 0     │
└───────┴────────┴───────┘
```

Start at the stored `measures.n` in the diagram and follow its two branches. Then start again at the SQL literal. In each path, check what reaches the equality test on the right and account for its result in the box.

![Two paths from stored n and one from literal 3, with only the first converting the right operand](figures/comparison-affinity.svg)

*The branch at the top shares a stored value. The change lower down happens to a comparison operand.*

The two branches from `measures.n` both deliver integer 3. The bare `n` carries INTEGER affinity, so SQLite converts the right operand `'3'` from text to integer for this comparison. The two integers compare equal, producing the first `1`. Unary `+` leaves the value alone and removes expression affinity, so the right operand stays text and the result is `0`. The unquoted `3` starts from its own literal, independent of the row's `n`. It also has no expression affinity, so the last pair compares integer to text and yields the other `0`. The arrows explain the comparison rules behind the three recorded results. [Conversions before comparison](https://www.sqlite.org/datatype3.html#type_conversions_prior_to_comparison)

What value and storage class remain in `measures.n` after this SELECT? Think back to [the jars from Lesson 006](#store-a-spelling-in-jars). The INSERT there turned `'003'` into integer 3 as it entered `jars.n`. Here the SELECT leaves the stored integer 3 in place.

## Choose a rule for text equality

The next two statements compare text literals. `COLLATE` selects the comparison rule. BINARY compares byte sequences. Built-in NOCASE folds the uppercase ASCII letters to lowercase when comparing text. Consider the alphabet that rule covers.

```sql
SELECT 'a'='A' COLLATE BINARY, 'a'='A' COLLATE NOCASE;
SELECT 'æ'='Æ' COLLATE NOCASE, typeof(x'61'), typeof('a');
```

**Predict.** For the first query, will changing the rule change equality? For the second, will the same case rule cover the letters in that pair? Identify the two storage classes alongside the comparison.

**Recorded observation**

```text
┌────────────────────────┬────────────────────────┐
│ 'a'='A' COLLATE BINARY │ 'a'='A' COLLATE NOCASE │
├────────────────────────┼────────────────────────┤
│ 0                      │ 1                      │
└────────────────────────┴────────────────────────┘
┌────────────────────────┬───────────────┬─────────────┐
│ 'æ'='Æ' COLLATE NOCASE │ typeof(x'61') │ typeof('a') │
├────────────────────────┼───────────────┼─────────────┤
│ 0                      │ blob          │ text        │
└────────────────────────┴───────────────┴─────────────┘
```

Read one box per query. The ASCII pair differs under BINARY and compares equal under NOCASE. The second pair, æ and Æ, falls outside ASCII. Built-in NOCASE leaves them distinct. In that same row the two `typeof()` calls identify a blob and a text character. Choosing a collation governs text comparison and leaves those classes alone. [SQLite collating sequences](https://www.sqlite.org/datatype3.html#collating_sequences)

### Ask for a rule by name

SQLite must resolve the rule a query requests. Read the last two lines of the file together. The second returns to the original comparison on `measures`.

```sql
SELECT 'a' = 'a' COLLATE absent_collation;
SELECT n='3', +n='3', 3='3' FROM measures;
```

**Predict.** Can matching spellings alone settle the first query if the named rule is unavailable? With the shell set to continue after errors, what should the second query do?

**Recorded observation**

```text
Parse error near line 6: no such collation sequence: absent_collation
┌───────┬────────┬───────┐
│ n='3' │ +n='3' │ 3='3' │
├───────┼────────┼───────┤
│ 1     │ 0      │ 0     │
└───────┴────────┴───────┘
```

Line 6 failed during preparation. The next statement found the original row and returned the same three truth values. Both statements ran during one whole-file load. The historical Python 3.12.7 binding linked to SQLite 3.43.2 reported extended code 257 (`SQLITE_ERROR_MISSING_COLLSEQ`, primary code 1). The native shell printed the diagnostic above. [Historical binding evidence](../OPERATORS-GUIDE.md#historical-binding-evidence) · [Missing-collation result code](https://www.sqlite.org/rescode.html#error_missing_collseq)

## Replay and sources

The displays are excerpts from the qualified Linux/ARM64 SQLite 3.49.2 shell. Its `.read` command loaded each file in full with headers, box display, visible NULL and `.bail off`. Follow the [native startup guide](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt) and the lesson procedures for the confined non-safe `:memory:` route.

- [Lesson 006](../lessons/006/README.md) uses three connections. Only the middle file needs the jars fixture. Each shell exited 0 after `.quit`.
- [Lesson 007](../lessons/007/README.md) uses one connection without a separate fixture. Its shell returned to the prompt and exited 1 after `.quit`. The separate batch runs also exited 0 for each 006 file and 1 for 007.

You can now explain how a comparison gets its truth value. What happens to an input row when a query uses that comparison as a filter or as a condition for matching two tables? Continue to [Rows, sets and joins](03-rows-sets-and-joins.md).
