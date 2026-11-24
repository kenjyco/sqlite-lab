# 06 — Transactions and failure scopes

[Course index](README.md) · Previous: [Schema, identity and constraints](05-schema-identity-and-constraints.md) · Next: [Foreign keys and UPSERT](07-foreign-keys-and-upsert.md)

A constraint tells us why a change is invalid. It does not, by itself, tell us
how much work is undone. A row, a statement and a transaction are different
units. The transaction, savepoint and conflict examples make those scopes observable before we introduce files or
concurrency. The prerequisites are data changes, then explicit transactions and
savepoints—not the allocation policy of AUTOINCREMENT.

The native conflict exercise places stamp 1 before BEGIN, stamp 2 in an earlier statement and stamp 3 in the failing statement. ABORT leaves IDs 1 and 2, FAIL leaves 1, 2 and 3, and ROLLBACK leaves only 1. The survivor SELECT on the same connection tells you which scope the error affected.

The numbered lesson files were verified with native SQLite 3.49.2 on Linux/ARM64. The detailed tuples and binding error metadata below come from the historical Python 3.12.7 / SQLite 3.43.2 observations.

## Undoing 4 → 8 is a transaction decision

The transaction example's exact baseline is:

```sql
CREATE TABLE stock(id INTEGER PRIMARY KEY,n INTEGER NOT NULL);
INSERT INTO stock VALUES(1,4),(2,7);
BEGIN;
UPDATE stock SET n=8 WHERE id=1;
ROLLBACK;
SELECT id,n FROM stock ORDER BY id;
```

The CREATE and initial INSERT finish before BEGIN. ROLLBACK therefore restores
the transaction's starting data, not an empty database. The SELECT returned
`[(1, 4), (2, 7)]`. Replace only the ROLLBACK with `COMMIT;`, as the separate
variation does, and the result is `[(1, 8), (2, 7)]`.

The arithmetic here is not an increment or a change to 5: id 1 starts at **4**
and is assigned **8**. Both operations complete the explicit transaction, but
one discards its update and one retains it. These are same-connection memory
observations, not a file reopen, crash test or power-loss durability guarantee.

The boundary uses the same setup and update, then attempts:

```sql
INSERT INTO stock VALUES(1,9);
SELECT id,n FROM stock ORDER BY id;
ROLLBACK;
SELECT id,n FROM stock ORDER BY id;
```

The INSERT fails with code 1555 / `SQLITE_CONSTRAINT_PRIMARYKEY`, because id 1
already exists. Default conflict handling is ABORT: reject that statement,
not the preceding UPDATE or the whole explicit transaction. After the host
catches this exact expected error, the first SELECT returns `[(1, 8), (2, 7)]`.
The transaction is still usable and its update still pending. The explicit
ROLLBACK then succeeds, and the second SELECT returns `[(1, 4), (2, 7)]`.

The boundary's final host status is 1 despite later successes. Error reporting
and database state are separate evidence. Likewise, closing the memory connection
would discard everything, but closure is not a substitute for observing the
specified SQL ROLLBACK.

## A savepoint is a rollback marker, not another BEGIN

The savepoint example reuses the stock shape in a fresh connection, then performs this exact
baseline sequence after inserting `(1,4),(2,7)`:

```sql
BEGIN;
UPDATE stock SET n=5 WHERE id=1;
SAVEPOINT inner_work;
UPDATE stock SET n=6 WHERE id=1;
ROLLBACK TO inner_work;
SELECT n FROM stock WHERE id=1;
RELEASE inner_work;
COMMIT;
SELECT n FROM stock WHERE id=1;
```

Both SELECTs returned `[(5,)]`. The marker lies **after** the change to 5.
ROLLBACK TO reverses work after that marker, removing the assignment to 6 but
not the earlier assignment to 5. It retains the target savepoint: the following
RELEASE succeeds. COMMIT finishes the outer transaction with 5 retained.

RELEASE removes a rollback marker; it does not necessarily commit. In the
variation, the sequence is BEGIN, SAVEPOINT, change 4 to 6, RELEASE, outer
ROLLBACK, SELECT. The SELECT returns `[(4,)]`. Work whose inner marker was
released still belongs to the outer transaction and can be undone there.
This qualifier matters: a savepoint used as the outermost transaction has a
different release boundary. The measured variation explicitly has an outer BEGIN.

The boundary releases `inner_work` and then attempts
`ROLLBACK TO inner_work;`. It fails with `OperationalError`, code 1 /
`SQLITE_ERROR`, message `no such savepoint: inner_work`. After the expected
error, the outer ROLLBACK and SELECT still succeed, yielding `[(4,)]`.
That boundary has no intervening UPDATE; the variation, not this unchanged
fixture, demonstrates outer undo of released inner work.

BEGIN does not nest into another transaction. Savepoints supply nested rollback
positions instead. This is source-backed transaction reasoning, not a separately
executed nested-BEGIN test. Native transactions and savepoints are already the
appropriate mechanism; no custom stack of compensating updates is needed for
these database-only changes.

## One error code can accompany three different surviving states

The conflict action example makes the failed statement contain more than one proposed row. Its
ABORT, FAIL and ROLLBACK cases each start with these exact statements:

```sql
CREATE TABLE stamps(id INTEGER PRIMARY KEY,code TEXT UNIQUE);
INSERT INTO stamps VALUES(1,'a');
BEGIN;
INSERT INTO stamps VALUES(2,'b');
```

The pre-BEGIN row is `(1,'a')`. Row `(2,'b')` belongs to the transaction. Now
compare the three exact failed statements, each in its own fresh case:

| Conflict action and source statement | Recorded rows from `SELECT id,code FROM stamps ORDER BY id;` |
|---|---|
| `INSERT OR ABORT INTO stamps VALUES(3,'c'),(4,'a');` | `[(1, 'a'), (2, 'b')]` |
| `INSERT OR FAIL INTO stamps VALUES(3,'c'),(4,'a');` | `[(1, 'a'), (2, 'b'), (3, 'c')]` |
| `INSERT OR ROLLBACK INTO stamps VALUES(3,'c'),(4,'a');` | `[(1, 'a')]` |

Each reports `IntegrityError`, 2067 / `SQLITE_CONSTRAINT_UNIQUE`, for the conflict
on `stamps.code`. The diagnostic category alone cannot identify surviving work:

- **ABORT** undoes the failed statement, including its earlier successful
  proposal `(3,'c')`. The earlier statement inserting `(2,'b')` survives pending.
- **FAIL** stops at the violation without undoing earlier successful rows of
  that statement. Thus `(3,'c')` survives pending too. A failing statement is
  not always all-or-nothing under this explicitly chosen policy.
- **ROLLBACK** undoes the entire explicit transaction, including `(2,'b')`.
  The pre-BEGIN row survives. The transaction has already ended, so this case
  does not issue another ROLLBACK.

ABORT and FAIL inspect their rows before a final explicit ROLLBACK. That final
rollback succeeds; the lesson adds no post-rollback SELECT. All three retain
host status 1. Do not silently reinterpret FAIL's surviving row as a committed
row, or use these UNIQUE results as rules for foreign-key violations.

## Skipping a conflict and replacing a row are different successes

The fourth conflict-action case has no explicit BEGIN:

```sql
CREATE TABLE stamps(id INTEGER PRIMARY KEY,code TEXT UNIQUE);
INSERT INTO stamps VALUES(1,'a');
INSERT OR IGNORE INTO stamps VALUES(2,'a');
SELECT id,code FROM stamps ORDER BY id;
INSERT OR REPLACE INTO stamps VALUES(2,'a');
SELECT id,code FROM stamps ORDER BY id;
```

The first SELECT returns `[(1, 'a')]`; the second returns `[(2, 'a')]`.
IGNORE skips the conflicting insertion. REPLACE resolves this uniqueness
conflict by deleting the conflicting row before inserting the proposed row.
The identity change from 1 to 2 is not an UPDATE of the old row's quantity or
label. Both statements succeed here, and the case has empty stderr and status 0.

This fixture measures rows, not trigger firings, foreign-key effects or change
counts. Those cannot be inferred just from the final pair. In particular,
REPLACE is not a generic spelling for “update the existing record.” The next
chapter's UPSERT supplies an explicit update policy for a uniqueness conflict.

## Reasoning checkpoint: locate every row in an undo scope

Place `(1,'a')`, `(2,'b')` and `(3,'c')` in three regions: before BEGIN, an
earlier statement after BEGIN, and an earlier row of the failing statement.
Then explain why ABORT, FAIL and ROLLBACK leave two, three and one rows.
For the savepoint baseline, draw the marker between assignments to 5 and 6.
Why does ROLLBACK TO preserve 5 while outer ROLLBACK after RELEASE can restore 4?

These are reading exercises. The important habit is to locate a change's scope
before choosing recovery, rather than issuing ROLLBACK blindly after every error.

## Replay and sources

Start each independent branch in a fresh literal `:memory:` session from the [native startup guide](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). Load its fixture once where directed, then run the named file in full. Compare each diagnostic and its recovery with the lesson. Quit and wait before opening a fresh branch.

Load a new fixture for each policy in Lesson 019. Follow the branch's final ROLLBACK for ABORT and FAIL. The ROLLBACK policy already ended its transaction, so its survivor read completes that branch.

- [Explicit transaction](../lessons/017/README.md) · [setup.sql](../lessons/017/setup.sql) · [01-rollback.sql](../lessons/017/01-rollback.sql) · [02-commit.sql](../lessons/017/02-commit.sql) · [03-error-and-recovery.sql](../lessons/017/03-error-and-recovery.sql)
- [Savepoint scope](../lessons/018/README.md) · [setup.sql](../lessons/018/setup.sql) · [01-rollback-to-savepoint.sql](../lessons/018/01-rollback-to-savepoint.sql) · [02-release-then-rollback.sql](../lessons/018/02-release-then-rollback.sql) · [03-released-savepoint-error.sql](../lessons/018/03-released-savepoint-error.sql)
- [Conflict actions](../lessons/019/README.md) · [setup.sql](../lessons/019/setup.sql) · [01-abort-conflict.sql](../lessons/019/01-abort-conflict.sql) · [02-fail-conflict.sql](../lessons/019/02-fail-conflict.sql) · [03-rollback-conflict.sql](../lessons/019/03-rollback-conflict.sql) · [04-ignore-and-replace.sql](../lessons/019/04-ignore-and-replace.sql)

Official background: [transactions](https://www.sqlite.org/lang_transaction.html),
[savepoints](https://www.sqlite.org/lang_savepoint.html) and
[conflict handling](https://www.sqlite.org/lang_conflict.html). These live
references may describe newer features; the discussion uses the fixed lesson
syntax and 3.43.2 observations, not newly tested interfaces.

**Takeaway:** failure category and undo scope are independent questions. Next,
[foreign keys and UPSERT](07-foreign-keys-and-upsert.md) add connection-level
enforcement, commit-time rejection and an explicit alternative to replacement.
