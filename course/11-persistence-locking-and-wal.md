# 11 — Persistence, locking and WAL

[Course index](README.md) · [Previous chapter](10-ctes-and-window-frames.md) · [Next chapter](12-indexes-query-plans-and-vdbe.md)

In an earlier transaction you could roll back a change and query the surviving row on the same connection. What evidence would convince you that a *different process* can read that row after the first one closes? And while both processes are still open, what determines which value each one sees?

Start with [row identity](05-schema-identity-and-constraints.md) and [transactions](06-transactions-and-failure-scopes.md). This branch can be read independently of STRICT tables and windows. Each lesson below uses a different owned file. The observations come from the native Linux/ARM64 SQLite 3.49.2 shell. Follow the changes on paper using the named connections. For a local replay, each lesson's complete procedure governs the database, process and cleanup steps. [File lesson guide](../OPERATORS-GUIDE.md#treat-file-lessons-as-a-separate-operation)

## Which row reaches the next connection?

A transaction groups changes that can commit or roll back together. A file lets us test the result independently of the connection that made it. Lesson 029 uses six foreground processes in succession. Each exits before the next opens the same identified file. The first process creates the database and loads the [fixture](../lessons/029/setup.sql) once. It requests DELETE journaling and FULL synchronization, reads the settings, and creates an empty marker table keyed by integer ID. [Lesson 029 procedure](../lessons/029/README.md)

On that creating connection the whole [commit file](../lessons/029/01-commit-marker.sql) contains:

```sql
BEGIN;
INSERT INTO marker VALUES(1,7);
COMMIT;
```

The second process opens the existing file read-only. Its whole [read file](../lessons/029/02-read-committed-marker.sql) asks:

```sql
SELECT id,n FROM marker ORDER BY id;
```

**Predict.** Which input can display the marker? What would that row establish about the create, commit and close sequence?

**Recorded observation.** During setup the journal-mode assignment and its readback each displayed `delete`; synchronous readback displayed `2` (FULL). The commit file returned no rows. The first process exited 0. The second displayed the following result and exited 0.

```text
id|n
1|7
```

That second read had to find a committed row in the reopened database. SQLite divides a database file into fixed-size blocks called **pages**.
One page can hold several small rows. A large record can span pages.
DELETE mode uses a rollback journal to preserve original pages during changes. FULL requests synchronization in the commit protocol. The observed row establishes persistence through a clean close. A crash or power failure would test the storage system under different conditions. [Atomic commit](https://www.sqlite.org/atomiccommit.html)

### Change the transaction ending

The third process opens that existing file for writing. Compare the final statement of its whole [rollback file](../lessons/029/03-rollback-second-marker.sql) with the first process's transaction.

```sql
BEGIN;
INSERT INTO marker VALUES(2,9);
ROLLBACK;
```

The fourth opens read-only and runs the whole [page inspection file](../lessons/029/04-inspect-pages.sql).

```sql
SELECT id,n FROM marker ORDER BY id;
PRAGMA page_size;
PRAGMA page_count;
```

**Predict.** Which IDs should the fourth process see? Can counting the returned rows tell you the page count?

**Recorded observation.** The rollback file completed silently. The next read displayed only `1|7`, followed by page size `4096` and page count `2`. Both processes exited 0. A bounded read of the first 18 bytes of the *closed* file found:

```text
53 51 4c 69 74 65 20 66 6f 72 6d 61 74 20 33 00 10 00
```

The first 16 bytes are the SQLite file signature including its terminating zero. The next two form a big-endian page-size field. Here `10 00` hexadecimal is 4096, agreeing with the SQL readback. The field also has a special encoding of 1 for 65536. This is a check between independent measurements. [File format](https://www.sqlite.org/fileformat2.html)

A **B-tree** organizes entries by key across pages. Starting at its root,
SQLite can follow the key range containing the entry it wants. In this
table the integer primary key is the rowid, so the key `1` leads to the
record containing `7`. A secondary index would have its own B-tree.

The **pager** reads and writes pages for those trees and manages their
transactional protection. The schema itself takes space, too. Knowing
that this file has two pages tells you neither how many rows it contains
nor which page holds the marker. The virtual file system (VFS) supplies the underlying file operations. [SQLite architecture](https://www.sqlite.org/arch.html)

### A read-only handle

The fifth process opens read-only. The operator **manually** enters `INSERT INTO marker VALUES(3,11);`. The sixth opens read-only after the fifth exits and runs the whole [final read](../lessons/029/05-final-read.sql), the same ordered SELECT as the second process.

**Predict.** Which process would report a failed write? Which can tell whether id 3 survived?

**Recorded observation.** The fifth displayed `Runtime error: attempt to write a readonly database (8)` and exited 1. The sixth displayed only `1|7` and exited 0. A diagnostic and a clean independent read answer different questions. Now keep two processes open to see how long one transaction can constrain the other.

## Who can proceed in rollback-journal mode?

The [Lesson 030 initializer](../lessons/030/setup.sql) sets DELETE mode and creates a one-row counter at 0, then closes. Terminals **A** and **B** are distinct foreground processes on the same reserved file. Each uses the whole [readiness check](../lessons/030/01-check-journal-mode.sql), which returned `delete`. Both use zero busy timeout. A returned prompt and an acknowledgment from the named terminal separate adjacent steps. The [twelve-step procedure](../lessons/030/README.md#run-the-schedule) supplies the exact acknowledgments.

A reader needs a shared lock. A writer can reserve its place before it needs exclusive access. Track the operation that tries to acquire each lock and the connection that already holds one. [Rollback locking](https://www.sqlite.org/lockingv3.html)

Start at step 0 with both connections ready and the counter at 0. If the trace is available, make a prediction before revealing each new group. Use Back and Next to revisit revealed groups and revise predictions alongside the results. You can follow the same order in the tables below.

**Predict for steps 1–4.** A runs `BEGIN IMMEDIATE;`. B also enters `BEGIN IMMEDIATE;`. Will that BEGIN succeed now? What changes after A rolls back? Which connection actually changes the counter?

<!-- interactive:sqlite.connection-views.primary -->

| Step | Complete input on the named terminal | Recorded observation |
|---|---|---|
| 1 · A | [Reserve the writer](../lessons/030/02-reserve-writer.sql) | BEGIN returned to the prompt. |
| 2 · B | Manual `BEGIN IMMEDIATE;` | `Runtime error: database is locked (5)`. |
| 3 · A | [Release the transaction](../lessons/030/03-release-transaction.sql), `ROLLBACK;` | Returned to the prompt. |
| 4 · B | [Begin, update to 1, commit, then read](../lessons/030/04-commit-first-update.sql) | The SELECT returned `1`. |

A's successful `BEGIN IMMEDIATE` reserved writing until its `ROLLBACK` at step 3. B's error at step 2 came from `BEGIN IMMEDIATE` itself, so B acquired no write transaction. The next contention happens later in a transaction. A can start a deferred transaction and establish a read view with a SELECT. In B's whole [update under that reader](../lessons/030/06-update-under-reader.sql), notice where the file ends:

```sql
BEGIN IMMEDIATE;
UPDATE counter SET n=2;
```

**Predict for steps 5–8.** Can B reserve writing while A holds its reader? If B's subsequent manual COMMIT is refused, which statement should B execute after A releases its reader?

| Step | Complete input on the named terminal | Recorded observation |
|---|---|---|
| 5 · A | [Begin DEFERRED and read](../lessons/030/05-hold-read-lock.sql) | A's SELECT returned `1` under `n`. |
| 6 · B | Load the two statements above, then enter **manual** `COMMIT;` | The file returned to the prompt without a diagnostic. The manual COMMIT displayed `Runtime error: database is locked (5)`. |
| 7 · A | [Release](../lessons/030/03-release-transaction.sql) again | A returned to the prompt without a diagnostic. |
| 8 · B | [Retry COMMIT once, then read](../lessons/030/07-retry-commit.sql) | No diagnostic on the retry. B's SELECT returned `2` under `n`. |

Compare steps 6–8. A’s SELECT has already returned, but it ran inside the transaction opened by `BEGIN DEFERRED`. That read transaction stays open until A’s `ROLLBACK` at step 7. Follow A’s release and B’s still-pending `2` to the single COMMIT retry. Find the first step where that `2` reaches the committed row.

A busy `COMMIT` here leaves B's transaction open. After A released its
reader, B retried `COMMIT` once without repeating the `UPDATE`. The retry
completed without a diagnostic. B then read `2`. Could B have read its
own pending change? Yes. A connection can see its own writes even before
commit, so B's row alone cannot establish that the transaction ended.
[Busy COMMIT](https://www.sqlite.org/lang_transaction.html) ·
[Visibility within a connection](https://www.sqlite.org/isolation.html)

**Predict for steps 9–12.** A enters `BEGIN EXCLUSIVE;`. What will B see when it enters `SELECT n FROM counter;` before and after A rolls back?

A ran the whole [exclusive BEGIN](../lessons/030/08-hold-exclusive-lock.sql). B's **manual** `SELECT n FROM counter;` returned `Runtime error: database is locked (5)` with no row. A ran [ROLLBACK](../lessons/030/03-release-transaction.sql) for the third time. B then ran the whole [counter read](../lessons/030/09-read-counter.sql) and saw `2`. A and B exited 0 and 1 respectively. A separate read-only process ran that last file again, read `2` and exited 0. B's status retained its earlier diagnostics even though its scheduled commit and final read succeeded.

Now combine the evidence. A could take exclusive access at step 9, so B
was no longer holding the write transaction. The fresh reader saw `2`
after both connections closed, so the change survived a clean reopen.
Together with the successful retry, those observations distinguish a
committed update from one visible only to B.

The [locking protocol](https://www.sqlite.org/lockingv3.html) describes a
PENDING lock that keeps new readers out while current readers finish.
The shell trace identifies the blocked statement and the surviving value.
It does not measure each operating-system lock transition.

## Whose committed value does a WAL reader see?

The [Lesson 031 fixture](../lessons/031/setup.sql) creates a separate database in WAL mode with a counter at 0. In write-ahead logging, a commit can add page versions to a log. A WAL frame records one version of a database page ([WAL file format](https://www.sqlite.org/fileformat2.html) §4.1). A read transaction uses a snapshot with an end mark in that log. A **checkpoint** copies eligible committed page content back to the main file. Those are three different events. WAL requires supported local locking and shared memory. This procedure targets 3.43.2 or later. [WAL](https://www.sqlite.org/wal.html) · [Isolation](https://www.sqlite.org/isolation.html)

The initializer closes. A and B open the same reserved file in distinct processes, run the [settings file](../lessons/031/01-check-wal-settings.sql) on each connection, and each observe `wal` and a `wal_autocheckpoint` threshold of `0`. This disables automatic checkpoints on those handles. The following groups are *one* eleven-step schedule with zero busy timeout. A's reader stays open across several steps, and each step's result or diagnostic, returned prompt and exact acknowledgment are checked before the next step. Write and checkpoint attempts do not overlap.

Before replay, follow [Initialize WAL and start two terminals](../lessons/031/README.md#initialize-wal-and-start-two-terminals).
For each planned launch (the initializer, A and B), establish separately that the selected build and launch will keep SQLite synchronization enabled on that connection, including in WAL mode. Complete all three checks before starting the initializer. If you cannot establish this for all three, follow the recorded sequence by reading.
[Lesson 031 schedule](../lessons/031/README.md#follow-the-snapshot-and-checkpoint-schedule)

The [upstream WAL-reset advisory](https://www.sqlite.org/wal.html#the_wal_reset_bug)
describes rare corruption when separate connections to one WAL database in
different threads or processes attempt writes or checkpoints at the same
time. The bug likely affects 3.7.0 through 3.51.2. Upstream fixed it in
3.51.3, with backports in 3.44.6 and 3.50.7. The 3.43.2 minimum is a
compatibility target. Confirm vendor patch status separately. The recorded
Linux/ARM64 SQLite 3.49.2 schedule establishes only the behavior observed in
that sequence. It cannot establish patch status or safety under simultaneous
attempts. No defect experiment or new WAL run is reported here.

A starts with the whole [open-snapshot file](../lessons/031/02-open-snapshot.sql), `BEGIN;` then `SELECT n FROM counter;`. B follows with the whole [commit file](../lessons/031/03-commit-new-value.sql):

```sql
BEGIN IMMEDIATE;
UPDATE counter SET n=1;
COMMIT;
SELECT n FROM counter;
```

In the connection trace above, choose WAL to start at readiness on the
separate file. On paper or in the trace, keep a column for each connection.
Record what it reads and which transaction is still open after each step.
At each FULL checkpoint, compare your prediction with the three fields
in the returned row.

**Predict for steps 1–4.** What will the two connections read if A keeps its transaction open across B's commit? Can B finish a FULL checkpoint while A needs the older view?

| Step | Input | Recorded observation |
|---|---|---|
| 1 · A | Open snapshot and read | `0` |
| 2 · B | Commit and read on B | `1` |
| 3 · A | [Read again](../lessons/031/04-read-counter.sql) inside A's original transaction | `0` |
| 4 · B | [Request FULL checkpoint](../lessons/031/05-full-checkpoint.sql), `PRAGMA wal_checkpoint(FULL);` | Under `busy\|log\|checkpointed`, the row was `1\|1\|0`. |

The SELECT at step 1 established A's snapshot. B could commit while A continued to read it. B's PRAGMA returned a result row reporting incomplete progress. There was one frame in the log and none had been copied. The older snapshot limited the work B could finish. B had already read `1` on its own connection. When will A see that value? [Checkpoint fields](https://www.sqlite.org/pragma.html#pragma_wal_checkpoint)

### Attempt to write from A's older view

In step 5 A manually enters `UPDATE counter SET n=2;`. Step 6 uses the whole [refresh file](../lessons/031/06-refresh-snapshot.sql) on A:

```sql
ROLLBACK;
BEGIN;
SELECT n FROM counter;
COMMIT;
```

**Predict for steps 5–7.** B has already finished writing. Can A promote its earlier view into a writer? At which SELECT can A see B's value? Does it need to wait for B to checkpoint again?

**Recorded observation.** The manual UPDATE displayed `Runtime error: database is locked (5)`. A's rollback ended the old read transaction. Its next transaction read `1` and committed. **After that read**, B ran the [same checkpoint file](../lessons/031/05-full-checkpoint.sql) a second time and obtained `0|1|1`. A saw the committed value before the successful checkpoint. Letting A write from its earlier snapshot would have allowed it to write against a superseded version.

**Predict for steps 8–11.** A enters `BEGIN IMMEDIATE;`, then B enters the same statement. What happens on B before and after A rolls back?

A loaded the whole [reserve file](../lessons/031/07-reserve-writer.sql). B's **manual** `BEGIN IMMEDIATE;` returned `Runtime error: database is locked (5)`. A [released its reservation](../lessons/031/08-release-writer.sql). B then loaded the whole [confirmation file](../lessons/031/09-confirm-writer-release.sql), which began IMMEDIATE and rolled back successfully. WAL allows one writer at a time. Here B failed to start a new transaction. At step 5 A already held one.

The native shell printed primary code 5 both times. A historical Python 3.12.7 binding linked to SQLite 3.43.2 exposed extended code 517 (`SQLITE_BUSY_SNAPSHOT`) for the stale promotion and 5 (`SQLITE_BUSY`) for the competing BEGIN. Its transaction flags at those points were true and false. The order of operations lets a shell reader reason about that difference without access to the binding.

In the DELETE history, B’s blocked COMMIT leaves the `2` pending through A’s release. The single retry commits it. Later, B’s blocked SELECT produces a diagnostic and no data row. After A rolls back, the SELECT succeeds and returns `2`. In the WAL history, A’s old view of `0` survives B’s commit of `1`. The first FULL returns `1|1|0` under `busy|log|checkpointed`. A’s failed UPDATE leaves the old view in place. A then rolls back, starts again, reads `1` and commits, so that fresh read is finished before the second FULL returns `0|1|1`.

**Transfer.** If A reads twice in one WAL transaction while another connection commits between those reads, which event would let A see the later value? In the recorded sequence, had the second FULL happened yet when A first saw `1`?

![DELETE keeps B’s update pending after blocked COMMIT. WAL FULL reports busy|log|checkpointed as 1|1|0 with A’s old view and 0|1|1 after A refreshes and commits.](figures/connection-views.svg)

*In DELETE, follow both A’s release and B’s pending update into the retry. In WAL, follow the branches from the old view to the separate FULL and UPDATE outcomes. The step numbers give the order. The links show what the SQL and recorded results imply about the transactions.*

## What survives the last close?

**Predict.** After both WAL processes exit, which file and row would an independent reader need to check? Does a completed checkpoint tell you the names present after that reader closes?

**Recorded observation.** A and B each exited 1 after their intentional failures. Only the main file was present before the final read-only reopen. A fresh process ran the whole [counter read](../lessons/031/04-read-counter.sql), saw `1` and exited 0. After that close, inventory found the same main-file inode and WAL and SHM companions. A read-only reopen can create those companions. Neither a checkpoint row nor an exit status tells an operator what is safe to remove.

For execution, use each lesson's complete gate before any open. It checks the lexical and physical routes, ownership, ACLs, absence of symlinks, unused scratch path, supported local storage, file identities and exact names, at least 10 MiB free, and less than 1 MiB for every permitted file. The A/B procedures allow 60 seconds per step and 300 seconds total including a ten-second shutdown reserve. Their acknowledgments establish order on the measured platform. Other hosts need their own qualification. Closure, holder checks and the final inventory precede any individual cleanup. Uncertain identities or holders require preserving the files. [Clean reopen](../lessons/029/README.md) · [Rollback locks](../lessons/030/README.md) · [WAL](../lessons/031/README.md)

## Reasoning checkpoint

A learner sees `database is locked (5)` and proposes repeating the last UPDATE in every case. Use the three histories to explain which transaction still has a pending update, which reader needs a new snapshot, and which connection never acquired a writer reservation. Then identify the measurements that distinguish a committed row from a completed checkpoint.

The next chapter moves up from stored pages to the choices SQLite makes when it searches them. [Indexes, query plans and VDBE](12-indexes-query-plans-and-vdbe.md)
