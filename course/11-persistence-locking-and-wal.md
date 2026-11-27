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

That second read had to find a committed row in the reopened database. DELETE mode uses a rollback journal to preserve original pages during changes. FULL requests synchronization in the commit protocol. The observed row establishes persistence through a clean close. A crash or power failure would test the storage system under different conditions. [Atomic commit](https://www.sqlite.org/atomiccommit.html)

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

The table B-tree uses the integer primary key as its rowid and stores the row's record. The pager manages pages beneath the B-trees, including pages used for the schema. A secondary index would have its own B-tree. Page count alone cannot tell you a row count or identify the page containing a particular row. The virtual file system (VFS) supplies the underlying file operations. [SQLite architecture](https://www.sqlite.org/arch.html)

### A read-only handle

The fifth process opens read-only. The operator **manually** enters `INSERT INTO marker VALUES(3,11);`. The sixth opens read-only after the fifth exits and runs the whole [final read](../lessons/029/05-final-read.sql), the same ordered SELECT as the second process.

**Predict.** Which process would report a failed write? Which can tell whether id 3 survived?

**Recorded observation.** The fifth displayed `Runtime error: attempt to write a readonly database (8)` and exited 1. The sixth displayed only `1|7` and exited 0. A diagnostic and a clean independent read answer different questions. Now keep two processes open to see how long one transaction can constrain the other.

## Who can proceed in rollback-journal mode?

The [Lesson 030 initializer](../lessons/030/setup.sql) sets DELETE mode and creates a one-row counter at 0, then closes. Terminals **A** and **B** are distinct foreground processes on the same reserved file. Each uses the whole [readiness check](../lessons/030/01-check-journal-mode.sql), which returned `delete`. Both use zero busy timeout. A returned prompt and an acknowledgment from the named terminal separate adjacent steps. The [twelve-step procedure](../lessons/030/README.md#run-the-schedule) supplies the exact acknowledgments.

A reader needs a shared lock. A writer can reserve its place before it needs exclusive access. Track the operation that tries to acquire each lock and the connection that already holds one. [Rollback locking](https://www.sqlite.org/lockingv3.html)

**Predict for steps 1–4.** A runs `BEGIN IMMEDIATE;`. B also enters `BEGIN IMMEDIATE;`. Will that BEGIN succeed now? What changes after A rolls back? Which connection actually changes the counter?

| Step | Complete input on the named terminal | Recorded observation |
|---|---|---|
| 1 · A | [Reserve the writer](../lessons/030/02-reserve-writer.sql) | BEGIN returned to the prompt. |
| 2 · B | Manual `BEGIN IMMEDIATE;` | `Runtime error: database is locked (5)`. B acquired no write transaction. |
| 3 · A | [Release the transaction](../lessons/030/03-release-transaction.sql), `ROLLBACK;` | Returned to the prompt. |
| 4 · B | [Begin, update to 1, commit, then read](../lessons/030/04-commit-first-update.sql) | The SELECT returned `1`. |

A's reservation lasted until step 3. The next contention happens later in a transaction. A can start a deferred transaction and establish a read view with a SELECT. In B's whole [update under that reader](../lessons/030/06-update-under-reader.sql), notice where the file ends:

```sql
BEGIN IMMEDIATE;
UPDATE counter SET n=2;
```

**Predict for steps 5–8.** Can B reserve writing while A holds its reader? If B's subsequent manual COMMIT is refused, which statement should B execute after A releases its reader?

| Step | Complete input on the named terminal | Recorded observation |
|---|---|---|
| 5 · A | [Begin DEFERRED and read](../lessons/030/05-hold-read-lock.sql) | A read `1` and kept its read transaction open. |
| 6 · B | Load the two statements above, then enter **manual** `COMMIT;` | Both file statements succeeded. The manual COMMIT displayed `Runtime error: database is locked (5)`. |
| 7 · A | [Release](../lessons/030/03-release-transaction.sql) again | A ended the read transaction. |
| 8 · B | [Retry COMMIT once, then read](../lessons/030/07-retry-commit.sql) | COMMIT succeeded on the same connection. Its SELECT returned `2`. |

The attempted COMMIT needed the reader to release its lock. B's update remained pending. The successful retry on B, with no second UPDATE between attempts, is the evidence for that distinction. The locking protocol describes a PENDING transition that keeps new readers out while existing readers finish. The shell observations identify the blocked statement and surviving value. They do not measure individual operating-system lock transitions. [Transactions and busy COMMIT](https://www.sqlite.org/lang_transaction.html)

**Predict for steps 9–12.** A enters `BEGIN EXCLUSIVE;`. What will B see when it enters `SELECT n FROM counter;` before and after A rolls back?

A ran the whole [exclusive BEGIN](../lessons/030/08-hold-exclusive-lock.sql). B's **manual** `SELECT n FROM counter;` returned `Runtime error: database is locked (5)` with no row. A ran [ROLLBACK](../lessons/030/03-release-transaction.sql) for the third time. B then ran the whole [counter read](../lessons/030/09-read-counter.sql) and saw `2`. A and B exited 0 and 1 respectively. A separate read-only process ran that last file again, read `2` and exited 0. B's status retained its earlier diagnostics even though its scheduled commit and final read succeeded.

## Whose committed value does a WAL reader see?

The [Lesson 031 fixture](../lessons/031/setup.sql) creates a separate database in WAL mode with a counter at 0. In write-ahead logging, a commit can add page versions to a log. A read transaction uses a snapshot with an end mark in that log. A **checkpoint** copies eligible committed page content back to the main file. Those are three different events. WAL requires supported local locking and shared memory. This procedure targets 3.43.2 or later. [WAL](https://www.sqlite.org/wal.html) · [Isolation](https://www.sqlite.org/isolation.html)

The initializer closes. A and B open the same reserved file in distinct processes, run the [settings file](../lessons/031/01-check-wal-settings.sql) on each connection, and each observe `wal` and a `wal_autocheckpoint` threshold of `0`. This disables automatic checkpoints on those handles. The following groups are *one* eleven-step schedule with zero busy timeout. [Lesson 031 schedule](../lessons/031/README.md#follow-the-snapshot-and-checkpoint-schedule)

A starts with the whole [open-snapshot file](../lessons/031/02-open-snapshot.sql), `BEGIN;` then `SELECT n FROM counter;`. B follows with the whole [commit file](../lessons/031/03-commit-new-value.sql):

```sql
BEGIN IMMEDIATE;
UPDATE counter SET n=1;
COMMIT;
SELECT n FROM counter;
```

**Predict for steps 1–4.** What will the two connections read if A keeps its transaction open across B's commit? Can B finish a FULL checkpoint while A needs the older view?

| Step | Input | Recorded observation |
|---|---|---|
| 1 · A | Open snapshot and read | `0` |
| 2 · B | Commit and read on B | `1` |
| 3 · A | [Read again](../lessons/031/04-read-counter.sql) inside A's original transaction | `0` |
| 4 · B | [Request FULL checkpoint](../lessons/031/05-full-checkpoint.sql), `PRAGMA wal_checkpoint(FULL);` | Under `busy\|log\|checkpointed`, the row was `1\|1\|0`. |

The SELECT at step 1 established A's snapshot. B could commit while A continued to read it. B's PRAGMA returned a result row reporting incomplete progress. There was one frame in the log and none had been copied. The older snapshot limited the work B could finish. B's SELECT already established that the commit was visible to B. [Checkpoint fields](https://www.sqlite.org/pragma.html#pragma_wal_checkpoint)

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

## What survives the last close?

**Predict.** After both WAL processes exit, which file and row would an independent reader need to check? Does a completed checkpoint tell you the names present after that reader closes?

**Recorded observation.** A and B each exited 1 after their intentional failures. Only the main file was present before the final read-only reopen. A fresh process ran the whole [counter read](../lessons/031/04-read-counter.sql), saw `1` and exited 0. After that close, inventory found the same main-file inode and WAL and SHM companions. A read-only reopen can create those companions. Neither a checkpoint row nor an exit status tells an operator what is safe to remove.

For execution, use each lesson's complete gate before any open. It checks the lexical and physical routes, ownership, ACLs, absence of symlinks, unused scratch path, supported local storage, file identities and exact names, at least 10 MiB free, and less than 1 MiB for every permitted file. The A/B procedures allow 60 seconds per step and 300 seconds total including a ten-second shutdown reserve. Their acknowledgments establish order on the measured platform. Other hosts need their own qualification. Closure, holder checks and the final inventory precede any individual cleanup. Uncertain identities or holders require preserving the files. [Clean reopen](../lessons/029/README.md) · [Rollback locks](../lessons/030/README.md) · [WAL](../lessons/031/README.md)

## Reasoning checkpoint

A learner sees `database is locked (5)` and proposes repeating the last UPDATE in every case. Use the three histories to explain which transaction still has a pending update, which reader needs a new snapshot, and which connection never acquired a writer reservation. Then identify the measurements that distinguish a committed row from a completed checkpoint.

The next chapter moves up from stored pages to the choices SQLite makes when it searches them. [Indexes, query plans and VDBE](12-indexes-query-plans-and-vdbe.md)
