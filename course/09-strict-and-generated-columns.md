# 09 — STRICT and generated columns

[Course index](README.md) · Previous: [Views, triggers and schema evolution](08-views-triggers-and-schema-evolution.md) · Next: [CTEs and window frames](10-ctes-and-window-frames.md)

How do stricter table contracts and generated values differ from ordinary SQLite affinity? Chapter 08 changed definitions while preserving or rejecting their effects. Here the definition answers three separate questions: what values can a column accept, what key identifies a row, and which values must be calculated from others?

These conditional features need the affinity, constraints and data changes already studied. STRICT requires SQLite 3.37.0+, WITHOUT ROWID 3.8.2+, and generated columns 3.31.0+. Qualify successful declarations before interpreting the negative cases. An unavailable feature can be studied from the recorded results without blocking later file or planner chapters.

The result boxes and diagnostics come from separate stdout and stderr captures of SQLite 3.49.2 on Linux/ARM64. Diagnostic line numbers count the complete batch input, including its shell settings and any fixture. The compatibility target is 3.43.2. Ordinary macOS replay remains unverified.

## STRICT still converts losslessly

Ordinary **affinity** guides conversion without requiring every stored value to have the declared column's preferred storage class. STRICT adds a type requirement after allowed lossless conversion. Read the whole [ordinary-affinity file](../lessons/025/01-ordinary-affinity.sql), on a fresh empty memory connection:

```sql
CREATE TABLE loose(n INTEGER,a ANY);
INSERT INTO loose VALUES('x','003');
SELECT n,typeof(n),a,typeof(a) FROM loose;
```

**Predict.** Can INTEGER affinity keep nonnumeric text? Does the ordinary type name ANY preserve the spelling `'003'`? Use typeof rather than appearance to decide.

**Recorded rows (stdout)**

```text
┌───┬───────────┬───┬───────────┐
│ n │ typeof(n) │ a │ typeof(a) │
├───┼───────────┼───┼───────────┤
│ x │ text      │ 3 │ integer   │
└───┴───────────┴───┴───────────┘
```

Nonnumeric x remains text. Ordinary ANY has numeric affinity under SQLite's type-name rules, so `'003'` becomes integer 3. [SQLite type affinity](https://www.sqlite.org/datatype3.html)

The whole [STRICT file](../lessons/025/02-strict-coercion.sql) creates a different table on another empty connection:

```sql
CREATE TABLE tight(n INTEGER,a ANY) STRICT;
INSERT INTO tight VALUES('3','003');
SELECT n,typeof(n),a,typeof(a) FROM tight;
INSERT INTO tight VALUES('x','003');
SELECT count(*) FROM tight;
```

**Predict.** Which proposed n can convert losslessly to integer? Does STRICT ANY follow the ordinary ANY conversion? How many rows will the last SELECT count?

**Recorded diagnostic (stderr)**

```text
Runtime error near line 6: cannot store TEXT value in INTEGER column tight.n (19)
```

**Recorded rows (stdout)**

```text
┌───┬───────────┬─────┬───────────┐
│ n │ typeof(n) │  a  │ typeof(a) │
├───┼───────────┼─────┼───────────┤
│ 3 │ integer   │ 003 │ text      │
└───┴───────────┴─────┴───────────┘
┌──────────┐
│ count(*) │
├──────────┤
│ 1        │
└──────────┘
```

The first stdout box precedes the error; the count follows it. STRICT INTEGER accepts text `'3'` as integer 3, while STRICT ANY preserves `'003'` as text. The later x cannot satisfy INTEGER, so the first row survives alone. This comparison changes both the table contract and the first n input; it demonstrates each named behavior rather than isolating every effect in one comparison.

Look back at [Compare a stored value with text](02-storage-affinity-and-comparison.md#compare-a-stored-value-with-text). Where does text `'3'` become an integer in the comparison, and where does that conversion happen in the `tight` example?

The shell's diagnostic exposes primary code 19. Historically, Python 3.12.7 linked to SQLite 3.43.2 reported extended code 3091 with symbolic name `unknown`; SQLite names 3091 `SQLITE_CONSTRAINT_DATATYPE`. That historical binding-name gap is not a native CLI extended-code observation. It belongs to this rejected INSERT, not the invalid declaration below. [STRICT contracts](https://www.sqlite.org/stricttables.html) · [Datatype result code](https://www.sqlite.org/rescode.html#constraint_datatype)

## WITHOUT ROWID changes identity, not rigid typing

The primary key in a **WITHOUT ROWID** table organizes its rows; there is no additional hidden rowid. Its primary-key columns must be non-NULL. These are key rules independent of STRICT typing. The whole [key file](../lessons/025/03-without-rowid-key.sql) starts on its own empty connection:

```sql
CREATE TABLE grid(x TEXT,y INTEGER,PRIMARY KEY(x,y)) WITHOUT ROWID;
INSERT INTO grid VALUES('a',1);
SELECT x,y FROM grid ORDER BY x,y;
INSERT INTO grid VALUES(NULL,2);
SELECT rowid FROM grid;
SELECT x,y FROM grid ORDER BY x,y;
```

**Predict.** Which insert satisfies the composite key? Does this table have any column named rowid? What will the last read find?

**Recorded diagnostic (stderr)**

```text
Runtime error near line 6: NOT NULL constraint failed: grid.x (19)
Parse error near line 7: no such column: rowid
  SELECT rowid FROM grid;
         ^--- error here
```

**Recorded rows (stdout)**

```text
┌───┬───┐
│ x │ y │
├───┼───┤
│ a │ 1 │
└───┴───┘
┌───┬───┐
│ x │ y │
├───┼───┤
│ a │ 1 │
└───┴───┘
```

The first stdout box comes before both diagnostics and the second afterward. NULL violates grid.x's key requirement. Selecting rowid then encounters a separate name-resolution error. The final ordered SELECT confirms that a,1 survives. A native primary constraint code 19 and a parse diagnostic are different observations.

Revisit [Compare two integer declarations](05-schema-identity-and-constraints.md#compare-two-integer-declarations). The ordinary `INT PRIMARY KEY` example has a nullable declared key and a hidden rowid that supplies identity. Which path to a hidden rowid has no counterpart in `grid`? Under [STRICT's primary-key rules](https://www.sqlite.org/stricttables.html), what would happen to those two NULLs in `id INT PRIMARY KEY`? WITHOUT ROWID requires a primary key and changes its organization; it does not make the table STRICT. No size or speed measurement follows from these rows. [WITHOUT ROWID rules](https://www.sqlite.org/withoutrowid.html)

### A STRICT declaration also restricts type names

The next file changes the type name in a STRICT declaration. The whole [type-name file](../lessons/025/04-invalid-strict-type.sql) starts empty:

```sql
CREATE TABLE tight(n VARCHAR(10)) STRICT;
SELECT count(*) FROM sqlite_schema WHERE name='tight';
```

**Predict.** Is VARCHAR(10) an allowed STRICT type name? If creation fails, what should the catalog count report?

**Recorded diagnostic (stderr)**

```text
Parse error near line 3: unknown datatype for tight.n: "VARCHAR(10)"
```

**Recorded rows (stdout)**

```text
┌──────────┐
│ count(*) │
├──────────┤
│ 0        │
└──────────┘
```

STRICT declarations accept INT, INTEGER, REAL, TEXT, BLOB and ANY, case-insensitively. VARCHAR(10) falls outside that list, so no tight table exists. This does not test a ten-character length limit. A successful STRICT declaration distinguishes this rule from missing STRICT support.

## A generated value belongs to its expression

A **generated column** defines a value from other columns of the same row. A DEFAULT supplies an initial omitted value; a generated expression maintains a relationship when its inputs change. The whole [VIRTUAL file](../lessons/026/01-virtual-generated-column.sql) starts empty:

```sql
CREATE TABLE parcel(n INTEGER, doubled INTEGER GENERATED ALWAYS AS(n*2) VIRTUAL);
INSERT INTO parcel(n) VALUES(3);
SELECT n,doubled FROM parcel;
UPDATE parcel SET n=4;
SELECT n,doubled FROM parcel;
```

**Predict.** Only n is inserted and updated. What will each SELECT read for doubled?

**Recorded rows (stdout)**

```text
┌───┬─────────┐
│ n │ doubled │
├───┼─────────┤
│ 3 │ 6       │
└───┴─────────┘
┌───┬─────────┐
│ n │ doubled │
├───┼─────────┤
│ 4 │ 8       │
└───┴─────────┘
```

The relationship follows n from 3 to 4. In a separate fresh connection, the whole [STORED file](../lessons/026/02-stored-generated-column.sql) uses the same expression:

```sql
CREATE TABLE parcel(n INTEGER, doubled INTEGER GENERATED ALWAYS AS(n*2) STORED);
INSERT INTO parcel(n) VALUES(3);
UPDATE parcel SET n=4;
SELECT n,doubled FROM parcel;
```

**Predict.** Does STORED mean the generated value stays at its initial value? What does this SELECT establish, and what can it not measure?

**Recorded rows (stdout)**

```text
┌───┬─────────┐
│ n │ doubled │
├───┼─────────┤
│ 4 │ 8       │
└───┴─────────┘
```

Both options return 4,8 after the update. Their documented distinction is when and where the expression's value is maintained: VIRTUAL is calculated when read; STORED is calculated when written and occupies storage. The query results establish values, not physical representation, page counts or cost. Omitting the option defaults to VIRTUAL. [Generated-column contract](https://www.sqlite.org/gencol.html)

For an occasional calculation, a SELECT expression can be simpler. A generated column puts the derivation in the table contract. This is design reasoning, not a newly executed comparison.

## Supply the calculated value explicitly

The whole [generated-write file](../lessons/026/03-reject-generated-write.sql) starts empty:

```sql
CREATE TABLE parcel(n INTEGER,doubled INTEGER AS(n*2));
INSERT INTO parcel(n,doubled) VALUES(3,6);
SELECT count(*) FROM parcel;
```

**Predict.** Six agrees with n*2. Does agreement make doubled a writable input? What row count distinguishes rejection from acceptance?

**Recorded diagnostic (stderr)**

```text
Parse error near line 4: cannot INSERT into generated column "doubled"
```

**Recorded rows (stdout)**

```text
┌──────────┐
│ count(*) │
├──────────┤
│ 0        │
└──────────┘
```

The INSERT target is forbidden, even for the right value. The existing empty table stays empty. The documented rule also forbids direct UPDATE of generated columns; only INSERT is tested here.

The whole [nondeterministic-definition file](../lessons/026/04-reject-nondeterministic-column.sql) tries a different boundary:

```sql
CREATE TABLE parcel(n INTEGER,r INTEGER AS(random()));
SELECT count(*) FROM sqlite_schema WHERE name='parcel';
```

**Predict.** A generated expression is a repeatable row relationship. Can random() meet that requirement? What will the catalog count show?

**Recorded diagnostic (stderr)**

```text
Parse error near line 3: non-deterministic functions prohibited in generated columns
  CREATE TABLE parcel(n INTEGER,r INTEGER AS(random()));
                               error here ---^
```

**Recorded rows (stdout)**

```text
┌──────────┐
│ count(*) │
├──────────┤
│ 0        │
└──────────┘
```

The definition is rejected and the catalog count is zero. Contrast the preceding case: there, a valid table survived a rejected INSERT; here the table never exists. No random result was measured.

## Restricted dependencies keep the derivation a row contract

The remaining restrictions are documentary, not additional executed errors. Generated expressions can use constants, same-row columns and deterministic scalar functions. They cannot use subqueries, aggregate/window/table-valued functions or direct ROWID references. A named INTEGER PRIMARY KEY column can be referenced. Dependencies cannot cycle; a table needs at least one ordinary column. Generated columns cannot have a DEFAULT or be part of the primary key under this contract. ALTER TABLE can add a VIRTUAL generated column but cannot add a STORED one on the target. [Generated-column limitations](https://www.sqlite.org/gencol.html)

These limits qualify Chapter 08's ordinary ADD COLUMN example: supported schema evolution depends on the kind of column. None of these documentary restrictions creates an extra numbered experiment.

## Reasoning checkpoint

For each decision, identify a different piece of evidence: rejecting x in STRICT INTEGER, preserving `'003'` in STRICT ANY, rejecting a NULL WITHOUT ROWID key, and deriving doubled after an update. Which results inspect a storage class, which inspect surviving rows, and which storage distinction comes from documentation? Explain why equal 4,8 results cannot establish equal storage cost and why supplying 6 still violates the generated-column contract.

## Replay and sources

Follow [Lesson 025](../lessons/025/README.md) in numbered order and [Lesson 026](../lessons/026/README.md), with the [native startup guide](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). Every linked SQL block is its complete file, on its own fresh literal `:memory:` connection; no fixture or earlier file is inherited. Successful files 025/01 and 026/01–02 exited 0 on both interactive and separate batch routes. All other files exited 1 on both routes after their diagnostics and in-file survivor queries. `.bail off` preserves continuation; 025/03 must report both errors. No manual recovery is needed.

Next, [CTEs and window frames](10-ctes-and-window-frames.md) returns to query composition. These specialized table options are not prerequisites for that branch.
