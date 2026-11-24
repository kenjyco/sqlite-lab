# Affinity in comparisons and collations

In [Lesson 006](../006/README.md), affinity could change a value as it entered a column. What changes when you put a plus sign in front of `n` in a comparison?

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:`. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

## [01-comparisons-and-collations.sql](01-comparisons-and-collations.sql)

Compare the bare column, unary plus and a literal. Expect `1, 0, 0`. NOCASE folds the ASCII pair and leaves the non-ASCII pair distinct. The missing collation fails, then the original comparison returns `1, 0, 0` again.

Run the whole file on the empty connection.

```text
.read lessons/007/01-comparisons-and-collations.sql
```

## Compare the same integer three ways

The table holds one integer. Predict where SQLite will convert the text `'3'` for comparison.

```sql
CREATE TABLE measures(n INTEGER);
INSERT INTO measures VALUES(3);
SELECT n='3', +n='3', 3='3' FROM measures;
```

Expect **1, 0, 0**. The column's INTEGER affinity converts the text operand to a number in the first comparison. Unary plus leaves the integer value intact and removes the expression's column affinity. In the second and third comparisons the integer and text retain their different storage classes, so they compare unequal. The table still holds integer 3.

## Change the rule for comparing text

Predict which pairs compare equal with the built-in collations.

```sql
SELECT 'a'='A' COLLATE BINARY, 'a'='A' COLLATE NOCASE;
SELECT 'æ'='Æ' COLLATE NOCASE, typeof(x'61'), typeof('a');
```

Expect **0, 1**, then **0, blob, text**. BINARY distinguishes `a` and `A`. Built-in NOCASE folds ASCII letters only, so it equates `a` and `A` and leaves `æ` and `Æ` distinct. The byte in `x'61'` and the character in `'a'` still belong to different storage classes.

## Ask for a missing collation

Even the two identical literals need a known comparison rule. The file next tests this statement.

```sql
SELECT 'a' = 'a' COLLATE absent_collation;
```

Expect a **no such collation sequence** diagnostic naming `absent_collation`. SQLite needs to resolve that collation before it can compare the values. The following query in the file checks recovery.

```sql
SELECT n='3', +n='3', 3='3' FROM measures;
```

Expect **1, 0, 0** again.

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

[Goal 007](../../goals/007.md) · [Course chapter](../../course/02-storage-affinity-and-comparison.md) · [Lesson 008](../008/README.md)
