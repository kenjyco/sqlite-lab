# WAL snapshots and checkpoint boundaries

A WAL reader keeps its snapshot even after another connection commits. A new
reader can see that commit before a checkpoint completes. This fixed two-process
experiment separates snapshot visibility, checkpoint progress and writer contention.

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.** Original CLI startup, formatting, diagnostics and
process statuses remain unverified. Read the [shared runtime and resource requirements](../../goals/CONVENTIONS.md), prerequisite
[Rollback-journal locking and transaction modes](../030/README.md), and every line of [lesson.py](lesson.py) before execution.
The separately authorized host trace checks extended error metadata directly;
code 517 is **not** inferred from CLI text. Only this lesson's new toy files qualify.

## Predictions — preserve BEFORE execution

New `.scratch/g031/snap.db` contains `counter(n INTEGER)`, initially one row `0`.
The parent initializes and closes before two distinct finite child processes A/B.
Each child opens one connection with `timeout=0`, `isolation_level=None`, and
accepts only its own ordered fixed steps or quit. Never invoke A/B manually.
Every SQL statement below is an individual `execute`, not `executescript`.

The table records predictions; [observed results](#actual-evidence-and-stop) appear separately below.

| Phase / step | Exact SQL | Prediction / acknowledgment |
|---|---|---|
| runtime | None | Python >=3.11, linked SQLite >=3.43.2; metadata only; status 0 |
| Parent init | `PRAGMA journal_mode=WAL; CREATE TABLE counter(n INTEGER); INSERT INTO counter VALUES(0);` | Actual mode `wal` required; no explicit transaction; close before children |
| A then B ready | Each: `PRAGMA journal_mode; PRAGMA wal_autocheckpoint=0;` | `wal`, then `0`; transaction false; distinct PID and `session-ready` each |
| 1 A | `BEGIN; SELECT n FROM counter;` | Row `0`, transaction true; snapshot established by SELECT; `A-snapshot` |
| 2 B | `BEGIN IMMEDIATE; UPDATE counter SET n=1; COMMIT; SELECT n FROM counter;` | Success while A reads; states true/true/false/false; row `1`; `B-committed` |
| 3 A | `SELECT n FROM counter;` | Old row `0`, transaction true; `A-old` |
| 4 B | `PRAGMA wal_checkpoint(FULL);` | One tuple `(1, log, checkpointed)`; actual nonnegative frame counts, checkpointed <= log; transaction false; `B-checkpoint-tried` |
| 5 A | `UPDATE counter SET n=2;` | OperationalError **517 SQLITE_BUSY_SNAPSHOT**; no row; transaction **stays true**; `A-promotion-tried` |
| 6 A | `ROLLBACK; BEGIN; SELECT n FROM counter; COMMIT;` | States false/true/true/false; new snapshot reads `1`; `A-new` |
| 7 B | `PRAGMA wal_checkpoint(FULL);` | `(0, log, checkpointed)` with equal nonnegative counts; transaction false; `B-checkpoint-done` |
| 8 A | `BEGIN IMMEDIATE;` | Success, transaction true; `A-writer` |
| 9 B | `BEGIN IMMEDIATE;` | OperationalError **5 SQLITE_BUSY**; no row; transaction **false**; `B-writer-tried` |
| 10 A | `ROLLBACK;` | Transaction false; `A-released` |
| 11 B | `BEGIN IMMEDIATE; ROLLBACK;` | Success after release; states true/false; `B-released` |
| Quit | No scheduled SQL | Each closes then `quit-closed`; wait for both actual exit statuses 0 |
| Fresh parent reopen | URI `mode=ro`; `SELECT n FROM counter;` | Only after both children exited 0: row `1`, transaction false; close |
| Postflight / cleanup | No SQL | Inventory allowed owned main/companions; prove no holders before targeted cleanup |

JSON rows are lists, e.g. `[[0]]`, `[[1]]`, `[["wal"]]` or `[[0, log, checkpointed]]`.
Columns are `journal_mode`, `wal_autocheckpoint`, `busy/log/checkpointed`, or `n`.
Successful nonqueries have null columns/rows: no result set, not a SQL NULL row.
Every actual statement prints SQL, phase, columns, rows, error, `in_transaction`,
role and PID. The two expected errors must be at `execute (includes prepare)`,
with exact class/code/name above and null columns/rows. Record actual messages;
wording is not an acceptance constant. Step 4's busy result is a **result row**,
not one of those exceptions. No exact frame count or sidecar presence is assumed.

Unexpected mode, error, value, success at an expected error, acknowledgment,
EOF, artifact or deadline stops dispatch. Require WAL or park: no emulation,
extra retry/checkpoint SQL, synchronous-OFF setting, extensions or external DBs.
Expected caught host errors do not imply nonzero process exit. Status 0 means
scripted checks completed, **not independent acceptance**; status 2 means stop.

## Portable reproduction — future authorized procedure

From standalone clone root, follow [runtime discovery](../../goals/CONVENTIONS.md#host-binding-fallback)
for a reviewed existing direct interpreter and ordinary shell variable
`PYTHON_BIN`. No installation or silent substitution. Do not use `set -e`.
Preserve stdout, stderr and immediate status separately; do not redirect to
unowned files. First run only the metadata selector:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/031/lesson.py runtime
printf 'exit=%s\n' "$?"
```

This opens no database and performs no filesystem preflight. `env -i` clears
environment; `-I -S -B` isolates imports, omits site initialization and bytecode
writes, not a sandbox. Children use the same reviewed `sys.executable -I -S -B`
and inherit that cleared environment. Interpreter/standard library are trusted.

### Owned-directory gate

Apply the [owned-file protocol](../../goals/CONVENTIONS.md#owned-file-protocol)
and [the rollback-locking lesson’s ancestor and exclusive-use checks](../030/README.md#owned-directory-gate-before-mkdir-or-execution),
substituting only `g031` and `snap.db`. Reject pre-existing `.scratch/g031`, even
empty; no reuse, clearing, renaming or alternative path. Creation history is an
operator gate: the program can verify emptiness, not prove prior nonexistence.
Before mkdir, inspect every literal route component/ancestor with individual
native `ls -ld` checks. Reject symlinks and unexpected ownership; ancestors must
be root/current-user-owned, and the checkout root, `.scratch` and `.scratch/g031` must belong to the current user.
No world-write except root-owned sticky ancestors. Review group access and
exclusive use; never chmod/chown ancestors to pass. Establish supported **local**
locking and no other users/jobs; network/synchronized mounts are not suitable.
Mode checks do not defend against hostile replacement or prove filesystem type.

If `.scratch` is absent, first review its ancestors and root free space, then:

```sh
mkdir -m 700 .scratch
```

Otherwise inspect it and skip that mkdir. Require Available >=10240 KiB:

```sh
df -k .scratch
```

Only after absence, ownership, locality, locking, exclusive-use and space gates:

```sh
mkdir -m 700 .scratch/g031
ls -ld .scratch .scratch/g031
ls -la .scratch/g031
```

Require successful creation, mode 700 and empty ordinary non-symlink directory;
no `mkdir -p`. Parent exclusively creates `snap.db` with `O_EXCL|O_NOFOLLOW`.
Only `snap.db`, `snap.db-journal`, `snap.db-wal`, `snap.db-shm` may appear, each
current-user-owned, regular, non-symlink, single-linked and **<1 MiB**. Need
>=10 MiB available throughout. Inventories print actual names/sizes and check
ancestor/main-database identity and permissions within each process. Unexpected
files, including dangling symlinks, block execution. No file is removed by code.

WAL/SHM may exist at initialization close, while children are live, or after a
read-only WAL reopen. Opening read-only does **not** guarantee no companion
creation. The source requires database-only just after exclusive file creation,
not between child starts/steps or after final reopen. Record actual inventories;
never treat expected sidecar absence as a gate or delete live companions.

### Fixed experiment

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/031/lesson.py experiment
printf 'exit=%s\n' "$?"
```

The [general concurrency protocol](../../goals/CONVENTIONS.md#concurrency-protocol) describes the unverified CLI schedule. The fixed Python schedule below requires the
exact previous acknowledgment before dispatch, <=60 seconds per step, 300-second
scheduled total with shutdown reserve, finite `select`/`os.read` lines/records.
No sleeps, races, generic commands or open-ended retries. Children validate their
actual results before acknowledgment; parent prints actual records and verifies
role/PID, result count and acknowledgment. Both zero exit statuses are printed
before its fresh read-only reopen. Review all results, not just final status.

Cursors close in `finally`; active transactions roll back and connections close.
On failure, bounded quit/close/wait drains both children; termination/kill is a
safety-only fallback, not a crash experiment. Preserve artifacts on failure.
Any unconfirmed termination blocks cleanup and acceptance; resolve both owned
PIDs through the operator's authorized containment procedure before proceeding.
Shutdown-path source review is not evidence of fault-injection execution.

### Postflight and conditional targeted cleanup

```sh
ls -la .scratch/g031
```

Prove parent and both reported child PIDs terminated and every owning connection
closed, including final parent reopen. Review close/wait paths and statuses;
use a reviewed native holder inspector for each exact existing file when
available, recording visibility limits. Uncertain holders block cleanup. All
companions remain until **all** owning connections close. Never copy a live main
file alone as a backup. Allowed companions after read-only reopen are inventoried,
not assumed absent. Reconfirm each present file belongs to this run, ordinary,
owned, non-symlink, single-linked and <1 MiB; any unexplained artifact blocks.

The following are an inventory of **conditional individual commands**, not an
unconditional script. Skip absent companions. No globs or recursive deletion;
never remove live WAL/SHM/journal. Failure does not authorize clearing and retry.

```sh
rm -- .scratch/g031/snap.db-journal
rm -- .scratch/g031/snap.db-wal
rm -- .scratch/g031/snap.db-shm
rm -- .scratch/g031/snap.db
ls -la .scratch/g031
rmdir .scratch/g031
ls -la .scratch
```

Run `rmdir` only after proving emptiness; leave `.scratch` itself alone. Record
cleanup independently, only after successful reviewed lifecycle/handle proof.

## Source-backed interpretation and limits

[Official WAL](https://www.sqlite.org/wal.html) describes reader/writer overlap,
reader end marks and checkpoint progress. A holds its old snapshot while B
commits `1`; checkpoint inability to finish does not undo that commit or prevent
a **new** reader from seeing it. Step 6's new transaction reads `1` before the
second FULL checkpoint. Checkpointing moves committed WAL content to the main
file; it does not refresh an existing reader's snapshot.
[Isolation](https://www.sqlite.org/isolation.html) explains that promoting A's
stale snapshot would fork history: step 5 requires actual host metadata 517,
not ordinary writer contention. Step 9 is instead primary BUSY with no begun
transaction because A already owns the single writer slot. WAL does not allow
two writers. [Transaction modes](https://www.sqlite.org/lang_transaction.html)
state EXCLUSIVE and IMMEDIATE have the same locking effect in WAL; this is a
documented contrast with rollback-journal locking, **not an extra executable experiment**.
[Checkpoint PRAGMA](https://www.sqlite.org/pragma.html#pragma_wal_checkpoint)
defines FULL and its busy/log/checkpointed result; automatic checkpoints are
disabled on both child connections so the two scheduled attempts are explicit.

These official live references may describe newer releases. WAL dates to 3.7.0;
this lesson gates on >=3.43.2 and supported shared-memory/locking, not a claim
that every historical build works. The operator must verify version applicability and
source access independently. Clean final reopen proves surviving committed `1`
across these clean closes only: no physical flush, crash recovery, power-loss,
network-filesystem, fairness or timing guarantee follows.

## Actual evidence and stop

Observed independently on 2026-11-17 after full source review and preservation
of predictions. The predictions above remain separate from these observations.
Python was
3.12.7 with SQLite 3.43.2; runtime status 0 with empty stderr. Experiment status
0 included two distinct child processes, eleven ordered acknowledgments, both
quit-closed acknowledgments and both waited exit statuses 0. Actual SQLite
errors were JSON records; stderr contained only bounded file inventories.

| Check | Actual independent observation |
|---|---|
| Initialization / ready | Actual `wal` at initialization and both ready checks; both auto-checkpoint results `0` |
| Steps 1–3 | A read `0`, B committed/read `1`, A still read `0` in its old transaction |
| Step 4 | FULL checkpoint returned `[[1, 1, 0]]`: blocked completion, one log frame and zero checkpointed |
| Step 5 | A UPDATE failed at execute with `OperationalError`, code `517`, `SQLITE_BUSY_SNAPSHOT`, message `database is locked`; transaction remained true |
| Steps 6–7 | A ended its old transaction, read `1` in a new one and committed; only then FULL returned `[[0, 1, 1]]` |
| Steps 8–11 | A reserved the writer; B BEGIN failed with `OperationalError`, code `5`, `SQLITE_BUSY`, message `database is locked`, transaction false; after A rollback B began/rolled back successfully |
| Shutdown / fresh reopen | Both children closed and exited before the parent independently reopened read-only and read `1`, then closed |
| Files / cleanup | Live WAL reached 4152 bytes and SHM 32768 bytes; final read-only reopen left main 8192, WAL 0, SHM 32768 bytes. After all handles ended, each exact owned file was removed and the empty owned scratch directory removed; scratch root empty |

All cursor columns, rows, exception phases, transaction states and acknowledgments
matched the independent predictions. Distinct process IDs were verified per run;
they are not portable expected constants. Frame counts and file sizes above are
observations, not requirements for another build. Source close/wait paths,
actual termination and supplementary native holder inspection supported cleanup;
no live companion was removed. No source or SQL correction was needed.

Official WAL, isolation, transaction and checkpoint sources were consulted
2026-11-17. The basic snapshot, error and checkpoint contracts apply to 3.43.2.
Acknowledged calls execute in sequence; this does not validate overlapping
checkpoint/write races or assert that this target includes later SQLite fixes.
The two checkpoints demonstrate progress separately from visibility: A's new
read saw committed `1` before the completed checkpoint. Failure shutdown paths
were source-reviewed, not fault-injected. Original CLI behavior and physical
crash/power-loss durability remain unverified. Complete the cleanup checks before leaving this experiment.

Next: [Indexes as access paths and constraints](../032/README.md).

Course chapter · [Persistence, locking and WAL](../../course/11-persistence-locking-and-wal.md)
