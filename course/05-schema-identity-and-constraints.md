# 05 — Schema, identity and constraints

[Course index](README.md) · Previous: [Subqueries and aggregation](04-subqueries-and-aggregation.md) · Next: [Transactions and failure scopes](06-transactions-and-failure-scopes.md)

Queries ask what rows mean. A schema also decides which rows may exist and how
we identify them. Three ideas that sound interchangeable—integer affinity,
primary key and automatic identity—actually impose different contracts. Keep
[affinity](02-storage-affinity-and-comparison.md) and
[NULL truth](01-expressions-null-and-errors.md) in mind as we separate them.
The examples use only simple row sources.

In the native exercises a duplicate integer key leaves ID 7 in place, and an AUTOINCREMENT fixture keeps IDs 1 and 3 after deleting 2. Compare both with the failed UPDATE and successful zero-match UPDATE that leave the same inventory.

The numbered lesson files were verified with native SQLite 3.49.2 on Linux/ARM64. The detailed tuples and binding error metadata below come from the historical Python 3.12.7 / SQLite 3.43.2 observations.

## Identity is more specific than affinity

The row identity example begins with an ordinary rowid table:

```sql
CREATE TABLE cards(id INTEGER PRIMARY KEY, label TEXT DEFAULT 'blank');
INSERT INTO cards(id) VALUES(7);
SELECT rowid,id,label FROM cards;
SELECT type,name FROM sqlite_schema WHERE name='cards' ORDER BY name;
```

The first SELECT returned `[(7, 7, 'blank')]`. Here `id` is an alias for the
hidden integer rowid, not a separate integer column that happens to match it.
Both references identify the same stored row. The omitted label receives its
declared default. The second SELECT returned `[('table', 'cards')]`: the schema
catalog describes an object, whereas the first query describes its data.
Even cursor names reveal resolution: the first result's columns were
`('id', 'id', 'label')`, not three distinct names inferred from SQL spelling.

Now change the declaration, not merely the value:

```sql
CREATE TABLE cards(id INT PRIMARY KEY);
INSERT INTO cards(id) VALUES(NULL),(NULL);
SELECT rowid,id FROM cards ORDER BY rowid;
```

The result was `[(1, None), (2, None)]`. INT has INTEGER affinity, but this
primary key is **not** the rowid alias. The rows have distinct hidden identities
while their declared keys are both NULL. The same variation creates
`CREATE TABLE labels(code TEXT PRIMARY KEY);`, inserts two NULLs, and observes
count 2. Ordinary rowid tables retain this primary-key NULL exception; do not
translate “PRIMARY KEY” into an unconditional implicit NOT NULL rule for every
SQLite table. Explicit NOT NULL, the rowid alias and the specialized table
contracts in [Chapter 09](09-strict-and-generated-columns.md) must be considered
separately.

Names can also hide identity. The variation's `CREATE TABLE shadow(rowid TEXT);`
and `INSERT INTO shadow VALUES('label');` make
`SELECT rowid,_rowid_ FROM shadow;` return `[('label', 1)]`. The declared `rowid`
shadows that spelling; the unshadowed `_rowid_` still accesses hidden identity.
The lesson does not establish that every spelling is always unshadowed.

Finally, attempting a second `INSERT INTO cards VALUES(7);` in the separate
INTEGER PRIMARY KEY boundary fails with `IntegrityError`, extended code 1555 /
`SQLITE_CONSTRAINT_PRIMARYKEY`. The observed message says
`UNIQUE constraint failed: cards.id`; the word UNIQUE in that message does not
change the extended category. That case stops at the error, so it supplies no
post-error state query.

## CHECK is not WHERE, and uniqueness is not presence

The constraint example makes independent constraints visible:

```sql
CREATE TABLE score(x INTEGER CHECK(x>0), tag TEXT UNIQUE);
INSERT INTO score VALUES(1,'a');
SELECT x,tag FROM score;
```

It returned `[(1, 'a')]`. In a fresh variation with the same CREATE, the exact
`INSERT INTO score VALUES(NULL,NULL),(NULL,NULL);` succeeds, and
`SELECT count(*) FROM score;` returns `[(2,)]`.

This is not an exception to SQL's unknown comparison. `NULL>0` remains NULL.
Rather, CHECK rejects a zero/false result and permits NULL, while WHERE retains
only true rows. The same unknown predicate therefore has different consequences
in these two contexts. UNIQUE also permits multiple NULLs. Neither constraint
requires a value to be present.

Separate negative fixtures establish what each rule rejects:

| Rule and exact failing INSERT | Recorded error category |
|---|---|
| `CHECK(x>0)`; `INSERT INTO score VALUES(0);` | 275 / `SQLITE_CONSTRAINT_CHECK` |
| `x INTEGER NOT NULL`; `INSERT INTO score VALUES(NULL);` | 1299 / `SQLITE_CONSTRAINT_NOTNULL` |
| `tag TEXT UNIQUE`; a second `INSERT INTO score VALUES('a');` | 2067 / `SQLITE_CONSTRAINT_UNIQUE` |

All were `IntegrityError` through the binding, but they are not one undifferentiated
failure. Presence, positivity and uniqueness are separate requirements. Combining
appropriate native constraints is simpler and more reliable than assuming a
type name or an application check supplies all three. This is design reasoning,
not an additional combined-schema experiment.

## Judge a change by surviving rows

The data change example starts with:

```sql
CREATE TABLE stock(id INTEGER PRIMARY KEY,n INTEGER NOT NULL);
INSERT INTO stock VALUES(1,4),(2,7);
SELECT id,n FROM stock ORDER BY id;
```

The baseline is `[(1, 4), (2, 7)]`. The variation adds 3 to id 1 with
`UPDATE stock SET n=n+3 WHERE id=1;`, deletes id 2 with
`DELETE FROM stock WHERE id=2;`, then runs the same SELECT. It returns `[(1, 7)]`.
This derives the final state from both operations rather than treating a change
count as the data itself.

The boundary instead attempts `UPDATE stock SET n=NULL WHERE id=1;`. It fails
with code 1299 / `SQLITE_CONSTRAINT_NOTNULL`. The host deliberately catches this
specific expected error and continues on the **same connection**. The following
ordered SELECT still returns `[(1, 4), (2, 7)]`. Next,
`UPDATE stock SET n=9 WHERE id=99;` succeeds, but the subsequent SELECT returns
those same rows again. A successful statement need not match any row, while a
rejected statement is not successful merely because it also leaves data unchanged.

The final host status remains 1 after the expected error, even though later
statements succeed. That status records host error policy, not the final quantity,
the number of rows or a claim that the connection became unusable.

## Automatic allocation does not mean gap-free numbering

The allocation example holds the data changes constant and changes the allocation contract:

```sql
CREATE TABLE ticket(id INTEGER PRIMARY KEY);
INSERT INTO ticket VALUES(1),(2);
DELETE FROM ticket WHERE id=2;
INSERT INTO ticket DEFAULT VALUES;
SELECT id FROM ticket ORDER BY id;
```

The result was `[(1,), (2,)]`. In this bounded ordinary fixture, deleting the
largest identity permits its reuse. It does not prove that every deleted identity
will be filled or that ordinary allocation always reuses a particular number.

The variation uses the exact declaration
`CREATE TABLE ticket(id INTEGER PRIMARY KEY AUTOINCREMENT);` with the same
INSERT, DELETE and default insertion. The result becomes `[(1,), (3,)]`, and
`SELECT seq FROM sqlite_sequence WHERE name='ticket';` returns `[(3,)]`.
AUTOINCREMENT retains a committed allocation high-water mark: deleting 2 does
not erase its relevance to the next automatic choice. The lesson reads the
sequence table; it does not edit it or test integer exhaustion.

This stronger non-reuse policy is not a promise of consecutive identifiers.
The missing 2 is already a gap. If ordinary row identity suffices, INTEGER
PRIMARY KEY is the simpler native contract; add AUTOINCREMENT only for its
specific allocation requirement, not because it sounds necessary for automatic
IDs. No performance comparison was measured here.

The invalid declaration `CREATE TABLE ticket(id INT PRIMARY KEY AUTOINCREMENT);`
fails with `OperationalError`, code 1 / `SQLITE_ERROR`, and observed message
`AUTOINCREMENT is only allowed on an INTEGER PRIMARY KEY`. Affinity alone still
does not supply the required identity contract.

## Reasoning checkpoint

Explain these pairs without adding SQL:

- Why can two INT PRIMARY KEY NULLs coexist, but a repeated INTEGER PRIMARY KEY
  value 7 cannot? Locate hidden identity versus declared-key uniqueness.
- Why does CHECK permit NULL while NOT NULL rejects it? Contrast the rule's
  acceptance condition with WHERE's.
- Why do the failed NULL UPDATE and successful id=99 UPDATE have equal surviving
  rows but different outcomes?
- Why does sequence 3 not mean that three ticket rows exist?

A sound answer separates identity, accepted values, statement outcome and current
row state. The next chapter adds a fifth question: **which unit can be undone?**

## Replay and sources

Start each independent branch in a fresh literal `:memory:` session from the [native startup guide](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). Load its fixture once where directed, then run the named file in full. Compare each diagnostic and its recovery with the lesson. Quit and wait before opening a fresh branch.

Read the catalog or surviving rows after a failed declaration or write. Lesson 015 uses the stock fixture, while Lesson 016's allocation branches declare their own tables.

- [Identity and catalog](../lessons/013/README.md) · [01-integer-primary-key.sql](../lessons/013/01-integer-primary-key.sql) · [02-primary-key-affinity.sql](../lessons/013/02-primary-key-affinity.sql) · [03-duplicate-rowid.sql](../lessons/013/03-duplicate-rowid.sql)
- [Constraint truth](../lessons/014/README.md) · [01-check-and-unique.sql](../lessons/014/01-check-and-unique.sql) · [02-null-constraints.sql](../lessons/014/02-null-constraints.sql) · [03-false-check.sql](../lessons/014/03-false-check.sql) · [04-not-null.sql](../lessons/014/04-not-null.sql) · [05-duplicate-tag.sql](../lessons/014/05-duplicate-tag.sql)
- [Surviving DML state](../lessons/015/README.md) · [setup.sql](../lessons/015/setup.sql) · [01-read-stock.sql](../lessons/015/01-read-stock.sql) · [02-update-and-delete.sql](../lessons/015/02-update-and-delete.sql) · [03-rejected-and-unmatched-update.sql](../lessons/015/03-rejected-and-unmatched-update.sql)
- [Allocation](../lessons/016/README.md) · [01-reuse-largest-rowid.sql](../lessons/016/01-reuse-largest-rowid.sql) · [02-autoincrement-sequence.sql](../lessons/016/02-autoincrement-sequence.sql) · [03-invalid-autoincrement-key.sql](../lessons/016/03-invalid-autoincrement-key.sql)

Official background: [CREATE TABLE](https://www.sqlite.org/lang_createtable.html),
[schema catalog](https://www.sqlite.org/schematab.html),
[UPDATE](https://www.sqlite.org/lang_update.html),
[DELETE](https://www.sqlite.org/lang_delete.html) and
[AUTOINCREMENT](https://www.sqlite.org/autoinc.html). These live pages may include
newer features; this explanation is bounded to the fixed 3.43.2 examples above.

**Takeaway:** define identity and constraints explicitly, then inspect surviving
rows. Next, [transactions and failure scopes](06-transactions-and-failure-scopes.md)
explain why a failed statement need not undo an earlier successful change.
