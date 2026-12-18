# VACUUM as a bounded database rewrite

Predict the 7-, 5- and 4-statement cases on paper. VACUUM execution remains parked.

Will rewriting a database preserve a surviving row's identity? Follow the
three hypothetical phases on one toy fixture. Predict what happens to the
explicit key, then decide which page counts would need to be measured.

**Documentary · VACUUM execution parked.** SQLite's source and maintenance
contract describe the predictions below. The phase outputs, counts, sizes,
timing, diagnostics and process statuses remain unobserved.

Use the guide’s [Documentation contracts](../../OPERATORS-GUIDE.md#documentation-contracts)
to record source access dates and version applicability as you work through the
case table on paper. Read the prerequisites
[Persistence, pages and the pager boundary](../029/README.md),
[Explicit transactions and statement errors](../017/README.md), and
[Integrity checks and PRAGMA scope](../041/README.md).
Their independent observations do not establish this operation's temporary-file
confinement or authorize reuse of their databases. Each future fixture must be
new and disposable.

## Concept: logical preservation versus physical rewriting

Deleting rows can leave reusable free pages inside a database rather than
returning that space to the filesystem. `page_count` describes database pages;
`freelist_count` describes unused pages on its freelist. Neither is a row count,
and neither fixes the physical layout of this small fixture in advance.

The documented VACUUM contract rebuilds a database into a temporary database,
then copies the rebuilt content back to the original. The temporary copy and
main database rollback journal can require **additional free space as large as
twice the original database size**. This is not an in-place deletion of a few
free pages. A smaller resulting file is not required for acceptance: page layout,
configuration and initial allocation matter, and this lesson promises no timing
or shrink ratio.

The surviving row has an explicit `id INTEGER PRIMARY KEY`, an alias of the
rowid in this ordinary rowid table. Its explicit identity is preserved by the
rewrite contract. VACUUM may change implicit rowids in tables without an
explicit INTEGER PRIMARY KEY; applications must not generalize this fixture's
identity prediction to those tables.

VACUUM cannot run inside an active transaction. Outstanding statements can
also prevent it, so a future run must finalize all prior cursors/statements and
exclude other connections before maintenance. Structural `integrity_check`
returning `ok` would be evidence about the checked structure, not every
application invariant or future write.

A successful rewrite is **not a backup, a secure physical-media erasure
guarantee, or proof of crash/power-loss safety**. Filesystem snapshots, prior
copies and storage hardware are outside the contract. No `VACUUM INTO`,
corruption injection, disk-full experiment or production maintenance workflow
is included.

## Why execution is parked

The historical prerequisite observations on 2026-11-17 used Python
**3.12.7** linked to a vendor SQLite **3.43.2** library. The course's native
memory verification uses SQLite **3.49.2** on Alpine Linux/ARM64. Both describe
specific environments. Confinement for maintenance depends on the exact build,
VFS and runtime state used for the future run.

In upstream 3.43.2 Unix source, `unixTempFileDir` tries the effective
`sqlite3_temp_directory` global first, then `SQLITE_TMPDIR`, `TMPDIR`,
`/var/tmp`, `/usr/tmp`, `/tmp` and the current directory, choosing a usable
directory. Upstream initialization defaults the global to NULL. VACUUM checks
autocommit and other active statements, reconstructs the B-tree in an internal
temporary attachment and copies it back. The attachment path passes the
connection's VFS name to URI parsing. In the usual Unix delete-on-close path,
SQLite can unlink a temporary filename while its descriptor remains open.
Compile-time alternatives and runtime configuration affect these paths. These source
facts explain the gate but do not prove the actual vendor library's native
Unix VFS behavior, current global-pointer state, or temporary-file containment.
A bounded matching-vendor-source lookup did not establish those facts; no
native VFS/global-pointer trace was provided.

Setting `SQLITE_TMPDIR`/`TMPDIR` alone is therefore insufficient. An empty temp
directory after a run is also insufficient: ephemeral, already-unlinked files
can escape an inventory. Existing memory and file observations do not prove
VACUUM confinement. Do not execute VACUUM to test whether this gate was safe.
No installation, raw C, `ctypes`, memory-pointer calls, VFS changes or forced
global assignment was used to bypass it. Those actions are not implicit
fallbacks for this documentary lesson.

### Future gate — not permission to execute now

A future run would require separate owner authorization naming the exact build
and confinement procedure. The actual runtime’s temporary-file selection and
containment would have to be established before any file or directory creation.
All of the following conditions would have to be met before any maintenance
database open or SQL.

- The actual build and native Unix VFS, with documented temporary-file selection
  and sufficient evidence that its global-directory state and all applicable
  selection paths confine temporary work to the owned directory. Upstream source
  alone is not a vendor-build match. No arbitrary fallback directory is allowed.
- Reviewed isolation under the [Runtime and startup gate](../../OPERATORS-GUIDE.md#runtime-and-startup-gate)
  before invoking the selected interface, even for version or help. The original
  CLI contract remains independently gated and a binding run cannot qualify it.
- A working directory at the supplied course root. Both the lexical and physical
  paths, their ancestors and `.scratch` if present would have to pass the
  [Owned file protocol](../../OPERATORS-GUIDE.md#owned-file-protocol), including
  ownership, symlink, permissions and ACL checks. The gate would require exclusive
  use, a local filesystem with supported locks and current-user-owned ordinary
  scratch directories. A permissions change would not be a way past the gate.
- A **new**, previously absent `.scratch/g043`, then its new empty `tmp`
  subdirectory, each created with mode 0700. The temp directory must stay
  owned, writable and stable throughout the run.
- At least **10 MiB** free throughout, with room for up to twice the original
  database size in extra work space. Each permitted database or companion must
  be a private, current-user-owned regular non-symlink file with a single link
  and a size strictly smaller than **1 MiB**. Unexpected growth, ownership,
  paths, permission failures or resource limits would stop the trial.
- The only named database paths would be `.scratch/g043/compact.db`,
  `.scratch/g043/compact.db-journal`, `.scratch/g043/compact.db-wal`, and
  `.scratch/g043/compact.db-shm`. Temporary work would be confined to the
  separately owned `tmp` location. Any unexpected residual would block cleanup
  pending review. The evidence would include inventories and recorded device and
  inode for the checked directories and each permitted database file or companion
  as it appeared, with identity rechecks before opens, reopens and cleanup.
- One connection at a time, with no active transaction or unfinalized
  cursor or statement before the variation. Each handle would have a defined
  point of closure.

A future authorized procedure would create `.scratch` only if absent and safe,
then `g043`, then `tmp`, as separate checked creations without `mkdir -p`.
A failed gate parks execution rather than substituting an in-memory database,
other path, larger fixture or different maintenance operation.

## Initial predictions — unexecuted, preserved separately from review

The three hypothetical phases contain **7 / 5 / 4 SQL statements**.
Baseline, variation and boundary are successive phases on the same newly owned
fixture, not three independent databases. These fences document future inputs;
they are **not instructions to run now**.

### Baseline — predicted free pages without an exact layout

```sql
PRAGMA journal_mode=DELETE;
CREATE TABLE fragments(id INTEGER PRIMARY KEY,data BLOB);
INSERT INTO fragments VALUES(1,zeroblob(8192)),(2,zeroblob(8192)),(3,zeroblob(8192));
DELETE FROM fragments WHERE id<>1;
SELECT id,length(data) FROM fragments ORDER BY id;
PRAGMA page_count;
PRAGMA freelist_count;
```

The journal-mode assignment would return `delete` and the SELECT would return
exactly `1|8192` in the original CLI's pipe presentation. CREATE, INSERT and
DELETE would yield no result set. The payloads would be zero-filled toy bytes.
Page and freelist counts and byte sizes would require measurement. A successful
CLI completion would have empty stderr and status 0. None of these results was
observed.

### Controlled variation — hypothetical rewrite and checks

```sql
VACUUM;
SELECT id,length(data) FROM fragments ORDER BY id;
PRAGMA integrity_check;
PRAGMA page_count;
PRAGMA freelist_count;
```

VACUUM would yield no result set. The SELECT would still return `1|8192` and
the integrity check would return `ok`. Comparing page and freelist counts with
baseline would require measurements after the rewrite. There is no prediction
for exact counts, size reduction or runtime. A successful CLI completion would
have empty stderr and status 0. The predicted row and integrity result do not
establish physical counts.

### Negative boundary — active transaction

```sql
BEGIN;
VACUUM;
ROLLBACK;
SELECT id,length(data) FROM fragments ORDER BY id;
```

The active transaction would cause the second statement to fail. This case
predicts primary engine code `SQLITE_ERROR` (1), with a diagnostic such as
`cannot VACUUM from within a transaction`. Exact wording and any wrapper class
remain unverified. The explicit ROLLBACK would then succeed and the SELECT would
still return `1|8192`.

The hypothetical CLI case assumes `.bail off` before the four SQL statements
so input would continue after the expected error. The dot command belongs to
the CLI and is outside the SQL statement count. The earlier error would still
lead to a nonzero final CLI status even if the last two statements succeeded.
Neither the actual diagnostic nor CLI status was observed. There is no host
exception-handling adaptation or observed host status for this study. Later
success would leave the VACUUM rejection unchanged.

## Per-case maintenance and evidence contract

This table describes only hypothetical behavior and the evidence a future
qualifying run would need. The gate remains unresolved.

| Case | Hypothetical operation | Logical effect predicted | Physical effect predicted | Evidence required in future | Future closure obligation |
| --- | --- | --- | --- | --- | --- |
| Baseline | DELETE journaling, table creation, inserts, deletion, and row and page checks | Only explicit id 1 would remain, with length 8192 | The database could retain reusable free pages. Exact counts and sizes are unknown. | Actual mode `delete`, row, page and freelist counts, complete output, diagnostics, status and owned-artifact inventory | Baseline statements would be finalized and handles closed. Only the owned fixture would carry forward. |
| Variation | VACUUM outside a transaction, followed by row, integrity and page checks | Id 1 and its 8192-byte payload length would survive. The integrity check would return `ok`. | A temporary database rewrite and journal work could change counts and layout. Shrinking is not required. | Actual row, `ok`, before and after counts, file and resource inventories, diagnostics, status and independently established confinement | All statements would be finalized and handles closed. The main and temp directories would be inspected without sweeping. |
| Boundary | BEGIN, rejected VACUUM, ROLLBACK and SELECT | The rewrite would be rejected and the rollback would leave the same row. | No successful rewrite would occur. The rejection would not establish zero filesystem activity. | Actual failing statement and phase, error category, code, message, continuation, final row and CLI status recorded separately | The rollback would finish and all handles would close. An uncertain lifecycle would block cleanup. |

## Actual state and documentary review

| Item | Actual status |
| --- | --- |
| Execution gate | **BLOCKED / PARKED**: actual vendor temporary-file selection, global state and native Unix VFS containment not established |
| Baseline | **NOT RUN** — no output, counts, sizes or status observed |
| Variation | **NOT RUN** — no rewrite, integrity result, physical comparison or runtime observed |
| Transaction boundary | **NOT RUN** — no diagnostic, surviving-state query or process status observed |
| Historical source review | Independently reviewed on 2026-11-17 for the maintenance and gating contract; execution remains parked |
| Runtime cleanup | **NOT NEEDED** — this documentary work created no database, temporary directory, sidecar, connection or runtime process |

Independent documentary review checked the exact inputs, logical predictions,
resource obligations and source basis for the unresolved containment gate. A
future execution review must compare actual observations independently and
cannot infer execution from these predictions. This is partial documentary
coverage, not observed VACUUM behavior.

## Conditional cleanup for a future authorized run

No cleanup is needed or authorized by this documentary-only work. In a future
qualifying run, all transactions would have to finish or roll back, all cursors
and statements would have to be finalized, and all connections closed before
cleanup. Every owned process would have to exit. A reviewed native inspector
would check exact paths for holders, accounting for visibility limits. The
review would record inventories of both `.scratch/g043` and its `tmp` before
any removal. Uncertain closure or ownership, a changed identity or an unexpected
entry would block cleanup. An unexpected residual in `tmp`, even one that
looks SQLite-generated, would require review. An empty `tmp` would not prove
confinement.

### Exact cleanup command inventory

The following lines document possible operations for that hypothetical run.
They are not instructions to execute. Each applicable file removal would be
considered individually, only for a present file proven to belong to that run.
The checks would require current-user ownership, regular non-symlink type,
private permissions, one link, size below 1 MiB and matching recorded device
and inode for the file and checked directories. Absent companions would be
skipped. A live or unexplained journal, WAL or SHM would block cleanup. Only
the literal `compact.db` stem and its listed companions would be eligible.
No substituted stem, recursive removal, globbing, temp-directory sweep or
unconditional script would be permitted.

```sh
rm -- .scratch/g043/compact.db-journal
rm -- .scratch/g043/compact.db-wal
rm -- .scratch/g043/compact.db-shm
rm -- .scratch/g043/compact.db
```

The first hypothetical `rmdir` would require the same owned `tmp` directory
to be confirmed empty. The second would require a separate check that the same
owned `.scratch/g043` was empty after removal of `tmp`.

```sh
rmdir .scratch/g043/tmp
rmdir .scratch/g043
```

The scratch root `.scratch` would remain in place. The final inventory would
be recorded separately from SQL evidence. None of these operations occurred.

## Sources and applicability

Official live manuals can describe later releases. The following contracts are
used only for the fixed syntax and maintenance concepts targeting **3.43.2**;
links do not establish the actual vendor library's provenance or containment.
Official references and the named version-tagged source were accessed and
independently reviewed on **2026-11-17**. That source review does not resolve
the actual vendor-build containment gate.

- [VACUUM](https://www.sqlite.org/lang_vacuum.html): rebuild/copy-back model,
  free-space requirement, transaction/statement restrictions, explicit versus
  implicit rowid identity, and limits of the maintenance result.
- [Temporary files](https://www.sqlite.org/tempfiles.html): VACUUM's transient
  database and journaling; temporary files are not simply visible leftover files.
- [Temporary directory global](https://www.sqlite.org/c3ref/temp_directory.html):
  global directory control, initialization/thread-safety caveats and VFS-specific
  behavior. This is not permission to set or inspect native pointers.
- Upstream **version-3.43.2** source:
  [os_unix.c](https://raw.githubusercontent.com/sqlite/sqlite/version-3.43.2/src/os_unix.c)
  (`unixTempFileDir` selection order),
  [main.c](https://raw.githubusercontent.com/sqlite/sqlite/version-3.43.2/src/main.c)
  (NULL initialization of `sqlite3_temp_directory`),
  [vacuum.c](https://raw.githubusercontent.com/sqlite/sqlite/version-3.43.2/src/vacuum.c)
  (internal temporary ATTACH/rebuild), and
  [attach.c](https://raw.githubusercontent.com/sqlite/sqlite/version-3.43.2/src/attach.c)
  (default connection VFS). These explain why the actual-build gate cannot be
  replaced by an upstream version match or environment assignment alone.

**VACUUM execution remains parked.** Continue to [literal-memory attachment](../044/README.md)
or [defensive connection policy](../045/README.md) under their own prerequisites and gates.

Course chapter · [Integrity, backup and VACUUM](../../course/15-integrity-backup-and-vacuum.md)
