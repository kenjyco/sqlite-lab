# Persistence, pages and the pager boundary

After qualifying the owned directory, run [setup.sql](setup.sql) once on the creating state.db connection, then [01-commit-marker.sql](01-commit-marker.sql). Predict which marker a fresh read-only connection will find.

This lesson builds on [row identity](../013/README.md) and
[explicit transactions](../017/README.md). The
[chapter on persistence and locking](../../course/11-persistence-locking-and-wal.md)
explains what a clean reopen can show. You can work through the predictions
before preparing a file.

## 1. Qualify the SQLite shell

Work from the supplied course folder. Use an existing executable and follow
[Identify and inspect your SQLite build](../../OPERATORS-GUIDE.md#identify-and-inspect-your-sqlite-build)
to find and assign its reviewed absolute path to `SQLITE_BIN`. The original
compatibility target is SQLite 3.43.2. Follow the
[Runtime and startup gate](../../OPERATORS-GUIDE.md#runtime-and-startup-gate)
before invoking the binary, even for version information.

Use a bounded disposable environment. Qualify the non-safe terminal launch
for `.read` and the separate batch launch before using them. The POSIX
commands below assume a qualified explicit empty init at `/dev/null`.
Check default configuration and account-home lookup, editor, history, temp
paths and inherited descriptors. Use synthetic startup and history locations.
Keep reviewed SQL files read-only to the CLI and restrict database writes to
the owned directory below. Personal files, network access, extension loading,
shell escapes and other file reads are outside this exercise. Use only the literal fixture and numbered .read operands in this schedule. If you cannot qualify
the startup or file boundary, stop at the predictions.

## 2. Owned-file gate, BEFORE mkdir or SQL

Use this procedure only with explicit authorization for the disposable file
exercise. Review the [Owned file protocol](../../OPERATORS-GUIDE.md#owned-file-protocol)
before creating a directory. Confirm exclusive use on a local filesystem
that supports SQLite locks. A network, synchronized or shared filesystem
does not qualify.

Inspect every ancestor of both the lexical path you used to enter the course
folder and the physical path from `pwd -P`, including the course root and
`.scratch` if present. Inspect without following symlinks, including dangling
links. Ancestors must be ordinary directories owned by root or your user.
Require current-user ownership of the course root, `.scratch` and the lesson directory.
Reject world-writable ancestors except root-owned sticky temporary
ancestors. Check that group access and ACLs preserve exclusive use. Leave
permissions alone if the gate fails.

Require at least 10 MiB free throughout the exercise. Check the Available
column of `df -k` for at least 10240 blocks. If `.scratch` is absent, check
space at the course root first, then create `.scratch` with
`mkdir -m 700 .scratch`. If it exists, apply the ownership, directory type
and exclusive-use checks above. Recheck the directory and space with
`df -k .scratch`. Require
`.scratch/g029` to be absent, even as an empty directory or dangling link.
After those checks, create and verify only the scratch directory:

```sh
mkdir -m 700 .scratch/g029
ls -ld .scratch .scratch/g029
ls -la .scratch/g029
df -k .scratch/g029
```

Verify mode 0700, ownership, ordinary directory type and empty inventory.
The only database paths in the scratch directory are `state.db`,
`state.db-journal`, `state.db-wal` and `state.db-shm`. Inventory before and
after every open and close, and during the run if a file appears. Each present
file must be regular, current-user-owned, non-symlink, single-linked and
strictly below 1 MiB. Require effective private access on every present
file, including companions. Check the mode, group access and ACLs as described
in the [Owned file protocol](../../OPERATORS-GUIDE.md#owned-file-protocol).
If private access cannot be confirmed, stop and leave the files and permissions
alone. After clean closure expect only `state.db`. Record
device and inode numbers for the checked ancestors, scratch directories
and the main file as soon as it is created. Recheck these identities with
native metadata tools before each reopen, the header read and cleanup. Stop
on any replacement, unexpected entry, unexplained sidecar, out-of-bounds size
or loss of exclusive use.

## 3. Commit, close and reopen

Use one foreground SQLite process at a time. Record the actual CLI version
and build. In the qualified shell, use a private file creation mask with
`umask 077`. Use the launches below one at a time. At each `sqlite>` prompt
enter these shell commands, one line at a time:

```text
.mode list
.headers on
.nullvalue NULL
.timeout 0
.bail off
```

Set a finite deadline for prompt return and process exit before starting.
Wait for the prompt and inspect each result before sending the next line.
A file may open lazily on first SQL access, so check the inventory after
that access too. At the end of each phase, enter `.quit`, wait until the
process exits, and record its status immediately in the launch shell with
`printf 'exit=%s\n' "$?"`. Check the closed inventory before the next launch.
On an unexpected result or timeout, stop sending lesson SQL. If the owned
process is responsive and has an open transaction, roll it back. Confirm
closure or retain the files for review.

Start the only connection allowed to create the database, with an empty
scratch directory:

```sh
"$SQLITE_BIN" -init /dev/null .scratch/g029/state.db
```

Enter `.read lessons/029/setup.sql` once. The journal-mode assignment and
readback should each produce a `journal_mode` heading and a `delete` row.
The `synchronous` heading should show `2`, meaning FULL. Check the readbacks
before proceeding. Enter `.read lessons/029/01-commit-marker.sql`. The transaction should finish without result rows. Quit and
require exit status 0.

Now launch a separate read-only process. Use this exact launch each time a
new read-only terminal is called for:

```sh
"$SQLITE_BIN" -init /dev/null -readonly 'file:.scratch/g029/state.db?mode=ro'
```

Enter `.read lessons/029/02-read-committed-marker.sql`. Predict and check the
entire result:

```text
id|n
1|7
```

Quit and require status 0. This row survived the commit and a clean
close/reopen.

## 4. Roll back, then compare the pages and header

Reopen the existing file for writing with `mode=rw`, which requires the
file to exist:

```sh
"$SQLITE_BIN" -init /dev/null 'file:.scratch/g029/state.db?mode=rw'
```

Enter `.read lessons/029/03-rollback-second-marker.sql`. The transaction should finish without result
rows. Quit and require status 0, then launch a new read-only process with the
same read-only command as above. Enter `.read lessons/029/04-inspect-pages.sql`. Check
for the `id|n` heading and only `1|7` again. Record the single integer below
each of `page_size` and `page_count`. The page size must be a power of two
from 512 through 65536, and the page count must be positive. Quit and require
status 0.

After confirming closure and the exact main-file identity again, read just
the first 18 bytes:

```sh
od -An -tx1 -N18 .scratch/g029/state.db
printf 'exit=%s\n' "$?"
```

Require status 0 and exactly 18 bytes. The first 16 must be the signature
`SQLite format 3` followed by a NUL byte:

```text
53 51 4c 69 74 65 20 66 6f 72 6d 61 74 20 33 00
```

For the remaining two bytes, multiply the first byte by 256 and add the
second. A field value of 1 encodes 65536. Check that the decoded size equals
the actual `PRAGMA page_size` result. For example, `10 00` decodes to 4096.
The page size and count are measured on your run.

## 5. Reject a write and read back again

Start a new read-only terminal using the command above. Enter this statement
manually:

```sql
INSERT INTO marker VALUES(3,11);
```

Expect a read-only write rejection, typically
`attempt to write a readonly database`, and a returned prompt. Record the
actual diagnostic, then quit and check for a nonzero status. After closure,
start another read-only terminal, enter `.read lessons/029/05-final-read.sql`
and check for exactly `id|n` and `1|7`. Quit and require status 0. IDs 2
and 3 should be absent.

The historical batch comparison used separate streams, EOF and waited process statuses. The procedure above uses returned prompts and waited exits.

## What survived and what the pages tell you

`id INTEGER PRIMARY KEY` aliases the rowid. The table B-tree uses that
integer as its key, and row records hold the column values. A secondary index
would have its own index B-tree, with indexed values and the rowid in its
keys for this table. The pager below the B-trees caches fixed-size pages and
implements the storage boundary for atomic commit and rollback through the
VFS. Page count describes database allocation. It cannot locate a record or
tell you how many rows exist. [File format](https://www.sqlite.org/fileformat2.html) · [Architecture](https://www.sqlite.org/arch.html)

DELETE journaling preserves the original page contents needed for rollback
and deletes its rollback journal at successful commit. FULL requests
synchronization as part of the commit protocol. The observed evidence here is
a row surviving a clean close and reopen. Crash recovery and power-loss
durability require different evidence. [Atomic commit](https://www.sqlite.org/atomiccommit.html)

The historical Python program was independently replayed with
Python 3.12.7 and SQLite 3.43.2. It observed page size 4096, page count 2
and header bytes ending in `10 00`. Its binding surfaced `SQLITE_READONLY`
(code 8) and the program completed with status 0 after catching the expected
error and checking the final row. Those observations are specific to the
historical host run.

## Reset safely

Finish or roll back any open transaction, finalize statements, and confirm
that every owned process and handle, including the final read-only process,
has closed. Check present exact filenames for holders with a reviewed native
open-handle inspector such as `lsof`, accounting for its visibility limits.
If closure or identity is uncertain, preserve the directory. Check ownership,
size, link count, type and identity again. Recheck private mode and effective
access, including group access and ACLs, for every present file and companion.
If private access cannot be confirmed, stop and leave the files and permissions
alone. After a successful run the only remaining file should be `state.db`.

The lines below are the exact cleanup inventory. Run each applicable removal
individually, after proving ownership and closure. Skip absent companions.
An unexpected path or unexplained companion blocks cleanup pending review.
Never remove a live sidecar.

```sh
rm -- .scratch/g029/state.db-journal
rm -- .scratch/g029/state.db-wal
rm -- .scratch/g029/state.db-shm
rm -- .scratch/g029/state.db
```

Verify the empty scratch directory, use `rmdir .scratch/g029`, and record the
closing inventory of `.scratch`. Retain the scratch root. A fresh run starts
by establishing the entire gate again.

Next, use two connections in [Rollback-journal locking and transaction modes](../030/README.md).
