# SQLite setup and operators guide

<a name="operating-the-sqlite-course"></a>

## Before you begin

Start with the supplied folder containing `README.md`, `OPERATORS-GUIDE.md`,
`course/` and `lessons/`. The lessons call this folder the “clone root,”
“repository root,” “course folder” or “course root.” The `course/` subfolder
is one level too deep for lesson paths. You do not need Git to use the supplied
folder. For `SELECT 1 AS answer;`, predict the heading, the number of data
rows and the value. [See the first recorded result](course/01-expressions-null-and-errors.md#try-a-literal).
You can read the [course](course/README.md) without installing anything.

For live practice, [follow the steps for your first session](#start-at-the-sqlite-prompt).
Qualify even help and
version invocations before running them. Use your operating-system shell to
look up and launch `sqlite3`. The current directory is where relative paths
start. For lesson paths like `lessons/001/01-select-literals.sql`, work in a
qualified view of the supplied folder. Use the private working directory
specified by the startup gate when no course files are needed.

If you lack a shell or the folder, see the optional
[installation choices](#obtain-the-sqlite3-command-line-shell) and
[public source options](#get-the-sqlite-lab-source-repository). Those choices
do not reproduce the qualified recorded route. Learners can proceed without
Python or Docker. A source ZIP also avoids needing Git.

## Obtain the sqlite3 command-line shell

If you already have a candidate executable, go straight to the
[shared discovery and startup checks](#identify-and-inspect-your-sqlite-build).
The installation choices here are optional. Package-manager commands install
software, so keep them separate from qualifying startup and the lesson route.
Package versions can differ from the recorded build, and each selected
executable needs its own evidence.

### macOS: Homebrew

With [Homebrew](https://brew.sh/) already installed, run the following.

```sh
brew install sqlite
brew --prefix sqlite
```

The official [sqlite formula](https://formulae.brew.sh/formula/sqlite) is
**keg-only on macOS** because macOS supplies its own SQLite. Both may coexist.
Shell lookup may select either build. Locate the
formula's `bin/sqlite3` under the prefix reported by `brew --prefix sqlite`.
Use that direct executable in the shared checks. Homebrew prefixes vary,
and Apple's executable has its own build and startup qualifications.

### macOS: MacPorts

First install and configure [MacPorts](https://www.macports.org/install.php),
then install the official [sqlite3 port](https://ports.macports.org/port/sqlite3/).

```sh
sudo port install sqlite3
port contents sqlite3
```

Find the installed `bin/sqlite3` in the port contents for the shared checks.
MacPorts is an alternative to Homebrew. Shell lookup may select another copy.

### Debian and Ubuntu

Install the CLI package inside your Debian or Ubuntu environment.

```sh
sudo apt update
sudo apt install sqlite3
```

See the [Debian sqlite3 package](https://packages.debian.org/stable/sqlite3)
and Microsoft's [Ubuntu SQLite instructions](https://learn.microsoft.com/windows/wsl/tutorials/wsl-database#install-sqlite).

### Fedora

On DNF-managed Fedora, install the **sqlite** package to obtain the CLI.

```sh
sudo dnf install sqlite
dnf provides /usr/bin/sqlite3
```

The [official package index](https://packages.fedoraproject.org/pkgs/sqlite/)
and [Fedora 45 sqlite file metadata](https://packages.fedoraproject.org/pkgs/sqlite/sqlite/fedora-45.html)
identify `/usr/bin/sqlite3` (also present in Fedora 44 metadata).
`dnf provides` confirms ownership for your configured repositories. Other
Fedora deployment models may have different package-management procedures.

### Arch Linux

The [official sqlite package file list](https://archlinux.org/packages/core/x86_64/sqlite/files/)
includes `usr/bin/sqlite3`. Install with a full system upgrade, following Arch's
package-management conventions.

```sh
sudo pacman -Syu sqlite
```

### Official SQLite downloads: macOS, Windows and Linux

Use the [official download page](https://www.sqlite.org/download.html) and
[CLI documentation](https://www.sqlite.org/cli.html). Choose a current
**sqlite-tools** bundle containing the command-line shell for your OS and CPU.
Library/DLL-only bundles and source archives serve different purposes.

- **macOS:** select `sqlite-tools-osx-arm64` for Apple Silicon or
  `sqlite-tools-osx-x64` for Intel. The official macOS tools are **unsigned**.
  Extract to a known location and identify its `sqlite3` directly. Shell
  lookup may still select Apple's or a package manager's copy.
- **Windows native:** select `sqlite-tools-win-arm64` or
  `sqlite-tools-win-x64` for the intended architecture. Check **Settings >
  System > About**, under **System type**, to identify your architecture.
  The x86 DLL download supplies a library rather than command-line tools.
  Extract the tools and locate `sqlite3.exe` with the PowerShell steps below.
- **Linux:** the official `sqlite-tools-linux-x64` bundle targets compatible
  x64 systems. ARM64 systems need a matching distribution package or build.
  Identify the extracted `sqlite3` by its direct path. Prefer the distribution
  route where no suitable official precompiled bundle is offered.

Check the archive before extracting it. With a verifier that supports
**SHA3-256**, compute the archive's digest and compare it with the value on
the official download page. Ordinary SHA-256 computes a different digest.
Record the extracted executable's digest separately. Download trust,
OS/architecture compatibility and startup qualification remain separate checks.
Resolve macOS or Windows security warnings through provenance checks and OS
guidance while keeping security controls in place.

### Windows Subsystem for Linux 2

Follow Microsoft's [WSL installation instructions](https://learn.microsoft.com/windows/wsl/install)
to install WSL2 and a Linux distribution. For Ubuntu or Debian, run the
[apt steps above](#debian-and-ubuntu) **inside that distribution**, then use
Linux shell lookup and the shared checks. See Microsoft's
[database tutorial](https://learn.microsoft.com/windows/wsl/tutorials/wsl-database).

Windows and WSL can resolve different PATH entries, filesystem locations and
executables. Select the Linux `sqlite3` inside WSL and keep course source and
execution there, using the Linux path and ownership assumptions. Qualify WSL
startup and each lesson independently. Native Windows qualification and the
recorded Linux/ARM64 observations do not establish WSL behavior.

## Get the sqlite-lab source repository

Skip this step if you have the supplied folder. An optional public clone or
ZIP of [kenjyco/sqlite-lab](https://github.com/kenjyco/sqlite-lab) may contain
different material from the supplied copy. With Git installed and the public
repository accessible, you can clone it and enter its root.

```sh
git clone https://github.com/kenjyco/sqlite-lab.git
cd sqlite-lab
```

Alternatively, choose **Code → Download ZIP** on GitHub, extract the archive,
and enter its **actual extracted directory**. See GitHub's
[source archive guidance](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives).
A clone includes Git history. A source ZIP is a snapshot requiring no Git
installation. The root is the directory containing `README.md`,
`OPERATORS-GUIDE.md`, `course/` and `lessons/`, regardless of its extracted name.

## Identify and inspect your SQLite build

On POSIX shells, use `command -v` for discovery. Bash and Zsh also offer the
optional `type -a sqlite3` to list matches. Neither lookup launches SQLite.

```sh
command -v sqlite3
```

Inspect the result for aliases, functions, shims or wrappers. Resolve the
executable to an absolute path and compare it with your package or extraction
location. If lookup directly identifies the reviewed executable by absolute
path, assign it as shown below. Otherwise set `SQLITE_BIN` to the reviewed
absolute path yourself. For example, use `SQLITE_BIN=/usr/bin/sqlite3` only
if that is the file you inspected. Quote the path in the assignment if it
contains spaces.

```sh
SQLITE_BIN=$(command -v sqlite3)
```

For a reviewed Homebrew installation, you can select the formula's executable
directly even when shell lookup finds a different copy.

```sh
SQLITE_BIN="$(brew --prefix sqlite)/bin/sqlite3"
```

On native Windows, use PowerShell, including a Windows Terminal PowerShell tab.
Replace `C:\Tools\sqlite` with your extraction directory. Find the executable,
check command resolution, and assign `$SQLiteBin` to the reviewed file.

```powershell
Get-ChildItem -LiteralPath 'C:\Tools\sqlite' -Filter sqlite3.exe -Recurse
Get-Command sqlite3.exe -All -ErrorAction SilentlyContinue
$SQLiteBin = (Resolve-Path -LiteralPath 'C:\Tools\sqlite\sqlite3.exe').Path
```

Direct-path invocation avoids changing global PATH. Record OS/architecture,
vendor provenance and executable digest. Obtain the shell build and linked
engine through qualified inspection.

Follow the [runtime and startup gate](#runtime-and-startup-gate) before
invoking the selected executable, including for version or help. Review matching vendor
source or documentation for option support and startup handling without
launching it. Help and version options can be processed after startup files.

Use an existing bounded disposable environment and satisfy the gate's startup,
path, access and closure checks. Each exact invocation needs independent
qualification with its verified isolation flags.

These commands are for **POSIX only**. Qualify startup separately for
`--version` and `--help`. Before running each command, verify that the
selected build accepts `-init /dev/null` and that the override suppresses
default initialization inside the disposable environment.

```sh
"$SQLITE_BIN" -init /dev/null --version
"$SQLITE_BIN" -init /dev/null --help
```

On **native PowerShell**, independently validate Windows startup, quoting,
confinement and empty-init handling. Replace the example below with the full
path of a verified existing empty regular file inside that confined environment.

```powershell
$SQLiteInit = 'C:\SQLiteQualification\empty-init.txt'
# Run each only after its own native startup qualification.
& $SQLiteBin -init $SQLiteInit --version
& $SQLiteBin -init $SQLiteInit --help
```

Validate native Windows equivalents for POSIX redirection and confinement.
If the boundary remains unresolved, read the recorded results or qualify WSL
separately. Inspection evidence applies only to that subprocess. Qualify lesson
sessions independently and keep persistent database filenames out of inspection
checks. Use interactive `.version` or `.help` only in an already qualified
non-destructive session that supports them.

The compatibility target remains **SQLite 3.43.2**. Recorded native runs used
**Linux/ARM64 SQLite 3.49.2**, distinct from historical Python binding
observations. Qualify the lesson's capability, input, connection and storage
gates separately. For FTS5 and R*Tree, use each lesson’s module check. A version
number alone cannot establish safe-mode, extension or VFS behavior.

## Find the course and qualify your route

From the supplied folder, use these entry points.

- [README.md](README.md) provides orientation and topic entry points.
- [course/README.md](course/README.md) links the 16 connected teaching chapters,
  with names such as `course/01-expressions-null-and-errors.md`. The
  [lesson index](course/README.md#lesson-index) gives the 45 lesson procedures.
- The [operator rules below](#start-at-the-sqlite-prompt) give the detailed
  execution contracts.
- [lessons/001/README.md](lessons/001/README.md) gives the first lesson procedure.
  Lesson directories use three-digit numbers such as `lessons/001/`. Each
  runnable lesson supplies complete numbered SQL files and, where needed,
  `setup.sql`. Documentary lessons can be read directly.

Read the lesson procedure and all required inputs before replay. A fixture is
supplied starting data and schema, usually in `setup.sql`. Load it once when
called for, then run the complete numbered file in order on the same connection.
Qualify each safe-mode typed-input session, confined non-safe `.read` route,
batch route, owned file-backed open and multi-process WAL schedule separately.

Continue below for the exact startup, input, ownership, timeout, evidence and
cleanup contracts. If a boundary cannot be qualified, keep reading the recorded
results instead. Replay requires the lesson's specific gates. VACUUM execution
remains parked.

## Runtime and startup gate

Use an existing reviewed executable and a bounded disposable environment.
Identify OS and architecture, vendor provenance and binary digest. Establish
the shell build and linked engine through qualified inspection. Review the
invocation's arguments, loader environment and inherited file descriptors.
Reconcile default startup-file lookup and explicit empty-init handling,
account-home fallback, HOME and XDG, editor, history and temporary paths.
Use a private owned working directory and synthetic paths. Deny access to
personal homes and databases, credentials, network, child commands and
writes to learner sources.

The [upstream 3.43.2 source](https://www.sqlite.org/2023/sqlite-amalgamation-3430200.zip)
shows that the first argument pass in `shell.c` supplies the explicit init path
to `process_sqliterc`. With an override, that routine skips default lookup.
Startup comes before the later processing of `--version` and `--help`. Default
lookup checks XDG configuration and can consult the account home from
`getpwuid()` before `HOME`. Changing `HOME` alone is insufficient.

Match the selected vendor build to its source or obtain separately authorized
startup-only evidence in a fully isolated disposable account or container.
For a startup-only test, check benign synthetic markers at every default init
location found in the source, with and without the verified empty-init override.
Require the override to suppress the marker. Never read personal init files.
Observe benign input, prompt return, quit and actual process closure. Check
permitted effects and exclusions. Qualify every exact invocation on its own,
including each help and version request, before running it. Use a verified
native empty-init equivalent and native quoting off POSIX. If any boundary is
unresolved, read the recorded session instead.

The compatibility target is SQLite 3.43.2. Version minima help screen a build
for a feature. Use the lesson's actual capability check. Upstream source is
not runtime evidence for a vendor build, and a host binding's version does not
establish the CLI version. Native acceptance on 3.43.2, including Apple's
shell, and ordinary macOS startup and replay remain unverified.

## Start at the SQLite prompt

For a first run, follow [Lesson 001](lessons/001/README.md). You can also
[read the recorded session](course/01-expressions-null-and-errors.md#try-a-literal)
without starting a program.

1. **Before launching**, inspect the lesson and its SQL. Work from the
   supplied folder for relative paths. [Identify the executable](#identify-and-inspect-your-sqlite-build)
   in your operating-system shell. Choose one input route below and
   [qualify that exact launch](#runtime-and-startup-gate). Read the lesson’s
   capability checks before starting. If you cannot establish the required
   isolation, use the recorded results.
2. **In your operating-system shell**, start a fresh connection for each
   independent memory exercise. Use the [launch for your route](#replay-a-fixed-memory-case)
   without `-bail` for interactive work. Pass exactly `:memory:` as the
   database argument. Adding a directory would turn it into a file path.
3. **At the `sqlite>` prompt**, [set the display once](#set-the-display-once-per-connection).
   The shell handles dot commands. It passes SQL statements ending in a
   semicolon to the engine and displays the rows the engine returns.
4. **On that connection**, enter any required fixture once. Wait for the
   prompt and check its output before proceeding. Run the complete numbered
   file, then any marked manual exercise. Follow the lesson through each
   expected error and its recovery.
5. **To finish**, enter `.quit` on its own line. Wait for exit and
   [check the status](#replay-a-fixed-memory-case). Closing the connection
   discards this in-memory database. To repeat the exercise, start fresh.

A *connection*, also called a handle, is the engine's open link to its
database. The [file lessons](#treat-file-lessons-as-a-separate-operation)
specify when to keep a handle open and when to close and reopen it.

### Choose one input route

| Route | Use and evidence boundary |
|---|---|
| **A · Type or paste reviewed SQL** | For eligible SQL-only exercises, retain safe mode in a separately qualified interactive launch. Enter the complete fixture if prescribed, then the numbered SQL and any manual exercise at the returned prompt. |
| **B · Interactive local `.read`** | Use the literal `.read` commands in the lesson, in order, on the named connection. SQLite 3.49.2 refuses `.read` in safe mode. This route requires a separate qualified **non-safe-mode** launch with stronger outer access limits; never disable protections mid-session or use a nonce. |
| **C · Batch stdin** | Standard input (`stdin`) carries the complete numbered file after any required whole fixture to one fresh, separately qualified process. Send the exact bytes and preserve the specified bail and display settings. Keep normal output (`stdout`) separate from diagnostics (`stderr`). EOF marks the end of input. Wait for the child to terminate and record its actual exit status or terminating signal. |

For B, work from the course folder only in a qualified view exposing the exact
reviewed inputs as immutable regular files with trusted ancestors, no symlinks
or substitutions and read-only access. Check exact bytes before and after.
Permit only the exact literal operands named by the lesson, such as
`lessons/002/setup.sql` and `lessons/002/01-order-and-filter.sql`. Exclude pipe-prefixed
input, nested reads, other dot commands in files, extension loading, file
functions, external attachments and unreviewed SQL. Confine access to the
trusted runtime, required terminal paths and reviewed inputs.

The recorded [FTS5](lessons/036/README.md) and [R*Tree](lessons/037/README.md)
routes each require their own confined non-safe qualification even for typed
SQL. Check the lesson's built-in module and baseline result before advancing.
Safe-mode module replay remains unverified. Safe mode on the reviewed build
also denies ATTACH. Qualify a separate confined non-safe launch for Lesson
044's exact literal-memory attachment. Never bypass safe mode mid-session.
[CLI input and safe mode](https://www.sqlite.org/cli.html) · [Lesson 044 isolation gate](lessons/044/README.md#open-a-fresh-memory-connection-for-each-branch)

### Set the display once per connection

Enter each line at the first prompt of a fresh interactive memory session.
Then apply any extra settings in the lesson.

```text
.mode box
.headers on
.nullvalue NULL
.bail off
.show
```

On the recorded build, `.show` reports box mode, headers on, the NULL
display and `filename: :memory:`. It does not report `.bail`. Set that
directly and check that the recovery result and prompt appear after a
deliberate error. [Try the first file](#run-the-first-memory-example).

### Follow the recorded shell session

[Chapter 01](course/01-expressions-null-and-errors.md) used the Alpine
Linux/ARM64 package `sqlite-3.49.2-r1` with engine 3.49.2. Ordinary macOS
startup, including editor and history behavior, remains unverified.

**How the recorded session started.** The selected executable was `/usr/bin/sqlite3` (SHA-256 `8b74dcda9e8fd95f59644448d95678efdb3622557a4b6f7e2998c234978442ad`). In an isolated environment with an empty working directory, the launch was `/usr/bin/sqlite3 -safe -init /dev/null :memory:`. The final argument selects a new in-memory database. The shell read the empty init file. Its editor and history still used separate, synthetic files. The process could reach neither personal files nor the network. These conditions qualified that particular launch. Changing HOME or copying the command into a personal shell does not establish them.

In that session, `SELECT NULL AS answer;` displayed a box with one cell marked `NULL`. The next statement, `SELECT 8 WHERE NULL;`, returned straight to the prompt. The misspelled `SELEC 1 AS answer;` produced a syntax diagnostic. Entering `SELECT 1 AS answer;` at the next prompt displayed 1 under `answer`. The chapter pairs each input with its screen output.

After `.quit`, the teaching process exited with status 1 after its deliberate errors. The process check found the shell and its observer closed. The working and temporary directories were empty, and the interactive history had been saved in the designated synthetic location.

## Choose reading or execution

The [lesson index](course/README.md#lesson-index) links all 45 lessons. Read a
lesson's prediction and recorded results when its startup or capability gate
cannot be met. An unavailable optional feature does not block independent
branches.

## Replay a fixed memory case

Inspect the numbered file and any fixture. For qualified POSIX typed input on
an eligible SQL-only route, use `"$SQLITE_BIN" -safe -init /dev/null :memory:`
and enter the reviewed SQL. For confined file loading, separately qualify
and launch `"$SQLITE_BIN" -init /dev/null :memory:` from the course folder.
When loading a file at that prompt, use only its literal `.read` command
from the lesson. Enter settings and any manual statements separately.
After entering a fixture interactively, wait for the prompt to return without
an unexpected diagnostic. A fixture such as the Lesson 002 setup, which contains
only `CREATE` and `INSERT`, can return to the prompt without printing rows.
Check setup rows only where the lesson specifies them. Stop before loading the
teaching file if setup produces an unexpected result or any error.

Check expected results, intentional diagnostics and recovery rows. A typed
statement and a file load can report different line numbers for the same
error. Locate the failing statement and compare the reason. Quit and wait
before opening a fresh branch.

For an expected-error file, set `.bail off` and launch without `-bail`. Check
continuation by looking for the recovery result and returned prompt. A deliberate
error can leave status 1 even when subsequent statements succeeded. At POSIX
shell return, record the waited status immediately with `printf 'exit=%s\n' "$?"`.
In 008, `.echo on` makes the final `LIMIT 0` statement visible despite its empty
result. The manual exercises in 001–003 and 010 follow their successful files.

In [020](lessons/020/README.md) and [041](lessons/041/README.md), set and read
back `PRAGMA foreign_keys` outside a transaction on the actual fresh handle
that will run the file. Follow the branch's required sequence and stop before
loading if any readback is wrong or absent. In 032–034, use `.explain off`
with headers on to show raw plan or instruction columns as specified.

For qualified batch replay, keep the required fixture and whole numbered file
on the same connection. Use the prescribed continuation behavior for expected
errors. Record exact input, stdout, stderr, EOF and the actual waited status or
signal separately. A NULL cell belongs to a row. An empty result may print no
heading or box. Distinguish the engine result, version-dependent plan text, CLI
display and final process status. Write down predictions before running and keep
blocked or unexecuted branches separate from observations.

In the qualified POSIX batch route, Lesson 001 uses its full SQL file:

```sh
"$SQLITE_BIN" -safe -init /dev/null -batch -bail -box -header -nullvalue NULL :memory: < lessons/001/01-select-literals.sql
```

Lesson 001’s full file selects the literal `2` in its second statement.
Lesson 002 uses the full setup and then the full lesson in one fresh
process. Its empty result adds no box. The recorded Linux/ARM64 SQLite 3.49.2
runs verified both exact boxed whole-file batches with status 0. Neither input
included the manual interactive error.

### Seven separate batch cases

A prompt lets you correct a mistake on the same connection. A batch with
`-bail` ends at the first error. To see what each input does on its own,
the following comparison used **seven fresh processes** on Linux/ARM64
SQLite 3.49.2. Each received one input through standard input, followed by EOF.

The original batch convention uses list output with pipe separators and
headings off unless requested. These seven cases requested headings.
The exact POSIX launch below requires its **own confined non-safe
qualification** before use. Never switch a running shell out of safe mode.

```sh
"$SQLITE_BIN" -init /dev/null -batch -bail -header -list -separator '|' -nullvalue NULL :memory:
```

For 001, the statement in the table was the entire input. For **each**
002 case, the input began with the full [setup](lessons/002/setup.sql)
that inserts beta before alpha, followed by just the indicated statement.
The numbered [001 file](lessons/001/01-select-literals.sql) uses the literal
`2` where the arithmetic case below calculates it.

| Case | Final statement | Observed output in order | Exit |
|---|---|---|---|
| 001 · Literal | `SELECT 1 AS answer;` | `answer` then `1` | 0 |
| 001 · Arithmetic | `SELECT 1 + 1 AS answer;` | `answer` then `2` | 0 |
| 001 · Typo | `SELEC 1 AS answer;` | Syntax error at `SELEC` | 1 |
| 002 · Ordered | `SELECT label FROM sample ORDER BY n;` | `label`, `alpha`, `beta` | 0 |
| 002 · Filtered | `SELECT label FROM sample WHERE n > 1 ORDER BY n;` | `label` then `beta` | 0 |
| 002 · Empty | `SELECT label FROM sample WHERE n > 2 ORDER BY n;` | No heading or data | 0 |
| 002 · Rejected | `INSERT INTO sample VALUES (NULL,'bad');` | `NOT NULL constraint failed: sample.n (19)` | 1 |

Successful cases wrote nothing to stderr. The empty case also wrote zero
bytes to stdout. Both failures wrote only to stderr. The exit status and
diagnostic distinguish an empty result from a rejected statement. These
observations leave native 3.43.2 and ordinary macOS replay unverified.

## Run the first memory example

Start on a fresh [qualified `:memory:` connection](#start-at-the-sqlite-prompt)
with the [display settings](#set-the-display-once-per-connection). Lesson 001 needs no fixture. Type both
reviewed statements in order at a qualified safe prompt, or enter
`.read lessons/001/01-select-literals.sql` in a separately qualified confined
non-safe shell. The heading stays `answer` as the value changes from 1 to 2.
Enter the marked typo manually. Correct it at the returned prompt, check the
row and prompt, then quit and wait for the actual status.
[Lesson 001](lessons/001/README.md) · [01-select-literals.sql](lessons/001/01-select-literals.sql)

For Lesson 002, start fresh and enter setup once. In the separately
qualified file-load route, use `.read lessons/002/setup.sql`, wait for
the prompt, then use `.read lessons/002/01-order-and-filter.sql` for the three
successful queries. Predict two labels, one, then zero. After the
attempted NULL insertion, repeat the first SELECT and check that alpha
and beta survive. Quit and wait.
[Lesson 002](lessons/002/README.md) · [setup.sql](lessons/002/setup.sql) · [01-order-and-filter.sql](lessons/002/01-order-and-filter.sql)

## Try windows after the relational prerequisites

One fresh connection holds the three-row fixture for both frame queries.
With ROWS the running sums are 1, 3 and 6. With RANGE the two peers
at `k=1` both get sum 3 and rank 1. After the invalid window call in `WHERE`,
the recovery SELECT builds a fresh `VALUES(1),(2)` row source and returns
1 and 2. What does this successful read establish? It shows that the same
connection could run another statement after the diagnostic. It did not read
back the three-row fixture. Quit and wait before reloading the fixture.
[Window baseline](lessons/028/README.md#baseline--accumulate-values-by-row-position) · [setup.sql](lessons/028/setup.sql) · [01-window-frames-and-placement.sql](lessons/028/01-window-frames-and-placement.sql)

## Treat file lessons as a separate operation

Persistence, rollback locking, WAL and backup require their own exact
authorized procedures. Their reviewed Linux/ARM64 SQLite 3.49.2 runs
establish clean reopen, the observed lock/checkpoint schedule and an
independent backup on supported local storage. Start by reading each
applicable procedure, fixture and numbered files, before any database open.
[Owned file protocol](#owned-file-protocol) · [Concurrency protocol](#concurrency-protocol)

| Lesson | Exact operator entry | Source |
|---|---|---|
| 029 persistence | [Qualify the SQLite shell](lessons/029/README.md#1-qualify-the-sqlite-shell) · [Owned-file gate before mkdir or SQL](lessons/029/README.md#2-owned-file-gate-before-mkdir-or-sql) | [setup.sql](lessons/029/setup.sql) · [01-commit-marker.sql](lessons/029/01-commit-marker.sql) · [02-read-committed-marker.sql](lessons/029/02-read-committed-marker.sql) · [03-rollback-second-marker.sql](lessons/029/03-rollback-second-marker.sql) · [04-inspect-pages.sql](lessons/029/04-inspect-pages.sql) · [05-final-read.sql](lessons/029/05-final-read.sql) |
| 030 rollback locks | [Owned-directory gate](lessons/030/README.md#owned-directory-gate-before-mkdir-or-execution) | [setup.sql](lessons/030/setup.sql) · [01-check-journal-mode.sql](lessons/030/01-check-journal-mode.sql) · [02-reserve-writer.sql](lessons/030/02-reserve-writer.sql) · [03-release-transaction.sql](lessons/030/03-release-transaction.sql) · [04-commit-first-update.sql](lessons/030/04-commit-first-update.sql) · [05-hold-read-lock.sql](lessons/030/05-hold-read-lock.sql) · [06-update-under-reader.sql](lessons/030/06-update-under-reader.sql) · [07-retry-commit.sql](lessons/030/07-retry-commit.sql) · [08-hold-exclusive-lock.sql](lessons/030/08-hold-exclusive-lock.sql) · [09-read-counter.sql](lessons/030/09-read-counter.sql) |
| 031 WAL | [Owned-directory gate](lessons/031/README.md#owned-directory-gate) | [setup.sql](lessons/031/setup.sql) · [01-check-wal-settings.sql](lessons/031/01-check-wal-settings.sql) · [02-open-snapshot.sql](lessons/031/02-open-snapshot.sql) · [03-commit-new-value.sql](lessons/031/03-commit-new-value.sql) · [04-read-counter.sql](lessons/031/04-read-counter.sql) · [05-full-checkpoint.sql](lessons/031/05-full-checkpoint.sql) · [06-refresh-snapshot.sql](lessons/031/06-refresh-snapshot.sql) · [07-reserve-writer.sql](lessons/031/07-reserve-writer.sql) · [08-release-writer.sql](lessons/031/08-release-writer.sql) · [09-confirm-writer-release.sql](lessons/031/09-confirm-writer-release.sql) |
| 042 backup | [Qualify the shell and backup route](lessons/042/README.md#qualify-the-shell-and-backup-route) · [Owned-file gate before mkdir or SQL](lessons/042/README.md#owned-file-gate-before-mkdir-or-sql) | [setup.sql](lessons/042/setup.sql) · [01-read-tokens.sql](lessons/042/01-read-tokens.sql) · [02-check-copy-integrity.sql](lessons/042/02-check-copy-integrity.sql) · [03-add-elm-to-source.sql](lessons/042/03-add-elm-to-source.sql) |

Load each phase on its specified handle and honor every close and reopen.
For Lesson 042, qualify `.backup` for the selected CLI and literal
destinations. Close the producing handles before reopening the copy read-only
in a separate process. Preserve the independent reviewer’s copy check before
the source change. Check both files after the change and failed destination.

## Owned file protocol

Require explicit authorization and exclusive use on local storage with
supported SQLite locking. Inspect the lexical and physical routes into the
course folder, including every ancestor and `.scratch` if present, without
following symlinks. Require ordinary directories with trusted ownership as
specified in the lesson. Check permissions, group access and ACLs for
exclusive use. Mode and free-space checks alone cannot establish exclusive
use or supported locks. Leave permissions alone if the gate fails.

Use only the lesson's exact `.scratch/gNNN` directory. Reject any pre-existing
lesson directory, even an empty one or a dangling link. If `.scratch` is absent,
create it with `mkdir -m 700 .scratch` only after checking its parent and free
space. Verify that the new `.scratch` is an ordinary directory you own with
mode 0700. If `.scratch` already exists, require an owned ordinary directory
with trusted ownership and conservative private access. Follow the lesson’s
private mode checks. Create each new lesson directory separately with
`mkdir -m 700` and the literal lesson path. Do not use `-p`. Verify current
ownership, mode 0700 and an empty inventory. Require at least **10 MiB free**
throughout (`df -k` Available at least 10240 blocks). Keep every permitted file **below 1 MiB**.

Use `umask 077` where prescribed. Follow the lesson's reservation and absence
checks before opening anything. Never start a trial with a pre-existing
database. Allowed basenames are `state.db` in 029, `locks.db` in 030, `snap.db`
in 031, and `source.db` and `copy.db` in 042, with only the named companions
formed by adding `-journal`, `-wal` or `-shm` to those basenames. Inventory the
exact paths before and after open and close and at the lesson's checkpoints.
Verify type, current owner, private mode, single link and size. Record device
and inode for the checked directories and files and recheck identities before
opens, reopens and cleanup. Stop on replacement, growth beyond the bound, an
unexpected path or an unexplained sidecar, including a super-journal.

For cleanup, finish or roll back transactions, finalize statements, close
handles and wait for every owned process to exit. Check exact paths for holders
with a reviewed native inspector and account for its visibility limits. If
closure, ownership, inventory or identity is uncertain, stop and preserve the
files. Remove only individually verified, present, owned regular non-symlink
files using the lesson's explicit `rm -- path` lines. Skip absent companions.
Use `rmdir` on the lesson directory only once empty and leave `.scratch` alone.
Record before and after inventories. Do not use recursive deletion, globbed
sidecar removal, `git clean` or an unconditional cleanup script. Ignore rules
provide no protection and do not make an ignored file safe to delete.

A `mode=ro` WAL reopen may create allowed WAL/SHM companions. Never remove live
journal/WAL/SHM files or copy an unknown live `.db` alone as a backup. The
[WAL documentation](https://www.sqlite.org/wal.html) explains companion-file
state. The [backup lesson](lessons/042/README.md) uses engine-mediated backup,
supported by the [SQLite backup API](https://www.sqlite.org/backup.html).
VACUUM execution is parked. Its temp-file selection and containment gate
remain unresolved. [Hypothetical maintenance contract and future gate](lessons/043/README.md)

## Concurrency protocol

For 030 and 031, use the exact startup flags and path in the lesson from the
course folder. Verify two distinct foreground processes A and B on the same
owned file. Keep the named handles open across the scheduled steps, with
`.timeout 0` and `.bail off`. Wait for the exact result or diagnostic, the
printed acknowledgment and the prompt before advancing. Allow at most 60
seconds per step within 300 seconds total, reserving 10 seconds for shutdown.
Use the scheduled release or rollback after each lock boundary. Do not use
background jobs, arbitrary sleeps or speculative retries. `SQLITE_BUSY`
records a boundary. It is not a reason to retry indefinitely.

On timeout or unexpected behavior, stop sending lesson input. Interrupt only
owned sessions if needed, roll back where responsive, then close and confirm
termination. Preserve files if closure is uncertain. For the final check, wait
for both original processes to terminate before opening the new read-only
connection required by the lesson.

In the reviewed Linux/ARM64 SQLite 3.49.2 WAL schedule, the stale update and
writer contention both printed `database is locked (5)`, with different
transaction states. The lesson keeps a reader open across an acknowledged
serial sequence of operations. Do not overlap write and checkpoint attempts.
The [upstream WAL-reset advisory](https://www.sqlite.org/wal.html#the_wal_reset_bug)
describes a rare corruption hazard when attempts to write or checkpoint
coincide on separate connections to one WAL file in different threads or
processes. Upstream says it likely affects 3.7.0 through 3.51.2 and was fixed
in 3.51.3, with backports in 3.44.6 and 3.50.7. The lesson's 3.43.2 minimum
is a capability floor and does not establish patch status. Confirm vendor
patch status separately. The historical observations establish only the
scheduled behavior. There is no defect experiment or new WAL run.

## Troubleshoot the smallest relevant boundary

| Observation | Check |
|---|---|
| Startup cannot be qualified | Use the recorded prompt and read the numbered SQL files. Version output alone cannot establish isolation. |
| `.read` refused in safe mode | Use the separately qualified non-safe file-load route, or read the recorded results. |
| Successful SELECT displays no rows | Check the actual returned prompt or EOF and compare with a one-row NULL query. |
| Error followed by a successful read | Preserve the original diagnostic and the readback. The earlier error can still determine final process status. |
| Setup error or unexpected state | Quit and wait. Start fresh with the fixture once after checking the exact branch. |
| Unsupported module or syntax | Read that lesson's capability gate and preserve the diagnostic. Continue with independent lessons. |
| Scratch path already exists or closure is uncertain | Stop before opening or deleting anything. Preserve the exact path and inventory. |

## Read references with their evidence limits

The [CLI manual](https://www.sqlite.org/cli.html) describes current shell
features. The [3.49.2 shell source](https://raw.githubusercontent.com/sqlite/sqlite/version-3.49.2/src/shell.c.in)
anchors the verified build's startup and command behavior. The
[historical binding evidence](#historical-binding-evidence) comes from a
separate environment. Consult each lesson's build and capability gates
before applying either set of observations to another installation.

## Historical binding evidence

The original 40 runnable lessons used Python 3.12.7 linked to SQLite 3.43.2.
Python represents SQL NULL as `None` and zero fetched rows as `[]`. Exception
classes, extended error metadata, output labels and exit conventions describe
that binding. The historical missing-collation code 257 is a binding
observation. Report a CLI code only if the CLI exposes it.

The historical setting `connection.isolation_level = None` suppressed the
binding's implicit BEGIN so that explicit transactions and SQLite's own
implicit transactions kept their intended scopes. One host call could prepare
SQL and begin stepping it, surfacing errors from either stage. The numbered
files exercise the corresponding SQL with the shell's own display, diagnostics
and exit behavior. The native API studies separate C pointer and callback
ownership from these shell and host observations.

## Documentation contracts

For a documentary lesson, read the cited official pages, record the access
date and version applicability, and fill the specified call or state table.
This is documentary evidence. It does not require compiling callbacks,
loading extensions, altering a VFS, crash tests or host setup. An optional
executable trace needs its own bounded procedure, an existing toolchain and
library version evidence. Do not invent commands for missing artifacts or
report predictions as observed results. Source review, native verification
and acceptance are separate checks.

## Resource and trust limits

Memory cases use only the supplied toy data and one connection at a time for
an independent branch. Keep them to at most 100 rows, usually fewer than ten.
Exclude personal databases, network access, file functions, arbitrary SQL,
extension loading and external attachments. Do not add clock-dependent or
random inputs, unbounded recursion or benchmarks. Keep temporary work in
memory where prescribed for sorting or large expressions. Do not enlarge a
fixture to force a disk spill. Close the connection to discard its state.

File and concurrency procedures change only the limits they name. SQLite
opens can create files, recover journals and obtain locks. Read-only opens
can have filesystem effects too. Stop on unexpected files, capability gaps,
diagnostics, resource growth or permission denials. Read the recorded results
when a gate fails. Do not install a feature or substitute a result to pass a
lesson gate.
