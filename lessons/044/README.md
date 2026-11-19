# ATTACH changes the database boundary

**HOST-BINDING FALLBACK — independently verified on Python 3.12.7 / SQLite 3.43.2.**
Original CLI startup, formatting, diagnostics and process statuses remain
unverified. Read the [evidence conventions](../../goals/CONVENTIONS.md#host-binding-fallback), and
prerequisites [Join cardinality and outer-row filtering](../010/README.md), [Explicit transactions and statement errors](../017/README.md) and
[WAL snapshots and checkpoint boundaries](../031/README.md). Review [lesson.py](lesson.py) before execution.
No prerequisite database or file procedure is reused.

## Predictions — preserved BEFORE execution

Require an existing reviewed direct Python **>=3.11** executable, standard-library
`sqlite3`, linked SQLite **>=3.43.2**, and ATTACH support. The compatibility target
is 3.43.2. `runtime` reads imported version metadata only: no connection or SQL.
Run it first; **run and independently verify baseline before variation or
boundary**. Separate processes store no gate state; the operator must enforce this order.
A missing module, version gate or ATTACH capability parks acceptance: do not
install, load extensions, change settings or substitute a different experiment.
The metadata selector alone does not prove ATTACH support.

Each SQL selector opens one fresh literal `:memory:` connection and sets
`isolation_level = None` before its first SQL. The exact original **3 / 12 / 4**
statements run individually with explicit cursors, never `executescript`.
Every cursor closes in `finally`, before the next statement; the connection
also closes in `finally`. The sole attachment exception is the fixed literal
`ATTACH DATABASE ':memory:' AS aux;`: at most two tiny databases, main and aux.
No external attachment, pathname substitution, URI, file copy, PRAGMA,
extension loading, additional query or concurrency belongs here.

| Selector | Prediction | Host status / stderr |
| --- | --- | --- |
| `runtime` | Report Python and linked SQLite; metadata gate passes | 0 / empty |
| `baseline` | Final columns `('id', 'label')`, rows `[(1, 'main')]` | 0 / empty |
| `variation` | Both joins: columns `('label', 'label')`, rows `[('main', 'aux')]`; DETACH succeeds | 0 / empty |
| `boundary` | Statement 4 fails during host execute with the detached-table diagnostic below | 1 / expected diagnostic only |

The program prints actual SQL, numbered phases, full `cursor.description`,
derived column labels and fetched rows. The join deliberately has duplicate
column labels **`('label', 'label')`**; it must not be renamed or collapsed into
a dictionary. CREATE, INSERT, ATTACH, BEGIN, UPDATE, ROLLBACK and DETACH must
have description/columns `None` and no fetch. No-result metadata is not an
empty SELECT result. Only baseline statement 3 and variation statements 6 and
11 fetch rows.

Boundary statements 1–3 attach, create `aux.items`, then successfully detach
with previous cursors closed. Statement 4, `SELECT id FROM aux.items;`, predicts:

- phase `statement 4: execute (includes prepare and initial step)`;
- Python exception class `OperationalError`;
- SQLite primary code **1**, name **`SQLITE_ERROR`**;
- message **`no such table: aux.items`**.

Record the actual class, code, name, message, SQL and phase, not just status 1.
The binding's execute call includes native preparation and initial stepping;
this trace cannot isolate the native prepare call. The name-resolution failure
is predicted at that host call, with no result metadata, fetch or later SQL.
A different diagnostic, missing expected failure, unexpected rows or metadata,
or cleanup error yields host status **2** and parks acceptance. Status **1** is
reserved for the exact expected boundary signature; **0** is ordinary success.
These labels, tuple/list formatting, stream choices and exit statuses are
Python host policy, not SQLite CLI evidence. A signature match still requires
independent review of the error's meaning and the preceding successful steps.

## Independent derivation and atomicity limit

Baseline creates one row in `main.items`. Variation creates the same main row
and one row in the separate `aux.items`. Schema qualification chooses the two
distinct tables; matching their IDs joins the labels in projection order as
`('main', 'aux')`. Both updates execute inside one explicit BEGIN/ROLLBACK unit.
The second join must show the same original labels after rollback, not
`('changed', 'changed')`. There is no query inside the transaction: the bounded
sequence observes successful updates and the post-rollback state only.

DETACH removes aux from the connection's database namespace. In boundary,
the detached memory database and its table are discarded; the following SELECT
cannot resolve `aux.items`. Reattaching a new memory database would not restore
the old table. That is a documentary lifetime explanation, **not an extra
reattach experiment**. Successful variation DETACH releases aux; final connection
closure discards main and any still-attached memory state on an earlier failure.
No persistent artifacts are expected, but this must be checked independently,
not asserted from source alone.

Attachment expands the connection's authority: a real pathname would bring
another database resource into scope. This lesson authorizes only literal
memory and grants no external-file access. Logical rollback across two memory
databases is **not evidence of multi-file commit atomicity, crash recovery or
durability**.

The official ATTACH contract describes crash-atomic transactions across attached
databases subject to conditions including a **non-memory main database** and
journal mode **not WAL**. The atomic-commit account explains the rollback-journal
and multi-file super-journal protocol, with documented filesystem/VFS locking,
synchronization, write-ordering and storage assumptions. Those main/journal-mode
conditions are not standalone proof that arbitrary `journal_mode=OFF` or
`synchronous=OFF` settings are safe: disabling journaling or synchronization
undermines the relevant guarantees. These are documentary conditions, not
settings read back or tested here. In WAL, transactions are atomic per database,
not necessarily across all attached database files. This in-memory experiment
neither enters WAL nor tests those disk protocols. External-file ATTACH,
super-journal handling, cross-file writes and crash tests require separate bounds.

Official sources: [ATTACH](https://www.sqlite.org/lang_attach.html),
[DETACH](https://www.sqlite.org/lang_detach.html), and
[atomic commit](https://www.sqlite.org/atomiccommit.html).
These primary contracts were reviewed on **2026-11-17** for the target-compatible
semantics. Live documentation may cover newer releases. Source contracts are
separate from the actual host-binding evidence below.

## Four isolated reproduction commands

From the standalone clone root, follow the shared conventions to discover and
review an existing direct interpreter, not an alias, function, shim or wrapper.
Set `PYTHON_BIN` to its reviewed absolute executable path as documented there.
Use a POSIX shell without `set -e`; capture stdout, stderr and immediate status
separately, without redirecting into unowned files. Review source first and stop
on a failed runtime or baseline gate. These are future procedures, not evidence.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/044/lesson.py runtime
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/044/lesson.py baseline
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/044/lesson.py variation
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/044/lesson.py boundary
printf 'exit=%s\n' "$?"
```

Environment clearing and `-I -S -B` isolate startup/import behavior and suppress
bytecode writes; they are not an OS sandbox. The reviewed interpreter and
standard library remain trusted host code.

## Actual evidence, independent acceptance and stop

The original predictions above were preserved before execution. Independent
review on **2026-11-17** compared complete actual output, diagnostics, statuses
and artifact inventories with the unchanged specification and those predictions.

| Item | Actual evidence / status |
| --- | --- |
| Runtime version and gate | Python **3.12.7**, linked SQLite **3.43.2**; metadata-only selector status **0**, empty stderr |
| Baseline | Columns `('id', 'label')`, rows `[(1, 'main')]`; status **0**, empty stderr |
| Variation | Both joins had columns `('label', 'label')` and rows `[('main', 'aux')]`; BEGIN, both UPDATEs, ROLLBACK and DETACH completed; status **0**, empty stderr |
| Non-result metadata | All successful CREATE, INSERT, ATTACH, transaction-control, UPDATE and DETACH statements had description/columns `None`, with no fetch |
| Boundary | ATTACH, CREATE and DETACH succeeded; statement 4 failed at host execute with `OperationalError`, code **1**, `SQLITE_ERROR`, message `no such table: aux.items`; status **1**, expected diagnostics only; no fetch or later SQL |
| Metadata detail | Each result description preserved the column name and six `None` metadata fields; duplicate join labels remained distinct tuple positions |
| Cleanup and artifacts | All four processes terminated; reviewed `finally` paths close cursors and connections. The full **135-file** repository inventory and hashes were unchanged after each selector; no persistent database, sidecar or bytecode artifact appeared |
| Independent review | Exact **3 / 12 / 4** SQL sequence, join derivation, rollback result and detached-name failure matched. No prediction or source correction was needed |

This accepts only the bounded in-memory engine and Python binding observations.
Reattachment, external files, super-journals and crash atomicity were not tested.

An independent reviewer must derive the join from the two fixed rows, confirm
rollback preserves both labels, and explain why detached aux is no longer
resolvable. Compare actual metadata, rows, complete diagnostic and host statuses
with the predictions; verify successful DETACH and closure, process termination,
and no persistent database, sidecar or bytecode artifacts. Do not replace these
checks with a pass label or a nonzero status. Unexpected observations block
acceptance. Original CLI behavior remains unverified even after host acceptance.

Continue to [Defensive connection policy and bounded execution](../045/README.md).

Course chapter · [ATTACH and defensive connections](../../course/16-attach-and-defensive-connections.md)
