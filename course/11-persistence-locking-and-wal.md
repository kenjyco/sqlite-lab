# 11 — Persistence, locking and WAL

[Course index](README.md) · Previous: [CTEs and window frames](10-ctes-and-window-frames.md) · Next: [Indexes, query plans and VDBE](12-indexes-query-plans-and-vdbe.md)

A successful query in memory establishes a logical result. A committed row
read after closing and reopening a file establishes something more: clean
persistence. Neither observation alone proves recovery after a crash. And once
two connections share a database, transaction lifetime determines not just what
can be undone, but who can write, who can read, and which committed version a
reader sees.

This branch needs [row identity](05-schema-identity-and-constraints.md) and
[transactions](06-transactions-and-failure-scopes.md), not windows or the
optional STRICT/generated-column chapter. Start with clean reopen on an owned file, then compare two-process schedules in rollback-journal and WAL modes.

The owned-file native runs on Linux/ARM64 SQLite 3.49.2 use real distinct processes for locking and WAL. In Lesson 031 A reads 0 even after B commits 1, then reads 1 after ending its old transaction. The two FULL checkpoints return `1|1|0` and `0|1|1` under `busy|log|checkpointed`. The first row describes incomplete checkpoint progress. The later stale write and writer contention each print `database is locked (5)`. Their timing distinguishes them.

Where shown below, Python 3.12.7 / SQLite 3.43.2 observations record the earlier binding's rows, codes or policies. The native and documentary lessons give their own evidence.

## Commit, close, reopen: what actually persisted?

The clean reopen example owns only `.scratch/g029/state.db` and its enumerated companions.
Its first connection requests DELETE journaling and FULL synchronization,
then reads the settings back:

```sql
PRAGMA journal_mode=DELETE;
PRAGMA synchronous=FULL;
PRAGMA journal_mode;
PRAGMA synchronous;
CREATE TABLE marker(id INTEGER PRIMARY KEY,n INTEGER);
BEGIN;
INSERT INTO marker VALUES(1,7);
COMMIT;
```

Journal-mode assignment and readback each returned `[('delete',)]`;
synchronous readback returned `[(2,)]`, meaning FULL. A successful assignment
alone would not be the same evidence as observing configuration. After closing
this connection, a new URI `mode=ro` connection ran:

```sql
SELECT id,n FROM marker ORDER BY id;
```

It returned `[(1, 7)]`. This is not a second SELECT from a still-open memory
connection. The state survived a clean COMMIT, closure and independent reopen.

The variation opens the same owned file with `mode=rw`, executes the following,
and closes again:

```sql
BEGIN;
INSERT INTO marker VALUES(2,9);
ROLLBACK;
```

A new read-only connection's ordered SELECT still returns only `[(1, 7)]`.
The transaction's proposed id 2 did not become surviving committed data.
Finally, another `mode=ro` connection attempts
`INSERT INTO marker VALUES(3,11);`. It reports `OperationalError`, code **8** /
`SQLITE_READONLY`, message `attempt to write a readonly database`. After closing
that connection, a fresh read-only SELECT again returns only `(1,7)`.
Rejection and unchanged reopened state are separate observations.

The whole experiment has host status 0 despite the caught read-only exception:
the fixed program expected that failure and completed its later state check.
That is Python error-handling policy, not evidence of a successful INSERT or
an observed CLI exit status.

## Pages explain the file, but page count is not row count

The reopened connection also executes `PRAGMA page_size;` and
`PRAGMA page_count;`. The recorded values were **4096** and **2**. After closure,
a bounded read of the first 18 bytes, independently compared with a native
byte read, found:

```text
53 51 4c 69 74 65 20 66 6f 72 6d 61 74 20 33 00 10 00
```

The first 16 bytes encode `SQLite format 3` plus NUL. The following two bytes
are a big-endian page-size field: `0x1000` is 4096, agreeing with the PRAGMA.
The documented special encoding 1 means 65536. These are header contracts;
4096 bytes and two pages are observations, not required defaults or a portable
allocation formula.

An ordinary rowid table such as marker uses a **table B-tree**: the integer
rowid is its key and records carry row values. INTEGER PRIMARY KEY makes id
that rowid alias. A secondary index, if one existed, would use an **index
B-tree** whose encoded keys include indexed values and the rowid in this
rowid-table case. No secondary index is created or inspected here.

The pager sits below B-tree operations. It deals in cached pages and
transactional page changes rather than application rows or SQL expressions;
the VFS supplies operating-system file and locking services. Schema storage
and other allocations mean two pages do not mean two rows. The 18-byte header
read does not inspect B-tree cells or prove a physical row layout.

Rollback journaling preserves original page contents needed for undo. FULL
synchronization requests part of the documented commit/flush protocol; it does
not measure whether the filesystem or storage hardware honors every promise.
The experiment proves **clean reopen persistence**, not power-loss durability,
process-kill recovery or safe handling of an arbitrary existing database.

## In DELETE mode, reserving a writer does not remove readers

The rollback journal example initializes a new `.scratch/g030/locks.db` with:

```sql
PRAGMA journal_mode=DELETE;
CREATE TABLE counter(n INTEGER);
INSERT INTO counter VALUES(0);
```

The initializer closes before **two distinct processes in the historical binding run**, A and B,
each open one connection. Both read back `delete`; each uses `timeout=0` and
explicit SQL transaction control. This is cross-process evidence, not two
cursors sharing one connection. The fixed schedule waits for each acknowledged
step; no sleeps or timing race determine which operation runs first.

First A executes `BEGIN IMMEDIATE;`. B's `BEGIN IMMEDIATE;` then fails with
**5 / SQLITE_BUSY**, and B's `in_transaction` is false. After A executes
`ROLLBACK;`, B can begin, run `UPDATE counter SET n=1;`, commit and read 1.
A's reservation excluded another writer, not all database access forever.

The reader-delayed COMMIT is a different boundary:

| Order | Exact SQL, executed individually | Recorded state |
|---|---|---|
| A establishes a reader | `BEGIN DEFERRED;` then `SELECT n FROM counter;` | Reads 1; A transaction active |
| B writes | `BEGIN IMMEDIATE;` then `UPDATE counter SET n=2;` | Both succeed; B transaction active |
| B tries to finish | `COMMIT;` | BUSY 5; B transaction **still active** |
| A ends reading | `ROLLBACK;` | A transaction ends |
| B finishes the same transaction | `COMMIT;` then `SELECT n FROM counter;` | Commit succeeds; reads 2; B transaction ended |

DEFERRED BEGIN alone does not establish a read snapshot; the SELECT is the
important additional operation. The small UPDATE can succeed while A reads,
yet B cannot complete the required commit locking transition until that reader
ends. **Failed COMMIT is not rollback.** Retrying the UPDATE would not be the
same recovery operation as the single COMMIT retry in the two-connection schedule.
The example is not a general retry loop or a fairness guarantee.

SQLite's rollback-locking contract describes SHARED readers, one RESERVED
future writer compatible with readers, a transient PENDING state preventing
new readers while existing ones drain, and EXCLUSIVE access excluding other
locks. The historical Python run observed BUSY and the surviving rows. The OS
lock bytes and the PENDING transition come from the locking protocol. The tiny fixture avoids relying on
cache-spill behavior; unexpected earlier contention would stop the procedure.

The last contrast is stronger locking: A's `BEGIN EXCLUSIVE;` blocks B's
`SELECT n FROM counter;` in DELETE mode. B gets BUSY with **no row** and no
active explicit transaction. After A rolls back, the same SELECT returns 2.
All three BUSY exceptions are `OperationalError`, at `execute (includes prepare)`,
with message `database is locked`; their transaction states are respectively
false, true, false. Identical diagnostics do not imply identical recovery state.
Both children close and exit before a fresh parent read-only reopen reads 2.

## WAL separates a reader's snapshot from later commits

The WAL example owns new `.scratch/g031/snap.db`, again with counter initially 0.
Initialization selects WAL and both child processes independently read back
`wal`. Each also executes `PRAGMA wal_autocheckpoint=0;`, returning 0, so the
schedule's two explicit FULL checkpoint attempts determine its checkpoint
observations.

A executes `BEGIN;` then `SELECT n FROM counter;`, reading 0. B executes:

```sql
BEGIN IMMEDIATE;
UPDATE counter SET n=1;
COMMIT;
SELECT n FROM counter;
```

B commits successfully and B's SELECT reads 1, while A retains its older read
transaction. A's next `SELECT n FROM counter;` still returns **0**. This is not a lost
commit: the reader is intentionally holding an older snapshot. WAL readers
use an end mark delimiting the committed log content visible to them; newer
commits do not silently replace that boundary inside the existing read
transaction.

Checkpointing transfers committed WAL page content to the main database file.
It must respect readers whose older snapshots still depend on earlier state.
While A holds its old snapshot, B runs `PRAGMA wal_checkpoint(FULL);` and gets
this actual result row, with columns busy, log, checkpointed:

```text
[[1, 1, 0]]
```

The JSON list notation is host transport. Busy indicator 1 says completion was
blocked; there was one log frame and zero checkpointed. This is a successful
PRAGMA returning incomplete progress, **not an exception**. Calling it a partial
checkpoint does not mean some frame had to move: in this observation none did.
Frame counts are measured values, not fixed requirements for every build.

## Stale promotion and a busy writer are not the same error

After B's commit and the incomplete checkpoint, A attempts:

```sql
UPDATE counter SET n=2;
```

This fails with `OperationalError`, extended code **517 /
SQLITE_BUSY_SNAPSHOT**. A's transaction remains active. Promoting this older
read view into a writer would fork the committed history: another connection
has already advanced it. B is no longer holding its write transaction, so
this cannot be explained merely as waiting for that writer to finish.

A then executes the exact reset-and-read sequence:

```sql
ROLLBACK;
BEGIN;
SELECT n FROM counter;
COMMIT;
```

The new transaction reads **1**. Crucially, it does so **before** B's second
`PRAGMA wal_checkpoint(FULL);`, which now returns `[[0, 1, 1]]`: no busy
indicator, and all log frames checkpointed. A new reader can see a committed
WAL value without waiting for that value to be copied into the main file.
Checkpoint completion does not refresh an existing reader, and checkpoint
incompletion does not undo a commit.

The final variation demonstrates that WAL still has only one writer. A starts
`BEGIN IMMEDIATE;`; B's same BEGIN fails with primary code **5 / SQLITE_BUSY**
and transaction false. Once A rolls back, B can begin and roll back successfully.
Both 517 and 5 had observed message `database is locked`, so text alone would
lose the distinction. The Python binding exposed the numeric extended metadata;
it was not inferred from untested CLI diagnostics.

The documentary transaction contract says EXCLUSIVE and IMMEDIATE have the same
locking effect in WAL, unlike the DELETE-mode contrast. That is not an extra
executed EXCLUSIVE/WAL test. These acknowledged calls also do not test
simultaneous checkpoint/write races or establish that 3.43.2 includes later
WAL fixes.

## File lifetimes are part of the experiment

Each file lesson has a separate, previously absent owned directory and a tiny
fixed database. The permitted main files are `state.db`, `locks.db` and
`snap.db` only in their respective owned scratch directories; allowed companions append
`-journal`, `-wal` or `-shm`. Source checks do not by themselves prove filesystem
locality, correct locking or exclusive use. Those require the complete operator
gates in the lessons before creating anything.

In the clean-reopen and rollback-journal cases only the main database remained after closure. In the WAL case,
after both children exited and the final parent read-only reopen closed, the
observed files were main 8192 bytes, WAL 0 bytes and SHM 32768 bytes. Even a
read-only WAL reopen can create allowed companions. Their presence is not
permission to remove them while connections are live. Do not copy a live main
file alone and call it a backup.

Historical cleanup followed explicit close/wait checks, supplementary holder
inspection and individual removal of positively identified owned files, then
removal of the empty owned scratch directory. No live sidecar was removed. Unexpected
files, uncertain ownership, unconfirmed process termination or uncertain handles
block cleanup; they do not justify a sweep. Reading this chapter needs no file
creation, checkpoint or cleanup action.

## Reasoning checkpoint

Trace three independent boundaries: transaction completion, reader visibility
and checkpoint progress. Explain why B's DELETE COMMIT failure leaves pending
work, while A's WAL stale UPDATE failure requires ending its old snapshot before
obtaining a fresh view. Why can A read WAL value 1 before the completed checkpoint?
Which observation establishes clean persistence, and why can neither FULL
synchronization nor the header bytes turn it into a power-loss test?

The simple native tools remain transactions, explicit transaction-state
inspection and SQLite's own journal modes—not a custom lock manager. Choosing
recovery requires understanding which boundary failed, not treating every
`database is locked` string as an instruction to retry indefinitely.

## Replay and sources

Use the complete [guide to file lessons](../OPERATORS-GUIDE.md#treat-file-lessons-as-a-separate-operation) and each linked lesson's exact schedule. Start from an unused owned directory on supported local storage, verify the named files and close every process before independent readback and exact cleanup. Lessons 030 and 031 use two acknowledged sessions, zero busy timeout, at most 60 seconds per step and 300 seconds total with shutdown reserve. Advance only at the documented readback and acknowledgment. When timing, file identity or closure is uncertain, stop the schedule, close the owned handles where possible and preserve the artifacts. The experiments establish clean reopen and the observed locking schedule.

- [Clean persistence and pages](../lessons/029/README.md) · [setup.sql](../lessons/029/setup.sql) · [01-commit-marker.sql](../lessons/029/01-commit-marker.sql) · [02-read-committed-marker.sql](../lessons/029/02-read-committed-marker.sql) · [03-rollback-second-marker.sql](../lessons/029/03-rollback-second-marker.sql) · [04-inspect-pages.sql](../lessons/029/04-inspect-pages.sql) · [05-final-read.sql](../lessons/029/05-final-read.sql)
- [Two-process DELETE locking](../lessons/030/README.md) · [setup.sql](../lessons/030/setup.sql) · [01-check-journal-mode.sql](../lessons/030/01-check-journal-mode.sql) · [02-reserve-writer.sql](../lessons/030/02-reserve-writer.sql) · [03-release-transaction.sql](../lessons/030/03-release-transaction.sql) · [04-commit-first-update.sql](../lessons/030/04-commit-first-update.sql) · [05-hold-read-lock.sql](../lessons/030/05-hold-read-lock.sql) · [06-update-under-reader.sql](../lessons/030/06-update-under-reader.sql) · [07-retry-commit.sql](../lessons/030/07-retry-commit.sql) · [08-hold-exclusive-lock.sql](../lessons/030/08-hold-exclusive-lock.sql) · [09-read-counter.sql](../lessons/030/09-read-counter.sql)
- [Two-process WAL boundaries](../lessons/031/README.md) · [setup.sql](../lessons/031/setup.sql) · [01-check-wal-settings.sql](../lessons/031/01-check-wal-settings.sql) · [02-open-snapshot.sql](../lessons/031/02-open-snapshot.sql) · [03-commit-new-value.sql](../lessons/031/03-commit-new-value.sql) · [04-read-counter.sql](../lessons/031/04-read-counter.sql) · [05-full-checkpoint.sql](../lessons/031/05-full-checkpoint.sql) · [06-refresh-snapshot.sql](../lessons/031/06-refresh-snapshot.sql) · [07-reserve-writer.sql](../lessons/031/07-reserve-writer.sql) · [08-release-writer.sql](../lessons/031/08-release-writer.sql) · [09-confirm-writer-release.sql](../lessons/031/09-confirm-writer-release.sql)

Official background: [file format](https://www.sqlite.org/fileformat2.html),
[architecture](https://www.sqlite.org/arch.html),
[atomic commit](https://www.sqlite.org/atomiccommit.html),
[rollback locking](https://www.sqlite.org/lockingv3.html),
[transactions](https://www.sqlite.org/lang_transaction.html),
[WAL](https://www.sqlite.org/wal.html),
[isolation](https://www.sqlite.org/isolation.html) and
[checkpoint PRAGMA](https://www.sqlite.org/pragma.html#pragma_wal_checkpoint).
These live sources may discuss newer versions. The explanations here remain
bounded to target-compatible contracts and the captured 3.43.2 and 3.49.2 schedules. They establish no
network-filesystem compatibility, physical flush honesty, crash survival,
lock fairness or timing guarantees.

**Takeaway:** clean persistence, an active transaction, a reader's snapshot and
checkpoint completion are different kinds of state. Next,
[indexes, query plans and VDBE](12-indexes-query-plans-and-vdbe.md) separates
what a query means from the machinery SQLite chooses to implement it.
