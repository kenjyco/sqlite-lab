# 15 — Integrity, backup and VACUUM

[Course index](README.md) · Previous: [Prepared statements, extensions and VFS](14-prepared-statements-extensions-and-vfs.md) · Next: [ATTACH and defensive connections](16-attach-and-defensive-connections.md)

Checking structure, validating relationships, copying a consistent database and
rebuilding its physical organization are different operations. None can stand
in for all the others. A structural `ok` does not mean every reference is valid;
a backup is not continual synchronization; deleting rows does not necessarily
shrink the file. Clear questions produce interpretable evidence.

Integrity study (041) joins foreign keys and persistence (020, 029). Backup
(042) additionally needs WAL and the native lifetime contract (031, 038, 041).
Maintenance reasoning (043) joins persistence, integrity and transactions
(029, 041, 017), but **its execution remains PARKED**. It is not a prerequisite
for the next chapter.

Goals 041–042 have historical Python **3.12.7** / linked SQLite **3.43.2**
observations; Goal 043 has **partial documentary coverage only**, without SQL
or native execution. File-backed experiments were **not rerun in this teaching
pass**. CLI startup, `.backup`, presentation and exit behavior remain unverified.
SQL excerpts below are exact source statements or identified subsets of cases,
not standalone procedures. Python result notation is host presentation.

## Integrity and foreign-key validity are independent questions

Goal 041's baseline verifies enforcement before creating its toy relationship:

```sql
PRAGMA foreign_keys=ON;
PRAGMA foreign_keys;
CREATE TABLE parent(id INTEGER PRIMARY KEY);
CREATE TABLE child(id INTEGER PRIMARY KEY,pid INTEGER REFERENCES parent(id));
INSERT INTO parent VALUES(1);
INSERT INTO child VALUES(1,1);
PRAGMA integrity_check;
PRAGMA foreign_key_check;
```

The readback is `[(1,)]`, structural integrity returns `[('ok',)]`, and the
foreign-key check returns `[]` with columns `('table', 'rowid', 'parent', 'fkid')`.
The empty check is a genuine result set with zero violation rows, not a
statement without result metadata. Parent 1 supplies the child's referenced key.

The fresh variation intentionally creates a logical violation, not byte damage:

```sql
PRAGMA foreign_keys=OFF;
PRAGMA foreign_keys;
CREATE TABLE parent(id INTEGER PRIMARY KEY);
CREATE TABLE child(id INTEGER PRIMARY KEY,pid INTEGER REFERENCES parent(id));
INSERT INTO child VALUES(1,9);
PRAGMA foreign_keys=ON;
PRAGMA foreign_keys;
PRAGMA integrity_check;
PRAGMA foreign_key_check;
```

Readbacks are 0 then 1. With enforcement off, child `(1,9)` was accepted while
parent remained empty. Turning enforcement back on does not retroactively reject
or repair it. Thus structure still returns `[('ok',)]` while the relationship
check returns `[('child', 1, 'parent', 0)]`.

Read that violation by its actual columns: child table, child **rowid 1**,
referenced table, **foreign-key constraint index 0**. The last zero is neither
a parent ID nor the missing key 9. This table's INTEGER PRIMARY KEY aliases
rowid, explaining the second field. Structural integrity does not validate
foreign-key relationships, and neither check proves every application invariant.
A healthy B-tree can faithfully store a relationship the application should not
have allowed.

## A silent PRAGMA is not a successful configuration change

The boundary produces no exception at all:

```sql
PRAGMA foreign_keys=OFF;
PRAGMA foreign_keyz=ON;
PRAGMA foreign_keys;
```

The misspelled PRAGMA succeeds without result metadata or fetch, but the correct
readback remains `[(0,)]`. All Goal 041 cases have host status 0 and empty stderr.
Here that includes a deliberate negative boundary: SQLite silently ignores an
unrecognized PRAGMA. Checking only for errors would falsely certify enforcement.

The lesson's further PRAGMA classification is **documentary**, not extra SQL:
metadata forms such as table_info/page_count observe an opened database;
foreign_keys/busy_timeout configure a connection; assignments to journal_mode
or user_version can affect persistent state; wal_checkpoint and
incremental_vacuum perform actions. WAL mode persists, but not every journal
assignment has identical persistence. busy_timeout can replace a prior busy
handler. Some PRAGMAs act during preparation. Neither a PRAGMA prefix nor
EXPLAIN is a general read-only safety rule, and even observation requires a
bounded database open.

## A backup must be checked after its producing handles close

Goal 042 owns only new `.scratch/g042/source.db`, `copy.db` and their enumerated
possible companions. It is a small fixed experiment, not a general backup tool.
Baseline selects DELETE journaling, creates
`tokens(id INTEGER PRIMARY KEY,label TEXT)` and inserts `(1,'oak')` using these
exact statements:

```sql
PRAGMA journal_mode=DELETE;
CREATE TABLE tokens(id INTEGER PRIMARY KEY,label TEXT);
INSERT INTO tokens VALUES(1,'oak');
```

The assignment returns `[('delete',)]`. Separate source and destination
connections, with no active transaction or cursor, then use the exact host call:

```python
source.backup(destination, pages=1, progress=progress, sleep=0)
```

This is one source-line excerpt; the progress function and resource handling
must be read in the full program. It transfers through SQLite, not a raw copy
of a potentially live main file. The callback records status/remaining/total;
actual records were **(0, 1, 2)** then **(101, 0, 2)**, followed by normal return.
Zero is OK with more work; 101 is DONE. The counts are measured values, not
constants required on every runtime.

Both connections close before a new read-only copy connection executes:

```sql
SELECT id,label FROM tokens ORDER BY id;
PRAGMA integrity_check;
```

It returns `[(1, 'oak')]` and `[('ok',)]`. An additional independent fresh
read-only reopen returned the same rows and metadata without changing the
files' hashes. That is stronger evidence of a usable copy than a success label
from the creating connection alone. It is still clean reopen evidence, not
crash recovery or a guarantee of production backup safety.

## Finite progress and finishing are part of success

The reviewed Python procedure allows only OK/DONE progress statuses, stops
immediately on BUSY/LOCKED, uses sleep=0 and permits at most **256** callbacks;
callback 256 must be DONE or it raises before another step. This is not an
unbounded retry recipe. Both connections close in finally paths.

The native documentary mapping is backup-init → step → finish: acquire a
backup handle for distinct source/destination connections, transfer pages,
release the acquired handle after completion or abandonment and check the
finish result. Python exposes objects rather than those C pointers. Review of
[CPython v3.12.7 connection.c](https://raw.githubusercontent.com/python/cpython/v3.12.7/Modules/_sqlite/connection.c)
established that callback exceptions lead to finish and abort the loop; on the
normal path finish is called and checked before normal return. Hence final
DONE **and normal return** matter. This lifecycle is source reasoning, not a
native call trace. A different Python implementation needs its corresponding
source checked before relying on the same abort bound.

## Copy independence is visible as later divergence

The variation reopens only the owned source read-write and runs
`INSERT INTO tokens VALUES(2,'elm');`, then closes. Separate read-only opens
run `SELECT id,label FROM tokens ORDER BY id;` on each file:

| Resource | Actual rows after the source change |
|---|---|
| source | `[(1, 'oak'), (2, 'elm')]` |
| copy | `[(1, 'oak')]` |

The copy's byte hash also remains unchanged. Divergence is the expected property
of an independent snapshot, not a missed synchronization event. Session
changesets from the preceding chapter answer a different logical-change question;
neither mechanism automatically supplies replication.

The destination boundary attempts to open `missing/copy.db` under the owned
goal directory while `missing` is absent. It reports `OperationalError`,
**14 / SQLITE_CANTOPEN**, `unable to open database file`. **Backup is never
called.** The failure is destination-open, not backup-step. Subsequent fresh
read-only opens return the same source/copy rows as the variation; hashes remain
unchanged and missing stays absent. Status 1 means that caught failure **plus**
completed preservation checks, not that both files were lost or that the backup
API itself failed mid-transfer. Baseline and variation have status 0.

Only two ordinary 8192-byte main files remained at closed transitions in this
recorded DELETE-mode experiment. After confirmed closure/process completion
and supplementary holder checks, the owned mains were removed individually and
the empty directory removed. No live sidecar sweep occurred. Those sizes and
clean artifacts do not establish concurrency, flush honesty or crash survival.
In particular, this example does not enable WAL. The WAL contract explains why
copying an arbitrary live **main file alone** can omit committed log content;
engine-mediated backup is the simple native facility for the snapshot question.

## VACUUM is a rewrite, not another check or backup

Goal 043 is **partial documentary coverage; VACUUM EXECUTION PARKED**.
No fixture, database, temporary directory, rewrite, diagnostic or physical count
was observed for that goal. The following explains the reviewed contract, not
an invitation to execute a command.

Deleting rows can leave reusable free pages inside a file. page_count describes
allocated database pages; freelist_count describes free pages on its freelist.
Neither is a row count. VACUUM rebuilds into a temporary database and copies
rebuilt content back, potentially requiring additional free space as large as
**twice the original database size** for temporary/journal work. This is not an
in-place removal of a few holes. No particular shrink ratio, page count or
timing is promised.

The unexecuted source fixture describes fragments with explicit id INTEGER
PRIMARY KEY and three 8192-byte zero BLOBs; deleting ids other than 1 predicts
one surviving `(id=1, length=8192)` row. The contract predicts the same explicit
identity and payload length after rebuilding, with a structural check of ok.
Those are **predictions**, not measured rows or a new runnable example. A table
without an explicit INTEGER PRIMARY KEY may have its implicit rowids changed
by VACUUM, so that identity prediction cannot be generalized to every table.

The negative contract prohibits VACUUM inside an active transaction; outstanding
statements can also prevent maintenance. No transaction-error diagnostic was
executed here. All handles and transactions must be accounted for before any
future separately bounded rewrite. A successful rewrite would not be a backup,
secure physical-media erasure guarantee or power-loss test.

Why not run it on the same tiny scale as backup? Temporary-file selection was
not established for the actual vendor-linked runtime. Upstream 3.43.2 Unix
source gives sqlite3_temp_directory precedence over SQLITE_TMPDIR, TMPDIR and
fallback locations; VACUUM uses an internal temporary attachment inheriting the
connection's VFS. Upstream defaults and a matching version number do not prove
that vendor implementation's current global state or containment. Merely setting
environment variables, or finding an empty directory afterward, cannot rule out
ephemeral already-unlinked files elsewhere.

The safe conclusion is to **leave execution parked**, not to run the operation
as a test of its own safety. The lesson records the unresolved actual-build,
VFS/global-state, owned-temporary-storage and space gates. No command here is
framed as safe to run now, and no native-pointer probe or VFS change is offered
as a workaround. Ordinary freed-page reuse can be sufficient when immediate
file shrinking is not required; the course need not invent another maintenance
experiment to replace the parked one.

## Reasoning checkpoint and replay boundary

Explain how a database can simultaneously have structural ok, a foreign-key
violation and a working independent backup. These are not contradictory results:
each checks a different property. Why does destination-open CANTOPEN establish
nothing about backup-step interruption? Why do unchanged copy rows after source
insertion establish independence but not crash durability? Finally, why can an
empty temporary directory after maintenance not prove confinement?

For Goal 041, use its full memory procedure and the
[shared host-binding conventions](../goals/CONVENTIONS.md#host-binding-fallback).
For Goal 042, read every source line and the **complete file procedure**, including
new unused owned paths, safe ancestors, exclusive local-filesystem use, at least
10 MiB free, files below 1 MiB, ordered selectors, independent copy reopen,
closure and conditional exact cleanup. Do not replay isolated excerpts or use
personal databases. File experiments were not rerun in this teaching pass.
Goal 043 is reading only; no runtime replay is supplied by this chapter.

| Study | Complete lesson | Exact executable source, where present | Original specification |
|---|---|---|---|
| 041 — checks and readback | [Lesson and replay](../lessons/041/README.md) | [lesson.py](../lessons/041/lesson.py) | [Goal 041](../goals/041.md) |
| 042 — bounded backup | [Lesson and full file procedure](../lessons/042/README.md) | [lesson.py](../lessons/042/lesson.py) | [Goal 042](../goals/042.md) |
| 043 — parked rewrite | [Documentary lesson](../lessons/043/README.md) | None; execution parked | [Goal 043](../goals/043.md) |

Official background: [PRAGMA](https://www.sqlite.org/pragma.html),
[foreign keys](https://www.sqlite.org/foreignkeys.html),
[backup](https://www.sqlite.org/backup.html),
[backup lifecycle](https://www.sqlite.org/c3ref/backup_finish.html),
[VACUUM](https://www.sqlite.org/lang_vacuum.html) and
[temporary files](https://www.sqlite.org/tempfiles.html).
Live pages can describe newer releases; these explanations remain bounded to
3.43.2-compatible contracts and the stated historical observations.

**Takeaway:** choose the operation by the property needed, then check its own
result and lifetime boundaries. Next,
[ATTACH and defensive connections](16-attach-and-defensive-connections.md)
asks what resources and operations one connection should be allowed to reach.
