# 15 — Integrity, backup and VACUUM

[Course index](README.md) · Previous: [Prepared statements, extensions and VFS](14-prepared-statements-extensions-and-vfs.md) · Next: [ATTACH and defensive connections](16-attach-and-defensive-connections.md)

A structurally sound database can still contain an orphaned child row. Start by deciding what each check can detect, then use a separately opened copy to examine what a backup preserves.

Integrity study joins foreign keys and persistence. Backup additionally needs WAL and the native lifetime contract.
Maintenance reasoning joins persistence, integrity and transactions, but **its execution remains PARKED**. It is not a prerequisite
for the next chapter.

The central question is: **how can SQLite examine consistency, copy an owned
database and distinguish verified maintenance from a proposed rewrite?**

The recorded native observations below use Linux/ARM64 SQLite **3.49.2**.
SQLite **3.43.2** remains the compatibility/documentary target; ordinary macOS
replay remains unverified. You can read every prediction without running SQL.
Lesson 041 uses fresh memory databases; Lesson 042 owns files under a separate
safety gate; Lesson 043 is documentary only. None is a crash or power-loss test.

## Integrity and foreign-key validity are independent questions

Recall that foreign-key enforcement controls writes on one connection. A
consistency check asks about data already present. The two inspection commands
ask different questions: `integrity_check` examines structural consistency and
other supported constraints, while `foreign_key_check` reports missing referenced
parents. [Integrity check](https://www.sqlite.org/pragma.html#pragma_integrity_check) ·
[Foreign-key check](https://www.sqlite.org/pragma.html#pragma_foreign_key_check)

Use a fresh empty literal `:memory:` connection for each Lesson 041 file, with
no fixture. First follow its [same-handle enforcement gate](../lessons/041/README.md):
on the empty autocommit connection, set/read ON=1, set/read OFF=0, and restore/read
ON=1 for file 01. For files 02 and 03 the recorded gate set OFF once more and read back 0. Stop before DDL if any readback differs. Build support matters,
and changing enforcement inside a transaction is ineffective.

This is the **complete** [01-check-valid-relationship.sql](../lessons/041/01-check-valid-relationship.sql):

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

**Predict:** which commands return a setting, a structural result and a list
of violations? Would zero violations require a row containing NULL?

**Recorded native observation:** `foreign_keys` displayed 1, `integrity_check`
displayed `ok`, and `foreign_key_check` displayed no rows before the prompt
returned. The interactive process exited 0. The separate batch process also exited 0 and wrote no diagnostic to stderr. The historical 3.43.2 binding
also exposed the four result-column names for the empty check; the native shell
did not print an empty-result box. Zero violations is neither a NULL violation
nor evidence that the check was skipped. Parent 1 supplies the referenced key.

Next read the **complete** [02-detect-orphan.sql](../lessons/041/02-detect-orphan.sql).
It starts on a separate empty connection qualified at OFF=0. This deliberately
varies relationship enforcement without corrupting database bytes:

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

**Predict:** after the orphan is inserted, can enabling enforcement repair it?
Must the two checks now agree?

**Recorded native observation:** the setting readbacks were 0 then 1;
`integrity_check` still displayed `ok`. Under headings `table`, `rowid`, `parent`,
`fkid`, the relationship check displayed `child`, 1, `parent`, 0. Both processes exited 0 and the batch stderr was empty. The violation itself is a query result. Enabling enforcement did not retroactively repair the stored row.

Read that violation by its actual columns: child table, child **rowid 1**,
referenced table, **foreign-key constraint index 0**. The last zero is neither
a parent ID nor the missing key 9. This table's INTEGER PRIMARY KEY aliases
rowid, explaining the second field. Structural integrity does not validate
foreign-key relationships, and neither check proves every application invariant.
A healthy B-tree can faithfully store a relationship the application should not
have allowed.

## A silent PRAGMA is not a successful configuration change

An unknown PRAGMA can be silently ignored. Read the **complete**
[03-misspelled-pragma.sql](../lessons/041/03-misspelled-pragma.sql) on its own
fresh connection qualified at OFF=0:

```sql
PRAGMA foreign_keys=OFF;
PRAGMA foreign_keyz=ON;
PRAGMA foreign_keys;
```

**Predict:** what evidence would distinguish an accepted setting from an ignored
spelling? Is a successful exit enough?

**Recorded native observation:** the misspelled assignment printed no diagnostic;
the correctly spelled readback displayed 0. Both processes exited 0 and the batch stderr was empty. This negative case has **no error message**.
Checking the effective value detects the mistake that an error-only check misses.
Close each memory connection to discard its state.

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

A backup asks whether a separately opened destination contains the intended
snapshot. It does not ask whether the original will shrink. Before any database
open, directory creation or shell command, read the full
[Lesson 042 procedure](../lessons/042/README.md#qualify-the-shell-and-backup-route).
It requires explicit authorization, qualified startup and `.backup`, lexical and
physical ancestor/ACL/ownership checks, exclusive absent scratch paths, at least
10 MiB free, files below 1 MiB, identity inventories, zero timeout, 15-second
process deadlines and exact conditional cleanup. Unknown entries or holders stop
the exercise. The chapter excerpts do not replace that procedure.

The backup example owns only new `.scratch/g042/source.db`, `copy.db` and their enumerated
possible companions. It is a small fixed experiment, not a general backup tool.
Baseline selects DELETE journaling, creates
`tokens(id INTEGER PRIMARY KEY,label TEXT)` and inserts `(1,'oak')` using the
complete [setup.sql](../lessons/042/setup.sql):

```sql
PRAGMA journal_mode=DELETE;
CREATE TABLE tokens(id INTEGER PRIMARY KEY,label TEXT);
INSERT INTO tokens VALUES(1,'oak');
```

**Predict:** after creating the source, what must be true before a copy can
count as an independently usable database?

The creating source handle loads that fixture once. The mode assignment returned `delete`. On this same handle, outside any transaction, the operator entered
this exact **CLI dot command**, owned by the README rather than a numbered SQL file:

```text
.backup .scratch/g042/copy.db
```

The prompt returned without a diagnostic. The source process closed before any
copy open. This is SQLite's engine-mediated backup, not a filesystem copy.
A live WAL main file alone may omit committed content held in its WAL;
[WAL file handling](https://www.sqlite.org/wal.html) explains why that shortcut
is not equivalent. This fixture itself uses DELETE journaling.

A new **read-only copy** process runs these two complete files, in order:

[01-read-tokens.sql](../lessons/042/01-read-tokens.sql):

```sql
SELECT id,label FROM tokens ORDER BY id;
```

[02-check-copy-integrity.sql](../lessons/042/02-check-copy-integrity.sql):

```sql
PRAGMA integrity_check;
```

**Predict:** how does a result from this fresh copy handle differ from a success
message from the producing handle? What additional property does the check add?

**Recorded native observation**, in the prescribed list mode with headers:

```text
id|label
1|oak
integrity_check
ok
```

The copy process closed with status 0. Before any mutation, an independent
reviewer opened the actual copy in another fresh read-only process, ran both
files and observed the same results, closure and unchanged closed-file hashes.
This establishes usable clean-reopen contents plus the checked structural
property. It does not demonstrate crash recovery.

## Finite progress and finishing are part of success

The [backup API contract](https://www.sqlite.org/c3ref/backup_finish.html)
explains the resources behind `.backup`. Read this as an API study, not a native
call trace or instructions to implement another backup program.

**Reason:** if a destination cannot even open, has backup stepping been tested?
If stepping reports DONE, may the caller omit finishing its acquired handle?

| Phase | Contract and ownership |
|---|---|
| Init | Distinct source/destination connections; NULL means no acquired backup handle. Read the destination diagnostic. |
| Step | OK means work remains; DONE means transfer completed. This bounded lesson abandons on BUSY or LOCKED rather than retrying indefinitely. |
| Finish | Release every acquired backup handle after completion or abandonment, check the result, then close connections before the independent reopen. |

The source contract answers these separately: failed acquisition creates no
backup handle to finish, while successful acquisition carries a finish obligation.
The native shell trial observes command completion and independent readbacks,
not C return values. Historical Python 3.12.7/SQLite 3.43.2 evidence used a
different one-page callback route: `(OK,1,2)` then `(DONE,0,2)`, with zero sleep
and a 256-callback bound. Those callback observations are not shell output.
The [lesson's lifecycle account](../lessons/042/README.md#backup-handle-lifetime)
retains the corresponding source-reviewed finish behavior.

## Copy independence is visible as later divergence

Reopen only the existing source **read-write** and run the complete
[03-add-elm-to-source.sql](../lessons/042/03-add-elm-to-source.sql) once:

```sql
INSERT INTO tokens VALUES(2,'elm');
```

Then close it. Run complete file 01 on a fresh read-only source process, close,
and run file 01 on a separate fresh read-only copy process. Number order is not
the schedule: file 01 is intentionally reused on several resources.

**Predict:** should the existing copy acquire elm automatically? Which file
hash should change if this is an independent snapshot?

**Recorded native observation:** the insert produced no result rows and its
process exited 0. The later source read displayed `1|oak` then `2|elm` under
`id|label`; the copy displayed only `1|oak`. Both readers exited 0. The source's
closed hash changed and the copy's remained unchanged. Independence is visible
as later divergence, not continuous synchronization or replication.

After those checks, the README requires both closed hashes and proof that the
`missing` directory is absent, including as a symlink. On one fresh existing-source
read-write handle, the operator entered the exact manual boundary command once:

```text
.backup .scratch/g042/missing/copy.db
```

**Predict:** does a destination-open failure imply the source or earlier copy
became unusable? What must be checked after the process closes?

**Recorded native diagnostic:**

```text
Error: cannot open ".scratch/g042/missing/copy.db"
```

The prompt returned and the process exited 1. No retry occurred. Both closed
file identities and hashes survived; fresh separate read-only file-01 reopens
again displayed source oak/elm and copy oak, with successful reader exits.
The failing operation did not replace those preservation checks. Historical
3.43.2 binding evidence classified its destination-open failure as
`SQLITE_CANTOPEN` (14), before acquiring a backup handle. It does not establish
backup-step interruption behavior.

**Trace the two files.** Start at the producing handle and find both times a
fresh copy reader closes before the source changes. Then follow each file down
its own lane. Where would elm have appeared if the copy had followed the source
write? Which earlier hash belongs to each final comparison?

![Separate source and copy timelines through closed reopens, a source-only write and a failed destination](figures/backup-divergence.svg)

*The copy lane keeps oak through the source-only write and the later attempt at a different destination.*

Read the two copy checks above the dashed line in order. After the producing
handle closed, the first read-only copy reader got `1|oak` and `ok` and closed
with exit 0. Both closed-file baseline hashes were then recorded. The fresh
independent read-only copy reader got the same results and confirmed both
hashes after its own exit 0, before `elm` was added. The lanes follow each file
over time. The sessions did not overlap. Below the dashed line, file 03 adds
`2|elm` only to the source. The closed source hash changed from its own baseline,
and the closed copy hash matched its own baseline.

After the failed destination process closed and exit 1 was confirmed, each
closed file's identity and hash were checked against its own pre-attempt record.
The final read-only checks ran in separate sessions, source first and then copy,
with exit 0 confirmed for each. The results still differed in the same way.
After both readers closed, each file's identity and hash were checked again
and still matched its own record. The figure's `66:6` and `66:9` are the device
and inode pairs recorded for the source and copy in this run. A new run uses
its own recorded pairs. How do those later readbacks show that the copy was
usable without following changes to the source? What would they leave unanswered
about concurrent writers, interruption during a backup step or power loss?
The figure follows only the historical clean-close sequence.

Only two ordinary 8192-byte main files remained at closed transitions in this
recorded DELETE-mode experiment. After confirmed closure/process completion
and supplementary holder checks, the owned mains were removed individually and
the empty directory removed. No live sidecar sweep occurred. Those sizes and
clean artifacts do not establish concurrency, flush honesty or crash survival.

## VACUUM is a rewrite, not another check or backup

The VACUUM study is **partial documentary coverage; VACUUM EXECUTION PARKED**.
No fixture, database, temporary directory, rewrite, diagnostic or physical count
was observed for this study. The following explains the reviewed contract, not
an invitation to execute a command.

Deleting rows can leave reusable free pages inside a file. page_count describes
allocated database pages; freelist_count describes free pages on its freelist.
Neither is a row count. VACUUM rebuilds into a temporary database and copies
rebuilt content back, potentially requiring additional free space as large as
**twice the original database size** for temporary/journal work. This is not an
in-place removal of a few holes. No particular shrink ratio, page count or
timing is promised.

[Lesson 043](../lessons/043/README.md#initial-predictions--unexecuted-preserved-separately-from-review)
owns these exact **7 / 5 / 4-statement documentary sequences**, successive phases
of one hypothetical fixture. The following are complete phase excerpts from that
README, **not numbered SQL files or instructions to execute**.

The baseline deliberately deletes two large toy payloads:

```sql
PRAGMA journal_mode=DELETE;
CREATE TABLE fragments(id INTEGER PRIMARY KEY,data BLOB);
INSERT INTO fragments VALUES(1,zeroblob(8192)),(2,zeroblob(8192)),(3,zeroblob(8192));
DELETE FROM fragments WHERE id<>1;
SELECT id,length(data) FROM fragments ORDER BY id;
PRAGMA page_count;
PRAGMA freelist_count;
```

**Predict on paper:** what row survives? Which of the two page measurements can
be calculated from row count alone?

**Documentary interpretation:** the SELECT predicts id 1 and length 8192.
Page and freelist counts must remain unknown until measured on a qualifying
runtime. Deletion can leave reusable allocation; three rows do not mean three
pages. No output, count or process status was observed.

The proposed rewrite and checks would follow on that same fixture:

```sql
VACUUM;
SELECT id,length(data) FROM fragments ORDER BY id;
PRAGMA integrity_check;
PRAGMA page_count;
PRAGMA freelist_count;
```

**Predict on paper:** is the explicit INTEGER PRIMARY KEY a logical identity
or merely an accidental physical position? Would a successful structural check
establish a shrink ratio?

**Documentary interpretation:** the contract predicts preservation of id 1 and
payload length 8192, with a structural check of `ok`. Allocation changes require
before/after measurements; no exact count, shrink ratio or runtime is predicted.
A table without an explicit INTEGER PRIMARY KEY can have its implicit rowids
changed by VACUUM. This fixture's identity prediction does not generalize to all
tables. No rewrite or post-rewrite result was observed.

The negative phase would use the same fixture, with CLI `.bail off` to continue
after an expected error (a shell setting, outside this SQL excerpt):

```sql
BEGIN;
VACUUM;
ROLLBACK;
SELECT id,length(data) FROM fragments ORDER BY id;
```

**Predict on paper:** which statement crosses the transaction restriction?
Does its rejection perform the explicit rollback on the next line for you?

**Documentary interpretation:** VACUUM inside BEGIN predicts `SQLITE_ERROR` (1),
then explicit ROLLBACK and the same surviving row. The README records the
anticipated diagnostic class and nonzero CLI status as predictions; neither was
observed. This is not permission to test the restriction.

**Source-backed interpretation:** the
[VACUUM manual](https://www.sqlite.org/lang_vacuum.html) supports logical
preservation while leaving the small fixture's allocation counts unmeasured.
The negative contract prohibits VACUUM inside an active transaction; outstanding
statements can also prevent maintenance. No transaction-error diagnostic was
executed here. All handles and transactions must be accounted for before any
future separately bounded rewrite. A successful rewrite would not be a backup,
secure physical-media erasure guarantee or power-loss test.

**Reason:** could setting a temporary-directory environment variable establish
where every temporary write occurs? Could an empty directory afterward rule out
an already-unlinked open file elsewhere?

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

For Lesson 041, open a fresh qualified literal `:memory:` session for each branch and compare structural and relationship results. For Lesson 042, read the fixture, numbered files and the full [file procedure](../lessons/042/README.md), including qualified `.backup`, unused owned paths, preflight, independent read-only reopen and exact cleanup. Run each whole file on its scheduled connection and close each handle at its stated boundary. After the bad destination diagnostic, repeat the two readbacks to check what survived. Lesson 043 remains a reading route.

- [Checks and readback](../lessons/041/README.md) · [01-check-valid-relationship.sql](../lessons/041/01-check-valid-relationship.sql) · [02-detect-orphan.sql](../lessons/041/02-detect-orphan.sql) · [03-misspelled-pragma.sql](../lessons/041/03-misspelled-pragma.sql)
- [Bounded backup](../lessons/042/README.md) · [setup.sql](../lessons/042/setup.sql) · [01-read-tokens.sql](../lessons/042/01-read-tokens.sql) · [02-check-copy-integrity.sql](../lessons/042/02-check-copy-integrity.sql) · [03-add-elm-to-source.sql](../lessons/042/03-add-elm-to-source.sql)
- [Parked rewrite](../lessons/043/README.md) (documentary, execution parked)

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
