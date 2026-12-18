# 05 — Schema, identity and constraints

[Course index](README.md) · Previous: [Subqueries and aggregation](04-subqueries-and-aggregation.md) · Next: [Transactions and failure scopes](06-transactions-and-failure-scopes.md)

Chapter 04 asked what result to build from the rows a fixture supplied. Here the focus moves to the tables that supply those rows. What identifies a stored row? Which values will the table accept? Which rows can you still read after a change?

Each numbered file below starts on its own fresh in-memory connection. The tables are ordinary SQLite rowid tables. The stock examples load a separate fixture before each file. All other tables are created by the numbered files themselves.

## Find the row's identity

[Lesson 013](../lessons/013/README.md) starts with a card and its table definition. An ordinary rowid table has a unique integer key for each row, called the **rowid**. In [the first file](../lessons/013/01-integer-primary-key.sql), compare a query of the card itself with a query of the schema catalog.

```sql
CREATE TABLE cards(id INTEGER PRIMARY KEY, label TEXT DEFAULT 'blank');
INSERT INTO cards(id) VALUES(7);
SELECT rowid,id,label FROM cards;
SELECT type,name FROM sqlite_schema WHERE name='cards' ORDER BY name;
```

**Predict.** What will each identity column show? Where will `label` get its value, and what does `sqlite_schema` have to say about `cards`?

**Recorded observation**

```text
┌────┬────┬───────┐
│ id │ id │ label │
├────┼────┼───────┤
│ 7  │ 7  │ blank │
└────┴────┴───────┘
┌───────┬───────┐
│ type  │ name  │
├───────┼───────┤
│ table │ cards │
└───────┴───────┘
```

In this declaration, `id INTEGER PRIMARY KEY` makes `id` an alias for the rowid. Both references reach the same integer key, and SQLite labels both columns `id` in this result. The INSERT omits `label`, so the column takes its default, `blank`. The second SELECT reads the schema catalog. Its row records an object of type `table` named `cards`. The first SELECT reads the data stored in that object. [SQLite schema catalog](https://www.sqlite.org/schematab.html)

### Compare two integer declarations

[The second file](../lessons/013/02-primary-key-affinity.sql) starts with a new `cards` table. In [Chapter 02](02-storage-affinity-and-comparison.md), the type name `INT` and the type name `INTEGER` both give a column INTEGER affinity. See what changing the spelling does to row identity.

```sql
CREATE TABLE cards(id INT PRIMARY KEY);
INSERT INTO cards(id) VALUES(NULL),(NULL);
SELECT rowid,id FROM cards ORDER BY rowid;
```

**Predict.** Can both rows be inserted with NULL for `id`? What will the two columns reveal about their identities?

**Recorded observation**

```text
┌───────┬──────┐
│ rowid │  id  │
├───────┼──────┤
│ 1     │ NULL │
│ 2     │ NULL │
└───────┴──────┘
```

`INT PRIMARY KEY` leaves the declared key separate from the hidden rowid. In this ordinary table, both declared keys can be NULL. SQLite assigned hidden rowids 1 and 2, which still distinguish the stored rows.

The rest of the same file tests two more declarations. The first uses a text primary key. The second uses the name `rowid` for a declared column.
Here `count(*)` counts rows, including rows whose key is NULL. You can
check how many inserts succeeded without needing a non-NULL key to count.

```sql
CREATE TABLE labels(code TEXT PRIMARY KEY);
INSERT INTO labels VALUES(NULL),(NULL);
SELECT count(*) FROM labels;
CREATE TABLE shadow(rowid TEXT);
INSERT INTO shadow VALUES('label');
SELECT rowid,_rowid_ FROM shadow;
```

**Predict.** How many labels can the first table hold with these inserts? In `shadow`, which SELECT expression names the stored text and which reaches the hidden integer?

**Recorded observation**

```text
┌──────────┐
│ count(*) │
├──────────┤
│ 2        │
└──────────┘
┌───────┬───────┐
│ rowid │ rowid │
├───────┼───────┤
│ label │ 1     │
└───────┴───────┘
```

Trace `id` and `rowid` in the first `cards` table, then find both NULL keys in the second `cards` table. In `shadow`, follow `rowid` and `_rowid_` and match each endpoint to one of the two identically headed result columns.

![Two names converge on rowid 7, two NULL keys sit beside rowids 1 and 2, and shadow has two distinct name paths](figures/rowid-names.svg)

*Two names can reach one rowid. A declared key or a column named `rowid` can also have a value of its own.*

The arrows in file 01 converge on one integer identity. The `id INTEGER PRIMARY KEY` alias explains the two 7s in the earlier box. File 02 starts on a fresh connection. Its `cards` outline encloses both rows with the declared `id` set to NULL, each beside its own hidden integer identity. The separate `labels` table also admitted two NULLs in its TEXT primary key, as its count of 2 shows. These nullable keys are in ordinary non-STRICT rowid tables. A separate key can explicitly require NOT NULL.

The last outline is the separate `shadow` table from file 02. Its two arrows explain the `label` and `1` in the box. The declared TEXT column takes over the spelling `rowid`, while `_rowid_` still reaches the hidden integer identity. The shell's headings happen to match. The SQL expressions tell you which value each name reaches. [SQLite rowid and column declarations](https://www.sqlite.org/lang_createtable.html)

Could the two `INT PRIMARY KEY` values still be stored as NULL under STRICT rules? Which arrows to a hidden identity would lose their target in a WITHOUT ROWID table? Carry those questions into [Chapter 09](09-strict-and-generated-columns.md#without-rowid-changes-identity-not-rigid-typing).

### Try a key twice

[The third file](../lessons/013/03-duplicate-rowid.sql) starts another ordinary `cards` table and uses the INTEGER PRIMARY KEY alias again. Each of the two INSERTs proposes the same key.

```sql
CREATE TABLE cards(id INTEGER PRIMARY KEY);
INSERT INTO cards VALUES(7);
INSERT INTO cards VALUES(7);
SELECT id FROM cards ORDER BY id;
```

**Predict.** Can the table give 7 to both rows? What should the SELECT show after both attempts?

**Recorded observation**

```text
Runtime error near line 3: UNIQUE constraint failed: cards.id (19)
┌────┐
│ id │
├────┤
│ 7  │
└────┘
```

The second INSERT violates uniqueness on the aliased key `cards.id`. The same connection still has the first card, so the final SELECT displays one 7. The readback tells you which row survived the rejected statement.

## Decide which values a table accepts

[Lesson 014](../lessons/014/README.md) follows three different rules. A CHECK tests an expression on the proposed row. UNIQUE rules out repeated equal keys. NOT NULL requires a value to be present. Each numbered file creates its own `score` table on a fresh connection.

### Give both constraints a value to test

[File 01](../lessons/014/01-check-and-unique.sql) gives `x` a CHECK and `tag` a UNIQUE constraint.

```sql
CREATE TABLE score(x INTEGER CHECK(x>0), tag TEXT UNIQUE);
INSERT INTO score VALUES(1,'a');
SELECT x,tag FROM score;
```

**Predict.** What does `x>0` evaluate to, and has the table already seen a tag that could conflict? Which row should you be able to read?

**Recorded observation**

```text
┌───┬─────┐
│ x │ tag │
├───┼─────┤
│ 1 │ a   │
└───┴─────┘
```

The comparison is true for 1. The table had no other tag, so `a` passes the uniqueness rule and the SELECT reads the inserted row.

### Give both constraints NULL

[File 02](../lessons/014/02-null-constraints.sql) keeps the same declaration and starts over. Recall from [Chapter 01](01-expressions-null-and-errors.md) how a comparison with NULL works.

```sql
CREATE TABLE score(x INTEGER CHECK(x>0), tag TEXT UNIQUE);
INSERT INTO score VALUES(NULL,NULL),(NULL,NULL);
SELECT count(*) FROM score;
```

**Predict.** What can SQLite conclude about `x>0` when `x` is NULL? How many rows might the table admit when both proposed tags are NULL?

**Recorded observation**

```text
┌──────────┐
│ count(*) │
├──────────┤
│ 2        │
└──────────┘
```

A CHECK rejects when its expression evaluates to zero. Here `NULL>0` evaluates to NULL, so the CHECK permits the missing value. A WHERE predicate keeps only true rows and would filter out a row under that same unknown condition. UNIQUE treats NULL values as distinct for the constraint, so both proposed tags also pass.

### Test the condition with zero

[File 03](../lessons/014/03-false-check.sql) uses only the CHECK column and proposes a known value. The SELECT counts whatever rows survive.

```sql
CREATE TABLE score(x INTEGER CHECK(x>0));
INSERT INTO score VALUES(0);
SELECT count(*) FROM score;
```

**Predict.** What does `x>0` say about zero, and what will the count reveal if the INSERT fails?

**Recorded observation**

```text
Runtime error near line 2: CHECK constraint failed: x>0 (19)
┌──────────┐
│ count(*) │
├──────────┤
│ 0        │
└──────────┘
```

The expression is false. SQLite rejects the INSERT during execution, and the count shows that no row was added.

### Require a present value

[File 04](../lessons/014/04-not-null.sql) declares a different rule on `x`. This case also reads the table after the insertion attempt.

```sql
CREATE TABLE score(x INTEGER NOT NULL);
INSERT INTO score VALUES(NULL);
SELECT count(*) FROM score;
```

**Predict.** Recall that the CHECK admitted a NULL. What will this declaration do when the proposed value is NULL?

**Recorded observation**

```text
Runtime error near line 2: NOT NULL constraint failed: score.x (19)
┌──────────┐
│ count(*) │
├──────────┤
│ 0        │
└──────────┘
```

NOT NULL rejects the missing value directly. The readback again counts zero stored rows, this time after a violation of the presence rule.

### Test a repeated tag

[File 05](../lessons/014/05-duplicate-tag.sql) isolates UNIQUE. Both inserts propose the same known tag.

```sql
CREATE TABLE score(tag TEXT UNIQUE);
INSERT INTO score VALUES('a');
INSERT INTO score VALUES('a');
SELECT tag FROM score;
```

**Predict.** Will the repeated `'a'` behave like the two NULL tags? How many tags should the final SELECT show?

**Recorded observation**

```text
Runtime error near line 3: UNIQUE constraint failed: score.tag (19)
┌─────┐
│ tag │
├─────┤
│ a   │
└─────┘
```

The second `a` conflicts with the first and is rejected. The original tag survives. The three failed INSERTs give distinct diagnostics because they violate distinct rules. Each SELECT reads the consequences on the connection that attempted the change. [SQLite table constraints](https://www.sqlite.org/lang_createtable.html)

## Follow changes through the surviving rows

[Lesson 015](../lessons/015/README.md) uses the same [stock fixture](../lessons/015/setup.sql) in three fresh connections, one per numbered file. Load it once on each connection. The INSERT supplies the two starting rows.

```sql
CREATE TABLE stock(id INTEGER PRIMARY KEY,n INTEGER NOT NULL);
INSERT INTO stock VALUES(1,4),(2,7);
```

### Read the baseline

[File 01](../lessons/015/01-read-stock.sql) asks for an ordered view of the stock.

```sql
SELECT id,n FROM stock ORDER BY id;
```

**Predict.** Which quantities belong to the two ids, and which id will be displayed first?

**Recorded observation**

```text
┌────┬───┐
│ id │ n │
├────┼───┤
│ 1  │ 4 │
│ 2  │ 7 │
└────┴───┘
```

The query establishes the starting quantities, 4 for id 1 and 7 for id 2. The ORDER BY gives a consistent order for comparing the readbacks.

### Change one row and remove another

[File 02](../lessons/015/02-update-and-delete.sql) applies an UPDATE to the fresh fixture, then a DELETE. Each WHERE identifies the row eligible for that operation.

```sql
UPDATE stock SET n=n+3 WHERE id=1;
DELETE FROM stock WHERE id=2;
SELECT id,n FROM stock ORDER BY id;
```

**Predict.** Which quantity does the UPDATE use for `n+3`? How many rows will the final SELECT display after the DELETE?

**Recorded observation**

```text
┌────┬───┐
│ id │ n │
├────┼───┤
│ 1  │ 7 │
└────┴───┘
```

The UPDATE matches id 1 and changes its quantity from 4 to 7. The DELETE matches and removes id 2. The survivor readback shows where the 7 came from. The starting 7 belonged to a different row.

### Compare two attempts to update

[File 03](../lessons/015/03-rejected-and-unmatched-update.sql) also starts with the original fixture. It tries two UPDATEs, checking the rows immediately after each one on that same connection.

```sql
UPDATE stock SET n=NULL WHERE id=1;
SELECT id,n FROM stock ORDER BY id;
UPDATE stock SET n=9 WHERE id=99;
SELECT id,n FROM stock ORDER BY id;
```

**Predict.** Which ids does each WHERE match? Can either assignment change a stored quantity? What should the two readbacks have in common?

**Recorded observation**

```text
Runtime error near line 1: NOT NULL constraint failed: stock.n (19)
┌────┬───┐
│ id │ n │
├────┼───┤
│ 1  │ 4 │
│ 2  │ 7 │
└────┴───┘
┌────┬───┐
│ id │ n │
├────┼───┤
│ 1  │ 4 │
│ 2  │ 7 │
└────┴───┘
```

The first UPDATE finds id 1 and proposes a NULL for its quantity. SQLite rejects that value under NOT NULL, and the first SELECT finds both starting rows. The second UPDATE succeeds. Its WHERE matches zero rows, so it changes zero rows and the second SELECT finds the same stock. The matching predicate tells you which rows are candidates. The diagnostic tells you that a proposed write failed. The SELECT tells you which rows and quantities survived. [SQLite UPDATE](https://www.sqlite.org/lang_update.html)

## Ask SQLite to allocate the next identity

[Lesson 016](../lessons/016/README.md) varies the declaration of a `ticket` table. The first two files insert ids 1 and 2, delete id 2, then INSERT without supplying an id. Each file creates its table on a fresh connection.

SQLite groups writes into **transactions**. Here there is no explicit
`BEGIN`. Each completed write commits on its own before the next one
starts. So deleting ticket 2 is a later change to the table. It doesn’t
undo the insertion. Keep that distinction in mind as you compare the
two ways of choosing the next id. [Implicit transactions](https://www.sqlite.org/lang_transaction.html#implicit_versus_explicit_transactions)

### Allocate with an ordinary integer key

[File 01](../lessons/016/01-reuse-largest-rowid.sql) uses the same type of identity as the first `cards` table.

```sql
CREATE TABLE ticket(id INTEGER PRIMARY KEY);
INSERT INTO ticket VALUES(1),(2);
DELETE FROM ticket WHERE id=2;
INSERT INTO ticket DEFAULT VALUES;
SELECT id FROM ticket ORDER BY id;
```

**Predict.** What is the largest id still in the table when SQLite has to choose a key? Which ids will the final query find?

**Recorded observation**

```text
┌────┐
│ id │
├────┤
│ 1  │
│ 2  │
└────┘
```

After the deletion, 1 is the current maximum. Ordinary automatic allocation here uses the next integer, reusing 2. In this fixture, deleting the largest id allowed that id to be used again.

### Allocate with AUTOINCREMENT

[File 02](../lessons/016/02-autoincrement-sequence.sql) adds AUTOINCREMENT to the key declaration and reads one more value from an internal table.

```sql
CREATE TABLE ticket(id INTEGER PRIMARY KEY AUTOINCREMENT);
INSERT INTO ticket VALUES(1),(2);
DELETE FROM ticket WHERE id=2;
INSERT INTO ticket DEFAULT VALUES;
SELECT id FROM ticket ORDER BY id;
SELECT seq FROM sqlite_sequence WHERE name='ticket';
```

**Predict.** Which id is the largest still present, and which is the largest already inserted? What would the two SELECTs show if SQLite remembered the latter when it chose the next id?

**Recorded observation**

```text
┌────┐
│ id │
├────┤
│ 1  │
│ 3  │
└────┘
┌─────┐
│ seq │
├─────┤
│ 3   │
└─────┘
```

The automatic insert uses 3 because the committed insertion of 2 still counts after deletion. SQLite maintains that high-water mark for the table in `sqlite_sequence`. Raising the mark takes an extra write, and the second SELECT reads the new mark of 3. The two surviving ids are 1 and 3. With AUTOINCREMENT, automatically allocated ids stay above the high-water mark set by committed inserts. It allows gaps, as the missing 2 demonstrates. Ordinary allocation also allows gaps because it generally chooses above the current maximum, with no rule to fill holes. [SQLite AUTOINCREMENT](https://www.sqlite.org/autoinc.html)

### Try the keyword on the other declaration

[File 03](../lessons/016/03-invalid-autoincrement-key.sql) uses the `INT PRIMARY KEY` spelling from the identity exercise. It follows the declaration with a catalog query.

```sql
CREATE TABLE ticket(id INT PRIMARY KEY AUTOINCREMENT);
SELECT count(*) FROM sqlite_schema WHERE name='ticket';
```

**Predict.** Does INTEGER affinity make this key eligible for AUTOINCREMENT? What would the catalog count reveal about whether the table was created?

**Recorded observation**

```text
Parse error near line 1: AUTOINCREMENT is only allowed on an INTEGER PRIMARY KEY
┌──────────┐
│ count(*) │
├──────────┤
│ 0        │
└──────────┘
```

The declaration fails during preparation. AUTOINCREMENT requires the INTEGER PRIMARY KEY rowid alias, which this INT key lacks. The successful catalog query confirms there is no `ticket` object on this connection.

## Replay and source trail

The displays are contiguous excerpts from whole-file loads on the qualified Linux/ARM64 SQLite 3.49.2 shell, with headers, box mode, visible NULL and `.bail off`. Follow the linked lessons for the confined non-safe `:memory:` route. After each file returns to the prompt, quit and wait before opening a fresh connection. The separate whole-file batch runs followed the same fixture order. [Native startup guide](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

The files with an intentional diagnostic exited 1 in both routes. That includes the duplicate identity, the three rejected constraint INSERTs, the stock file that first attempts a NULL update, and the invalid AUTOINCREMENT declaration. Each finished its in-file readback. The other files exited 0.

Here a failed statement and a successful statement can leave the same rows. When several changes belong to a single unit of work, what can you keep or undo together? Continue to [Transactions and failure scopes](06-transactions-and-failure-scopes.md).
