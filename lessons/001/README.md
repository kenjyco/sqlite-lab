# Goal 001 — HOST-BINDING FALLBACK

**Status: HOST-BINDING FALLBACK independently verified on Python 3.12.7 / SQLite 3.43.2.**
This independently replayable companion to [Goal 001](../../goals/001.md)
uses an existing Python standard-library `sqlite3` binding, not the SQLite CLI.
Read the [evidence and safety conventions](../../goals/CONVENTIONS.md) first.
The original CLI contract is unchanged; this is not full Goal 001 acceptance.

## Runtime gate and portable replay

Run commands from the standalone clone root in a POSIX shell. No installation
is part of this lesson. Discover an existing Python with:

```sh
command -v python3
```

Review the result before executing it. It must resolve to a direct Python 3.11+
interpreter executable, not an alias, shell function, shim or wrapper. Resolve
any shim/wrapper to its actual interpreter and review that executable first;
if this cannot be established, stop. Set `PYTHON_BIN` to that reviewed **absolute
executable path** (replace the placeholder; do not run it literally):

```sh
PYTHON_BIN='/absolute/path/to/reviewed/python3'
```

`PYTHON_BIN` is a shell variable used explicitly below, not a repository helper
or a required personal path. Require the standard-library `sqlite3` module and
linked SQLite **>=3.43.2**, the compatibility floor (not a promise of CLI or
optional-module support). First run this import-only runtime/version gate:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/001/lesson.py runtime
printf 'exit=%s\n' "$?"
```

This imports only `sqlite3` and `sys`, checks versions, and reports Python and
linked SQLite versions without opening a connection or executing SQL. Missing
`sqlite3`, a failed import, or a version below the floor blocks replay; do not
install or silently substitute a runtime. The observed replay used Python
**3.12.7** linked to SQLite **3.43.2**; other runtime versions must be measured
independently.
Record your own selected executable, versions and gate status before proceeding.

Every Python invocation uses `env -i` with only `PATH=/usr/bin:/bin LC_ALL=C`
and `-I -S -B`: isolated mode ignores Python environment customization and
excludes the script/current directory from import search; `-S` suppresses site
initialization; `-B` suppresses bytecode writes. This startup isolation is **not
an OS sandbox**: the interpreter and its installed standard library remain
trusted host code, with the process's normal OS permissions. No personal
startup files need to be inspected. A binding's library version proves nothing
about any installed CLI.

After exact source review and authorization to execute SQL, invoke each case
separately, recording stdout, stderr and the immediately following status:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/001/lesson.py baseline
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/001/lesson.py variation
printf 'exit=%s\n' "$?"

env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/001/lesson.py malformed
printf 'exit=%s\n' "$?"
```

Use a shell that continues after a nonzero status (not `set -e`) so the negative
case's status is recorded. All commands use only the lesson source; no external
fixtures or private workspace are required. Unknown selectors are rejected;
there is no arbitrary-SQL input.

## Predictions — preserve before execution

Every case prints `HOST-BINDING FALLBACK` on stdout. The remaining predicted
observations are below; these are **not measured output**.

| Case | Exact SQL | Predicted cursor columns | Predicted fetched rows | Predicted error / stderr | Host exit status |
|---|---|---|---|---|---|
| baseline | `SELECT 1 AS answer;` | `('answer',)` | `[(1,)]` | None; empty stderr | 0 |
| variation | `SELECT 1 + 1 AS answer;` | `('answer',)` | `[(2,)]` | None; empty stderr | 0 |
| malformed | `SELEC 1 AS answer;` | Not available: execute fails | Not fetched; no result row | `OperationalError`, code `1`, name `SQLITE_ERROR`; syntax/prepare message (wording not asserted) | 1 |

The source derives `columns:` from actual `cursor.description` and `rows:`
from actual `fetchall()`. It does not print expected result values as if they
were observations. On `sqlite3.Error`, stderr reports actual exception class,
`sqlite_errorcode`, `sqlite_errorname` and message. A malformed statement is
predicted to fail during preparation inside `execute`; it is neither a returned
NULL nor a successful empty result. No columns or rows are printed on that path.

`1` and `1 + 1` are expressions; `AS answer` supplies the result column label,
not a table or stored value. Python tuples, lists, `repr`, prefixes, stream
selection and printing are host presentation choices, not SQLite CLI formatting.
Exit 1 is an explicit host policy for caught SQLite errors, not a SQLite engine
process status. Successful cases exit 0; unexpected malformed-case success is
reported and exits 2. Invalid usage/version gates also exit 2. Unexpected results
or errors block acceptance rather than being silently treated as a pass.

## Actual evidence — HOST-BINDING FALLBACK

Independently observed on 2026-11-16 with Python 3.12.7 and linked SQLite 3.43.2,
after source review and preservation of the prediction table above. All three
cases match their predictions. Every invocation printed `HOST-BINDING FALLBACK`
on stdout; the table gives the remaining stdout and the entire stderr.

| Case | Actual remaining stdout | Actual stderr | Host exit status |
|---|---|---|---|
| runtime | Python 3.12.7 build description; `linked SQLite: 3.43.2` | Empty | 0 |
| baseline | `columns: ('answer',)` then `rows: [(1,)]` | Empty | 0 |
| variation | `columns: ('answer',)` then `rows: [(2,)]` | Empty | 0 |
| malformed | None; no cursor result | `error class: OperationalError`, `error code: 1`, `error name: 'SQLITE_ERROR'`, `error message: 'near "SELEC": syntax error'` (one per line) | 1 |

The exact error wording is an observation for this runtime, not a portable
assertion. The malformed statement produced an exception rather than a NULL or
an empty successful result. Source review established unconditional connection
closure in `finally` on these paths; all processes terminated with the statuses
above. The complete learner file inventory and hashes were unchanged across
execution, with no database, sidecar or bytecode artifacts. This verifies the
bounded SQL values, result metadata and error category through this host binding;
it does not verify the original CLI contract in full.

Each SQL-case invocation makes one literal `sqlite3.connect(":memory:")` connection
and attempts exactly its one selected fixed statement. `finally` closes every
successfully opened connection on the execution/error paths before the explicit
process exit. There are no database filenames, URIs, extensions, attachments,
network calls, extra SQL probes or persistent fixtures. Memory state is discarded
on closure; no file cleanup procedure or durability claim follows. Review exact
source, actual output/status and closure before accepting host evidence; stop
on a failed gate or unexpected artifact or diagnostic.

**Still unverified:** CLI startup isolation, CLI headers and empty-result
presentation, CLI diagnostics and CLI exit statuses. Python evidence cannot
verify any of these. No Goal 002/003 implementation or broader acceptance is
implied.
