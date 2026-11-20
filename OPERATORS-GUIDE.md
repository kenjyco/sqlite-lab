# Operating the SQLite course

Use this guide to choose a runtime, replay the existing examples and interpret
their results. Start from the standalone repository root, the directory containing
this file and `lessons/`. The [course](course/README.md) explains the concepts.
Each runnable lesson links its source, predictions and procedure. Documentary
lessons identify what was established from sources.

## Choose reading or execution

Reading needs only a Markdown viewer. Replay needs Python **>=3.11**, its
standard-library `sqlite3` module, a **linked SQLite runtime >=3.43.2**, and a
POSIX shell and command environment supporting `env -i`. Python's version and
SQLite's library version are separate facts. A version gate screens a runtime;
it does not certify every feature, platform or filesystem.

Evidence labels in this guide mean:

| Label | What it establishes |
|---|---|
| **Locally verified** | Observed on one macOS 14.5 arm64 host, with Python 3.12.7 / SQLite 3.43.2 and local APFS storage. The eight memory selectors shown below were checked on 2026-11-17. |
| **Officially documented, unexecuted** | The cited distributor documents the route; no installation or replay through that route was performed for this guide. |
| **Conditional** | Runtime selection, imports, versions, feature support and the individual lesson's resource gates still have to pass on that host. |
| **Unverified** | No course execution evidence establishes the route or behavior. Reading remains available. |

The course has 40 historically verified Python host-binding lessons
(001–037, 041–042, 044), four documentary lessons (038–040, 045) and one partial
documentary lesson with execution parked (043). Historical file results concern
that one host; the guide's new replay covers only 001 and 028. No cross-platform
support claim follows from either set of observations.

The native SQLite CLI is a separate, **startup-unverified and unnecessary**
program for this replay. No server, service, C compiler, matching native headers,
extension loading or custom VFS is required to read the completed course.
Documentary API tables are not executable C programs. See the
[evidence overview](README.md#what-the-evidence-establishes).

## Select and check an existing interpreter

First discover what your shell would select:

```sh
command -v python3
```

Inspect that result before executing it. An alias, shell function, version-manager
shim or wrapper is not the interpreter. Resolve it using its installation records
to a trusted existing executable, inspecting any symlink chain and its final
target; stop if the target is uncertain. Do not assign a shim automatically to
`PYTHON_BIN`. The variable below is an ordinary shell variable, not a supplied
helper. **Replace this placeholder only after choosing the real executable:**

```sh
PYTHON_BIN='/absolute/path/to/reviewed/python3'
```

Read [the expression source](lessons/001/lesson.py) and
[complete instructions](lessons/001/README.md). From the repository root, run
its metadata-only selector first:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/001/lesson.py runtime
printf 'exit=%s\n' "$?"
```

Require status 0, empty stderr, Python >=3.11 and linked SQLite >=3.43.2.
The locally checked output reported Python 3.12.7 and `linked SQLite: 3.43.2`.
This selector imports metadata without opening a database or executing SQL.
Stop on import or version failure. Installing a standalone SQLite CLI does not
establish that an existing Python binding now uses a different library:
[`sqlite3.sqlite_version`](https://docs.python.org/3.12/library/sqlite3.html#sqlite3.sqlite_version)
reports the runtime library actually used by that binding.

Keep the invocation intact. `env -i` clears inherited environment, then sets the
small PATH and locale shown; Python `-I` isolates import search, `-S` omits site
initialization and `-B` suppresses bytecode writes. These are startup controls,
**not an OS sandbox**: the interpreter and standard library remain trusted code.
See [Replay a fixed memory case](#replay-a-fixed-memory-case) and the
[Python 3.12 command-line documentation](https://docs.python.org/3.12/using/cmdline.html).
No pip package, virtual environment or repository install is needed for these
standard-library examples.

## Replay a fixed memory case

Lessons 001–005 use the same startup and comparison procedure. After
[selecting the interpreter](#select-and-check-an-existing-interpreter), read
the exact source for the lesson you are following. Use its own commands from
the repository root, starting with its metadata-only `runtime` selector.
Check its version and build requirements before SQL. If a required feature
is unavailable, stop the affected case.

Run only the documented selectors and their fixed SQL, one process per case.
Each SQL selector opens a fresh literal `:memory:` connection and closes it in
`finally`. Keep the statements separate. Where a lesson sets
`isolation_level = None`, its SQL controls transaction boundaries. With the
binding's implicit transaction handling, a write can trigger a `BEGIN`.
Substituting `executescript()` can change those boundaries.

Use a shell without `set -e` and record stdout, stderr and the immediate status
separately. Compare the actual columns and rows with the lesson's predictions.
A row containing `None` holds SQL NULL at that position. An empty list means
zero rows. For an expected failure, check which statement failed, its phase,
error class, code, name and message category, and any rows that should survive.
Status 1 alone cannot establish the intended error.

Keep the supplied toy inputs, one connection and at most 100 rows. Do not
expand a fixture or introduce clock-dependent or random inputs. Exclude personal databases, external
data files, extensions, network calls, package installation and ad hoc probes.
Stop on a failed gate, an unexpected result or an unexpected artifact.
File-backed work, native CLI and API procedures have separate gates. VACUUM
execution remains parked.

## Platform routes and their limits

Try the existing-interpreter procedure first on every POSIX host. The optional
installation commands here are **officially documented, unexecuted** alternatives
for someone who separately chooses to provision a runtime. They were checked
against official sources, not run. They assume that the named package manager
already exists and is appropriate for that OS release. Review its proposed
changes; installation is not an automatic response to a failed lesson gate.
After any separately chosen setup, resolve the direct interpreter and run the
same `runtime` selector. Package listings are not linked-runtime measurements.

| Platform / route | Evidence and actionable selection or setup | Course status |
|---|---|---|
| macOS, existing Python | Discover with `command -v python3`, resolve its actual executable and use the metadata gate above. The local 3.12.7 build is one observed installation, not evidence for every macOS Python. | **Locally verified** only for the recorded host; other installations **conditional**. |
| macOS, Homebrew | With Homebrew already installed, the official [Python 3.12 formula](https://formulae.brew.sh/formula/python@3.12) documents `brew install python@3.12`, a dependency on `sqlite`, and `python3.12` under the Homebrew prefix's `bin`. Locate that versioned executable in the actual prefix and review its target; unversioned `python3` may select something else. | **Officially documented, unexecuted; conditional** on the formula's current OS/architecture support and the actual linked runtime. No Homebrew installation is assumed. |
| macOS, MacPorts | Independently, the official [python312 port](https://ports.macports.org/port/python312/) documents `sudo port install python312` and `port contents python312`. Use the latter's installed-file listing to locate the versioned executable and inspect its target. The [Python 3.12 Portfile](https://raw.githubusercontent.com/macports/macports-ports/master/lang/python312/Portfile) declares a `sqlite3` library dependency. | **Officially documented, unexecuted; conditional** on the installed port and linked-runtime gate. MacPorts is not interchangeable with Homebrew. |
| macOS, python.org | Follow the official [Mac installation instructions](https://docs.python.org/3.12/using/mac.html): choose a supported Python 3 installer, then resolve its framework executable, including any `/usr/local/bin` symlink. The [3.12.7 release page](https://www.python.org/downloads/release/python-3127/) documents a universal2 installer; it identifies a historical release, not the provenance of the locally tested build or a recommendation to pin an old patch. | Installer route **officially documented, unexecuted**. Its linked SQLite version is **unverified here**; confirm it after selection. Preserve Apple-managed Python files. |
| Debian 13 (trixie) | Official package records list [python3 in the 3.13 series](https://packages.debian.org/trixie/python3) and [libsqlite3-0 in the 3.46.1 series](https://packages.debian.org/trixie/libsqlite3-0). If separately provisioning this release, `sudo apt install python3` uses the documented [APT install operation](https://manpages.debian.org/trixie/apt/apt.8.en.html). Select the resulting interpreter through discovery and target inspection. | **Officially documented, unexecuted; conditional**. Debian 12's [3.40.1 library listing](https://packages.debian.org/bookworm/libsqlite3-0) is below this course's gate; do not lower the gate or mix releases to pass. |
| Ubuntu 24.04 LTS (noble) | Official records list [python3.12](https://packages.ubuntu.com/noble/python3.12) and [libsqlite3-0 in the 3.45.1 series](https://packages.ubuntu.com/noble/libsqlite3-0). The [APT package-management procedure](https://ubuntu.com/server/docs/how-to/software/package-management/) supports `sudo apt install python3.12` when separately provisioning this release. Resolve the installed `python3.12`, then use it as `PYTHON_BIN`. | **Officially documented, unexecuted; conditional**. Other Ubuntu releases need their own package/version check. |
| Fedora | The [Fedora Python guide](https://developer.fedoraproject.org/tech/languages/python/python-installation.html) describes preinstalled Python. Use existing `python3` discovery and the course gate. The [version-specific interpreter guide](https://developer.fedoraproject.org/tech/languages/python/multiple-pythons.html) identifies system Python 3.14 on Fedora 43 and 3.13 on 41/42; [sqlite-libs listings](https://packages.fedoraproject.org/pkgs/sqlite/sqlite-libs/) distinguish library packages by release. | Selection route **officially documented, unexecuted; conditional**. Those listings do not prove which library your Python loaded. No generic Fedora installation or upgrade is needed for this guide. |
| Arch Linux, x86_64 | Official [Python package metadata](https://archlinux.org/packages/core/x86_64/python/) lists `sqlite` as an optional database-integration dependency; [SQLite metadata](https://archlinux.org/packages/core/x86_64/sqlite/) lists the library package. On an already maintained, synchronized Arch installation, the [pacman install operation](https://man.archlinux.org/man/pacman.8.en) supports `sudo pacman -S python sqlite` if separately provisioning. Review both packages, then resolve the interpreter and check it. | **Officially documented, unexecuted; conditional**. Rolling versions and optional dependencies preclude a fixed-version promise; this is not an upgrade or partial-upgrade recipe. |
| WSL2 Linux guest | In Windows, Microsoft's documented `wsl.exe --list --verbose` identifies the installed distribution and WSL version. Open that distribution's Linux shell and follow its release-specific route above with a **Linux** Python, not a Windows executable. If WSL is absent, consult [Microsoft's installation prerequisites](https://learn.microsoft.com/en-us/windows/wsl/install) as a separate setup task. | WSL discovery **officially documented, unexecuted**; course replay **conditional**, with no local WSL evidence. |
| Native Windows / PowerShell | Reading is available. This repository's POSIX `env -i` invocation and file lessons' ownership, `O_NOFOLLOW` and process procedures have no established native Windows adaptation. | Execution **unverified**; no translated PowerShell replay recipe is claimed. |

For WSL, keep Linux work in the Linux guest filesystem. Microsoft's
[filesystem guidance](https://learn.microsoft.com/en-us/windows/wsl/filesystems)
distinguishes it from Windows-mounted paths such as `/mnt/c`. That guidance is
not proof of SQLite locking. Use a private guest-local directory for file-backed
lessons; shared, synchronized, network and Windows-mounted directories are
excluded from this course's file procedure. Even a guest-local directory still
needs independently validated local locking and all the other file gates.

## Run the first memory example

After the runtime gate and source review, within your chosen execution scope,
run each case separately from the repository root. Use a shell **without
`set -e`**, so the intentional failure does not prevent recording its status.
Keep stdout, stderr and the immediately following status distinct. Do not redirect
output into arbitrary files.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/001/lesson.py baseline
printf 'exit=%s\n' "$?"
```

Successful baseline stdout is:

```text
HOST-BINDING FALLBACK
columns: ('answer',)
rows: [(1,)]
```

Stderr is empty and status is 0. The connection evaluates `SELECT 1 AS answer;`
and closes before exit. Continue with the changed expression, then the typo:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/001/lesson.py variation
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/001/lesson.py malformed
printf 'exit=%s\n' "$?"
```

| Case | Locally verified result | Host status |
|---|---|---|
| `variation` | Same label and columns, `rows: [(2,)]`; empty stderr | 0 |
| `malformed` | Stdout only `HOST-BINDING FALLBACK`; stderr reports `OperationalError`, code `1`, name `'SQLITE_ERROR'`, message `'near "SELEC": syntax error'`; no columns or rows | 1 |

The negative case's status 1 is expected **only with that syntax-error category
for the fixed `SELEC` input**. Another error or an unexpected status is a failure.
The expression example maps any caught SQLite error to 1; that number alone cannot certify
the intended error. Wording can vary on another runtime. Python's labels,
tuples, lists and exit policy are host presentation, not SQLite CLI output.
Every SQL invocation starts fresh literal `:memory:` state and closes it;
these observations establish no durable-file behavior.

## Try windows after the relational prerequisites

[Window frames](lessons/028/README.md) builds on [aggregation](lessons/012/README.md) and [row sources](lessons/008/README.md), using only three
toy rows. Read its complete instructions and [source](lessons/028/lesson.py).
It shares no database with the expression example. Preserve this order and check each result
before moving on:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/028/lesson.py runtime
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/028/lesson.py baseline
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/028/lesson.py variation
printf 'exit=%s\n' "$?"
```

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/028/lesson.py boundary
printf 'exit=%s\n' "$?"
```

| Selector | Locally verified outcome | Host status |
|---|---|---|
| `runtime` | Python 3.12.7 / SQLite 3.43.2; no connection | 0 |
| `baseline` | Two statements without result sets, then `[(1, 1), (2, 3), (3, 6)]` | 0 |
| `variation` | Two statements without result sets, then `[(1, 3, 1, 1), (2, 3, 1, 2), (3, 6, 3, 3)]` | 0 |
| `boundary` | Statement 1 execute rejects window placement in WHERE: `OperationalError`, `1`, `SQLITE_ERROR`, `misuse of window function row_number()`; no cursor result or fetch | 1 |

The first three cases have empty stderr; boundary diagnostics go to stderr.
The source also prints exact SQL, phases and actual column labels; compare them
with the complete lesson, not just the last row or exit code. Baseline `ROWS`
over unique toy ids accumulates 1, 3, 6. Variation `RANGE` over `k` includes both
`k=1` peers, giving 3, 3, 6; ranks are 1, 1, 3 and separately ordered row numbers
are 1, 2, 3. Final `ORDER BY id` determines output order. Status 2 indicates a
gate, unexpected error/success or mismatch, not an accepted boundary.

SQL excerpts in `course/` are reading excerpts, not complete runnable commands.
There is **no general-purpose test suite or package manifest** here. Verification
uses the existing fixed selectors and source-grounded reports; there is no
`make test`, `pytest`, compiler step or general runner to invoke.

| Later branch | What to check before treating it as executable |
|---|---|
| [UPSERT](lessons/021/README.md), [table organization](lessons/025/README.md), [generated column](lessons/026/README.md) | Conditional UPSERT/RETURNING, STRICT/WITHOUT ROWID and generated-column syntax/build gates (see the individual lessons). |
| [JSON](lessons/035/README.md), [FTS5](lessons/036/README.md), [R*Tree](lessons/037/README.md) | JSON, FTS5 and R*Tree availability on the actual build; historical availability does not make them universal prerequisites. |
| [prepared statement](lessons/038/README.md), [extension](lessons/039/README.md), [VFS](lessons/040/README.md), [defensive policy](lessons/045/README.md) | Documentary contracts only; no executed native C/API, extension, VFS or defensive-policy trace. |
| [VACUUM](lessons/043/README.md) | VACUUM execution remains parked because actual vendor temporary-file containment is unproved. Reading only; no execution command is supplied here. |

## Treat file lessons as a separate operation

Persistence, rollback locking, WAL and backup are **not routine first runs**. Reading them requires no
database opens. Their historical local APFS evidence is not proof of crash
survival, power-loss durability, arbitrary filesystem safety or production backup
safety. A separate safe execution scope must cover their complete procedures.

Begin with [Owned file protocol](goals/CONVENTIONS.md#owned-file-protocol) and,
for two processes, the [general unverified CLI concurrency protocol](goals/CONVENTIONS.md#concurrency-protocol).
For the fixed Python process schedules, read the appropriate lesson's full operator gate and every source line:

| Lesson | Exact operator entry | Source |
|---|---|---|
| 029 persistence | [Owned-file gate before mkdir or SQL](lessons/029/README.md#2-owned-file-gate-before-mkdir-or-sql) | [lesson.py](lessons/029/lesson.py) |
| 030 rollback locks | [Owned-directory gate](lessons/030/README.md#owned-directory-gate-before-mkdir-or-execution) | [lesson.py](lessons/030/lesson.py) |
| 031 WAL | [Owned-directory gate](lessons/031/README.md#owned-directory-gate) | [lesson.py](lessons/031/lesson.py) |
| 042 backup | [Resource gate before mkdir or database opens](lessons/042/README.md#resource-gate-before-mkdir-or-database-opens) | [lesson.py](lessons/042/lesson.py) |

Those procedures require previously absent, newly created, owned mode-700
`.scratch/g029`, `g030`, `g031` or `g042` directories as applicable. Reject even
an empty pre-existing scratch directory for the lesson. Inspect every ancestor and the lexical
route for symlinks, ownership and trusted access; establish exclusive use and
local storage with validated SQLite locking. Mode checks and `df` alone do not
prove these properties. Require at least **10 MiB free**, and every permitted
lesson file **below 1 MiB**. Stop on unexpected entries or growth.

The rollback-lock and WAL examples use distinct Python processes, `timeout=0`, fixed acknowledgments,
at most 60 seconds per step and a 300-second scheduled bound with shutdown
reserve. Do not invoke their internal A/B roles manually or add retries.
The full lesson procedures govern ordered execution, closed cursors/connections,
process exit and independent readbacks. For backup, the backup callback-abort bound
also needs the corresponding Python implementation reviewed; a version minimum
alone does not establish it on another build.

Cleanup is conditional: inventory first, prove all owning processes ended and
handles closed, then identify each owned regular non-symlink file individually.
Only the exact permitted, present files qualify for removal; remove the owned scratch
directory only once empty and leave `.scratch` itself. Uncertain holders or
ownership mean stop and preserve the files. Do not use recursive deletion,
globbed sidecar removal, `git clean` or an unconditional cleanup script.
The [.gitignore](.gitignore) ignores `.scratch/` and sidecars; **ignored does not
mean safe to delete**.

A `mode=ro` WAL reopen may create allowed WAL/SHM companions. Never remove live
journal/WAL/SHM files or copy an unknown live `.db` alone as a backup. The
[WAL documentation](https://www.sqlite.org/wal.html) explains companion-file
state; [the backup lesson](lessons/042/README.md) uses engine-mediated backup, supported
by the [SQLite backup API](https://www.sqlite.org/backup.html) and
[Python Connection.backup](https://docs.python.org/3.12/library/sqlite3.html#sqlite3.Connection.backup).
This guide supplies no file experiment, checkpoint or VACUUM quick-test command.

## Troubleshoot the smallest relevant boundary

| Symptom | Check | Likely cause | Smallest safe response |
|---|---|---|---|
| Python missing or intercepted | `command -v python3`, installation records and executable target | Missing interpreter, alias/function/shim or different PATH selection | Select a trusted existing direct interpreter; if none is available, keep reading and treat provisioning as a separate choice. |
| Python version looks right but SQLite is too old | Lesson `runtime` output, especially linked SQLite | Interpreter is linked to a different library than expected | Stop SQL; review the selected distribution. Do not assume a CLI install updates this binding. |
| Import or version gate fails | Exact stderr and immediate status | Missing standard-library binding or incompatible version/build | Stop. The expression example can report an uncaught import traceback rather than a uniform gate code; do not treat that as its deliberate SQL error. |
| `env`/POSIX command or ownership API unavailable | Shell/platform and documented invocation | Native Windows or another unsupported command environment | Use reading mode or separately select a suitable POSIX environment; do not omit isolation flags to force a run. |
| Intentional case exits 1 | Selector, phase, error class/code/name and message category | Expected malformed SQL or window placement rejection | Accept only the complete predicted result; preserve diagnostics. Status 1 alone is insufficient. |
| Unexpected exit 2 | Usage, versions, actual output and source's stop branch | Gate failure, unexpected success/error or result mismatch | Stop that case and compare with its complete lesson. Do not disable checks or improvise SQL. |
| JSON/FTS5/R*Tree unavailable | Actual module/function diagnostic and lesson gate | Build omits a conditional capability | Park that branch and continue independent reading; do not auto-install or load an extension. |
| Scratch directory for this lesson exists or ownership is uncertain | Full inventory, creation history, ancestors and exclusive-use gate | Leftover or unowned state | Stop before opening anything; do not clear, reuse or change permissions to pass. |
| `SQLITE_BUSY` / `SQLITE_BUSY_SNAPSHOT` | Numeric code, operation, transaction state and fixed schedule | Writer/reader contention (5) or stale WAL snapshot promotion (517) | Follow only the lesson's specified release/rollback transition. A blocked COMMIT can leave a live transaction; never retry blindly. |
| WAL/SHM remnants | Ownership, exact allowed names, close/wait evidence and holder visibility | Live state, or allowed companions after read-only WAL reopen | Preserve until every cleanup gate passes; unexplained artifacts require investigation, not a sweep. |
| CLI startup unverified | [Startup gate](goals/CONVENTIONS.md#runtime-and-startup-gate) | Vendor shell startup behavior has not been established | Use the accepted Python route. Do not invoke the CLI, even for version/help, until its own isolation gate is proved. |

The upstream `-init /dev/null` option is a source-backed candidate, **not verified
Apple vendor startup behavior**. Version/help flags alone do not establish safe
startup. Do not probe personal `.sqliterc` or replace the gate by changing HOME.
The [CLI manual](https://www.sqlite.org/cli.html) describes a separate shell with
dot commands, formatting and file operations; Python evidence does not verify it.

## Read references with their evidence limits

Official platform references above were accessed **2026-11-17**. They describe
distribution options, not installations performed here; package revisions,
supported OS releases and available builds can change. The support labels apply
to the route, not to every future package version.

Python references use the **3.12 documentation series**, which is maintained
beyond patch 3.12.7. The exact [CPython v3.12.7 SQLite implementation](https://raw.githubusercontent.com/python/cpython/v3.12.7/Modules/_sqlite/connection.c)
anchors the historical backup lifecycle. SQLite's live CLI, WAL and backup pages
can describe releases and fixes newer than **3.43.2**. The shared conventions
link the [official 3.43.2 source distribution](https://www.sqlite.org/2023/sqlite-amalgamation-3430200.zip)
for the version-specific shell startup analysis. These documents were consulted
for applicability, not treated as additional runtime traces.

The commands newly checked for this guide were exactly the expression selectors
`runtime`, `baseline`, `variation`, `malformed`, and the window selectors `runtime`, `baseline`,
`variation`, `boundary`, with the isolation flags and immediate status capture
shown above. All matched the recorded outputs/errors on the local host; no
database, sidecar or bytecode artifacts appeared. No installation, file lesson,
native CLI/C/API, extension or VACUUM execution was performed for this guide.
Continue through the [course index](course/README.md) and each lesson's actual
prerequisites, retaining those boundaries.
