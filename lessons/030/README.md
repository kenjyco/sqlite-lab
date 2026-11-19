# Rollback-journal locking and transaction modes

A writer reservation excludes another writer, but a reader can still delay
COMMIT. This experiment follows those two boundaries and shows that a COMMIT rejected
with `SQLITE_BUSY` leaves the transaction active until it can finish or roll back.

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**
Original CLI startup, presentation, diagnostics and process statuses are unverified.
Read the [shared runtime and resource requirements](../../goals/CONVENTIONS.md) and the prerequisites [Explicit transactions and statement errors](../017/README.md) and [persistence and its owned-file procedure](../029/README.md). Read every line of [lesson.py](lesson.py) **before execution**. This is a separately authorized owned-file experiment,
not permission to open other databases. No installation or external data is used.

## Predictions — before execution

These are the original predictions; measured results appear under
[actual evidence](#actual-evidence-and-independent-acceptance). The fixed fixture is `counter(n INTEGER)`
with one initial row `0`, in new `.scratch/g030/locks.db`, DELETE mode.
The parent initializes and closes before starting two distinct finite Python
processes A/B. Each child owns exactly one connection, `timeout=0`,
`isolation_level=None`, and accepts only its fixed ordered step numbers or quit:
no arbitrary SQL or path. Do not invoke internal A/B selectors manually.

| Phase / step | Exact SQL in that phase | Prediction |
|---|---|---|
| runtime | None | Python >=3.11; linked SQLite >=3.43.2; metadata only, status 0 |
| Parent init | `PRAGMA journal_mode=DELETE; CREATE TABLE counter(n INTEGER); INSERT INTO counter VALUES(0);` | Mode `[('delete',)]`; create/insert succeed, no explicit transaction; close |
| A then B ready | Each: `PRAGMA journal_mode;` | `delete`, no transaction; distinct PID and `session-ready` each |
| 1 A | `BEGIN IMMEDIATE;` | Success, transaction true; `A-reserved` |
| 2 B | `BEGIN IMMEDIATE;` | BUSY, transaction **false**; `B-tried` |
| 3 A | `ROLLBACK;` | Success, transaction false; `A-released` |
| 4 B | `BEGIN IMMEDIATE; UPDATE counter SET n=1; COMMIT; SELECT n FROM counter;` | Success; transaction true/true/false/false; row `1`; `B-done` |
| 5 A | `BEGIN DEFERRED; SELECT n FROM counter;` | Row `1`; transaction true; SELECT establishes reader; `A-reading` |
| 6 B | `BEGIN IMMEDIATE; UPDATE counter SET n=2; COMMIT;` | Begin/update succeed; COMMIT BUSY; transaction **stays true**; `B-commit-tried` |
| 7 A | `ROLLBACK;` | Reader released; transaction false; `A-read-ended` |
| 8 B | `COMMIT; SELECT n FROM counter;` | One scheduled retry succeeds after step 7; row `2`, transaction false; `B-committed` |
| 9 A | `BEGIN EXCLUSIVE;` | Success, transaction true; `A-exclusive` |
| 10 B | `SELECT n FROM counter;` | BUSY, **no row**, transaction false; `B-read-tried` |
| 11 A | `ROLLBACK;` | Success, transaction false; `A-exclusive-ended` |
| 12 B | `SELECT n FROM counter;` | Row `2`, transaction false; `B-final` |
| Quit | Each closes, then acknowledges `quit-closed` | Both exit 0; parent waits for both terminations |
| Independent parent reopen | URI `mode=ro`, `SELECT n FROM counter;` | Only after both children ended: row `2`, transaction false; close |
| Inventory / cleanup | No SQL | Only clean owned `locks.db`; targeted cleanup after handle review |

Each SQL statement is a separate `execute`, never `executescript`.
Result columns are `journal_mode` for PRAGMAs and `n` for SELECTs. Successful
nonqueries have null columns/rows (no result set, not a NULL data row).
The JSON transport represents rows as `[["delete"]]`, `[[1]]` or `[[2]]` rather
than Python tuple notation. Every actual result includes SQL, phase, columns,
rows, error and `in_transaction`; role/PID are printed with it.

Exactly three errors are expected: steps 2, 6 COMMIT, and 10. Each must be
`OperationalError`, code `5`, name `SQLITE_BUSY`, at `execute (includes prepare)`;
record the actual message independently (typically `database is locked`).
No result row is produced by step 10. A failed COMMIT is **not** rollback.
Unexpected errors, values, success at a BUSY boundary, EOF, acknowledgment,
artifact, or deadline block acceptance; no further scheduled SQL is accepted.
Expected caught host errors do not imply a nonzero child process status.
Whole-experiment status 0 means scripted checks completed, **not acceptance**;
status 2 means stopped. CLI error-session exit statuses remain unverified.

## Portable reproduction — future authorized procedure

Use the standalone clone root. Follow [shared runtime discovery](../../goals/CONVENTIONS.md#host-binding-fallback)
for an existing reviewed direct interpreter and `PYTHON_BIN`; do not install or
silently substitute a runtime. Do not use `set -e`. Retain stdout, stderr and
immediate statuses separately, not in unowned redirected files.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/030/lesson.py runtime
printf 'exit=%s\n' "$?"
```

This selector imports metadata only: no database, SQL or filesystem preflight.
`env -i` clears inherited environment; `-I -S -B` isolates imports, omits site
initialization and bytecode writes. It is not a sandbox. Child invocations use
that same reviewed `sys.executable -I -S -B` and inherit the cleared environment.
Review the interpreter and standard library as trusted code.

### Owned-directory gate, before mkdir or execution

Reject pre-existing `.scratch/g030`, **even empty**. Do not clear, reuse, rename,
or substitute another path. The program requires a pre-created empty directory;
it cannot prove creation history, which is an operator gate.
Inspect each literal route component and every ancestor with individual native
metadata checks (`ls -ld` on the actual paths). A physical cwd can hide a symlink
in the route used to reach it. Reject all symlinks and unexpected ownership.
Ancestors must be root- or current-user-owned; clone root, `.scratch`, and `g030`
must be current-user-owned. No world-write except root-owned sticky temporary
ancestors. Review existing group access for trusted exclusive use; do not chmod
ancestors to make a gate pass. The owned scratch directory must remain mode 700.

Establish **local filesystem, supported SQLite locking, and exclusive use** by
operator review, not inference from `df` or Python's mode checks. No other user,
job or process may access the owned scratch directory. Do not use network/synchronized
mounts. The checks do not defeat hostile concurrent replacement; uncertain
exclusive use blocks execution. Program inventories remember ancestor and main
database identity/permissions to reject observed replacements within each process.

If `.scratch` is absent, review ancestors and free space at the clone root first,
then create only that directory; otherwise skip mkdir after inspecting it:

```sh
mkdir -m 700 .scratch
```

Require at least **10 MiB available** (Available >=10240 in 1-KiB blocks):

```sh
df -k .scratch
```

Only after absence, ownership, locality, locking and free-space gates pass:

```sh
mkdir -m 700 .scratch/g030
ls -ld .scratch .scratch/g030
ls -la .scratch/g030
```

No `mkdir -p`. Require successful mode-700 creation and an empty ordinary owned
non-symlink directory. Only `locks.db`, `locks.db-journal`, `locks.db-wal`,
`locks.db-shm` may ever appear; each must be current-user-owned, ordinary regular,
non-symlink, single-linked and **<1 MiB**. Even dangling symlinks block the run.
No deletion, extension loading, ATTACH, checkpoint, byte edits or sidecar tampering
occurs in the executable. The parent reserves a new database with exclusive
creation, initializes it, and closes it. Before each child opens `mode=rw`, only
that previously created owned database is permitted. During transactions an
allowed journal may exist: absence of a journal is **not** required then.

### Fixed experiment and immediate status

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/030/lesson.py experiment
printf 'exit=%s\n' "$?"
```

The two Python processes follow a fixed schedule. After the reader releases its lock, the writer retries the same COMMIT once. No step depends on sleeps or an open-ended retry loop. Each step is issued only after the exact previous acknowledgment. Native
`select` plus bounded `os.read` avoids blocking buffered pipe reads; records and
command counts are finite. Step deadlines are at most 60 seconds, total bound
300 seconds, with ten seconds reserved from scheduled steps for shutdown.
Each child's fixed statements verify results before acknowledging. Parent prints
actual records, verifies role/PID/ack and waits for child exit statuses before its
independent read-only reopen. Inspect **all actual results**, not just status.

Cursors close in `finally`; open transactions roll back before connection close.
On failure the parent attempts bounded quit/rollback/close and waits for both
owned children. An unresponsive child is terminated only as failed-run containment
(with kill fallback), never as a crash-recovery experiment or acceptance evidence.
Such a run is blocked: preserve artifacts for review. No persistent background
process is intended. If termination cannot be established, stop without cleanup.

### Postflight inventory and conditional cleanup command inventory

```sh
ls -la .scratch/g030
```

After successful close and independent reopen, require only owned `locks.db`,
<1 MiB. Unexpected companions after clean closure require investigation, not
acceptance. Confirm the parent and **both reported child PIDs** have terminated;
review close paths and statuses. Use a reviewed native open-handle inspector on
each exact existing file if available; record its visibility limits. Any uncertain
holder blocks cleanup. Inventory again and individually prove each present file
belongs to this run, is owned, regular, non-symlink, single-linked and <1 MiB.

These are conditional individual commands, **not an unconditional script**.
Skip absent companions. Unexpected files or uncertain ownership/handles block
removal. Never remove a live journal, WAL or SHM; no glob or recursive deletion.

```sh
rm -- .scratch/g030/locks.db-journal
rm -- .scratch/g030/locks.db-wal
rm -- .scratch/g030/locks.db-shm
rm -- .scratch/g030/locks.db
ls -la .scratch/g030
rmdir .scratch/g030
ls -la .scratch
```

Run `rmdir` only after proving emptiness; leave `.scratch` itself alone. Record
cleanup separately. A failure does not authorize clearing artifacts and retrying.

## Source-backed interpretation, not physical lock measurement

[Rollback locking](https://www.sqlite.org/lockingv3.html) describes SHARED readers,
one RESERVED future writer compatible with existing/new SHARED readers, PENDING
which blocks new readers while existing readers drain, and EXCLUSIVE excluding
other locks. The pager does not separately track the transient PENDING state.
[Transaction modes](https://www.sqlite.org/lang_transaction.html) explain why
DEFERRED BEGIN alone does not establish the reader, IMMEDIATE reserves writing,
and EXCLUSIVE also excludes readers in DELETE (unlike WAL). Step 6 illustrates
reader-delayed commit, not inability to perform the small UPDATE. Its failed
COMMIT leaves the transaction active; step 8 is the **single scheduled retry**
after verified reader release. Unexpected earlier cache-spill contention stops
the tiny fixture; do not enlarge or tune it to force a result.

The [atomic-commit account](https://www.sqlite.org/atomiccommit.html) supplies the
rollback-journal contract, not evidence that this lesson inspected journal bytes,
OS lock bytes, PENDING directly, fairness, physical flushes, crash recovery or
network-filesystem behavior. Final clean reopen proves only the committed `2`
survives these clean closes on the observed runtime/filesystem.

## Actual evidence and independent acceptance

Observed independently on 2026-11-17 after exact source review and preservation
of predictions. Runtime Python 3.12.7 / SQLite 3.43.2, runtime status 0 with empty
stderr. The experiment used separate parent, A and B processes; all twelve
acknowledgments arrived in the specified order. Parent and both children exited
0. SQLite errors were captured in actual JSON results; stderr contained only
bounded file inventories.

| Steps | Actual observation |
|---|---|
| Init / ready | Three actual journal-mode results were `delete`; A and B had distinct process IDs |
| 1–4 | A reserved writing; B BEGIN returned BUSY with transaction false; after A rollback B committed and read `1` |
| 5–6 | A read `1` inside its transaction; B updated to `2`, but COMMIT returned BUSY with B transaction still true |
| 7–8 | A released the reader; the same B transaction committed on the one scheduled retry and read `2` |
| 9–12 | A EXCLUSIVE blocked B SELECT, with no row; after A rollback B read `2` |
| Shutdown / reopen | Both quit-closed acknowledgments and exit 0 were observed before the parent independently reopened read-only and read `2` |
| Resources | A 4616-byte rollback journal was observed during the open write transaction; it was never opened or removed manually. After closure only the owned 8192-byte database remained |
| Cleanup | Reviewed close/wait lifecycle and supplementary native holder inspection established no owned live handles; removed the owned database and then the empty `.scratch/g030` directory; the `.scratch` root remained empty |

The three expected failures at steps 2, 6 and 10 were `OperationalError`, code
`5`, name `SQLITE_BUSY`, message `database is locked`, at execute (includes
prepare). Their transaction states were respectively false, true, false. Full
SQL, cursor metadata, actual rows and state transitions matched the independent
predictions; no SQL or source correction was needed. Runtime PIDs are recorded
per run, not portable expected constants. Journal size/presence is an observation,
not a stable timing or allocation requirement.

Official rollback-locking, transaction and atomic-commit sources were consulted
2026-11-17; the basic contracts used here apply to SQLite 3.43.2. Cross-process
behavior is verified for this local runtime/filesystem. OS lock bytes, physical
flush behavior, crash recovery and network filesystems were not tested. Failure
shutdown paths were source-reviewed, not exercised by fault injection. Host JSON,
exception handling, transaction policy and process statuses are binding behavior;
CLI-specific evidence remains unverified. Complete the reviewed cleanup before
continuing to [WAL snapshots and checkpoints](../031/README.md).

Course chapter · [Persistence, locking and WAL](../../course/11-persistence-locking-and-wal.md)
