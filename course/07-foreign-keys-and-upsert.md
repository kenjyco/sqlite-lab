# 07 — Foreign keys and UPSERT

[Course index](README.md) · [Previous chapter](06-transactions-and-failure-scopes.md) · [Next chapter](08-views-triggers-and-schema-evolution.md)

Chapter 05 used constraints to decide whether a table could accept a row. Chapter 06 followed the changes that survived a statement error or a rollback. Now ask when a relationship between two rows must be valid, and what an insert can do when its key belongs to an existing row.

## Declare a relationship and enable its check

A **foreign key** links columns in a child table to a key in a parent table. Here `child.pid` refers to `parent.id`. With enforcement enabled, a non-NULL `pid` needs a matching parent at the time SQLite checks the constraint. `REFERENCES` declares the relationship. `PRAGMA foreign_keys` sets or reports whether the current connection enforces foreign keys. SQLite can change that setting while no transaction or savepoint is open. [Foreign-key support](https://www.sqlite.org/foreignkeys.html) · [Enforcement setting](https://www.sqlite.org/pragma.html#pragma_foreign_keys)

Each [Lesson 020](../lessons/020/README.md) file starts on its own fresh, empty `:memory:` connection and creates its own tables. Before each file load, the recorded session manually set `PRAGMA foreign_keys=1;`, then `PRAGMA foreign_keys=0;`, then `PRAGMA foreign_keys=1;`. A separate `PRAGMA foreign_keys;` after each assignment verified 1, 0 and 1 on that same connection. Follow the lesson's check and stop before loading a file if a readback is missing or wrong. Foreign-key enforcement needs SQLite 3.6.19 or newer and a build with foreign-key and trigger support.

The whole [valid-parent file](../lessons/020/01-valid-parent.sql) repeats the enablement and readback before it creates either table.

```sql
PRAGMA foreign_keys=ON;
PRAGMA foreign_keys;
CREATE TABLE parent(id INTEGER PRIMARY KEY);
CREATE TABLE child(id INTEGER PRIMARY KEY,pid INTEGER REFERENCES parent(id));
INSERT INTO parent VALUES(1);
INSERT INTO child VALUES(1,1);
SELECT id,pid FROM child ORDER BY id;
```

**Predict.** One statement reads the connection setting and another reads the child table. What value and what pair of IDs will those two statements display?

**Recorded observation**

```text
┌──────────────┐
│ foreign_keys │
├──────────────┤
│ 1            │
└──────────────┘
┌────┬─────┐
│ id │ pid │
├────┼─────┤
│ 1  │ 1   │
└────┴─────┘
```

The first box shows enforcement at 1. The second shows child id 1 with `pid` 1. That `pid` matches the row in `parent`. The setting assignment itself produces no result row, so each setting check uses a separate query.

### Try a child with no matching parent

The separate [immediate-orphan file](../lessons/020/02-immediate-orphan.sql) again reads back enforcement at 1, creates the same tables and inserts only parent 1. The excerpt begins where the two inputs diverge.

```sql
INSERT INTO child VALUES(1,9);
SELECT count(*) FROM child;
```

**Predict.** The child still has id 1, but which parent would it need now? What count would distinguish a rejected insert from a stored child?

**Recorded observation**

```text
Runtime error near line 6: FOREIGN KEY constraint failed (19)
┌──────────┐
│ count(*) │
├──────────┤
│ 0        │
└──────────┘
```

The INSERT reports a foreign-key constraint failure at line 6. The read returns one result row containing 0, the number of child rows after the error. This foreign key is **immediate**, so SQLite checks it by the end of the INSERT. Whether this write can proceed depends on foreign-key enforcement and the missing parent.

## Leave a relationship incomplete until commit

A **deferred** foreign key lets an explicit transaction build up a relationship across several statements. A successful `COMMIT` requires the relationship to be valid at that boundary. In the [third file](../lessons/020/03-failed-deferred-commit.sql), a fresh empty connection again enables enforcement and reads back 1. The file creates `parent` with its `id` key, then continues with this excerpt. There are no parent rows in this branch. [Deferred foreign keys](https://www.sqlite.org/foreignkeys.html)

```sql
CREATE TABLE child(pid INTEGER REFERENCES parent(id) DEFERRABLE INITIALLY DEFERRED);
BEGIN;
INSERT INTO child VALUES(9);
COMMIT;
SELECT count(*) FROM child;
ROLLBACK;
SELECT count(*) FROM child;
```

**Predict.** Does the INSERT or the COMMIT encounter the missing parent? If COMMIT fails, use the two counts to distinguish an immediate rollback from an open transaction you can still roll back yourself.

**Recorded observation**

```text
Runtime error near line 7: FOREIGN KEY constraint failed (19)
┌──────────┐
│ count(*) │
├──────────┤
│ 1        │
└──────────┘
┌──────────┐
│ count(*) │
├──────────┤
│ 0        │
└──────────┘
```

The error is at line 7, the `COMMIT`. The first count is 1 because the failed commit left the transaction active with its uncommitted child. The explicit `ROLLBACK` ends the transaction, and the second count is 0. In the immediate branch, the INSERT itself was rejected. Here the INSERT succeeded inside a transaction and its change survived until the explicit recovery.

### Supply the parent before committing

The whole [repair file](../lessons/020/04-repair-deferred-key.sql) starts over on an empty connection. It reads the enforcement setting twice, once before `BEGIN` and once after attempting to switch it off inside the transaction.

```sql
PRAGMA foreign_keys=ON;
PRAGMA foreign_keys;
CREATE TABLE parent(id INTEGER PRIMARY KEY);
CREATE TABLE child(pid INTEGER REFERENCES parent(id) DEFERRABLE INITIALLY DEFERRED);
BEGIN;
PRAGMA foreign_keys=OFF;
PRAGMA foreign_keys;
INSERT INTO child VALUES(9);
INSERT INTO parent VALUES(9);
COMMIT;
SELECT pid FROM child;
```

**Predict.** Track the setting outside and inside the transaction. As the transaction reaches COMMIT, which rows will exist and can the child's `pid` find a match?

**Recorded observation**

```text
┌──────────────┐
│ foreign_keys │
├──────────────┤
│ 1            │
└──────────────┘
┌──────────────┐
│ foreign_keys │
├──────────────┤
│ 1            │
└──────────────┘
┌─────┐
│ pid │
├─────┤
│ 9   │
└─────┘
```

Follow `pid` 9 down each path. Find the statement that needs parent 9 to exist, then locate the first read after that statement. In the repair path, check where each setting read falls relative to `BEGIN`.

![Immediate rejection, deferred rollback and a parent supplied before commit](figures/foreign-key-timing.svg)

*Each path uses its own connection. The broken links mark the missing parent and the solid link shows the match made before the repair commit.*

In 02, parent 1 cannot satisfy `pid` 9. The immediate `INSERT` fails and the child count is 0. In 03, the failed `COMMIT` leaves the transaction open. The count of 1 sits inside the outline because that child is still pending on the same connection. After plain `ROLLBACK`, the count outside the outline is 0.

In the separate repair file, both setting reads return 1, including the one inside `BEGIN` after the attempt to switch enforcement off. The assignment there has no effect. The child can precede its parent because the check is deferred. Follow the solid link to parent 9, inserted before `COMMIT`. The last read finds `pid` 9 after the successful commit. That 9 is the parent key carried by the child, not a row count.

When does the relationship have to hold in each path? Put your finger on the end of the statement or transaction that checks it, and name the read that tells you what the connection kept.

### Read other relationship rules in a schema

These rules come from SQLite's foreign-key contract. The numbered branches above exercise activation and timing with a single numeric key.

- A nullable child key can leave the relationship unspecified. Any NULL component in a composite child key exempts that row from needing a matching parent.
- A foreign key refers to named parent columns. They must be a primary key or collectively unique. If a UNIQUE index supplies that rule, its collations must match those declared for the parent columns. Comparison applies the parent's affinity to the child value and uses the parent's collation.
- A `RESTRICT` action on a parent update or deletion checks for dependent child rows immediately, even on a deferred foreign key. With `NO ACTION`, the constraint's normal timing applies, so a deferred violation can wait until COMMIT. [SQLite foreign-key rules](https://www.sqlite.org/foreignkeys.html)

## Read a row returned by a write

The rest of this chapter is optional depth. It uses UPSERT (SQLite 3.24.0 or later) and RETURNING (3.35.0 or later) on a build that supports both. Later chapters can proceed without this syntax.

With `RETURNING`, a top-level write can produce result rows. A subsequent `SELECT` is a separate read of the table after that write finishes. Each branch of [Lesson 021](../lessons/021/README.md) loads the [tally fixture](../lessons/021/setup.sql) on a fresh connection. It creates an empty table with key `k` and a `NOT NULL` quantity `n`. This is the whole [insert-returning file](../lessons/021/01-insert-returning.sql). [SQLite RETURNING](https://www.sqlite.org/lang_returning.html)

```sql
INSERT INTO tally VALUES('red',1) RETURNING k,n;
SELECT k,n FROM tally ORDER BY k;
```

**Predict.** Which statement produces each box? What values should appear if the write and the read both succeed?

**Recorded observation**

```text
┌─────┬───┐
│  k  │ n │
├─────┼───┤
│ red │ 1 │
└─────┴───┘
┌─────┬───┐
│  k  │ n │
├─────┼───┤
│ red │ 1 │
└─────┴───┘
```

The first box comes from the INSERT and reports the inserted row. The second shows the row the later SELECT reads on this connection. A RETURNING row reports values from the write. To establish a commit when a transaction is open, check how that transaction ends. These readings come from one memory connection per file.

### Update a row when its key already exists

Chapter 06's `INSERT OR REPLACE` resolved a UNIQUE conflict through deletion and insertion. SQLite also uses `ON CONFLICT` to name constraint algorithms in a schema. In an **UPSERT**, `ON CONFLICT(k)` names the uniqueness rule the INSERT is prepared to handle. `DO UPDATE` changes the existing row that caused the conflict. Its expression can use values from that row alongside the proposed values, which are qualified with `excluded`. [SQLite UPSERT](https://www.sqlite.org/lang_upsert.html) · [Constraint conflict algorithms](https://www.sqlite.org/lang_conflict.html)

The whole [upsert-returning file](../lessons/021/02-upsert-returning.sql) starts with an empty `tally` on another connection. The first INSERT supplies a row for the second INSERT to encounter.

```sql
INSERT INTO tally VALUES('red',1);
INSERT INTO tally VALUES('red',2) ON CONFLICT(k) DO UPDATE SET n=tally.n+excluded.n RETURNING k,n;
SELECT k,n FROM tally ORDER BY k;
```

**Predict.** Which number comes from `tally.n`, and which from `excluded.n`? Work out the value for each display and count how many stored rows the last SELECT will find.

**Recorded observation**

```text
┌─────┬───┐
│  k  │ n │
├─────┼───┤
│ red │ 3 │
└─────┴───┘
┌─────┬───┐
│  k  │ n │
├─────┼───┤
│ red │ 3 │
└─────┴───┘
```

The stored 1 and proposed 2 add to 3 when the second INSERT takes the `DO UPDATE` branch. The first box shows `RETURNING` from that update. The second shows the single `red` row in the table. SQLite restricts RETURNING to top-level INSERT, UPDATE and DELETE statements. Its rows go directly to the caller and are unavailable as input to a subquery. Each of these examples returns one row, so there is no multirow order to compare. [RETURNING limits](https://www.sqlite.org/lang_returning.html)

### Check which constraint DO NOTHING handles

`DO NOTHING` skips an insertion when its specified uniqueness conflict occurs. In the whole [DO NOTHING file](../lessons/021/03-do-nothing-constraint.sql), the fresh fixture again has a primary key on `k` and a `NOT NULL` constraint on `n`. Inspect what the second INSERT proposes for each column.

```sql
INSERT INTO tally VALUES('red',1);
INSERT INTO tally VALUES('blue',NULL) ON CONFLICT(k) DO NOTHING;
SELECT k,n FROM tally ORDER BY k;
```

**Predict.** Does the proposed key match the row you already have? Does the proposed quantity satisfy its own column rule? What will the final read find?

**Recorded observation**

```text
Runtime error near line 2: NOT NULL constraint failed: tally.n (19)
┌─────┬───┐
│  k  │ n │
├─────┼───┤
│ red │ 1 │
└─────┴───┘
```

The proposed key `blue` is new. The proposed NULL violates the required quantity, so the runtime error names `tally.n`. `ON CONFLICT(k) DO NOTHING` handles a uniqueness conflict on `k`. The later SELECT still finds only `red` with quantity 1.

## Replay and sources

The boxes and diagnostics come from complete file loads in the Linux/ARM64 SQLite 3.49.2 shell. Use the [native startup guide](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt) and the full [Lesson 020](../lessons/020/README.md) or [Lesson 021](../lessons/021/README.md) procedure for each fresh connection. Keep the activation check, branch, and any recovery on the connection where they belong. `.bail off` lets the source continue through its reads and recovery after an intentional error. The immediate orphan, failed deferred commit and rejected NULL runs returned to the prompt and exited with status 1 after `.quit`. Their separate batch runs also exited 1. All other branches exited 0 on both routes.

Next, [views, triggers and schema evolution](08-views-triggers-and-schema-evolution.md) use the same habit of tracing a statement and its transaction to see how a stored definition affects what you read, what changes together and what an outer rollback can undo.
