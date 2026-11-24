# 07 — Foreign keys and UPSERT

[Course index](README.md) · Previous: [Transactions and failure scopes](06-transactions-and-failure-scopes.md) · Next: [Views, triggers and schema evolution](08-views-triggers-and-schema-evolution.md)

Some rules describe a value in one row; others require a relationship between
rows. Some write policies reject a conflict; others deliberately update an
existing row. These distinctions build on constraints and transaction lifetime,
not on a general rule that every error ends a transaction.

Foreign-key enforcement builds on constraints and transactions.
UPSERT builds on conflict actions and uses **conditional syntax, optional
to the essential path**: UPSERT needs SQLite 3.24.0+, RETURNING 3.35.0+, and the
chosen build must support the behavior. Neither is a prerequisite for later
file/planner/API core study.

Native readback shows that an immediate foreign-key error leaves zero child rows. A failed deferred COMMIT leaves one pending child until ROLLBACK. In the UPSERT exercise check both the RETURNING row and the independent SELECT.

The numbered lesson files were verified with native SQLite 3.49.2 on Linux/ARM64. The detailed tuples and binding error metadata below come from the historical Python 3.12.7 / SQLite 3.43.2 observations.

## A declaration is not connection configuration

The foreign key example begins with activation **outside** a transaction and reads it back:

```sql
PRAGMA foreign_keys=ON;
PRAGMA foreign_keys;
CREATE TABLE parent(id INTEGER PRIMARY KEY);
CREATE TABLE child(id INTEGER PRIMARY KEY,pid INTEGER REFERENCES parent(id));
INSERT INTO parent VALUES(1);
INSERT INTO child VALUES(1,1);
SELECT id,pid FROM child ORDER BY id;
```

The PRAGMA query returned `[(1,)]`, and the SELECT returned `[(1, 1)]`.
REFERENCES names the relationship; foreign_keys controls its enforcement per
connection. The assignment has no result set, so its success alone is not the
readback. Version metadata is insufficient too: foreign-key support requires
3.6.19+ and a build without the relevant FOREIGN_KEY/TRIGGER omissions.

The controlled variation keeps parent 1 but attempts the exact
`INSERT INTO child VALUES(1,9);`. It fails with `IntegrityError`, 787 /
`SQLITE_CONSTRAINT_FOREIGNKEY`, message `FOREIGN KEY constraint failed`.
The same connection then runs `SELECT count(*) FROM child;` and gets `[(0,)]`.
Readback plus rejected-data evidence establishes actual enforcement on this
build; declaring a REFERENCES clause or observing successful valid data alone
would not establish rejection.

## Deferred means checked later, not optional

The deferred boundary changes the child contract and the point of failure:

```sql
PRAGMA foreign_keys=ON;
PRAGMA foreign_keys;
CREATE TABLE parent(id INTEGER PRIMARY KEY);
CREATE TABLE child(pid INTEGER REFERENCES parent(id) DEFERRABLE INITIALLY DEFERRED);
BEGIN;
INSERT INTO child VALUES(9);
COMMIT;
SELECT count(*) FROM child;
ROLLBACK;
SELECT count(*) FROM child;
```

Readback is again 1. The INSERT succeeds, but COMMIT fails with the same FK
category 787. The first count is **1**: the failed COMMIT left the transaction
active with the pending child row. Explicit ROLLBACK succeeds, and the second
count is **0**. The host catches only the expected error to allow these state
checks, retaining final status 1.

This is a critical counterexample to “COMMIT was attempted, so the transaction
must be finished.” Deferral allows temporary inconsistency within a transaction;
it does not permit that inconsistency to become committed state. A failed
COMMIT is not the same operation as a successful ROLLBACK.

The separate repair case demonstrates valid temporary inconsistency:

```sql
PRAGMA foreign_keys=ON;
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

The OFF assignment inside BEGIN is a no-op: readback remains `[(1,)]`. The child
can nevertheless be inserted before its parent because the constraint is
deferred. Supplying parent 9 repairs the relationship before COMMIT, which then
succeeds; the final result is `[(9,)]`. The repair is the added parent, **not**
disabling enforcement. This case has empty stderr and host status 0.

## The relationship contract has further boundaries

The following are documentary rules explained in Lesson 020, not extra executed
fixtures:

- A nullable child key does not require a parent when NULL. For a composite
  child key, any NULL component removes the matching-parent requirement.
  REFERENCES alone therefore does not require a relationship to be present.
- The referenced parent key must be named PRIMARY KEY or collectively UNIQUE
  columns, not the anonymous rowid. A supporting UNIQUE index must use those
  parent columns' declared collations.
- Parent affinity is applied to child values for comparison, and the parent's
  collation governs equality. This is not a requirement that the child's
  declared collation match the parent's.
- RESTRICT acts immediately even when the constraint is deferred. Deferred
  NO ACTION can instead leave a violation to COMMIT. The action name and
  constraint timing must both be understood.

These rules connect referential integrity back to NULL and comparison affinity.
They are not evidence that this lesson executed composite-key, collation or
referential-action tests. Likewise, the UNIQUE conflict algorithms from the
previous chapter do not all carry over to FK errors.

## UPSERT expresses an update, not replacement deletion

The UPSERT example first shows DML producing a result set:

```sql
CREATE TABLE tally(k TEXT PRIMARY KEY,n INTEGER NOT NULL);
INSERT INTO tally VALUES('red',1) RETURNING k,n;
SELECT k,n FROM tally ORDER BY k;
```

The INSERT's returned rows were `[('red', 1)]`; the independent SELECT's stored
rows were also `[('red', 1)]`. A statement being DML no longer implies it has no
result set. The historical Python run fetched all RETURNING rows before issuing the SELECT.

In the variation, the same CREATE is followed by:

```sql
INSERT INTO tally VALUES('red',1);
INSERT INTO tally VALUES('red',2) ON CONFLICT(k) DO UPDATE SET n=tally.n+excluded.n RETURNING k,n;
SELECT k,n FROM tally ORDER BY k;
```

Both returned and selected rows are `[('red', 3)]`. The uniqueness conflict on
`k` directs execution into DO UPDATE. `tally.n` is the stored 1; `excluded.n`
is the proposed insertion's 2. Adding them produces 3 in the existing row.
`excluded` is not another stored table or the row that REPLACE deleted.

Choose this native policy when the desired operation really is a uniqueness-
driven update. REPLACE's deletion/insertion contract is different, even when
some final values happen to look alike. The lesson supplies no trigger or
foreign-key comparison between the two policies.

## DO NOTHING is not “ignore every problem”

The boundary starts with red 1, then attempts:

```sql
INSERT INTO tally VALUES('blue',NULL) ON CONFLICT(k) DO NOTHING;
SELECT k,n FROM tally ORDER BY k;
```

It fails with 1299 / `SQLITE_CONSTRAINT_NOTNULL`, and the same-connection SELECT
returns only `[('red', 1)]`. Blue is not a duplicate key in this fixture; its
required quantity is missing. The specified UPSERT policy handles uniqueness,
not every constraint failure. A broad exception-swallowing interpretation would
hide precisely the data defect the schema was meant to reject.

RETURNING reports top-level statement values, not proof of a durable commit.
The later SELECT independently inspects stored state on this memory connection;
it is not a file reopen or a crash-survival test. Each RETURNING produces one
row here, so there is no measured multirow ordering rule. The documented
non-composability of RETURNING as a DML subquery is a source contract, not an
additional query executed by the lesson.

## Reasoning checkpoint

Why does an immediate FK failure leave count 0, while a deferred failed COMMIT
leaves count 1 until rollback? Locate the point of rejection, not just the common
error code. In the repair case, which statement changes an invalid relationship
into a valid one? Then explain why the proposed blue row cannot reach DO NOTHING
as a solution to its missing quantity.

These questions need only the supplied source and observations. Do not add SQL
or disable constraints to make an invalid fixture appear successful.

## Replay and sources

Start each independent branch in a fresh literal `:memory:` session from the [native startup guide](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). Load its fixture once where directed, then run the named file in full. Compare each diagnostic and its recovery with the lesson. Quit and wait before opening a fresh branch.

Read back `PRAGMA foreign_keys` as 1 before running each relationship branch. The deferred repair and rollback checks belong on the connection where the transaction began. Use the UPSERT syntax only when the build supports it.

- [FK activation and timing](../lessons/020/README.md) · [01-valid-parent.sql](../lessons/020/01-valid-parent.sql) · [02-immediate-orphan.sql](../lessons/020/02-immediate-orphan.sql) · [03-failed-deferred-commit.sql](../lessons/020/03-failed-deferred-commit.sql) · [04-repair-deferred-key.sql](../lessons/020/04-repair-deferred-key.sql)
- [UPSERT and RETURNING](../lessons/021/README.md) · [setup.sql](../lessons/021/setup.sql) · [01-insert-returning.sql](../lessons/021/01-insert-returning.sql) · [02-upsert-returning.sql](../lessons/021/02-upsert-returning.sql) · [03-do-nothing-constraint.sql](../lessons/021/03-do-nothing-constraint.sql)

Official background: [foreign keys](https://www.sqlite.org/foreignkeys.html),
[foreign_keys PRAGMA](https://www.sqlite.org/pragma.html#pragma_foreign_keys),
[UPSERT](https://www.sqlite.org/lang_upsert.html) and
[RETURNING](https://www.sqlite.org/lang_returning.html). These are live pages;
only behavior applicable to the fixed 3.43.2 examples and the explicitly labeled
documentary distinctions is used here.

**Takeaway:** distinguish activation, relationship validity, check timing and
write policy. Next, [views, triggers and schema evolution](08-views-triggers-and-schema-evolution.md)
show how stored schema definitions affect reads, side effects and rollback.
