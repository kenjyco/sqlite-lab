# Goal 002 — HOST-BINDING FALLBACK

**Status: HOST-BINDING FALLBACK independently verified on Python 3.12.7 / SQLite 3.43.2.**
This standalone companion to [Goal 002](../../goals/002.md) uses Python's
standard-library `sqlite3`, not the SQLite CLI. Prerequisite:
[Goal 001's accepted host-binding fallback](../001/README.md). No code or state
is imported from that lesson. Read the [evidence conventions](../../goals/CONVENTIONS.md).
The original CLI procedures are unchanged and remain unverified.

## Concept first

The fixture inserts `(2,'beta')` before `(1,'alpha')`. `SELECT label` projects
only the label, while `ORDER BY n` explicitly orders by a column not projected.
Insertion order is not the output-order rule; without `ORDER BY`, no particular
row order is promised. `WHERE n > 1` selects a subset; `WHERE n > 2` selects
zero rows, not a row containing SQL NULL. Explicit `NOT NULL` rejects the bad
INSERT. A subsequent baseline SELECT in the **same connection** observes the
two surviving rows before closure; this is not a durability or transaction
experiment.

## Runtime gate and portable replay

Run the replay commands from the standalone clone root, in a POSIX
shell. Do not install software. Discover an existing interpreter:

```sh
command -v python3
```

Review the result before execution: require a direct Python 3.11+ interpreter
executable, not an alias, function, shim or wrapper. Resolve any shim/wrapper to
its actual interpreter and review it first; otherwise stop. Set the documented
shell variable to that reviewed absolute executable path (replace the placeholder):

```sh
PYTHON_BIN='/absolute/path/to/reviewed/python3'
```

Require standard-library `sqlite3` and linked SQLite **>=3.43.2**. First run the
import-only selector; it opens no connection and executes no SQL:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/002/lesson.py runtime
printf 'exit=%s\n' "$?"
```

Record the selected executable, actual Python/linked SQLite versions, stdout,
stderr and status. Missing/failed `sqlite3` import or a version below the floor
blocks replay; do not silently substitute a runtime. Each invocation uses a
cleared environment with only the shown PATH/locale, isolated mode `-I` (ignores
Python environment customization and excludes script/current directory import
search), `-S` (no site initialization) and `-B` (no bytecode writes). No personal
startup files need inspection. These flags are **not an OS sandbox**: the
reviewed interpreter and installed standard library remain trusted host code.

After exact source review and separate SQL execution authorization, run each
selector independently, capturing stdout, stderr and the immediately following
status. Use a shell that continues on nonzero status, not `set -e`.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/002/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/002/lesson.py filter
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/002/lesson.py empty
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/002/lesson.py notnull
printf 'exit=%s\n' "$?"
```

## Predictions — preserve before execution

Every SQL case opens one fresh literal `sqlite3.connect(":memory:")` connection
and executes exactly this fixed setup:

```sql
CREATE TABLE sample(n INTEGER NOT NULL, label TEXT NOT NULL);
INSERT INTO sample VALUES (2,'beta'),(1,'alpha');
```

Each prints `HOST-BINDING FALLBACK` on stdout, then actual cursor `columns:`
and fetched `rows:`. Predictions below are **not measured output**.

| Case | SQL after setup | Predicted columns | Predicted fetched rows | Predicted stderr | Host exit |
|---|---|---|---|---|---|
| baseline | `SELECT label FROM sample ORDER BY n;` | `('label',)` | `[('alpha',), ('beta',)]` | Empty | 0 |
| filter | `SELECT label FROM sample WHERE n > 1 ORDER BY n;` | `('label',)` | `[('beta',)]` | Empty | 0 |
| empty | `SELECT label FROM sample WHERE n > 2 ORDER BY n;` | `('label',)` | `[]` | Empty | 0 |
| notnull | `INSERT INTO sample VALUES (NULL,'bad');` then `SELECT label FROM sample ORDER BY n;` in the same connection | `('label',)` from SELECT | `[('alpha',), ('beta',)]` from surviving-state SELECT | Phase `notnull INSERT`; `IntegrityError`, code `1299`, name `SQLITE_CONSTRAINT_NOTNULL`; NOT NULL diagnostic (wording not asserted) | 1 |

The source derives column labels from `cursor.description` and rows from
`fetchall()`, never from these predictions. An empty successful result is `[]`;
a returned SQL NULL would be Python `None` inside a row (not predicted here).
The rejected INSERT raises an exception, not a NULL value or empty SELECT.
The negative case reports actual exception class, SQLite code/name and message
to stderr, then observes surviving state before `finally` closes the connection.
Setup errors are separately labelled `connection/setup` and stop the case;
they are not evidence of the expected rejection. A failed observation SELECT
has its own phase and blocks acceptance.

Python tuple/list `repr`, labels, stream choices and process status are host
presentation policies, not CLI output. Caught SQLite errors select exit **1**,
applied after closure (and after surviving-state observation for the expected
rejection). Successful cases select **0**. Usage/import/version gates and an
unexpected successful negative-case INSERT select **2**; unexpected success is
explicitly reported and the subsequent SELECT still reports actual state.
Unexpected values or errors block acceptance regardless of process status.

## Actual evidence — HOST-BINDING FALLBACK

Independently observed on 2026-11-16 with Python 3.12.7 and linked SQLite 3.43.2,
after review of the exact source and preservation of the predictions above.
All four cases match those predictions. Every invocation printed
`HOST-BINDING FALLBACK` on stdout. All four SQL cases reported
`columns: ('label',)`; the remaining observations follow.

| Case | Actual rows | Actual stderr | Host exit |
|---|---|---|---|
| baseline | `[('alpha',), ('beta',)]` | Empty | 0 |
| filter | `[('beta',)]` | Empty | 0 |
| empty | `[]` | Empty | 0 |
| notnull | `[('alpha',), ('beta',)]` from surviving-state SELECT | Diagnostic below | 1 |

The import-only gate printed Python 3.12.7's build description and
`linked SQLite: 3.43.2`, with empty stderr and status 0. The negative case's
entire stderr was:

```text
error phase: notnull INSERT
error class: IntegrityError
error code: 1299
error name: 'SQLITE_CONSTRAINT_NOTNULL'
error message: 'NOT NULL constraint failed: sample.n'
```

This wording is an observation for this runtime, not a portable assertion.
The rejection is distinct from the successful zero-row SELECT. The subsequent
ordered projection returned both valid labels and no `bad` row within the same
connection. Source review established explicit closure in `finally` on every
observed path; all processes terminated with the recorded statuses. The complete
learner file inventory and hashes were unchanged across execution, with no
database, sidecar or bytecode artifacts. No CLI presentation or process-status
claim follows from these Python observations.

Each selected SQL case owns one connection, closed explicitly in `finally`;
no connection/state is shared between invocations. There are no extra SQL
probes, explicit transaction operations, arbitrary inputs, database paths,
URIs, extensions, attachments, network calls, frameworks or external fixtures.
Closure discards in-memory state; this makes **no durability claim**.

**Still unverified:** CLI startup isolation, headers, empty-result presentation,
diagnostics and exit statuses. Host-binding evidence cannot verify those.
Goal 001's accepted fallback status is unchanged; no later-goal work is implied.
