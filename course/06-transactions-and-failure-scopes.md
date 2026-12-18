# 06 — Transactions and failure scopes

[Course index](README.md) · [Previous chapter](05-schema-identity-and-constraints.md) · [Next chapter](07-foreign-keys-and-upsert.md)

In Chapter 05, an ordered SELECT showed which rows survived an update. Suppose one change succeeds and the next runs into a constraint. Which changes survive the failure? The answer depends on where each change happened and how far SQLite rolled back.

A **transaction** is a unit of work. SQLite starts an implicit transaction for a statement that accesses the database when there is no transaction already running. A successful implicit transaction commits automatically when its last active statement finishes. In these examples, `BEGIN` opens an explicit transaction across statements. A successful `COMMIT` keeps its changes, and a plain `ROLLBACK` discards its pending changes. A read on the same connection can see those changes while the transaction is open. [SQLite transactions](https://www.sqlite.org/lang_transaction.html)

## Compare the two ways to end a transaction

The [Lesson 017 fixture](../lessons/017/setup.sql) creates `stock` with `id INTEGER PRIMARY KEY` and a required quantity `n`. It inserts quantity 4 for id 1 and quantity 7 for id 2. Each branch loads that fixture before `BEGIN` on its own fresh `:memory:` connection. The following is the whole [rollback file](../lessons/017/01-rollback.sql).

```sql
BEGIN;
UPDATE stock SET n=8 WHERE id=1;
ROLLBACK;
SELECT id,n FROM stock ORDER BY id;
```

**Predict.** At the final `SELECT`, what quantity will each id have? Which statements took effect before the transaction began?

**Recorded observation**

```text
┌────┬───┐
│ id │ n │
├────┼───┤
│ 1  │ 4 │
│ 2  │ 7 │
└────┴───┘
```

The update belonged to the explicit transaction. Rolling back that transaction restored 4 for id 1. The fixture rows were already in place when `BEGIN` ran, and id 2 never matched the update.

### Keep the update

On a new connection with the same fixture, the whole [commit file](../lessons/017/02-commit.sql) changes just the transaction ending.

```sql
BEGIN;
UPDATE stock SET n=8 WHERE id=1;
COMMIT;
SELECT id,n FROM stock ORDER BY id;
```

**Predict.** Which cell would you change in the previous result to reflect this choice?

**Recorded observation**

```text
┌────┬───┐
│ id │ n │
├────┼───┤
│ 1  │ 8 │
│ 2  │ 7 │
└────┴───┘
```

The same ordered read now finds 8 for id 1. In both branches the read follows a successful end to the explicit transaction. The difference is whether its update was kept. The database lives only for the life of its connection.

### Read before and after recovery

The [error-and-recovery file](../lessons/017/03-error-and-recovery.sql) starts from a fresh copy of the fixture. It tries another write after the update and adds a read before the plain `ROLLBACK`. The two reads are on the same connection.

```sql
BEGIN;
UPDATE stock SET n=8 WHERE id=1;
INSERT INTO stock VALUES(1,9);
SELECT id,n FROM stock ORDER BY id;
ROLLBACK;
SELECT id,n FROM stock ORDER BY id;
```

**Predict.** Which constraint does the insert encounter? Look for id 1 in both reads. If the insert fails, what would tell you whether the earlier update was still pending?

**Recorded observation**

```text
Runtime error near line 3: UNIQUE constraint failed: stock.id (19)
┌────┬───┐
│ id │ n │
├────┼───┤
│ 1  │ 8 │
│ 2  │ 7 │
└────┴───┘
┌────┬───┐
│ id │ n │
├────┼───┤
│ 1  │ 4 │
│ 2  │ 7 │
└────┴───┘
```

The statement tried to insert a second row with primary key 1. The default conflict policy, **ABORT**, rejected the insert and kept the explicit transaction open. The first read sees 8, the earlier update still pending. The successful `ROLLBACK` then ends the transaction and the second read sees 4. The shell continued through the recovery with `.bail off`.

## Put a rollback marker inside a transaction

A **savepoint** gives you a named position to return to within a transaction. SQLite uses savepoints for nested rollback positions, since a transaction started with `BEGIN` cannot contain another `BEGIN`. The separate [Lesson 018 fixture](../lessons/018/setup.sql) gives each branch the same two initial stock rows on a fresh connection. In the whole [rollback-to file](../lessons/018/01-rollback-to-savepoint.sql), mark where `inner_work` falls between the two updates. [SQLite savepoints](https://www.sqlite.org/lang_savepoint.html)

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

**Predict.** Which assignment belongs to the work after the marker? What will the two reads show, and will the marker still be available to `RELEASE`?

**Recorded observation**

```text
┌───┐
│ n │
├───┤
│ 5 │
└───┘
┌───┐
│ n │
├───┤
│ 5 │
└───┘
```

`ROLLBACK TO` undoes the assignment to 6 and leaves the transaction open with 5 pending. The target marker stays active, so `RELEASE` can remove it. The outer `COMMIT` then keeps 5, as the second read confirms.

### Release the marker, then undo the outer work

The [release-then-rollback file](../lessons/018/02-release-then-rollback.sql) starts a new explicit transaction after loading the fixture on another connection. This excerpt starts immediately after `BEGIN`.

```sql
SAVEPOINT inner_work;
UPDATE stock SET n=6 WHERE id=1;
RELEASE inner_work;
ROLLBACK;
SELECT n FROM stock WHERE id=1;
```

**Predict.** Is the assignment to 6 still subject to the outer rollback after the marker is released? What will the read show?

**Recorded observation**

```text
┌───┐
│ n │
├───┤
│ 4 │
└───┘
```

The read shows 4. Releasing `inner_work` removed the marker while the outer transaction still owned the change to 6. Only the plain `ROLLBACK` ended that transaction. SQLite also allows a savepoint to start a transaction when none is open. Releasing an outermost savepoint in that arrangement acts like `COMMIT`. Here each file explicitly starts an outer transaction with `BEGIN`. [Release and rollback rules](https://www.sqlite.org/lang_savepoint.html)

### Refer to a released marker

The whole [released-savepoint error file](../lessons/018/03-released-savepoint-error.sql) runs on a fresh copy of the fixture. It changes only the transaction structure, leaving the rows untouched.

```sql
BEGIN;
SAVEPOINT inner_work;
RELEASE inner_work;
ROLLBACK TO inner_work;
ROLLBACK;
SELECT n FROM stock WHERE id=1;
```

**Predict.** Which rollback command needs the marker? After that command runs, can the shell still finish the outer transaction?

**Recorded observation**

```text
Runtime error near line 4: no such savepoint: inner_work
┌───┐
│ n │
├───┤
│ 4 │
└───┘
```

`ROLLBACK TO inner_work` fails because the name was removed. The outer transaction remains open and the plain `ROLLBACK` succeeds. The 4 in this read is the unchanged fixture value. The previous branch, which assigned 6, is the one that shows an outer rollback undoing released work.

Start each trace at `n = 4` for stock id 1. Find the value when `inner_work` is set, then follow the arrows to each read. Which read happens before the outer transaction ends?

![Three savepoint paths with marker lifetimes, transaction outlines and value reads](figures/savepoint-scope.svg)

*Each path starts on its own connection. The outlines trace transaction scope and the read boxes mark recorded results.*

In 01, the dashed rail starts after the write to 5. `ROLLBACK TO` takes the value from 6 back to 5 without ending the rail. The first read of 5 is inside the outer outline while the name still exists. `RELEASE` removes the name, and the second read finds 5 outside the outline after `COMMIT`. In 02, the rail starts at 4 and the value goes straight to 6. The rail ends at `RELEASE`, but the outline continues to plain `ROLLBACK`, which restores 4 before the read. In 03, the value never changes. The error falls beyond the end of the rail, and the outline still reaches plain `ROLLBACK`. The read of 4 comes after that recovery.

Which [savepoint boundary](https://www.sqlite.org/lang_savepoint.html) survives `ROLLBACK TO`, `RELEASE` and plain `ROLLBACK` in these files? For each action, check separately whether `inner_work` can still be named and whether the outer transaction is still open.

## Locate each row before comparing conflict actions

In [Lesson 019](../lessons/019/README.md), each branch loads its own [stamps fixture](../lessons/019/setup.sql) on a fresh connection. The fixture creates `stamps` with a unique `code` and stores id 1 with code `a` before any `BEGIN`. The first three files then place changes at three different points.

- Id 2 with code `b` is inserted in a separate statement inside the transaction.
- Id 3 with code `c` is the first proposal in the two-row insert.
- Id 4 proposes the existing code `a` in that same insert.

**Predict.** When id 4 repeats code `a`, how far back does SQLite undo work under ABORT (the default), FAIL or ROLLBACK? Name the ids you expect at the next `SELECT` in each fresh branch.

If the trace controls are available, choose a **Conflict action**. Your first prediction for that action shows where the earlier insert puts id 2. Use **Next** to find the collision. Follow the arrow from id 4 back to id 1. Find id 3 inside the insert and id 2 in the transaction but outside that insert.

Use **Next** again to check which rows and outlines remain at the read. Revise your prediction alongside the result or use **Back** to revisit the moment before the conflict. Changing the action returns to the fixture for a fresh prediction.

Without the controls, make your predictions, read the three cases and follow the outlines in the figure after the three reads. [SQLite conflict actions](https://www.sqlite.org/lang_conflict.html)

<!-- interactive:sqlite.conflict-scope.primary -->

### Try ABORT

The whole [ABORT file](../lessons/019/01-abort-conflict.sql) reads the survivors before ending the transaction.

```sql
BEGIN;
INSERT INTO stamps VALUES(2,'b');
INSERT OR ABORT INTO stamps VALUES(3,'c'),(4,'a');
SELECT id,code FROM stamps ORDER BY id;
ROLLBACK;
```

**Predict.** If the failed statement is the unit that is undone, which ids should the read still find?

**Recorded observation**

```text
Runtime error near line 3: UNIQUE constraint failed: stamps.code (19)
┌────┬──────┐
│ id │ code │
├────┼──────┤
│ 1  │ a    │
│ 2  │ b    │
└────┴──────┘
```

ABORT backs out the two-row insert, including its earlier change for id 3. The read sees id 1 from the fixture and id 2 pending from the preceding statement. The file then rolls back the open transaction.

### Try FAIL

The [FAIL file](../lessons/019/02-fail-conflict.sql) also starts with `BEGIN` and inserts id 2. The excerpt shows the rest of the file.

```sql
INSERT OR FAIL INTO stamps VALUES(3,'c'),(4,'a');
SELECT id,code FROM stamps ORDER BY id;
ROLLBACK;
```

**Predict.** Suppose processing stops at the first offending row and SQLite keeps the work done up to that point. Which additional id would the read find?

**Recorded observation**

```text
Runtime error near line 3: UNIQUE constraint failed: stamps.code (19)
┌────┬──────┐
│ id │ code │
├────┼──────┤
│ 1  │ a    │
│ 2  │ b    │
│ 3  │ c    │
└────┴──────┘
```

The same UNIQUE diagnostic appears, but id 3 is visible too. FAIL stops at id 4 and keeps the earlier successful insertion within that statement. Ids 2 and 3 are both pending at the read. The final plain `ROLLBACK` ends the transaction in both the ABORT and FAIL files. Their recordings stop without a post-rollback read.

### Try ROLLBACK as the conflict action

The [ROLLBACK policy file](../lessons/019/03-rollback-conflict.sql) has the same `BEGIN` and earlier insert of id 2. This is the rest of that file.

```sql
INSERT OR ROLLBACK INTO stamps VALUES(3,'c'),(4,'a');
SELECT id,code FROM stamps ORDER BY id;
```

**Predict.** If the policy ends the whole transaction at the failed insert, which id was stored early enough to survive?

**Recorded observation**

```text
Runtime error near line 3: UNIQUE constraint failed: stamps.code (19)
┌────┬──────┐
│ id │ code │
├────┼──────┤
│ 1  │ a    │
└────┴──────┘
```

Only id 1 survives. The conflict action already rolled back the transaction, including the earlier statement that inserted id 2. The survivor read follows that automatic rollback. The source ends there.

![Id 4 collides with fixture id 1 on code a. At SELECT, ABORT leaves ids 1 and 2, FAIL leaves ids 1, 2 and 3, and ROLLBACK leaves id 1.](figures/conflict-scope.svg)

*Drawn outlines show which rows belong to the insert or the transaction. At each recorded read, rows inside a remaining transaction outline are still pending.*

Compare id 3 across the three reads. It disappears with the insert under ABORT, stays inside the open transaction under FAIL and disappears with the whole transaction under ROLLBACK. Id 4 never appears in a read. Follow the two later plain `ROLLBACK` statements in the files. They discard the pending rows, leaving the fixture row on each connection. That later state follows from the transaction rules. Neither file reads it back.

How can the FAIL statement report an error and still leave id 3 visible? If work stopped after that read, what in the figure would tell you that id 3 was still subject to rollback?

### Skip or replace the conflicting row

On a fresh connection, load the same fixture before running the [IGNORE and REPLACE file](../lessons/019/04-ignore-and-replace.sql). Its statements run without an explicit `BEGIN`. The two writes share that connection with the reads that follow them.

```sql
INSERT OR IGNORE INTO stamps VALUES(2,'a');
SELECT id,code FROM stamps ORDER BY id;
INSERT OR REPLACE INTO stamps VALUES(2,'a');
SELECT id,code FROM stamps ORDER BY id;
```

**Predict.** Each insert proposes id 2 for the existing code `a`. Track which id owns `a` after each policy. Which readback would distinguish keeping the original row from inserting the proposed row?

**Recorded observation**

```text
┌────┬──────┐
│ id │ code │
├────┼──────┤
│ 1  │ a    │
└────┴──────┘
┌────┬──────┐
│ id │ code │
├────┼──────┤
│ 2  │ a    │
└────┴──────┘
```

IGNORE skips the proposal, leaving id 1. For this UNIQUE conflict, REPLACE deletes the conflicting row and inserts the proposed row, so the second read finds id 2. Both writes succeed here. The shell finishes each statement before starting the next in this file, so each write’s implicit transaction commits without an explicit `COMMIT`. The reads on that same connection show which row owns `a` and do not test durability. The next chapter uses an explicit update of a matching row and introduces foreign-key checks, which follow their own enforcement rules. [Conflict policy conditions](https://www.sqlite.org/lang_conflict.html)

## Replay and sources

The boxes and diagnostics come from complete file loads in the Linux/ARM64 SQLite 3.49.2 shell. For replay, use a fresh literal `:memory:` session per file, load the matching fixture once and run the whole numbered file. The [native startup guide](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt) and [Lesson 017](../lessons/017/README.md), [Lesson 018](../lessons/018/README.md) and [Lesson 019](../lessons/019/README.md) give the shell settings and load order.

In the recordings, `.bail off` let each file continue to its recovery statements after an intentional error. After `.quit`, those shell processes exited with status 1, as did their separate batch runs. The other branches exited with status 0 on both routes. Check each survivor read before interpreting the exit status. A process status describes how the run ended. The rows show what was visible at the point where each read ran.

Carry that distinction into [foreign keys and UPSERT](07-foreign-keys-and-upsert.md). There the statement that reports the error might be `COMMIT` itself.
