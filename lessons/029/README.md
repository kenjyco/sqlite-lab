# Persistence, pages and the pager boundary

A committed row can survive a clean close and reopen; a rolled-back row does
not. This lesson connects those observations to database pages and the pager,
while keeping clean persistence separate from crash or power-loss durability.

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.** Original CLI-specific startup, presentation, diagnostics
and exit-status evidence remains unverified. Read the [shared runtime and resource requirements](../../goals/CONVENTIONS.md), the prerequisites
[Schema catalog and row identity](../013/README.md) and
[Explicit transactions and statement errors](../017/README.md), and [lesson.py](lesson.py).
This separately authorized file experiment extends the earlier in-memory host
fallback; reading the conventions is not itself authorization for file access.

## Predictions — preserve BEFORE execution

The fixed experiment owns only `.scratch/g029/state.db` and its enumerated
companions. Use tiny toy data, one connection at a time, zero lock timeout and
individual `execute` calls, never `executescript`. `isolation_level=None` is set
before SQL. Every cursor is explicitly closed; each connection is closed in
`finally`, with host rollback first if a transaction remains open. There are no
SQL/path arguments, extensions, arbitrary directory creation or deletion.

The table records predictions; [observed results](#actual-evidence-and-independent-acceptance) appear separately below.

| Phase | Prediction |
|---|---|
| `runtime` | Imported Python and linked SQLite metadata; no connection or SQL; Python >=3.11, SQLite >=3.43.2; status 0 if gate passes |
| Baseline, `mode=rwc` | `PRAGMA journal_mode=DELETE` returns `[('delete',)]`; FULL assignment succeeds. Explicit readbacks return `[('delete',)]` and `[(2,)]`. Create table, BEGIN, insert `(1,7)`, COMMIT and close |
| Independent `mode=ro` reopen | `SELECT id,n FROM marker ORDER BY id` returns `[(1, 7)]` |
| Separate `mode=rw` reopen | BEGIN, insert `(2,9)`, ROLLBACK, close |
| New `mode=ro` reopen | Rows still `[(1, 7)]`; page_size and page_count each one positive integer; close |
| Header read | First 16 bytes `53 51 4c 69 74 65 20 66 6f 72 6d 61 74 20 33 00`; next two encode page_size; compare actual bytes, not a guessed default |
| Read-only write boundary | `INSERT INTO marker VALUES(3,11)` fails at execute (includes prepare): `OperationalError`, code `8`, name `SQLITE_READONLY`; record actual message (typically `attempt to write a readonly database`) |
| Independent final `mode=ro` reopen | Still exactly `[(1, 7)]`; no id 2 or 3 |
| Inventory / cleanup | Only owned `state.db` remains after clean closes; every owned file <1 MiB; confirmed handles terminated before targeted removal |

Only the two explicit baseline mode/synchronous readbacks supplement the original procedure's
SQL, to verify the configuration rather than equate requesting it with observing
it. No other probe SQL is added. Non-query statements report `columns: None`
and `no result set; no fetch`. Predicted result labels are `('journal_mode',)`,
`('synchronous',)`, `('id', 'n')`, `('page_size',)` and `('page_count',)` as
applicable. The script prints actual labels and rows; independent review must
compare them. Page size is a valid power of two from 512 through 65536; no exact
page size, page count or allocation is predicted. Positive page count is not a
benchmark.

The expected boundary prints its **actual** class, code, name, message, SQL and
phase on stderr, then closes the rejected-write connection before a fresh
read-only readback. That expected, caught host exception is distinct from the
**whole experiment status**: 0 means the scripted checks completed, including
unchanged state after the boundary; 2 means a gate, mismatch, unexpected success,
error or artifact blocked progress. Expected boundary diagnostics therefore make
stderr nonempty even on status 0. A nonzero boundary CLI process status is only
a prediction. The Python source does not launch the CLI or measure its status. Status 0 is not independent acceptance.

## Portable reproduction — future, separately authorized actions

Work from the standalone clone root, not a lesson subdirectory. Do not execute
until source review and explicit owned-file authorization are complete. Do not
run concurrently or retry over a leftover directory. These commands are a
manual procedure, not a script to paste blindly. Do not use `set -e`; retain
stdout, stderr and immediate status separately without redirecting into unowned
files. No install, private startup configuration or parent workspace is needed.

### 1. Runtime discovery (no database)

Follow the [shared discovery procedure](../../goals/CONVENTIONS.md#host-binding-fallback):

```sh
command -v python3
```

Review a direct existing Python 3.11+ executable, not an alias, function, shim
or wrapper; resolve to the actual interpreter or stop. Set the ordinary shell
variable to its reviewed absolute path (replace the placeholder):

```sh
PYTHON_BIN='/absolute/path/to/reviewed/python3'
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/029/lesson.py runtime
printf 'exit=%s\n' "$?"
```

Require standard-library sqlite3 and linked SQLite >=3.43.2. Stop on any failed
gate; do not silently substitute tooling. `env -i`, `-I -S -B` clear inherited
environment, isolate imports, omit site initialization and suppress bytecode
writes. This trusts the reviewed interpreter/standard library; it is not an OS
sandbox. The metadata selector performs no database or directory operations.

### 2. Owned-file gate, BEFORE mkdir or SQL

Review the clone root and **every ancestor**, plus `.scratch` if present,
using native metadata inspection (for example individual `ls -ld` calls on each
actual ancestor). Reject symlinks and unexpected ownership. The program accepts root- or
current-user-owned ancestors, requires the clone root, `.scratch` and `g029`
to be current-user-owned, and rejects world-writable ancestors except root-owned
sticky temporary-directory ancestors. Existing group permissions require
operator review of trusted access; the mode bits alone do not establish
exclusive use. Do not repair permissions or follow a symlink
just to make a gate pass. Inspect the lexical path you used to reach the clone
as well: a physical current-working-directory path can hide a symlink in that
route. Any inability to establish safe ancestors blocks execution.

Establish by operator review that the filesystem is **local**, supports SQLite
locking, and is not a network/synchronized/shared mount. Neither `df` nor the
program proves locking correctness. Establish exclusive use: no other user,
process or background job may access this directory during the run. The checks
are not protection against a hostile concurrent path replacement; stop if
exclusive use cannot be guaranteed.

Reject a pre-existing `.scratch/g029` **even if empty**. Do not reuse, empty,
rename or substitute a different path with this lesson. The executable expects
a pre-created empty directory and cannot prove its creation history; the
operator's rejection of a pre-existing directory is a mandatory separate gate.
If `.scratch` is absent, first review ancestors and available space at the
clone root; only then create that one directory:

```sh
mkdir -m 700 .scratch
```

Skip that command if `.scratch` already exists and has passed the owned ordinary
directory checks. Require **at least 10 MiB available**, using the 1-KiB-block
Available column (>=10240), and confirm locality/locking separately:

```sh
df -k .scratch
```

Only after the gate and proof that the owned scratch directory was absent:

```sh
mkdir -m 700 .scratch/g029
ls -ld .scratch .scratch/g029
ls -la .scratch/g029
```

Use no `mkdir -p`. Verify successful creation, ownership, ordinary-directory type,
no symlinks and an empty owned scratch directory. Enumerated future files are exactly
`state.db`, `state.db-journal`, `state.db-wal`, `state.db-shm`; none may already
exist, including dangling symlinks. The program independently checks the empty
directory and all ancestors, and creates no directories. A failure leaves
artifacts in place for review, not automatic cleanup.

### 3. Experiment and immediate status

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/029/lesson.py experiment
printf 'exit=%s\n' "$?"
```

Record the actual runtime, exact inputs, complete stdout/stderr, immediate
status, each closed/reopened connection's rows, mode/synchronous observations,
page values and header bytes separately from predictions. Stop on unexpected
results, diagnostics, size growth, permission/locking failure or files. No
additional SQL, crash injection, checkpoints, byte edits or retries are allowed.
A failed run is not permission to clear its files and start again.

After the process exits, inspect the directory without opening the database:

```sh
ls -la .scratch/g029
```

Require only the owned ordinary regular non-symlink `state.db` after successful
clean closure, under 1 MiB. The program inventories only the four allowed names,
requires current ownership and single links, checks every file's size, and
stops on any other name/type/owner. It never deletes a sidecar. Unexpected
companions after clean closure block acceptance and require investigation.
After verifying ownership, size and absence of symlinks again, independently
read only the first 18 bytes:

```sh
od -An -tx1 -N18 .scratch/g029/state.db
printf 'exit=%s\n' "$?"
```

Compare `od` bytes with the script's bounded `O_NOFOLLOW` header read. Decode
bytes 16–17 (zero-based) as a big-endian integer: `256*b16+b17`, except encoded
1 means 65536. It must equal actual `PRAGMA page_size`. For example, `10 00`
would mean 4096, **not a predicted value**. The first 16 bytes must be exactly
`SQLite format 3` plus NUL. Do not edit bytes. Header identity alone does not
prove row persistence; the independent SQL reopens supply that separate evidence.

### 4. Handle verification and conditional targeted cleanup

Ensure the owned Python invocation has terminated, no owned jobs remain, and
all transactions/cursors/connections/file descriptors have closed. Review the
`finally` paths as well as observed process termination. Check for other holders
using a reviewed native process/open-handle inspector if available (for example
native `lsof` on each existing exact filename); record tool behavior and its
permission/visibility limits. If handles cannot be ruled out, **stop without
cleanup**. No live journal/WAL/SHM may be removed.

Inventory again with `ls -la .scratch/g029`. For each present enumerated file,
individually establish it belongs to this run, is current-user-owned, regular,
non-symlink, single-linked and <1 MiB. Unexpected paths, uncertain ownership or
uncertain handles block cleanup; investigate without widening deletion scope.
The following is a command inventory, **not an unconditional script**. Run
only each applicable individual line; skip absent companions. Even an allowed
but unexpected companion requires review before removal:

```sh
rm -- .scratch/g029/state.db-journal
rm -- .scratch/g029/state.db-wal
rm -- .scratch/g029/state.db-shm
rm -- .scratch/g029/state.db
```

After applicable removals, verify the directory is empty, remove it, and record
the post-cleanup parent inventory:

```sh
ls -la .scratch/g029
rmdir .scratch/g029
ls -la .scratch
```

Leave `.scratch` itself alone. No glob, recursive removal, broad sweep or
automatic cleanup is permitted. Record cleanup independently as NOT RUN,
verified, unexpected or blocked. Stop after verified cleanup.

## What the observations mean — documentary mapping

The [file-format B-tree section](https://www.sqlite.org/fileformat2.html#b_tree_pages)
distinguishes **table B-trees** (interior page type 0x05, leaf 0x0d) from
**index B-trees** (interior 0x02, leaf 0x0a). `marker` is an ordinary rowid table:
`id INTEGER PRIMARY KEY` aliases the integer rowid, which is the table B-tree
key; the row record holds column values. It is not a separately allocated
secondary index just because its declaration says PRIMARY KEY. A secondary
index, if one were created, would use an index B-tree whose key record includes
indexed values and the rowid for this rowid-table case. **No secondary index is
created or experimentally observed here.** WITHOUT ROWID tables have a different
mapping and are outside this experiment.

The [database header specification](https://www.sqlite.org/fileformat2.html#the_database_header)
defines the magic string and page-size encoding. This is the source of the
18-byte comparison, not evidence about individual cell placement. `page_count`
counts database pages, not rows or index trees; schema pages, interior/leaf pages
and other allocations make row-count-to-page-count inference invalid. We do not
parse a B-tree page or infer its contents from the file size/header.

The [architecture pager description](https://www.sqlite.org/arch.html)
places the pager below the B-tree layer: it caches and reads/writes fixed-size
pages and provides the atomic-commit/rollback storage boundary, working through
the OS/VFS layer. It does not understand application rows or SQL expressions.
DELETE journaling and FULL synchronization configure the baseline; the
[atomic-commit account](https://www.sqlite.org/atomiccommit.html) explains the
rollback-journal and flush protocol plus filesystem/hardware assumptions.
Selecting FULL is not a measurement of physical media flush honesty.

Clean COMMIT, explicit close and new read-only reopen demonstrate that `(1,7)`
survived that **clean reopen** on this observed runtime/filesystem. Rolling back
`(2,9)` and later independently reading only `(1,7)` distinguishes discarded
transaction state. Rejecting `(3,11)` and reopening unchanged state demonstrates
the read-only connection boundary on this clean owned file. None of these proves
recovery after process kill, OS crash or power loss, concurrent safety, lock
fairness, performance, physical page layout or arbitrary read-only-file safety.
No crash durability test is authorized.

## Actual evidence and independent acceptance

Observed independently on 2026-11-17 after exact source review. The predictions
above remain separate from these observations. Runtime was
Python 3.12.7 / SQLite 3.43.2; runtime status 0 with empty stderr. Experiment
status 0 included the expected read-only diagnostic on stderr.

| Check | Actual independent observation |
|---|---|
| Configuration | `delete` returned by assignment and readback; synchronous readback `2` (FULL) |
| Baseline reopen | `[(1, 7)]` after commit and close |
| Rollback reopen | `[(1, 7)]`; inserted `(2,9)` absent |
| Page metadata | `page_size=4096`, `page_count=2`; observed allocation, not a portable exact requirement |
| Header | `53 51 4c 69 74 65 20 66 6f 72 6d 61 74 20 33 00 10 00`; separate native `od` read agreed; `0x1000=4096` |
| Boundary | Execute raised `OperationalError`, code `8`, `SQLITE_READONLY`, message `attempt to write a readonly database` |
| Final new read-only connection | `[(1, 7)]`; ids 2 and 3 absent |
| Resources and cleanup | Owned process terminated; all reviewed cursors/connections closed; only the 8192-byte owned regular `state.db` remained, no companions; exact file removal then empty-directory removal completed |

Actual cursor labels matched every prediction. A native open-file inspection
reported no holder; this supplements the reviewed single-process lifecycle and
confirmed termination, rather than claiming universal process visibility.
The scratch root remained empty. No runtime result required a SQL correction.
Before execution, the directory gate was corrected to permit trusted existing
group permissions and root-owned sticky temporary ancestors while retaining
ownership, symlink and exclusive-use checks; filesystem permissions were not
changed. New scratch directories used mode 700.

Official file-format, architecture and atomic-commit sources were consulted
2026-11-17. The header encoding and described storage/lifecycle contracts apply
to 3.43.2; no newer syntax or physical durability guarantee is inferred.

Acceptance requires independently reviewing exact SQL and actual output (not
merely trusting this script's comparisons), mode DELETE and synchronous FULL,
committed clean reopen, rolled-back row absence, the first-18-byte/PRAGMA
agreement, positive page count, actual boundary phase/class/code/name/message,
unchanged final reopened state, resource bounds and confirmed closure/cleanup.
A metadata match alone does not establish the diagnostic category: review the
actual message and fixed read-only INSERT context too. Record each stage as
NOT RUN, verified, unexpected or blocked. Python labels, tuple formatting,
transaction policy, stream routing and process status are host behavior, not CLI
evidence. The acceptance is limited to these engine/host observations and documentary
contracts; the original CLI-specific contract remains unverified.

Next: [Rollback-journal locking and transaction modes](../030/README.md).

Course chapter · [Persistence, locking and WAL](../../course/11-persistence-locking-and-wal.md)
