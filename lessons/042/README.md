# Consistent backup and independent reopen

After the owned-file gate, run [setup.sql](setup.sql) once on the creating source.db handle. Back up to the absent copy.db and close. Predict which row [01-read-tokens.sql](01-read-tokens.sql) will find on the fresh read-only copy.

Read [WAL snapshots](../031/README.md), [native API lifetime](../038/README.md)
and [integrity checks](../041/README.md) first. The
[backup chapter](../../course/15-integrity-backup-and-vacuum.md) explains why
copying the main file of a live WAL database can miss committed changes.

## Qualify the shell and backup route

Use the standalone clone root, an existing direct reviewed `sqlite3`
executable and the [startup checks](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt).
Set `SQLITE_BIN` to the reviewed absolute executable path and record the
actual build, version and source ID. The compatibility target is SQLite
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

## Owned-file gate before mkdir or SQL

Use this exercise only with explicit authorization for the disposable backup
run. Apply the [owned-file protocol](../../goals/CONVENTIONS.md#owned-file-protocol).
Use an exclusively held local filesystem with supported SQLite locks.
Inspect the ancestors of both the lexical path into the clone and the physical
path from `pwd -P`. Reject symlinks, including dangling links, and require
ordinary directories owned by root or your user. The clone root, `.scratch`
and `.scratch/g042` must belong to your user. Reject world-writable ancestors
except root-owned sticky temporary directories. Check groups and ACLs for
exclusive access and leave permissions alone if a gate fails.

Require at least 10 MiB free throughout. Check the Available column of
`df -k` for at least 10240 blocks. If `.scratch` is absent, check space at
the clone root, then create it with `mkdir -m 700 .scratch`. Inspect
ownership, type, access and free space at `.scratch` before proceeding.
Require `.scratch/g042` to be absent even as a dangling link or empty
directory. Then create it and verify mode 0700, ownership, free space and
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
opens the database lazily. Record device and inode for the ancestors,
directories and each main file as soon as the file appears. Recheck them
before every reopen and before cleanup. Completed boundaries after the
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

From the clone root, start the sole source-creating connection with its database in the verified empty `.scratch/g042` directory.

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
reviewer open the actual copy again in a separate read-only process and
repeat `.read lessons/042/01-read-tokens.sql` and `.read lessons/042/02-check-copy-integrity.sql` and confirm both results, closure and unchanged hashes.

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
`.read lessons/042/01-read-tokens.sql` again. Expect only `1|oak` under `id|label`. Close and
verify the copy hash is unchanged from baseline. Verify the variation before
trying the negative destination. The copy is an independent snapshot from the
backup step.

## Boundary · Destination directory is absent

Hash both closed main files. Prove `.scratch/g042/missing` is absent, including
as a symlink, and keep it absent. Reopen the existing source with the same
read/write launch and terminal settings. Enter only this backup command.

```text
.backup .scratch/g042/missing/copy.db
```

Expect a destination-open diagnostic, a returned prompt and nonzero status
after quit. If it succeeds, stop the trial. Do not retry. After the intended
failure and full process exit, require the same two file identities and
hashes and no new entry. In distinct fresh read-only processes, run `.read lessons/042/01-read-tokens.sql`
on source and then copy again. Expect `1|oak`, `2|elm` from source and only
`1|oak` from copy, under `id|label` each time. Close each and verify the
hashes again.

The earlier batch comparison captured separate streams, EOF and waited statuses. The current procedure uses the qualified interactive backup command.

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
cleanup. Finish or roll back transactions, finalize outstanding statements
and confirm all owned processes and read-only reopens have exited. Check
exact file holders, identities, permissions and inventory again. Uncertain
closure, replacement, an unexpected entry or unexplained companion blocks
removal. Use only the corresponding literal commands from the
[exact cleanup inventory](../../goals/042.md#exact-cleanup-command-inventory)
for individually verified owned files. Skip absent companions and never
remove a live sidecar. Remove only the empty scratch directory with
`rmdir .scratch/g042`, retain `.scratch` and record the closing inventory.
A repeat needs a new, empty scratch directory through the same checks.

Continue to [Lesson 043 — VACUUM as a bounded rewrite](../043/README.md).
[Course chapter](../../course/15-integrity-backup-and-vacuum.md)
