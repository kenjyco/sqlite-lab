# 09 — STRICT and generated columns

[Course index](README.md) · Previous: [Views, triggers and schema evolution](08-views-triggers-and-schema-evolution.md) · Next: [CTEs and window frames](10-ctes-and-window-frames.md)

Ordinary affinity converts some values without forbidding other storage classes.
A rowid identifies a row without necessarily being the declared primary key.
A default supplies an omitted value without defining a permanent relationship
between columns. This chapter adds specialized contracts to those foundations:
STRICT typing, WITHOUT ROWID keys and generated values.

These table features are **conditional core branches**, not prerequisites for essential
file, planner or API study. The table organization example needs constraints and comparison/affinity;
the generated column example needs constraints and data changes. STRICT dates from SQLite 3.37.0,
WITHOUT ROWID from 3.8.2, generated columns from 3.31.0. Availability was observed
on the linked 3.43.2 build, not promised for every runtime. Park an unsupported
feature without installing it or making it a gate for unrelated core work.

In the native STRICT exercise, `'3'` becomes an integer while STRICT ANY preserves `'003'` as text. In the generated-column exercise, VIRTUAL and STORED both produce doubled value 8 for input 4. Use the declarations to tell when the computation happens.

The numbered lesson files were verified with native SQLite 3.49.2 on Linux/ARM64. The detailed tuples and binding error metadata below come from the historical Python 3.12.7 / SQLite 3.43.2 observations.

## STRICT still converts losslessly

The table organization example first establishes the ordinary-table comparison:

```sql
CREATE TABLE loose(n INTEGER,a ANY);
INSERT INTO loose VALUES('x','003');
SELECT n,typeof(n),a,typeof(a) FROM loose;
```

The result is `[('x', 'text', 3, 'integer')]`. Ordinary INTEGER affinity keeps
nonnumeric text `x`, while ordinary ANY derives numeric affinity and converts
`003` to integer 3. The English word ANY does not override the ordinary type-name
rules.

The STRICT case changes the table contract and supplies convertible numeric text:

```sql
CREATE TABLE tight(n INTEGER,a ANY) STRICT;
INSERT INTO tight VALUES('3','003');
SELECT n,typeof(n),a,typeof(a) FROM tight;
INSERT INTO tight VALUES('x','003');
SELECT count(*) FROM tight;
```

The first SELECT returns `[(3, 'integer', '003', 'text')]`. STRICT INTEGER still
accepts a lossless conversion from text `'3'` to integer 3. STRICT ANY, however,
preserves the supplied text `'003'`, including its leading zeros. The result
therefore refutes both “STRICT forbids every coercion” and “ANY means exactly
the same conversion policy in every table.”

The later INSERT of `'x'` fails: text that cannot satisfy the integer contract
is rejected. The binding reported `IntegrityError`, numeric extended code
**3091**, symbolic name **`unknown`**, and message
`cannot store TEXT value in INTEGER column tight.n`. SQLite documents 3091 as
`SQLITE_CONSTRAINT_DATATYPE`; this Python binding did not map that symbolic name.
Do not replace the actual `unknown` observation with the official name, or
interpret the missing name mapping as lack of STRICT support.

After that expected rejection, the same-connection count returns `[(1,)]`.
The valid row remains and the invalid row was not added. The error case retains
host status 1. The lesson's final source permits this narrowly observed name
mapping so that it can reach the required count; the numeric code and diagnostic
still identify the datatype rejection.

STRICT also restricts declarations to INT, INTEGER, REAL, TEXT, BLOB and ANY
(case-insensitively). The separate
`CREATE TABLE tight(n VARCHAR(10)) STRICT;` fails with `OperationalError`, code
1 / `SQLITE_ERROR`, message `unknown datatype for tight.n: "VARCHAR(10)"`.
That is an unsupported type-name boundary, not evidence of a ten-character
length check. Successful STRICT setup elsewhere distinguishes this rejection
from an unsupported STRICT keyword.

## WITHOUT ROWID changes identity, not rigid typing

The WITHOUT ROWID variation is not STRICT:

```sql
CREATE TABLE grid(x TEXT,y INTEGER,PRIMARY KEY(x,y)) WITHOUT ROWID;
INSERT INTO grid VALUES('a',1);
SELECT x,y FROM grid ORDER BY x,y;
INSERT INTO grid VALUES(NULL,2);
SELECT rowid FROM grid;
```

The valid key reads as `[('a', 1)]`. The declared composite PRIMARY KEY is the
table's key organization, with no hidden rowid. Its key columns are NOT NULL,
so `(NULL,2)` fails with 1299 / `SQLITE_CONSTRAINT_NOTNULL` on `grid.x`.
The next statement also fails, with code 1 / `SQLITE_ERROR` and
`no such column: rowid`: this fixture has neither hidden identity nor a declared
column of that name.

Compare the ordinary INT PRIMARY KEY NULLs in
[Chapter 05](05-schema-identity-and-constraints.md). Their hidden rowids allowed
separate row identities despite NULL declared keys; this table has a different
key contract. WITHOUT ROWID does not itself make values STRICT. Typing and
row-key organization are independent axes, and neither observed result is a
benchmark or file-size measurement. The lesson adds no post-error survivor
SELECT after the NULL-key rejection.

## A generated value belongs to its expression

The generated column example defines the relationship between source and derived values directly:

```sql
CREATE TABLE parcel(n INTEGER, doubled INTEGER GENERATED ALWAYS AS(n*2) VIRTUAL);
INSERT INTO parcel(n) VALUES(3);
SELECT n,doubled FROM parcel;
UPDATE parcel SET n=4;
SELECT n,doubled FROM parcel;
```

The SELECTs return `[(3, 6)]` and `[(4, 8)]`. Only n is supplied or updated;
the expression determines doubled. This is not a DEFAULT that was assigned once
and then left unrelated to later changes.

The variation is:

```sql
CREATE TABLE parcel(n INTEGER, doubled INTEGER GENERATED ALWAYS AS(n*2) STORED);
INSERT INTO parcel(n) VALUES(3);
UPDATE parcel SET n=4;
SELECT n,doubled FROM parcel;
```

It also returns `[(4, 8)]`. The documented distinction is **when and where** the
value is maintained: VIRTUAL is computed when read; STORED is computed when
written and occupies storage. Omitting the option defaults to VIRTUAL.
These are documentary storage/evaluation contracts, not conclusions measured
from equal query results. The lesson does not inspect pages, compare sizes or
time either option.

For an occasional derived value, an expression in a SELECT is a simpler native
alternative to adding a schema column. A generated column makes the derivation
part of the table contract when that is desired; neither choice requires an
application-maintained duplicate value. This is design reasoning, not another
executed fixture.

## Even the mathematically right supplied value is not writable

The write boundary deliberately proposes the correct double:

```sql
CREATE TABLE parcel(n INTEGER,doubled INTEGER AS(n*2));
INSERT INTO parcel(n,doubled) VALUES(3,6);
```

It still fails with `OperationalError`, code 1 / `SQLITE_ERROR`, message
`cannot INSERT into generated column "doubled"`. The contract is not “supply a
value and SQLite checks it against n*2”; it is “supply n and let the expression
determine doubled.” Direct UPDATE of a generated column is also prohibited by
the source contract, though this lesson executes only the INSERT rejection.

The definition boundary fails even earlier:

```sql
CREATE TABLE parcel(n INTEGER,r INTEGER AS(random()));
```

It reports the distinct code-1 diagnostic
`non-deterministic functions prohibited in generated columns`. No random value
is queried or used as an expectation; the schema expression itself is rejected.
Sharing an error code with the write boundary does not make these the same
failure. One rejects a write target, the other a definition.

## Restricted dependencies keep the derivation a row contract

Lesson 026's documentary rules permit constants, columns of the same row and
scalar deterministic functions. They exclude subqueries, aggregate/window/table-
valued functions and direct ROWID references (a named INTEGER PRIMARY KEY column
can be referenced). Generated-column dependencies must not form direct or
indirect cycles. A generated column cannot have a DEFAULT or participate in a
PRIMARY KEY under the documented restriction, and the table must have at least
one non-generated column.

These are source-backed restrictions, not additional executed negative cases.
Likewise, ALTER TABLE cannot ADD a STORED generated column on this target,
although a VIRTUAL column may be added. The lesson executes no ALTER experiment
for that distinction. Do not infer unrestricted schema evolution from the
successful ordinary ADD COLUMN in the previous chapter.

## Reasoning checkpoint

Explain why these are independent questions:

1. Can `'3'` become an integer, and can `'x'` satisfy STRICT INTEGER?
2. Should numeric-looking text preserve its spelling under this table's ANY?
3. Does the table have a hidden rowid, or does its declared key organize it?
4. Is doubled supplied data or a derivation, and when is that derivation stored?

The actual results answer the first three and demonstrate recomputation for the
fourth; the VIRTUAL/STORED storage distinction comes from documentation. Why
can't equal `(4,8)` results establish equal storage or cost? Why does supplying
the correct 6 still violate the generated-column write contract?

## Replay and sources

Start each independent branch in a fresh literal `:memory:` session from the [native startup guide](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). Load its fixture once where directed, then run the named file in full. Compare each diagnostic and its recovery with the lesson. Quit and wait before opening a fresh branch.

Each specialized declaration has its own gate and fresh session. After the rejected write or declaration, inspect the rows or catalog indicated in the lesson. If a feature is absent, read its results and continue with the core route.

- [Specialized table contracts](../lessons/025/README.md) · [01-ordinary-affinity.sql](../lessons/025/01-ordinary-affinity.sql) · [02-strict-coercion.sql](../lessons/025/02-strict-coercion.sql) · [03-without-rowid-key.sql](../lessons/025/03-without-rowid-key.sql) · [04-invalid-strict-type.sql](../lessons/025/04-invalid-strict-type.sql)
- [Generated values](../lessons/026/README.md) · [01-virtual-generated-column.sql](../lessons/026/01-virtual-generated-column.sql) · [02-stored-generated-column.sql](../lessons/026/02-stored-generated-column.sql) · [03-reject-generated-write.sql](../lessons/026/03-reject-generated-write.sql) · [04-reject-nondeterministic-column.sql](../lessons/026/04-reject-nondeterministic-column.sql)

Official background: [STRICT tables](https://www.sqlite.org/stricttables.html),
[WITHOUT ROWID](https://www.sqlite.org/withoutrowid.html),
[datatype constraint code](https://www.sqlite.org/rescode.html#constraint_datatype)
and [generated columns](https://www.sqlite.org/gencol.html). Live documentation
can include later functionality; the examples and documentary rules here remain
bounded to behavior applicable to the 3.43.2 target.

**Takeaway:** type enforcement, key organization and derivation are separate
schema choices. Next, [CTEs and window frames](10-ctes-and-window-frames.md)
returns to query composition; these conditional table options do not gate it.
Return to the [course index](README.md) to choose another branch.
