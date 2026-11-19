# Consistent backup and independent reopen

A completed backup is an independent snapshot. Change the source after the
copy closes, then reopen each separately to see that independence. A failed
destination open must also leave both existing databases unchanged.

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.** Read the [runtime and resource requirements](../../goals/CONVENTIONS.md),
prerequisites [Persistence, pages and the pager boundary](../029/README.md), [WAL snapshots and checkpoint boundaries](../031/README.md),
[Prepared statement and native API lifetime](../038/README.md) and [Integrity checks and PRAGMA scope](../041/README.md), and every line of
[lesson.py](lesson.py). This is a small fixed Python backup experiment, not a
backup utility. Original CLI startup, `.backup`, formatting, diagnostics and
statuses remain **unverified**; no raw file copy substitutes for the backup API.

## Initial predictions — preserve before execution

Use an existing reviewed direct Python **3.11+** executable with standard-library
sqlite3 and linked SQLite **>=3.43.2**. Target host is Python **3.12.7** / SQLite
**3.43.2**; record the actual runtime rather than assuming it. The only fixture
is `tokens(id INTEGER PRIMARY KEY,label TEXT)` with `(1,'oak')`, then `(2,'elm')`.

The table records predictions; [observed results](#interpretation-actual-evidence-and-stop) appear separately below.

| Selector / phase | Prediction | Host status |
| --- | --- | --- |
| runtime | Imported Python/SQLite metadata only; no filesystem preflight, connection or SQL | 0 |
| baseline source | `PRAGMA journal_mode=DELETE` returns `[('delete',)]`; CREATE and INSERT 1 oak have no result metadata | 0 on complete baseline |
| baseline backup | Separate source/destination connections; pages=1; finite actual callback records; only OK/DONE, final DONE and normal return | same |
| baseline after closing both | Independently reopen copy `mode=ro`: rows `[(1, 'oak')]`; integrity `[('ok',)]`; close | 0 |
| variation | Owned source `mode=rw`: insert 2 elm and close; separate readonly source gives `[(1, 'oak'), (2, 'elm')]`; separate readonly copy still `[(1, 'oak')]`; close each | 0 |
| boundary destination open | Absent `missing` stays absent; `OperationalError`, primary code 14, `SQLITE_CANTOPEN`; backup never called | 1 only after readbacks |
| boundary preservation | New separate readonly source/copy connections return the variation's unchanged rows | included in 1 |
| resource inventory / independent reviewer reopen / cleanup | Exact owned files only, <1 MiB each; all handles closed before conditional cleanup | operator review |

Expected columns are `('journal_mode',)`, `('id', 'label')` and
`('integrity_check',)` respectively. Actual full `cursor.description`, derived
columns and fetched rows are printed and checked. DDL/INSERT have description
`None`, no result set and no fetch, not an empty SELECT. Each cursor closes in
`finally` before the next operation; every successfully opened connection closes
in `finally`, including unexpected destination-open success. No `executescript`.
All connections use `timeout=0, isolation_level=None`; no active transaction or
cursor is carried into backup. Individual statements complete their implicit
transactions; no explicit BEGIN is added.

Actual exception class, SQLite code/name/message, phase and current SQL are
reported. Boundary predicts a destination-**open** failure, not a backup-step
failure; message wording is recorded, not fixed (typically `unable to open
database file`). Unexpected success closes that connection and stops without
backup or preservation SQL. Wrong error, gate, metadata, rows or artifact means
status **2** and no further experiment. Expected caught boundary failure still
requires both successful preservation readbacks before host status **1**.
Runtime/baseline/variation success is **0**. These are host policies, not CLI
statuses or independent acceptance. Boundary stderr is intentionally nonempty.

## Source review and documentary lifecycle

Python's [Connection.backup documentation](https://docs.python.org/3.12/library/sqlite3.html#sqlite3.Connection.backup)
defines `pages`, progress arguments `(status, remaining, total)` and `sleep`.
The script records actual callback tuples; it does not predict page counts,
file sizes, elapsed time or number of callbacks. Each call uses `pages=1` and
`sleep=0`. BUSY or LOCKED immediately raises; no retry or sleep is allowed.
Only OK (0) and DONE (101) are accepted, with at most 256 steps: if callback
256 is not DONE it raises before another step. Unexpected status also raises.

The version-matched [CPython v3.12.7 connection.c, around lines 1923–1967](https://raw.githubusercontent.com/python/cpython/v3.12.7/Modules/_sqlite/connection.c)
is the implementation detail to check: the backup loop calls the progress callback after
step; a callback exception goes directly to `sqlite3_backup_finish(bck_handle)`
and returns the exception rather than continuing the loop. On the normal path,
finish is called and its return checked before normal Python return. Thus
final callback DONE **and normal return** matter; DONE alone is not the whole
release/error contract. That exact CPython source was independently reviewed on 2026-11-17; its
lifecycle mapping is source evidence, not direct native-call instrumentation. On a
different Python build, review the corresponding implementation before relying
on the callback-abort bound; a metadata minimum alone does not establish it.

Documentary native mapping from the [backup overview](https://www.sqlite.org/backup.html)
and [init/step/finish contract](https://www.sqlite.org/c3ref/backup_finish.html):

| Native lifecycle | Documentary meaning; not a direct C trace |
| --- | --- |
| `sqlite3_backup_init` | Acquire a backup handle for distinct source/destination connections; failure supplies no usable backup handle |
| `sqlite3_backup_step` | Transfer up to the specified pages; OK means more work, DONE means complete; BUSY/LOCKED are not completion |
| `sqlite3_backup_finish` | Release an acquired handle after completion or abandonment; check its result before calling the normal path successful |

Python exposes connection objects and `backup`, **not direct C pointers** or
native call counts. Neither the prepared-statement study's pointer table nor this Python return
establishes an observed C trace. The official SQLite and Python references were accessed and independently
reviewed on **2026-11-17** for the observed runtime; live docs can describe newer
releases.

## Replay procedure and operator responsibilities

Work from the standalone clone root. No installation, private database, personal
startup file or surrounding workspace is required. Follow the
[shared interpreter discovery](../../goals/CONVENTIONS.md#host-binding-fallback):

```sh
command -v python3
```

Review a direct existing executable, not an alias, function, shim or wrapper;
resolve to the actual interpreter or stop. Replace this placeholder with its
reviewed absolute executable path:

```sh
PYTHON_BIN='/absolute/path/to/reviewed/python3'
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/042/lesson.py runtime
printf 'exit=%s\n' "$?"
```

`env -i` clears environment; `-I -S -B` isolates imports, omits site initialization
and suppresses bytecode writes. This trusts the interpreter and standard library;
it is not an OS sandbox. The runtime selector opens no database and inspects no
lesson directories. Stop on any runtime/import/version gate failure.

### Resource gate BEFORE mkdir or database opens

Apply the [owned-file protocol](../../goals/CONVENTIONS.md#owned-file-protocol).
The operator must inspect every literal path component and ancestor, including the
clone root and `.scratch` if present, using individual native metadata checks
such as `ls -ld`. Reject symlinks, including in the lexical route to cwd, and
unexpected ownership. Require ordinary directories: ancestors root- or
current-user-owned; clone root, `.scratch` and the scratch subdirectory current-user-owned. Reject
world-write except root-owned sticky temporary ancestors. Existing trusted
775 ancestors are allowed only after reviewing group access and exclusive use;
**do not chmod/chown existing directories** to pass a gate. Program lstat checks
supplement but cannot prove lexical-route safety or prevent hostile replacement.

Establish exclusive use, supported locks and a **local** filesystem, not a
network, synchronized or shared mount. No other processes/users may access the
scratch files. Metadata and `df` do not prove locality or locking correctness.
Reject pre-existing `.scratch/g042`, even empty; do not reuse, clear, rename or
substitute a path. The program cannot prove creation history. If `.scratch` is
absent, inspect ancestors and available root space first, then only:

```sh
mkdir -m 700 .scratch
```

Skip that line for an existing, reviewed owned ordinary `.scratch`. Check at
least **10 MiB** available (Available >=10240 in 1-KiB blocks); the operator maintains
this resource gate throughout the run:

```sh
df -k .scratch
```

Only after all gates and proven absence:

```sh
mkdir -m 700 .scratch/g042
ls -ld .scratch .scratch/g042
ls -la .scratch/g042
```

Require newly created mode 700, owned ordinary empty directory. No `mkdir -p`.
The lesson never creates directories. Baseline rejects every existing entry,
including databases, companions and `missing`. Initial opens create only absent
owned `source.db` and `copy.db` paths. Later opens use URI `mode=rw` or `mode=ro`
to avoid unintended creation. Boundary alone attempts creation under the absent
`missing` directory; SQLite must not create that directory.

Every SQL selector checks ancestors and the exact inventory before proceeding.
Only `source.db`, `copy.db` and each basename's `-journal`, `-wal`, `-shm` are
recognized. Every present entry must be current-user-owned, ordinary regular,
non-symlink, single-linked and **<1 MiB**. At closed transitions this DELETE-mode
experiment requires exactly both main files (only source during baseline setup);
companions after clean closure block progress rather than being deleted. Any
unexpected name/type/owner/size, including a dangling symlink or `missing`, blocks.
Names and sizes may print; no private absolute paths or timings are printed.
Checks assume exclusive use, not an adversarial race-safe filesystem sandbox.

### Ordered selectors and independent review

Review exact source **before** SQL. Do not use `set -e`; preserve stdout, stderr
and each immediate status separately without redirecting into unowned files.
Run baseline and independently verify it before variation; run and verify
variation before boundary. The operator must enforce this order; separate processes store
no acceptance gate state. Never retry over leftovers after failure.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/042/lesson.py baseline
printf 'exit=%s\n' "$?"
```

Both backup connections close before the script independently reopens copy
readonly for ordered rows and integrity_check. The operator must additionally review
inventory and independently reopen that completed owned copy readonly, using a
separately reviewed bounded host invocation, compare `[(1, 'oak')]` and
`[('ok',)]` with actual metadata, and explicitly close cursor/connection. Merely
trusting script assertions or backup success text is insufficient. Do not open
unknown files or use the unverified CLI for this check.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/042/lesson.py variation
printf 'exit=%s\n' "$?"
```

Insertion closes before separate source and copy readonly readbacks. This shows
snapshot independence, not continual synchronization.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/042/lesson.py boundary
printf 'exit=%s\n' "$?"
ls -la .scratch/g042
```

Expect status 1 only with actual CANTOPEN 14 at destination open, no backup call,
missing directory still absent and successful unchanged source/copy readbacks.
Stop on any discrepancy; do not retry into another directory.

### Closed-handle proof and conditional exact cleanup

The operator must prove all owned invocations terminated and every connection/cursor
closed, including independent reviewer handles and error paths. Supplement
source review and termination with a reviewed native holder inspector, e.g.
`lsof` on each exact existing filename, recording visibility/permission limits.
If holders cannot be ruled out, stop without cleanup. Never delete a live journal,
WAL or SHM file. Inspect the complete directory again:

```sh
ls -la .scratch/g042
```

Reconfirm each present file belongs to this run, is owned regular non-symlink,
single-linked and <1 MiB. Any unexpected entry or unexplained companion blocks
cleanup pending review. These exact specification commands are a **conditional
inventory, not an unconditional script**. Run only applicable individual lines;
skip absent companions. The lesson performs no deletion.

```sh
rm -- .scratch/g042/source.db-journal
rm -- .scratch/g042/source.db-wal
rm -- .scratch/g042/source.db-shm
rm -- .scratch/g042/source.db
rm -- .scratch/g042/copy.db-journal
rm -- .scratch/g042/copy.db-wal
rm -- .scratch/g042/copy.db-shm
rm -- .scratch/g042/copy.db
rmdir .scratch/g042
```

Run `rmdir` only after a fresh inventory proves emptiness; record post-cleanup
`ls -la .scratch`. Leave `.scratch` itself alone. No globs, recursive sweep,
automatic cleanup or deletion of `missing` is authorized.

## Interpretation, actual evidence and stop

The [WAL contract](https://www.sqlite.org/wal.html) explains why a live main
file alone may omit committed state still in its WAL. Arbitrarily copying that
main file is not a consistent backup method. This experiment uses engine-mediated
backup in DELETE mode; it does not enable WAL, introduce concurrency or test
checkpoint behavior. The copy's unchanged rows after a source insertion show
an independent snapshot, not replication or continual synchronization. Clean
close and reopen plus `integrity_check` do not prove crash/power-loss durability,
physical flush honesty, completeness of application invariants or production
backup safety. No extension, ATTACH, network, temp-work experiment, repair,
crash injection, real database or raw file-copy action belongs here.

Observed independently on **2026-11-17**, after final source review and
preserved predictions. Actual evidence is recorded separately below.

| Actual evidence | Observed result |
| --- | --- |
| Runtime | Python 3.12.7 / linked SQLite 3.43.2; status 0, empty stderr |
| Baseline | Selected mode `[('delete',)]`; backup callbacks `(0, 1, 2)` then `(101, 0, 2)`; normal return; both connections closed before copy reopen |
| Closed copy and additional independent reviewer reopen | Both returned `[(1, 'oak')]` and integrity `[('ok',)]` with the expected columns; baseline status 0, empty stderr |
| Variation | Source `[(1, 'oak'), (2, 'elm')]`; copy `[(1, 'oak')]`; status 0, empty stderr |
| Boundary | Destination-open `OperationalError`, code 14, `SQLITE_CANTOPEN`, message `unable to open database file`; backup not called; unchanged source/copy readbacks; final status 1 |
| Owned resources | New mode-700 owned scratch directory on a supported local filesystem; more than 10 MiB free; source and completed copy each 8192 bytes |
| Cleanup | All owned invocations terminated; reviewed explicit closure; exact-file holder check reported no holders; both main files removed individually, then the empty owned scratch directory |

Actual SELECT columns were `('id', 'label')`, integrity columns
`('integrity_check',)`, and the mode assignment returned `('journal_mode',)`.
Full descriptions contained the name followed by six `None` fields. CREATE and
INSERT had no result metadata and were not fetched. Page counts and file sizes
above are observations of this runtime, not required constants for other builds.

The additional reviewer reopen used a fresh isolated Python process and only
the owned copy's `mode=ro` URI, ordered SELECT and integrity check, with explicit
cursor and connection closure. It left both file hashes unchanged. After the
source insertion, the copy's byte hash was still unchanged. After the failed
destination open, both files' hashes and rows matched the variation; `missing`
remained absent. These state checks support the snapshot and failure-preservation
conclusions independently of the program's assertions.

Closed-transition inventories contained only the two owned regular, single-link
main files, with no residual journal/WAL/SHM or unexpected entries. The holder
check supplements source-reviewed closure and process completion; it is not a
claim of unrestricted system-wide visibility. Cleanup restored the complete
132-file/hash repository inventory and left `.scratch` empty. No existing file
or directory was reused or removed. All corrected pre-execution predictions
matched without a retry.

**Original CLI-specific criteria remain unverified.** This accepted fallback
establishes the bounded engine-mediated copy, independent reopen, later source
change and failed-destination preservation. It does not establish concurrent
backup, crash recovery, production backup safety or a directly instrumented
native API trace. **Stop after the verified cleanup.**

Next: [VACUUM as a bounded database rewrite](../043/README.md). You can also continue directly to [literal-memory attachment](../044/README.md).

Course chapter · [Integrity, backup and VACUUM](../../course/15-integrity-backup-and-vacuum.md)
