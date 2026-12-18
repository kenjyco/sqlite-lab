# WAL snapshots and checkpoint boundaries

After the owned-file and synchronization checks below, initialize the reserved snap.db with [setup.sql](setup.sql) once and close. Open A and B on that inode and use [01-check-wal-settings.sql](01-check-wal-settings.sql) on both. Expect wal and 0 before opening the snapshot.

This lesson follows [rollback-journal locking](../030/README.md). The
[persistence and locking chapter](../../course/11-persistence-locking-and-wal.md)
explains WAL snapshots and how they differ from rollback-journal reads.

## Owned-directory gate

Use SQLite 3.43.2 or later on a local filesystem with supported WAL shared
memory and locks. Work from the standalone clone root with a direct,
reviewed `SQLITE_BIN`. Apply the
[SQLite startup checks](../029/README.md#1-qualify-the-sqlite-shell) and
[owned-file checks](../029/README.md#2-owned-file-gate-before-mkdir-or-sql)
using the paths below. The terminal route requires qualified non-safe startup
with read-only sources, synthetic startup and history paths, and database
writes confined to this lesson's owned directory. The commands assume a
qualified POSIX empty init.

The [upstream WAL-reset advisory](https://www.sqlite.org/wal.html#the_wal_reset_bug)
describes rare corruption when separate connections to the same WAL database
in different threads or processes attempt writes or checkpoints at the same
time. Upstream says the bug likely affects 3.7.0 through 3.51.2 and was fixed
in 3.51.3, with backports in 3.44.6 and 3.50.7. The 3.43.2 minimum is for
compatibility. Confirm the selected vendor build's patch status separately.
The recorded Linux/ARM64 SQLite 3.49.2 run used the serial schedule below.
It establishes neither patch status nor safety under simultaneous attempts.
No defect experiment or new WAL run is reported here.

Confirm explicit authorization and exclusive use. Review ACLs on both lexical and physical ancestors. Inspect every lexical and
physical ancestor without following symlinks, including dangling links.
Ancestors must belong to root or the current user. The clone root and
scratch directories must belong to the current user. Reject world-writable
ancestors except root-owned sticky temporary ancestors. Review inherited ACLs and effective group access
and leave permissions alone if the gate fails. Require at least 10 MiB free
throughout (`df -k` Available at least 10240). If `.scratch` is absent, check
space at the clone root before creating it with `mkdir -m 700 .scratch`.
Verify the scratch root before creating anything within it.

Require `.scratch/g031` to be absent, including as an empty directory or
dangling link. After checking space in `.scratch`, create the scratch directory
with `mkdir -m 700 .scratch/g031`. Verify its ownership, mode 0700, ordinary
directory type and empty inventory. Before any SQLite open, reserve the
main file. Use a reviewed shell whose no-clobber creation of a missing path
is exclusive and does not follow a symlink.

```sh
(umask 077 && set -C && : > .scratch/g031/snap.db)
```

Check success and verify the only entry is the new zero-byte `snap.db`,
an owned regular file of mode 0600 with one link. The only allowed companions
are `snap.db-journal`, `snap.db-wal` and `snap.db-shm`. Every present file
must be regular, current-user-owned, non-symlink, single-linked and under
1 MiB. Require private mode and check effective group and ACL access on
every present file, including companions, as described in the
[Owned file protocol](../../OPERATORS-GUIDE.md#owned-file-protocol).
If private access cannot be confirmed, stop and leave the files and permissions
alone. Record device and inode numbers of ancestors, scratch directories
and the main file. Recheck them before each open or reopen and cleanup.
Inventory before and after each open and close and at the schedule
boundaries. Stop on a replaced inode, unexpected entry, unexplained
sidecar or other gate failure.

The WAL and shared-memory companions can exist when initialization closes,
while either session is live and after the final read-only reopen. A
read-only process on this WAL database can recreate those companions.
Record what appears at each transition. The main-file-only requirement
applies immediately after reservation.

## Initialize WAL and start two terminals

Record the actual CLI version and build. For each planned launch (the
initializer, A and B), establish separately that the selected build and
launch will keep SQLite synchronization enabled on that connection,
including in WAL mode. Complete all three checks before starting the
initializer. Neither the journal-mode and autocheckpoint checks below nor
the recorded checkpoint rows establish synchronization. If you cannot
establish it for all three, stay with reading.

With `umask 077` and the reserved file checked, start the initializer from
the clone root:

```sh
"$SQLITE_BIN" -init /dev/null 'file:.scratch/g031/snap.db?mode=rw'
```

Enter these settings in each SQLite terminal in this lesson:

```text
.mode list
.headers on
.nullvalue NULL
.timeout 0
.bail off
```

At the initializer prompt, enter `.read lessons/031/setup.sql` once. Check for a `journal_mode` heading and one
`wal` row. If WAL is unavailable, close and park the exercise. Enter
`.quit`, wait for exit and record `printf 'exit=%s\n' "$?"` in the launch
shell. Require status 0 and check the actual inventory before moving on.

Label two separate terminals **A** and **B**, both in the clone root with
the reviewed `SQLITE_BIN` set. Run this command once in each, recording its
printed PID and `sqlite>` prompt. Leave both processes in the foreground on
the same owned file.

```sh
sh -c 'umask 077
printf "sqlite PID=%s\n" "$$"
exec "$@"' sqlite "$SQLITE_BIN" -init /dev/null 'file:.scratch/g031/snap.db?mode=rw'
```

Starting with the launch of A, allow at most 300 seconds for the two
sessions, with the last 10 seconds reserved for shutdown. Allow at most
60 seconds for each readiness or numbered step. Verify the PIDs are
distinct. Apply the settings above on both connections. Enter `.read lessons/031/01-check-wal-settings.sql` on each connection.

Check the `journal_mode` heading with `wal` and `wal_autocheckpoint` with
`0`. The second statement disables automatic checkpointing on that
connection and returns its new threshold. On each terminal, enter
`.print session-ready` on its own line, then wait for the exact
`session-ready` acknowledgment and prompt from both.

## Follow the snapshot and checkpoint schedule

Run the complete input on the named live terminal. Check each result or diagnostic and returned prompt. Then enter the listed acknowledgment and wait for its exact reply and prompt before advancing. A and B keep separate connections open, and A holds its snapshot across several steps. The acknowledgments keep the attempts in sequence. Do not overlap write or checkpoint attempts. Record each checkpoint row under `busy|log|checkpointed`.

| Step | Session | Whole file or manual input | Acknowledgment | Predicted observation |
|---|---|---|---|---|
| 1 | A | `.read lessons/031/02-open-snapshot.sql` | `.print A-snapshot` | BEGIN and SELECT read `0`. The SELECT establishes A's snapshot. |
| 2 | B | `.read lessons/031/03-commit-new-value.sql` | `.print B-committed` | B begins, updates, commits and reads `1` while A still holds its read transaction. |
| 3 | A | `.read lessons/031/04-read-counter.sql` | `.print A-old` | SELECT still reads `0` in A's old snapshot. |
| 4 | B | `.read lessons/031/05-full-checkpoint.sql` | `.print B-checkpoint-tried` | FULL returns a result row with busy `1`. The nonnegative checkpointed frame count is less than the log frame count. |
| 5 | A | Type `UPDATE counter SET n=2;` | `.print A-promotion-tried` | UPDATE from A's stale snapshot gets a BUSY-family error. A's read transaction stays open. |
| 6 | A | `.read lessons/031/06-refresh-snapshot.sql` | `.print A-new` | ROLLBACK ends the old transaction. A begins again, reads `1` and commits. |
| 7 | B | `.read lessons/031/05-full-checkpoint.sql` | `.print B-checkpoint-done` | FULL returns busy `0`. The two nonnegative frame counts are equal. |
| 8 | A | `.read lessons/031/07-reserve-writer.sql` | `.print A-writer` | BEGIN IMMEDIATE reserves the writer. |
| 9 | B | Type `BEGIN IMMEDIATE;` | `.print B-writer-tried` | BEGIN IMMEDIATE gets a BUSY error while A holds the writer. B has no transaction. |
| 10 | A | `.read lessons/031/08-release-writer.sql` | `.print A-released` | ROLLBACK releases A's writer reservation. |
| 11 | B | `.read lessons/031/09-confirm-writer-release.sql` | `.print B-released` | B can now begin IMMEDIATE and roll back. |

Steps 4 and 7 are the only explicit FULL checkpoint attempts, both with
busy timeout zero. Record all three fields and use the measured frame
counts. Step 4 reports incomplete checkpoint progress in a result row.
Steps 5 and 9 report statement errors. Any unexpected result, missing
acknowledgment or timeout ends the schedule. No sleeps or speculative
retries. Drain only the owned processes, rolling back open transactions
where responsive, then close and confirm termination. Preserve uncertain
files for review.

## Check what survives

Enter `.quit` in A and B, wait for both exits and run
`printf 'exit=%s\n' "$?"` in each launch shell. Expect nonzero status in
each deliberate error session. Their later successes are recorded by the
results and acknowledgments from those steps.

Once both PIDs have terminated, inventory the actual files and verify
their ownership and the main-file identity again. Then open a fresh
read-only terminal:

```sh
"$SQLITE_BIN" -init /dev/null -readonly 'file:.scratch/g031/snap.db?mode=ro'
```

Use the same settings. Enter `.read lessons/031/04-read-counter.sql` and require the `n` heading and
the single row `1`. Enter `.quit`, wait, require status 0 and record the
inventory, including any WAL/SHM created during the reopen. This checks
which committed value survived these clean closes.

The historical batch comparison used separate streams, EOF and waited process statuses. The procedure above uses returned prompts and waited exits.

## Explain the two errors and the two checkpoint rows

A WAL reader holds an end mark that bounds the committed data it can see.
B can commit while A is reading. At step 5, promoting A's old snapshot to
a writer would fork the committed history. SQLite documents this case as
`SQLITE_BUSY_SNAPSHOT`. A takes a fresh snapshot by ending its old
transaction. Step 6 reads the committed value before step 7 completes
the checkpoint. Checkpointing transfers committed WAL pages to the main
file while respecting the older readers that still hold snapshots.
[WAL](https://www.sqlite.org/wal.html) · [Isolation](https://www.sqlite.org/isolation.html) · [Checkpoint PRAGMA](https://www.sqlite.org/pragma.html#pragma_wal_checkpoint)

The error in step 9 comes from the single writer slot being held by A.
IMMEDIATE and EXCLUSIVE have the same locking effect in WAL. The WAL
index uses shared memory, so these readers and writers must share a host
with supported locking. [Transaction modes](https://www.sqlite.org/lang_transaction.html)

The historical Python program, independently replayed on Python
3.12.7 with SQLite 3.43.2, exposed code 517 at step 5 and code 5 at step 9.
Both had message `database is locked`. Its transaction flags were true and
false respectively. Its two checkpoint triples were `1|1|0` and `0|1|1`.
On the CLI, classify the errors from the statements and their contexts.
Record numeric codes only when the shell exposes them.

## Reset safely

Finish or roll back transactions and confirm every statement, connection and
owned process has closed, including the initializer and final reader.
Check exact present paths for holders with a reviewed native inspector such
as `lsof`, accounting for its visibility limits. Recheck the inventory
and identities. Recheck private mode and effective access, including group
access and ACLs, for every present file and companion. If private access cannot
be confirmed, stop and leave the files and permissions alone. Uncertain closure,
a replaced inode, an unexpected entry or an unexplained sidecar blocks cleanup.

For each present file individually proven owned, regular, non-symlink,
single-linked and under 1 MiB, run only its applicable literal line.
Skip absent companions. Never remove a live companion or copy a live main
file alone as a backup.

```sh
rm -- .scratch/g031/snap.db-journal
rm -- .scratch/g031/snap.db-wal
rm -- .scratch/g031/snap.db-shm
rm -- .scratch/g031/snap.db
```

Verify the directory is empty, run `rmdir .scratch/g031` and record the
closing inventory of `.scratch`. Retain the scratch root. Establish the
entire gate again for any new run.

Next, go from storage and transactions to
[Indexes, query plans and VDBE](../../course/12-indexes-query-plans-and-vdbe.md).
