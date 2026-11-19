# Integrity checks and PRAGMA scope

Structural integrity and valid foreign-key relationships are separate checks.
This lesson also shows why a successful PRAGMA statement needs a readback: an
unrecognized setting can silently do nothing.

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**
Original CLI startup, formatting, diagnostics and process statuses remain
unverified. Read the [shared runtime and evidence conventions](../../goals/CONVENTIONS.md#host-binding-fallback)
and prerequisites [Foreign-key activation and deferred enforcement](../020/README.md) and [Persistence, pages and the pager boundary](../029/README.md).
Review [lesson.py](lesson.py) before execution. No prerequisite database is reused;
the persistence lesson's file procedure is not executed here.

## Predictions — preserved BEFORE execution

Require an existing reviewed direct Python **>=3.11** executable, standard-library
`sqlite3`, and linked SQLite **>=3.43.2**; the compatibility target is **3.43.2**.
`runtime` reports imported metadata only, with no connection or SQL. Run it
first, then **run and independently verify baseline before variation or boundary**.
Separate processes store no gate state: the operator must enforce that order.
A failed runtime or foreign-key readback gate parks acceptance; do not install
software, load extensions or substitute tools.

Each SQL selector opens a fresh literal `:memory:` connection, sets
`isolation_level = None` before SQL, and uses individual `execute` calls, never
`executescript`. Explicit cursors and the connection close in `finally`.
There are exactly **8 / 9 / 3** original statements in baseline / variation /
boundary, with no additional SQL, PRAGMA probes or mutations. The actual
foreign-key readback must have columns `('foreign_keys',)` and the expected
value: absence of support cannot silently pass as an empty result.

The table records predictions; [observed results](#actual-evidence-independent-acceptance-and-stop) appear separately below.

| Selector | Prediction | Host status / stderr |
| --- | --- | --- |
| `runtime` | Report Python and linked SQLite; pass metadata gate | 0 / empty |
| `baseline` | ON readback `[(1,)]` before DDL; integrity `[('ok',)]`; FK check `[]` | 0 / empty |
| `variation` | OFF readback `[(0,)]` before DDL; ON readback `[(1,)]`; integrity `[('ok',)]`; FK check `[('child', 1, 'parent', 0)]` | 0 / empty |
| `boundary` | OFF; misspelt `foreign_keyz=ON` succeeds with no result; actual foreign_keys remains `[(0,)]` | 0 / empty |
| Closure / artifact review | Explicit closure; independently check no persistent database, sidecar or bytecode artifacts | independent review |

The program prints full actual SQL, numbered `execute (includes prepare and
initial step)` phases, complete actual `cursor.description`, derived column
labels, and all returned rows with numbered `fetchall` phases. The host execute
phase does not separate native prepare from initial stepping. Settings, DDL and
INSERT statements have description `None`: no result set and no fetch, not an
invented empty SELECT. The unknown PRAGMA likewise has no result set.

`integrity_check` requires columns `('integrity_check',)`.
Both FK checks require actual columns **`('table', 'rowid', 'parent', 'fkid')`**,
even when the baseline returns `[]`. A zero-row result set is not an absent
result set or a NULL row. The full description is preserved in output; column
names and values are checked, not replaced with expected output.

Host status **0** means the supplied checks matched, including the silent-no-op
boundary. **2** means an import/version gate, unexpected metadata, values or
error failed: stop, with no later SQL. Errors print actual phase, SQL, exception
class, SQLite code/name and message to stderr; failed execute calls invent no
result metadata. These statuses are host policy, not verified CLI statuses.
There is no intended error/status-1 case in this lesson.

### Independent derivation

Baseline enables enforcement outside any transaction and verifies `1` before
creating either table. `parent.id` is an INTEGER PRIMARY KEY; inserting parent
1 supplies the referenced key. Child `(id=1,pid=1)` therefore has a matching
parent. The structural check predicts `ok`, and the foreign-key check has no
violations.

Variation explicitly disables enforcement and verifies `0`. It creates an
empty parent table and inserts child `(1,9)` without a matching parent 9.
Enabling enforcement afterward, verified by `1`, does **not retroactively
reject or repair** that existing row. The database remains structurally intact,
so `integrity_check` can return `ok` while `foreign_key_check` returns the
violation. The four values mean child table `child`, child **rowid 1** (the
INTEGER PRIMARY KEY aliases rowid), referenced table `parent`, and **foreign-key
constraint index 0**. The final `0` is not parent ID 0, nor the missing key 9.
Structural integrity checking does not validate foreign-key relationships;
use the separate foreign-key check for that purpose. Neither check here is a
claim that every possible application invariant was validated.

Boundary first explicitly requests OFF, then misspells the setting as
`foreign_keyz`. SQLite silently ignores unrecognized PRAGMAs: expect no error,
no result metadata and no rows to fetch for that statement. The subsequent
correctly spelled readback must still return `0`. Successful execution with no
output is **not proof that a setting took effect**. This is an intended negative
boundary with ordinary status 0 and empty stderr, not an expected SQL error.

## Four isolated reproduction commands

From the standalone clone root, follow the shared runtime procedure to discover
and review an existing direct interpreter, not an alias, function, shim or
wrapper. Set `PYTHON_BIN` to its reviewed absolute executable path. No private
workspace path or pre-existing database is required. Use a POSIX shell without
`set -e`; capture stdout, stderr and each immediate status separately without
writing unowned files. These are future commands, not execution evidence.
Stop on failed runtime/baseline gates before attempting the remaining cases.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/041/lesson.py runtime
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/041/lesson.py baseline
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/041/lesson.py variation
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/041/lesson.py boundary
printf 'exit=%s\n' "$?"
```

## Source-only PRAGMA classification — no additional SQL

These classifications concern the named forms and their scope, not permission
to execute them. Even observation requires opening a database, which can have
host effects. PRAGMA syntax is not a read-only safety rule.

| PRAGMA | Scope / source contract |
| --- | --- |
| `table_info`, `page_count` | Observations of schema/page metadata on an opened database; they do not authorize opening arbitrary files. |
| `foreign_keys`, `busy_timeout` | Connection configuration. foreign_keys controls enforcement for that connection and cannot be changed effectively inside a transaction; busy_timeout sets the connection's busy handler and can replace a previous handler. |
| `journal_mode`, `user_version` | Potentially persistent state changes, not generic observations when assigned. WAL journal mode persists; not every mode/assignment has identical persistence. user_version sets an application-controlled database-header integer. |
| `wal_checkpoint`, `incremental_vacuum` | Actions: checkpoint WAL content or perform incremental free-page reclamation under the documented preconditions. Not harmless metadata probes. |

Some PRAGMAs act during **prepare**, others during execution; behavior can vary
by PRAGMA and release. “Starts with PRAGMA” neither proves read-only behavior
nor tells when an effect occurs. No classification-row SQL is added to this
lesson's exact supplied cases.

Official source contracts:
[PRAGMA overview](https://www.sqlite.org/pragma.html),
[integrity_check](https://www.sqlite.org/pragma.html#pragma_integrity_check),
[foreign_key_check](https://www.sqlite.org/pragma.html#pragma_foreign_key_check),
[foreign_keys](https://www.sqlite.org/pragma.html#pragma_foreign_keys), and
[foreign-key support and activation](https://www.sqlite.org/foreignkeys.html#fk_enable).
The overview also documents the named classification entries and silent handling
of unknown PRAGMAs. These contracts target syntax available in **3.43.2**;
live pages may describe newer releases. Foreign keys require build support
(no relevant OMIT_FOREIGN_KEY/OMIT_TRIGGER omissions), not merely a sufficient
version number. Actual readbacks are mandatory, with baseline ON gating DDL.
Official PRAGMA and foreign-key references were accessed and independently
reviewed on **2026-11-17** for these target-compatible contracts. The
classification table is source evidence only; no extra SQL was executed.

## Actual evidence, independent acceptance and stop

Observed independently on **2026-11-17**, after complete source review and
preserved predictions. Actual observations are recorded separately here.

| Selector | Actual results in order | Status / stderr |
| --- | --- | --- |
| `runtime` | Python 3.12.7; linked SQLite 3.43.2 | 0 / empty |
| `baseline` | FK ON `[(1,)]`; integrity `[('ok',)]`; FK violations `[]` | 0 / empty |
| `variation` | FK OFF `[(0,)]`; ON `[(1,)]`; integrity `[('ok',)]`; FK violations `[('child', 1, 'parent', 0)]` | 0 / empty |
| `boundary` | Misspelt setting succeeded without a result; correct readback `[(0,)]` | 0 / empty |

Both FK checks reported columns `('table', 'rowid', 'parent', 'fkid')`;
the integrity and enforcement readbacks reported `('integrity_check',)` and
`('foreign_keys',)`. Each full description entry contained its column name
followed by six `None` fields. Settings, DDL, INSERT and the unknown PRAGMA
reported description `None` and were not fetched. All predictions matched.

The empty parent table makes the variation's child reference invalid; the
observed row identifies child rowid 1 and constraint index 0. Its concurrent
structural `ok` result therefore does not validate that relationship. The
boundary's successful typo did not activate enforcement. These conclusions
come from the observed values and metadata, not the program's pass labels.

All four processes terminated. Source review confirmed explicit cursor and
connection closure, and complete 130-file/hash inventories were unchanged
after each selector, with no database, sidecar or bytecode artifacts. This is bounded memory evidence, not proof of durable
storage, absence of all possible disk spill or an OS sandbox. **Original CLI
startup, presentation, diagnostics and statuses remain unverified.**

No actual corruption, `writable_schema`, personal database, repair tool,
installation, extension loading, attachment, external file, file database or
concurrency experiment belongs here. Environment clearing and `-I -S -B` trust
the reviewed interpreter and standard library; they are not an OS sandbox.
Next: [Consistent backup and independent reopen](../042/README.md).

Course chapter · [Integrity, backup and VACUUM](../../course/15-integrity-backup-and-vacuum.md)
