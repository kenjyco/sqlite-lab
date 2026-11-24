# 02 — Storage, affinity and comparison

[Course index](README.md) · Previous: [Expressions, NULL and errors](01-expressions-null-and-errors.md) · Next: [Rows, sets and joins](03-rows-sets-and-joins.md)

The previous chapter used `typeof()` to distinguish integer arithmetic from
real arithmetic. Now put values in columns. Does the word INTEGER in a schema
mean every stored value must be an integer? In an ordinary SQLite table, no.
To reason correctly, keep three layers separate:

1. A **value's storage class** says what kind of value it is now.
2. A column's **declared type** determines its **affinity**, a conversion
   preference applied in specified contexts.
3. A **collation** supplies text-comparison rules.

In the native storage exercise, the same text `'003'` becomes integer 3 in one column and stays text in another. Then compare `n='3'` and `+n='3'` to see what affinity an expression brings to a predicate.

Historical tuples and binding diagnostics in the explanations come from Python 3.12.7 linked to SQLite 3.43.2. Use the numbered lesson files for the verified Linux/ARM64 SQLite 3.49.2 routes.

## A storage class belongs to the value

The affinity example starts without a table:

```sql
SELECT typeof(NULL),typeof(3),typeof(3.5),typeof('3'),typeof(x'33');
```

It returned `[('null', 'integer', 'real', 'text', 'blob')]`, exposing SQLite's
five storage classes. The quotes on `'3'` matter: this is text, not integer 3.
The `x'33'` literal is a blob containing a byte, not text merely because that
byte could encode a character. `typeof()` reports lowercase text names; the
string `'null'` in this result is not itself SQL NULL.

Now inspect conversion as values enter a table. The stored-affinity file starts on a fresh connection after this fixture is loaded:

```sql
CREATE TABLE jars(id INTEGER, n INTEGER, t TEXT, b BLOB);
INSERT INTO jars VALUES(1,'003','003',x'303033');
SELECT n,typeof(n),t,typeof(t),hex(b),typeof(b) FROM jars ORDER BY id;
```

The recorded SELECT rows were
`[(3, 'integer', '003', 'text', '303033', 'blob')]`.
The same text literal `'003'` was supplied to `n` and `t`, yet their stored
values differ. INTEGER affinity converts that well-formed numeric text to
integer 3, losing its leading-zero spelling. TEXT affinity retains the text
`003`. The blob retains its bytes; `hex(b)` displays those bytes as the text
`303033`, without changing the stored blob into text.

This gives a practical distinction: a quantity and an identifier that happens
to contain digits are not necessarily the same modeling problem. The observed
conversion preserves the numeric quantity 3, not the textual spelling `003`.
Choose the intended representation rather than treating conversion as validation.

## A preference is not a restriction

The controlled variation recreates the baseline fixture, adds the following
row and selects only that row:

```sql
INSERT INTO jars VALUES(2,'x','x','x');
SELECT n,typeof(n),typeof(b) FROM jars WHERE id=2;
```

It returned `[('x', 'text', 'text')]`, with no error. Nonnumeric text remains
text in the ordinary INTEGER-affinity column. BLOB affinity likewise does not
force inserted text to become a blob; it leaves the supplied text alone.
This directly refutes “declaring INTEGER rejects text.” The earlier NOT NULL
failure enforced a different rule: a constraint explicitly prohibited NULL.
An affinity is not that constraint.

The boundary case is successful too, but it exposes why type names must be
interpreted by SQLite's rules rather than by their English meaning:

```sql
CREATE TABLE odd(a FLOATING POINT, b STRING);
INSERT INTO odd VALUES('003','003');
SELECT typeof(a),typeof(b) FROM odd;
```

The result was `[('integer', 'integer')]`. For ordinary tables, affinity is
derived by ordered name matching: `INT` first; then `CHAR`, `CLOB` or `TEXT`;
then `BLOB` or no declared type; then `REAL`, `FLOA` or `DOUB`; otherwise NUMERIC.
Thus `POINT` contains `INT`, so FLOATING POINT matches the INTEGER rule before
its apparent floating-point meaning can matter. STRING matches none of the
special names and gets NUMERIC affinity, not TEXT. Both convert `'003'` here.

No error was expected or observed in the affinity example. A boundary can be a counterexample
to a mistaken mental model, not necessarily a rejected statement. Later study
of STRICT tables adds a distinct table contract; it does not retroactively
change these ordinary-table observations.

## Affinity can change comparison without changing stored data

The collation example narrows the problem to one stored integer:

```sql
CREATE TABLE measures(n INTEGER);
INSERT INTO measures VALUES(3);
SELECT n='3', +n='3', 3='3' FROM measures;
```

The SELECT returned `[(1, 0, 0)]`. Why are three comparisons that appear to
involve “three” not equivalent?

- `n='3'` has a column operand with INTEGER affinity. That numeric affinity
  causes the other operand's text `'3'` to be converted for comparison, so
  numeric 3 equals numeric 3.
- `+n='3'` still has the integer value 3 on the left, but unary plus removes
  the column's expression affinity. Without affinity prompting conversion,
  integer 3 and text `'3'` remain different storage classes and compare unequal.
- `3='3'` likewise has no column affinity to cause conversion.

Unary plus is therefore not a neutral rewrite of every SQL expression, even
though it leaves this operand's value unchanged. Conversely, a true comparison
does not prove that text was stored in `n` or that stored data was rewritten.
Storage-time conversion and comparison-time conversion answer different
questions.

This is also why inspecting only host display is insufficient. Use SQLite's
own value/type and expression rules to reason about the comparison; do not
substitute a host language's equality or coercion rules.

## Text equality needs a text rule

The variation removes columns and chooses explicit collations:

```sql
SELECT 'a'='A' COLLATE BINARY, 'a'='A' COLLATE NOCASE;
SELECT 'æ'='Æ' COLLATE NOCASE, typeof(x'61'), typeof('a');
```

The recorded rows were `[(0, 1)]`, then `[(0, 'blob', 'text')]`.
BINARY distinguishes the lowercase and uppercase ASCII letters. Built-in NOCASE
folds ASCII letters and regards `a` and `A` as equal. But it does **not** fold
`æ` into `Æ`. “Case-insensitive” here is a specifically bounded built-in rule,
not a general Unicode or locale-aware comparison service.

The second query also reminds us that a blob containing byte `61` and text
`a` have different storage classes. Collation is a rule for text comparison,
not permission to treat every byte representation as the same text.

Choosing a collation name requires the collation to exist. The boundary is:

```sql
SELECT 'a' = 'a' COLLATE absent_collation;
```

Despite identical text operands, SQLite must resolve the requested comparison
rule. Preparation failed, with no result columns or rows. The recorded binding
reported `OperationalError`, **extended code 257 / `SQLITE_ERROR_MISSING_COLLSEQ`**,
and `no such collation sequence: absent_collation`. Its primary code is 1
(the low byte of 257), but flattening this observation to only code 1 loses the
specific missing-collation information. Exact wording is runtime-specific;
code/category and the failing SQL identify the boundary. No external collation
was installed or loaded.

## Inspectable checkpoint: which layer explains the surprise?

Use the source to assign each observation to its cause:

| Observation | Explanation to check |
|---|---|
| `003` becomes integer 3 in `n` | Storage-time affinity conversion |
| `'x'` remains text in `n` and `b` | Ordinary affinity is not rigid enforcement |
| `n='3'` differs from `+n='3'` | Expression affinity changes comparison coercion |
| ASCII equality changes under NOCASE | Text collation, not numeric conversion |
| Missing collation fails even for equal literals | A comparison rule must be resolved before evaluation |

As a reasoning exercise, ask whether the single observed `('integer','integer')`
result proves FLOATING POINT and STRING have identical affinities. It does not:
the rules derive INTEGER and NUMERIC respectively, and this particular input
converts the same way under both. Equal outcomes for one input do not establish
equivalent mechanisms.

## Replay and sources

Start each independent branch in a fresh literal `:memory:` session from the [native startup guide](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). Load its fixture once where directed, then run the named file in full. Compare each diagnostic and its recovery with the lesson. Quit and wait before opening a fresh branch.

Lesson 006 uses an empty connection for literals, one fresh jars fixture for both stored-affinity reads, and a third empty connection for the unusual declarations. In Lesson 007, compare the collation error with the valid comparison that follows inside the file.

- [Storage and affinity](../lessons/006/README.md) · [setup.sql](../lessons/006/setup.sql) · [01-literal-storage-classes.sql](../lessons/006/01-literal-storage-classes.sql) · [02-stored-affinities.sql](../lessons/006/02-stored-affinities.sql) · [03-type-name-affinity.sql](../lessons/006/03-type-name-affinity.sql)
- [Comparison and collation](../lessons/007/README.md) · [01-comparisons-and-collations.sql](../lessons/007/01-comparisons-and-collations.sql)

Official background: [SQLite datatypes, affinity and collations](https://www.sqlite.org/datatype3.html)
and [missing-collation result code](https://www.sqlite.org/rescode.html#error_missing_collseq).
These live documents may include later features; this chapter applies only the
ordinary-table and comparison rules used by the fixed 3.43.2 lesson examples.

**Takeaway:** ask separately what was stored, what conversion a comparison
requests, and how text is compared. Next, [rows, sets and joins](03-rows-sets-and-joins.md)
uses predicates to decide not only equality but how many rows a query constructs.
