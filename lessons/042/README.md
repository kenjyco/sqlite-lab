# Consistent backup and independent reopen

After the owned-file gate, run [setup.sql](setup.sql) once on the creating source.db handle. Back up to the absent copy.db and close. Predict which row [01-read-tokens.sql](01-read-tokens.sql) will find on the fresh read-only copy.

Read [WAL snapshots](../031/README.md), [native API lifetime](../038/README.md)
and [integrity checks](../041/README.md) first. The
[backup chapter](../../course/15-integrity-backup-and-vacuum.md) explains why
copying the main file of a live WAL database can miss committed changes.

## Qualify the shell and backup route

Work from the supplied course folder with an existing `sqlite3` executable.
Follow [Identify and inspect your SQLite build](../../OPERATORS-GUIDE.md#identify-and-inspect-your-sqlite-build)
to set `SQLITE_BIN` to the reviewed absolute executable path. Follow the
[Runtime and startup gate](../../OPERATORS-GUIDE.md#runtime-and-startup-gate)
before any invocation, including version checks. Record the actual build,
version and source ID. The compatibility target is SQLite
3.43.2. Use a qualified non-safe shell with explicit empty init, synthetic
startup/history paths and filesystem confinement. It must have read-only
access to the literal lesson sources and writable access to the owned
directory below. Exclude personal files, network, extensions, shell
escapes and other file reads or writes. The allowed .read operands are the fixture and numbered files named in this procedure. Use only the two literal `.backup` commands
shown here.

Before opening the source, check the selected shell's `.backup` implementation
for bounded completion on this tiny fixture and for immediate abandonment on
lock contention, with zero busy timeout and no retry. Bound each foreground
phase with a finite deadline for prompt return and exit. If the command or its
behavior cannot be qualified, the backup remains a prediction. The
[backup API contract](#backup-handle-lifetime) still applies as a reading exercise.
Do not install another shell to pass this gate or substitute a file copy.

## Owned-file gate before mkdir or SQL

Use this exercise only with explicit authorization for the disposable backup
run. Apply the [Owned file protocol](../../OPERATORS-GUIDE.md#owned-file-protocol).
Use an exclusively held local filesystem with supported SQLite locks.
Inspect the ancestors of both the lexical path into the course folder and the
physical path from `pwd -P`. Reject symlinks, including dangling links, and
require ordinary directories owned by root or your user. The course root,
`.scratch` and `.scratch/g042` must belong to your user. Reject world-writable ancestors
except root-owned sticky temporary directories. Check group access and ACLs
for exclusive use. If any requirement fails or cannot be confirmed, do not
proceed. Leave permissions and existing files alone.

Require at least 10 MiB free throughout. Check the Available column of
`df -k` for at least 10240 blocks. If `.scratch` is absent, check space at
the course root, then create it with `mkdir -m 700 .scratch`. Before creating
`.scratch/g042`, verify that `.scratch` is an ordinary directory you own with
owner-only mode `0700`, that group access and ACLs preserve exclusive use,
and that it has enough free space. Require `.scratch/g042` to be absent even
as a dangling link or empty directory. Then create it and verify mode 0700, ownership, free space and
empty inventory. Use `umask 077` for the launch shell.

```sh
mkdir -m 700 .scratch/g042
ls -ld .scratch .scratch/g042
ls -la .scratch/g042
df -k .scratch/g042
```

Allow only `source.db`, `copy.db` and their respective `-journal`, `-wal`
and `-shm` companions. Every present entry must be an owned regular
non-symlink file, single-linked and strictly smaller than 1 MiB. Inventory
before and after every open and close, including first access if the shell
opens the database lazily. At each inventory, confirm that permissions on
every present main file and companion are effectively private, taking group
access and ACLs into account. If you cannot confirm private access, stop and
leave the files and permissions alone. Record device and inode for the
ancestors and directories, and for each main file or permitted companion
when it appears.
Recheck the recorded identities of present entries before every reopen and
before cleanup. Completed boundaries after the
backup must contain only the two distinct main files. Stop on an unexpected
entry, changed identity, unexplained sidecar or lost ownership or confinement.

Use a 15-second bound for each foreground subprocess. On timeout preserve the owned trial and confirm closure before any further operation.

## Terminal settings and phase handoffs

Run one foreground process at a time. At each `sqlite>` prompt enter the
following shell commands one by one.

```text
.mode list
.headers on
.nullvalue NULL
.timeout 0
.bail off
```

Wait for the prompt and inspect the result after each input. At the end of
each phase, enter `.quit`, wait for exit and record the actual status
immediately with `printf 'exit=%s\n' "$?"`. For successful phases, require the expected output,
no displayed diagnostic, and waited status 0. On a deadline or unexpected behavior, stop
sending lesson inputs. Roll back any open transaction if the owned process is
responsive, then confirm closure or preserve its files for review. No
transaction or active statement may span the backup.

## Baseline · Back up the one-row source

From the course root, start the sole source-creating connection in the verified
empty `.scratch/g042` directory. Both `source.db` and `copy.db` must be absent
before this launch.

```sh
"$SQLITE_BIN" -init /dev/null .scratch/g042/source.db
```

Enter `.read lessons/042/setup.sql` once. Require the `journal_mode` heading
and value `delete`, successful setup and a returned prompt. Confirm that
`source.db` is the only entry and prove that `copy.db` is absent immediately
before backup. Enter this shell command, which asks SQLite to create the copy.

```text
.backup .scratch/g042/copy.db
```

Require the prompt to return without a diagnostic, close the source process
and check the closed two-file inventory. Then open the copy in a new read-only
process. Reuse this launch whenever the instructions call for a fresh copy
reopen.

```sh
"$SQLITE_BIN" -init /dev/null -readonly 'file:.scratch/g042/copy.db?mode=ro'
```

Enter `.read lessons/042/01-read-tokens.sql` and then `.read lessons/042/02-check-copy-integrity.sql`. Expect
`id|label` with only `1|oak`, then `integrity_check` with `ok`. Close
and hash the two clean files. Before varying the source, have an independent
reviewer open the actual copy again in a fresh, separately qualified read-only
process. The reviewer repeats `.read lessons/042/01-read-tokens.sql` and
`.read lessons/042/02-check-copy-integrity.sql`, confirms `1|oak` and `ok`,
then verifies process exit with status 0 and unchanged closed-file hashes.
Do not change the source until this independent check is complete.

## Variation · Add one row only to the original

Open the existing source read/write. The URI's `mode=rw` requires the file
to exist.

```sh
"$SQLITE_BIN" -init /dev/null 'file:.scratch/g042/source.db?mode=rw'
```

Enter `.read lessons/042/03-add-elm-to-source.sql` to add `(2,'elm')`.
It should succeed without result rows. Close this process, then open the
source in a new read-only process.

```sh
"$SQLITE_BIN" -init /dev/null -readonly 'file:.scratch/g042/source.db?mode=ro'
```

Enter `.read lessons/042/01-read-tokens.sql`. Expect `id|label`, then `1|oak` and `2|elm`, in that
order. Close, then open a separate read-only copy process and enter
`.read lessons/042/01-read-tokens.sql` again. Expect only `1|oak` under `id|label`.
After both readers have closed, verify that the source hash has changed from
its own closed baseline and that the copy hash matches its own closed baseline.
Verify the variation before trying the negative destination. The copy is an
independent snapshot from the backup step.

## Boundary · Destination directory is absent

Before the attempt, record the device and inode pair and the hash of each
closed main file, using this run’s values for `source.db` and `copy.db`.
Prove `.scratch/g042/missing` is absent, including as a symlink, and keep it
absent. Reopen the existing source with the same read/write launch and
terminal settings. Enter only this backup command.

```text
.backup .scratch/g042/missing/copy.db
```

Expect a destination-open diagnostic, a returned prompt and nonzero status
after quit. If it succeeds, stop the trial. Do not retry. As soon as you have
waited for the failed backup process to exit, verify that no new entry appeared
and that each closed file’s device and inode pair and hash match its own
pre-attempt record. In distinct fresh read-only processes, run `.read lessons/042/01-read-tokens.sql`
on source and then copy again. Expect `1|oak`, `2|elm` from source and only
`1|oak` from copy, under `id|label` each time. Wait for the source reader to
exit before opening the copy reader. After both readers have exited, verify
again that each file’s device and inode pair and hash match its own pre-attempt
record.

The earlier batch comparison of the numbered SQL files captured separate output
and diagnostic streams, EOF and waited statuses. A later historical review
used nine foreground interactive sessions on Linux/ARM64 with SQLite
3.49.2. Before the source changed, an independent reviewer reopened the
actual copy read-only and confirmed `1|oak` and integrity `ok`, matching the
first copy check. Adding `elm` changed the closed source’s hash and left the
copy’s hash unchanged. Separate reopens showed `oak` and `elm` in the source
and only `oak` in the copy. After the missing-parent backup failed with status
1, final separate reopens confirmed the same rows and both files kept their
pre-attempt hashes. Ordinary macOS shell replay remains unverified.

## Backup handle lifetime

| C API phase | What the caller checks |
| --- | --- |
| `sqlite3_backup_init` | Use distinct source and destination connections. A NULL return gives no backup handle to finish. Read the destination diagnostic. |
| `sqlite3_backup_step` | OK means more pages remain. DONE means the transfer completed. This bounded example abandons on BUSY or LOCKED. |
| `sqlite3_backup_finish` | Release every acquired backup handle after completion or abandonment and check the return. Then close both connections before reopening the copy. |

The historical Python program requested one page per step with zero
sleep and allowed up to 256 callbacks, with callback 256 required to report
DONE. A callback error drains the acquired handle. Successful completion
required final DONE and normal return through checked finish. On 2026-11-17
Python 3.12.7 with SQLite 3.43.2 reported `(OK,1,2)` then `(DONE,0,2)`.
The separate destination-open failure exposed `SQLITE_CANTOPEN` before a
backup handle was acquired. Those are historical binding results. The CLI
experiment evaluates the shell diagnostic, process status, independent
reopens and hash preservation. It exercises neither crash recovery nor backup
with concurrent writers. [Backup API](https://www.sqlite.org/backup.html) ·
[Init, step and finish](https://www.sqlite.org/c3ref/backup_finish.html) ·
[CPython v3.12.7 backup implementation](https://raw.githubusercontent.com/python/cpython/v3.12.7/Modules/_sqlite/connection.c) ·
[CLI](https://www.sqlite.org/cli.html)

## Reset safely

Require the independent copy reopen and the final preservation checks before
cleanup. Finish or roll back transactions, finalize outstanding statements,
close all handles and wait for every owned process, including each read-only
reopen, to exit. Check exact paths for holders with a reviewed native inspector
and account for its visibility limits. Record the inventory before removal.
Uncertain closure or ownership, replacement, an unexpected entry or an
unexplained companion blocks cleanup. A clean trial leaves only the two main
files at the closed boundary.

### Exact cleanup command inventory

This is an inventory of literal commands to consider individually. Before each
applicable file removal, confirm again that permissions on every present main
file and companion are effectively private, taking group access and ACLs into
account. If you cannot confirm private access, stop and leave the files and
permissions alone. Verify that the exact path belongs to this run and is a
current-user-owned regular file with no symlink, one link and size below
1 MiB. Recheck its recorded device and inode and the identities
of the checked directories. Skip absent companions. Never remove a live
journal, WAL or SHM. Use only the literal `source.db` and `copy.db` stems and
the listed companions. Do not substitute another stem, use globs or recursive
removal, or run the inventory as a script.

```sh
rm -- .scratch/g042/source.db-journal
rm -- .scratch/g042/source.db-wal
rm -- .scratch/g042/source.db-shm
rm -- .scratch/g042/source.db
rm -- .scratch/g042/copy.db-journal
rm -- .scratch/g042/copy.db-wal
rm -- .scratch/g042/copy.db-shm
rm -- .scratch/g042/copy.db
```

Verify that the same owned `.scratch/g042` is empty before removing it.

```sh
rmdir .scratch/g042
```

Retain `.scratch` and record the closing inventory. A repeat needs a new,
empty lesson directory through the same checks.

Continue to [Lesson 043 — VACUUM as a bounded rewrite](../043/README.md).
[Course chapter](../../course/15-integrity-backup-and-vacuum.md)
