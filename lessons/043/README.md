# VACUUM as a bounded database rewrite

Read this documentary lesson alongside its [canonical goal](../../goals/043.md). Predict the 7-, 5- and 4-statement cases on paper. VACUUM execution remains parked.

Will rewriting a database preserve a surviving row's identity? Follow the
three hypothetical phases on one toy fixture. Predict what happens to the
explicit key, then decide which page counts would need to be measured.

**Documentary · VACUUM execution parked.** SQLite's source and maintenance
contract describe the predictions below. The phase outputs, counts, sizes,
timing, diagnostics and process statuses remain unobserved.

Read the [shared runtime and resource requirements](../../goals/CONVENTIONS.md) and prerequisites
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

A future run requires separate owner authorization naming the exact build and
confinement procedure. Establish all of the following before any maintenance
database open or SQL:

- The actual build and native Unix VFS, with documented temporary-file selection
  and sufficient evidence that its global-directory state and all applicable
  selection paths confine temporary work to the owned directory. Upstream source
  alone is not a vendor-build match. No arbitrary fallback directory is allowed.
- Reviewed startup isolation for the selected interface. The original CLI
  contract remains independently gated; no binding run substitutes for it.
- Clone-root working directory; inspect every ancestor and `.scratch` if present
  for symlinks and ownership under the shared owned-file protocol. Require
  exclusive use, a local filesystem with supported locks, and current-user-owned
  ordinary scratch directories. Do not change permissions to force a gate through.
- A **new**, previously absent `.scratch/g043`, then its new empty `tmp`
  subdirectory, each created with mode 0700. The temp directory must stay
  owned, writable and stable throughout the run.
- At least **10 MiB** free throughout, with room for up to twice the original
  database size in extra work space. Each permitted database or companion must
  be a regular, owned non-symlink file strictly smaller than **1 MiB**. Stop on
  unexpected growth, ownership, paths, permission failures or resource limits.
- Enumerated database files only: `.scratch/g043/compact.db`,
  `.scratch/g043/compact.db-journal`, `.scratch/g043/compact.db-wal`, and
  `.scratch/g043/compact.db-shm`. Temporary work has the separately owned `tmp`
  location; an unexpected residual there requires review, not deletion.
- No other connection, active transaction or unfinalized cursor/statement before
  the variation; all participating handles have an explicit close lifecycle.

The specification's directory shorthand does not create missing ancestors:
a future authorized procedure must create `.scratch` only if absent and safe,
then `g043`, then `tmp`, as separate checked creations without `mkdir -p`.
A failed gate parks execution rather than substituting an in-memory database,
other path, larger fixture or different maintenance operation.

## Initial predictions — unexecuted, preserved separately from review

These are the exact **7 / 5 / 4 SQL statements** from the specification.
Baseline, variation and boundary are successive phases on the same newly owned
fixture, not three independent databases. These fences document future inputs;
they are **not instructions to run now**.

### Baseline — create holes without asserting a layout

```sql
PRAGMA journal_mode=DELETE;
CREATE TABLE fragments(id INTEGER PRIMARY KEY,data BLOB);
INSERT INTO fragments VALUES(1,zeroblob(8192)),(2,zeroblob(8192)),(3,zeroblob(8192));
DELETE FROM fragments WHERE id<>1;
SELECT id,length(data) FROM fragments ORDER BY id;
PRAGMA page_count;
PRAGMA freelist_count;
```

Predict `delete` from the journal-mode assignment and exactly `1|8192` from the
SELECT in the original CLI's pipe presentation. CREATE, INSERT and DELETE have
no result set. The payloads are zero-filled toy bytes. Record actual page and
freelist counts rather than predicting numeric allocations or byte sizes.
Successful CLI completion predicts empty stderr and status 0, not an observation.

### Controlled variation — rewrite, then check

```sql
VACUUM;
SELECT id,length(data) FROM fragments ORDER BY id;
PRAGMA integrity_check;
PRAGMA page_count;
PRAGMA freelist_count;
```

Predict no result set for VACUUM, preserved `1|8192`, and `ok` for the integrity
check. Record both physical counts after rewriting and compare with baseline;
no specific counts, size reduction or runtime are predicted. Successful CLI
completion predicts empty stderr and status 0. Logical preservation and
structural checking are separate from physical-count evidence.

### Negative boundary — active transaction

```sql
BEGIN;
VACUUM;
ROLLBACK;
SELECT id,length(data) FROM fragments ORDER BY id;
```

Predict that the second statement is rejected because a transaction is active,
not because of disk space or corruption. The anticipated primary engine code
is `SQLITE_ERROR` (1), with a diagnostic such as `cannot VACUUM from within a
transaction`; exact wording and any wrapper class remain unverified. Then
explicit ROLLBACK succeeds and the SELECT still returns `1|8192`.

The original CLI uses `.bail off` before these four statements to continue
after the expected error. **`.bail off` is a CLI command, not SQL.** It predicts
a nonzero final CLI status despite the later successful statements; the actual
CLI status and diagnostics are unverified. There is no host exception-handling
adaptation or observed host status for this VACUUM study. Later success must not be
mistaken for acceptance of the rejected VACUUM.

## Per-case maintenance and evidence contract

Every effect in this table is a **prediction/source contract**, not measured
behavior. Evidence must be collected only after a future gate passes.

| Case | Operation | Logical effect predicted | Physical effect predicted | Evidence required in future | Cleanup obligation |
| --- | --- | --- | --- | --- | --- |
| Baseline | Select DELETE journaling; create/insert/delete; inspect row and page metadata | Only explicit id 1 remains, length 8192 | Database allocation can retain reusable free pages; no exact count/size asserted | Actual mode `delete`, row, page/freelist counts, complete output/diagnostics/status and owned-artifact inventory | Close/finalize baseline handles; retain only owned fixture for variation |
| Variation | VACUUM outside a transaction; row, integrity and page checks | Preserve id 1 and its 8192-byte payload length; integrity predicts `ok` | Temporary database rewrite and journal work; counts/layout may change; shrinking is not required | Actual row, `ok`, before/after counts, file/resource inventories, diagnostics/status, and independently established confinement | Close/finalize all handles; inspect main and temp directories, do not sweep |
| Boundary | BEGIN; rejected VACUUM; ROLLBACK; SELECT | Maintenance rejected; rollback leaves the same row | No successful rewrite from this rejected statement; no claim of zero filesystem activity | Actual failing statement/phase, error category/code/message, continuation, final row and CLI status separately | Complete rollback and close all handles; stop if lifecycle is uncertain |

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

First finish/roll back transactions, finalize cursors/statements, close all
connections and confirm every owned process has terminated. Check exact file
holders. If handles are uncertain, stop without deleting anything. Inspect both `.scratch/g043` and
its `tmp`; record inventories. An unexpected residual, even an apparently
SQLite-generated temporary file, blocks cleanup pending ownership review.
Do not infer confinement merely from an empty `tmp`.

Only after each present enumerated database/companion is verified to belong to
that run, current-user-owned, regular, non-symlink and safely closed may its
individual exact path be removed. Skip absent companions; never remove a live
journal/WAL/SHM. The [unexecuted conditional cleanup inventory](../../goals/043.md#exact-cleanup-command-inventory)
lists the exact paths for a hypothetical qualifying run. No recursive removal, globbing or
temp-directory sweep is permitted. Remove `tmp` and then `g043` only when each
is confirmed empty, using individual `rmdir` operations; leave `.scratch`
itself alone. Record final inventory separately from SQL evidence. **No such
cleanup is needed or authorized by this documentary-only work.**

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
