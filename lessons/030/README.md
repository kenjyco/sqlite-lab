# Rollback-journal locking and transaction modes

After the owned-file gate, initialize the reserved locks.db with [setup.sql](setup.sql) once and close. Open A and B on the same inode and use [01-check-journal-mode.sql](01-check-journal-mode.sql) on both. Expect delete before either takes a lock.

This lesson follows [explicit transactions](../017/README.md) and
[clean persistence](../029/README.md). The
[persistence and locking chapter](../../course/11-persistence-locking-and-wal.md)
explains the lock transitions.

## Owned-directory gate, before mkdir or execution

From the standalone clone root, use the
[SQLite startup checks](../029/README.md#1-qualify-the-sqlite-shell) and
[owned-file checks](../029/README.md#2-owned-file-gate-before-mkdir-or-sql)
with the exact paths below. Use a reviewed direct `SQLITE_BIN` and the
qualified POSIX empty-init flags. The compatibility target is SQLite
3.43.2. The terminal route requires qualified non-safe startup with
read-only sources, synthetic startup and history paths, and database
writes confined to this lesson's owned directory. Qualify batch startup
separately if comparing the original batch inputs.

Confirm explicit authorization, exclusive use and a local filesystem
with supported SQLite locks. Inspect every lexical and physical ancestor
without following symlinks, including dangling links. Require root or
current-user ownership of ancestors and current-user ownership of the clone
and scratch directories. Reject world-writable ancestors except root-owned
sticky temporary ancestors. Review inherited ACLs and effective group access and leave permissions alone
if the gate fails. Require at least 10 MiB free throughout (`df -k` Available
at least 10240). Check space at the clone root before creating a missing
`.scratch` with `mkdir -m 700 .scratch`. Verify it before the next step.

Require `.scratch/g030` to be absent, even as an empty directory or dangling
link. After passing the checks and verifying free space in `.scratch`, create
the scratch directory with `mkdir -m 700 .scratch/g030`. Verify current ownership,
mode 0700, directory type, the absence of symlinks and an empty inventory
before reserving a file. Use the reviewed shell's no-clobber mode only if its
creation of a missing path is exclusive and does not follow a symlink. With
the scratch directory verified empty, reserve the file from the clone root:

```sh
(umask 077 && set -C && : > .scratch/g030/locks.db)
```

Check success and verify the only entry is the new zero-byte `locks.db`,
an owned regular file of mode 0600 with one link. This reservation must
precede any SQLite open. The only allowed companions are `locks.db-journal`,
`locks.db-wal` and `locks.db-shm`. Every present file must be regular,
current-user-owned, non-symlink, single-linked and under 1 MiB. Require
private mode and check effective group and ACL access on every present file,
including companions, as described in the [Owned file protocol](../../OPERATORS-GUIDE.md#owned-file-protocol).
If private access cannot be confirmed, stop and leave the files and permissions
alone. Record device
and inode numbers of ancestors, scratch directories and the main file.
Recheck them before every open or reopen and cleanup. Inventory the exact
files before and after each open and close, and at the schedule boundaries.
A rollback journal may appear during a transaction. Stop on an unexpected
entry, an unexplained sidecar, a replacement or any gate failure.

## Initialize and open two terminals

Record the actual CLI version and build. With `umask 077` and the reserved
file checked, start the initializer from the clone root:

```sh
"$SQLITE_BIN" -init /dev/null 'file:.scratch/g030/locks.db?mode=rw'
```

Use the following settings in every SQLite terminal in this lesson:

```text
.mode list
.headers on
.nullvalue NULL
.timeout 0
.bail off
```

At the initializer prompt, enter `.read lessons/030/setup.sql` once.
Check the `journal_mode` heading and
`delete` row. Enter `.quit`, wait for the process to exit, then record
`printf 'exit=%s\n' "$?"` in its launch shell. Require status 0 and only
the owned main file before opening the next two connections.

Label two separate terminals **A** and **B**, both in the clone root with
the reviewed `SQLITE_BIN` set. Start this command once in each terminal and
record its printed PID and `sqlite>` prompt. The command stays in the
foreground, and both processes open the same existing file.

```sh
sh -c 'umask 077
printf "sqlite PID=%s\n" "$$"
exec "$@"' sqlite "$SQLITE_BIN" -init /dev/null 'file:.scratch/g030/locks.db?mode=rw'
```

Starting with the launch of A, allow at most 300 seconds overall for the two
sessions, with the last 10 seconds reserved for shutdown. Allow at most
60 seconds for each readiness or numbered step. Verify that A and B have
distinct PIDs and both stay open during the schedule. Set the terminal
settings above in each. On both, enter `.read lessons/030/01-check-journal-mode.sql`. Require `journal_mode` and
`delete`, then enter `.print session-ready` on its own line and wait for
the exact `session-ready` acknowledgment and prompt from both.

## Run the schedule

Run the complete input on the named live terminal. Check each result or diagnostic and returned prompt. Then enter the listed acknowledgment and wait for its exact reply and prompt before advancing.

| Step | Session | Whole file or manual input | Acknowledgment | Predicted observation |
|---|---|---|---|---|
| 1 | A | `.read lessons/030/02-reserve-writer.sql` | `.print A-reserved` | BEGIN IMMEDIATE reserves writing. |
| 2 | B | Type `BEGIN IMMEDIATE;` | `.print B-tried` | BEGIN IMMEDIATE gets a BUSY/locked error. B has no transaction. |
| 3 | A | `.read lessons/030/03-release-transaction.sql` | `.print A-released` | ROLLBACK releases the writer reservation. |
| 4 | B | `.read lessons/030/04-commit-first-update.sql` | `.print B-done` | B begins, updates, commits and reads `1`. |
| 5 | A | `.read lessons/030/05-hold-read-lock.sql` | `.print A-reading` | A begins DEFERRED and reads `1`. The SELECT establishes the read transaction. |
| 6 | B | `.read lessons/030/06-update-under-reader.sql` then type `COMMIT;` | `.print B-commit-tried` | BEGIN and UPDATE succeed. COMMIT gets a BUSY/locked error while A is reading. B's transaction stays open. |
| 7 | A | `.read lessons/030/03-release-transaction.sql` | `.print A-read-ended` | ROLLBACK releases A's reader lock. |
| 8 | B | `.read lessons/030/07-retry-commit.sql` | `.print B-committed` | The same transaction commits on the single scheduled retry. B reads `2`. |
| 9 | A | `.read lessons/030/08-hold-exclusive-lock.sql` | `.print A-exclusive` | BEGIN EXCLUSIVE succeeds and excludes readers. |
| 10 | B | Type `SELECT n FROM counter;` | `.print B-read-tried` | SELECT gets a BUSY/locked error and produces no data row. B has no explicit transaction. |
| 11 | A | `.read lessons/030/03-release-transaction.sql` | `.print A-exclusive-ended` | ROLLBACK releases the exclusive lock. |
| 12 | B | `.read lessons/030/09-read-counter.sql` | `.print B-final` | SELECT succeeds and returns `2`. |

A typical locked diagnostic says `database is locked`. Record the actual
text and statement. Use the one scheduled COMMIT in step 8 after A's
acknowledged release. Do not repeat the UPDATE. Unexpected contention earlier
in step 6, an unexpected result, a missing acknowledgment or a deadline
ends the schedule. No sleeps or speculative retries. Drain only the owned
processes, rolling back open transactions where responsive, then close
and confirm termination. Preserve uncertain files for review.

## Check what survives

At the end, enter `.quit` in each terminal, wait for both exits and record
`printf 'exit=%s\n' "$?"` in each launch shell. Expect A to succeed and B
to report nonzero status for the earlier deliberate errors. Those statuses
belong to the CLI sessions. Check the actual successful COMMIT and readback
in step 8 separately.

Verify both PIDs have terminated and only the owned main file remains.
After rechecking identity and ownership, open an independent read-only
terminal from the clone root:

```sh
"$SQLITE_BIN" -init /dev/null -readonly 'file:.scratch/g030/locks.db?mode=ro'
```

Use the same settings and enter `.read lessons/030/09-read-counter.sql`. Expect
exactly the `n` heading and one row, `2`. Quit, wait, require status 0 and
check that only the main file remains.

The historical batch comparison used separate streams, EOF and waited process statuses. The procedure above uses returned prompts and waited exits.

The historical
Python program, independently replayed on Python 3.12.7 with
SQLite 3.43.2, exposed `SQLITE_BUSY` (5) at steps 2, 6 and 10. Its transaction
flags were respectively false, true and false. The CLI schedule reconstructs
that state from the failed statements, the successful COMMIT retry and the
readbacks. Report a numeric CLI code only if the CLI itself displays it.

## Interpret the three lock boundaries

A SHARED lock lets a connection read. A RESERVED lock lets one connection
reserve the right to write while readers can still hold or acquire SHARED
locks. PENDING prevents new readers from joining while existing readers
finish. EXCLUSIVE excludes other locks. Step 6 shows that a reader can delay
the writer's promotion to the lock required to commit. The tiny UPDATE and
the eventual COMMIT retry test that sequence. The CLI shows contention and
surviving rows. PENDING and the OS lock bytes are described by the locking
protocol. [Rollback locking](https://www.sqlite.org/lockingv3.html) · [Transaction modes](https://www.sqlite.org/lang_transaction.html)

## Reset safely

Finish or roll back transactions and confirm every statement, connection
and owned process has closed, including the initializer and the final
reader. Check holders of each present exact path with a reviewed native
inspector such as `lsof`, accounting for visibility limits. Recheck file
identity and inventory. Recheck private mode and effective access, including
group access and ACLs, for every present file and companion. If private access
cannot be confirmed, stop and leave the files and permissions alone. An
uncertain holder, replaced inode, unexpected entry or unexplained sidecar
blocks cleanup.

For each present file individually proven owned, regular, non-symlink,
single-linked and under 1 MiB, run only its applicable literal line. Skip
absent companions. Never remove a live sidecar.

```sh
rm -- .scratch/g030/locks.db-journal
rm -- .scratch/g030/locks.db-wal
rm -- .scratch/g030/locks.db-shm
rm -- .scratch/g030/locks.db
```

Verify the directory is empty, run `rmdir .scratch/g030`, and record the
closing inventory of `.scratch`. Keep the scratch root. Start from the owned
gate again for any new trial.

Next, see how a reader and a writer can proceed together in
[WAL snapshots and checkpoints](../031/README.md).
