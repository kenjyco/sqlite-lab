# SQLite setup and operators guide

<a name="operating-the-sqlite-course"></a>

## Before you begin

You can read the [course](course/README.md) and recorded results without
installing anything. For live replay, obtain the SQLite command-line shell
and the sqlite-lab source repository, identify the shell executable, and qualify
each intended invocation before running it. This includes help and version
checks as well as lesson sessions.

1. [Obtain the sqlite3 command-line shell](#obtain-the-sqlite3-command-line-shell).
2. [Get the sqlite-lab source repository](#get-the-sqlite-lab-source-repository).
3. [Identify and inspect your SQLite build](#identify-and-inspect-your-sqlite-build).
4. [Find the course and qualify your route](#find-the-course-and-qualify-your-route).
5. Continue into [the existing operator rules](#start-at-the-sqlite-prompt).

Learners can proceed without Python or Docker. A source archive also avoids
needing Git. The routes below describe official distribution options.
Recorded native execution evidence covers Linux/ARM64 SQLite 3.49.2, and
ordinary macOS startup and replay remain unverified.

## Obtain the sqlite3 command-line shell

Choose **one** route for your environment, then
[get the sqlite-lab source repository](#get-the-sqlite-lab-source-repository)
before following the
[shared discovery and startup checks](#identify-and-inspect-your-sqlite-build).
Package-manager commands install software. Keep installation separate from
qualifying startup and the lesson route. Package versions can differ from the
recorded build, and each selected executable needs its own evidence.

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

The public source is [kenjyco/sqlite-lab](https://github.com/kenjyco/sqlite-lab).
With Git installed and the public repository accessible, clone it and enter
its root.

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

Inspect the result for aliases, functions or wrappers. Resolve the executable's
absolute path and compare it with your package or extraction location. For a
reviewed Homebrew installation, select the executable under its formula prefix.
For another route, assign its reviewed absolute path to the same variable.

```sh
SQLITE_BIN="$(brew --prefix sqlite)/bin/sqlite3"  # Homebrew only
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

Follow the canonical [runtime and startup gate](goals/CONVENTIONS.md#runtime-and-startup-gate)
and [Before a new launch](#start-at-the-sqlite-prompt) before invoking the
selected executable, including for version or help. Review matching vendor
source or documentation for option support and startup handling without
launching it. Help and version options can be processed after startup files.

Use an existing bounded disposable environment and satisfy the gate's startup,
path, access and closure checks. Each exact invocation needs independent
qualification with its verified isolation flags.

On **POSIX only**, use these candidates once qualified. Verify that the selected
build accepts explicit `-init /dev/null` and that it suppresses default
initialization inside the boundary.

```sh
# Run each only after its own startup qualification.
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

Start at the repository root and open these entry points.

- [README.md](README.md) provides orientation and topic entry points.
- [course/README.md](course/README.md) links the 16 connected teaching chapters,
  with names such as `course/01-expressions-null-and-errors.md`.
- The [operator rules below](#start-at-the-sqlite-prompt) give the detailed
  execution contracts.
- [lessons/001/README.md](lessons/001/README.md) gives the first lesson procedure.
  Lesson directories use three-digit numbers such as `lessons/001/`. Each
  runnable lesson supplies complete numbered SQL files and, where needed,
  `setup.sql`. Documentary lessons can be read directly.

Read the lesson procedure and all required inputs before replay. Run complete
numbered files. Preserve fixture order and fresh versus continuing connections.
Qualify each safe-mode typed-input session, confined non-safe `.read` route,
batch route, owned file-backed open and multi-process WAL schedule separately.

Continue below for the exact startup, input, ownership, timeout, evidence and
cleanup contracts. If a boundary cannot be qualified, keep reading the recorded
results instead. Replay requires the lesson's specific gates. VACUUM execution
remains parked.

## Start at the SQLite prompt

[Chapter 01](course/01-expressions-null-and-errors.md) follows one native shell from its first prompt to exit. Read it directly if you want to try predicting results. The session used Alpine Linux/ARM64, package `sqlite-3.49.2-r1`, with the SQLite 3.49.2 engine. Lesson 002 also has verified interactive setup and query file loads and separate batch input. An ordinary macOS shell launch, including its editor and history behavior, remains unverified.

**How the recorded session started.** The selected executable was `/usr/bin/sqlite3` (SHA-256 `8b74dcda9e8fd95f59644448d95678efdb3622557a4b6f7e2998c234978442ad`). In an isolated environment with an empty working directory, the launch was `/usr/bin/sqlite3 -safe -init /dev/null :memory:`. The final argument selects a new in-memory database. The shell read the empty init file. Its editor and history still used separate, synthetic files. The process could reach neither personal files nor the network. These conditions qualified that particular launch. Changing HOME or copying the command into a personal shell does not establish them.

**Before a new launch.** Identify the direct executable, OS/architecture, vendor
provenance, digest, shell build and linked engine. Independently qualify its
startup in an existing bounded disposable environment before SQL, even before
help/version requests: reconcile default rc lookup and explicit empty-init
handling, account-home fallback, HOME/XDG, editor, history and temporary paths.
Use a private owned cwd and synthetic paths; deny personal homes/databases,
credentials, network, child commands and writes to learner sources. Review
argv, loader environment and inherited descriptors. Observe benign input,
prompt return, quit and actual child closure; check permitted effects and
exclusions. Qualify a new build with its own startup evidence. If the
boundary or startup behavior is unresolved, read the recorded session.

**Input routes after qualification.** Every memory session must select literal,
unadorned `:memory:`—not a filename or path ending in that text. Its database
belongs to one connection and disappears on close; separate processes share
no fixture. Qualify each distinct interactive/batch and safe/non-safe startup.

| Route | Use and evidence boundary |
|---|---|
| **A · Type or paste reviewed SQL** | Use a qualified interactive launch and enter the manual prompt exercises specified by the lesson after its numbered file returns. |
| **B · Interactive local `.read`** | Use the literal .read commands in the lesson, in order, on the named connection. SQLite 3.49.2 refuses `.read` in safe mode. This route requires a separate qualified **non-safe-mode** launch with stronger outer access limits; never disable protections mid-session or use a nonce. |
| **C · Batch stdin** | Feed the entire numbered file after any required whole fixture to one fresh, separately qualified process. Use the prescribed bail and display settings. Check byte delivery, keep stdout and stderr separate, and record the waited status or signal at EOF. |

For B, work from the repository root only in a qualified view exposing the exact
reviewed inputs as immutable regular files with trusted ancestors, no symlinks
or substitutions and read-only access. Check exact bytes before and after.
Permit only the exact literal operands named by the lesson, such as
`lessons/002/setup.sql` and `lessons/002/01-order-and-filter.sql`. Exclude pipe-prefixed
input, nested reads, other dot commands in files, extension loading, file
functions, external attachments and unreviewed SQL. Confine access to the
trusted runtime, required terminal paths and reviewed inputs. For Lesson
044, safe mode on the reviewed build also denies ATTACH. Qualify a separate
non-safe launch for its exact literal-memory attachment.
[CLI input and safe mode](https://www.sqlite.org/cli.html) · [Lesson 044 isolation gate](lessons/044/README.md#open-a-fresh-memory-connection-for-each-branch)

**Display at the prompt.** At the `sqlite>` prompt, the following
**shell dot commands** selected the display. A new qualified interactive replay
needs these settings and their readback checked on its identified build. Enter
each on its own line. The shell showed the selected settings at `.show`. The
final line allowed input to continue after a SQL error.

```text
.mode box
.headers on
.nullvalue NULL
.show
.bail off
```

**SQL** ends with a semicolon. For example, `SELECT NULL AS answer;` displayed a box with one cell marked `NULL`. The next statement, `SELECT 8 WHERE NULL;`, returned straight to the prompt. The misspelled `SELEC 1 AS answer;` produced a syntax diagnostic. Entering `SELECT 1 AS answer;` at the next prompt displayed 1 under `answer`. The chapter pairs each input with its screen output.

To leave the shell, enter `.quit` on its own line. The teaching process exited with status 1 after its deliberate errors. The process check found the shell and its observer closed. The working and temporary directories were empty, and the interactive history had been saved in the designated synthetic location. For current SQL-native source practice, see [Run the first memory example](#run-the-first-memory-example). To repeat, wait for exit, open a new qualified literal `:memory:` connection and begin again. No file-backed database is needed.

## Choose reading or execution

You can read the predictions and results without starting a shell. The
[goal index](goals/README.md#goal-index) links all 45 lessons. To execute a
memory case, identify an installed command with `command -v sqlite3`,
resolve the reviewed direct executable, and use `SQLITE_BIN` for its
absolute path. Qualify startup before invoking it, then confirm the
build and version. The compatibility target is SQLite 3.43.2. Use
the actual capability probe in the lesson. An unavailable optional
feature can be read while independent branches continue.
[Runtime and startup gate](goals/CONVENTIONS.md#runtime-and-startup-gate)

## Replay a fixed memory case

From the clone root, inspect the numbered file and any fixture in the lesson. After qualifying startup and confinement, launch `"$SQLITE_BIN" -init /dev/null :memory:`. At this non-safe prompt, use the literal `.read` commands shown there. Inspect the fixture result before loading the teaching file. Check the expected output, including every intentional error and the readback that follows it. Use `.quit` and wait before starting a fresh branch.

For an expected-error file use `.bail off` and launch without `-bail`. A returned prompt confirms that the file finished. A nonzero waited status records a diagnostic even when subsequent statements succeeded. In 008, `.echo on` makes the final LIMIT 0 visible despite its empty result. The four manual prompt exercises run after their successful files.

For qualified batch replay of a memory file, deliver its complete bytes at stdin after any required fixture, on the same connection. Enable continuation for an expected error. Capture stdout, stderr, EOF and waited status separately. Check each recovery row. Use the interactive same-handle setting gate in 020/041 and the qualified handle schedules in the four file-backed lessons.

In the qualified POSIX batch route, Lesson 001 uses its full SQL file:

```sh
"$SQLITE_BIN" -safe -init /dev/null -batch -bail -box -header -nullvalue NULL :memory: < lessons/001/01-select-literals.sql
```

Lesson 002 uses the full setup and then the full lesson in one fresh
process. Its empty result adds no box. The pilot verified both exact
positive batch inputs, separate from the interactive diagnostics.

## Run the first memory example

In a fresh qualified non-safe shell, enter `.read lessons/001/01-select-literals.sql`. The heading stays
`answer` as the value changes from 1 to 2. Enter the marked typo
manually, correct it at the returned prompt, then quit.
[Lesson 001](lessons/001/README.md) · [01-select-literals.sql](lessons/001/01-select-literals.sql)

For Lesson 002, start fresh and enter setup once. In the separately
qualified file-load route, use `.read lessons/002/setup.sql`, wait for
the prompt, then use `.read lessons/002/01-order-and-filter.sql` for the three
successful queries. Predict two labels, one, then zero. After the
attempted NULL insertion, repeat the first SELECT and check that alpha
and beta survive. Quit and wait.
[Lesson 002](lessons/002/README.md) · [setup.sql](lessons/002/setup.sql) · [01-order-and-filter.sql](lessons/002/01-order-and-filter.sql)

## Try windows after the relational prerequisites

One fresh connection holds the fixture for both successful queries.
With ROWS the running sums are 1, 3 and 6. With RANGE the two peers
at `k=1` both get sum 3 and rank 1. The numbered file includes the invalid WHERE use and reads the two input values after the diagnostic. Quit and wait before reloading the fixture.
[Window baseline](lessons/028/README.md#baseline--accumulate-values-by-row-position) · [setup.sql](lessons/028/setup.sql) · [01-window-frames-and-placement.sql](lessons/028/01-window-frames-and-placement.sql)

## Treat file lessons as a separate operation

Persistence, rollback locking, WAL and backup require their own exact
authorized procedures. Their reviewed Linux/ARM64 SQLite 3.49.2 runs
establish clean reopen, the observed lock/checkpoint schedule and an
independent backup on supported local storage. Start by reading each
applicable procedure, fixture and numbered files, before any database open.
[Owned-file protocol](goals/CONVENTIONS.md#owned-file-protocol) · [Concurrency protocol](goals/CONVENTIONS.md#concurrency-protocol)

| Lesson | Exact operator entry | Source |
|---|---|---|
| 029 persistence | [Owned-file gate before mkdir or SQL](lessons/029/README.md#2-owned-file-gate-before-mkdir-or-sql) | [setup.sql](lessons/029/setup.sql) · [01-commit-marker.sql](lessons/029/01-commit-marker.sql) · [02-read-committed-marker.sql](lessons/029/02-read-committed-marker.sql) · [03-rollback-second-marker.sql](lessons/029/03-rollback-second-marker.sql) · [04-inspect-pages.sql](lessons/029/04-inspect-pages.sql) · [05-final-read.sql](lessons/029/05-final-read.sql) |
| 030 rollback locks | [Owned-directory gate](lessons/030/README.md#owned-directory-gate-before-mkdir-or-execution) | [setup.sql](lessons/030/setup.sql) · [01-check-journal-mode.sql](lessons/030/01-check-journal-mode.sql) · [02-reserve-writer.sql](lessons/030/02-reserve-writer.sql) · [03-release-transaction.sql](lessons/030/03-release-transaction.sql) · [04-commit-first-update.sql](lessons/030/04-commit-first-update.sql) · [05-hold-read-lock.sql](lessons/030/05-hold-read-lock.sql) · [06-update-under-reader.sql](lessons/030/06-update-under-reader.sql) · [07-retry-commit.sql](lessons/030/07-retry-commit.sql) · [08-hold-exclusive-lock.sql](lessons/030/08-hold-exclusive-lock.sql) · [09-read-counter.sql](lessons/030/09-read-counter.sql) |
| 031 WAL | [Owned-directory gate](lessons/031/README.md#owned-directory-gate) | [setup.sql](lessons/031/setup.sql) · [01-check-wal-settings.sql](lessons/031/01-check-wal-settings.sql) · [02-open-snapshot.sql](lessons/031/02-open-snapshot.sql) · [03-commit-new-value.sql](lessons/031/03-commit-new-value.sql) · [04-read-counter.sql](lessons/031/04-read-counter.sql) · [05-full-checkpoint.sql](lessons/031/05-full-checkpoint.sql) · [06-refresh-snapshot.sql](lessons/031/06-refresh-snapshot.sql) · [07-reserve-writer.sql](lessons/031/07-reserve-writer.sql) · [08-release-writer.sql](lessons/031/08-release-writer.sql) · [09-confirm-writer-release.sql](lessons/031/09-confirm-writer-release.sql) |
| 042 backup | [Owned-file gate before mkdir or SQL](lessons/042/README.md#owned-file-gate-before-mkdir-or-sql) | [setup.sql](lessons/042/setup.sql) · [01-read-tokens.sql](lessons/042/01-read-tokens.sql) · [02-check-copy-integrity.sql](lessons/042/02-check-copy-integrity.sql) · [03-add-elm-to-source.sql](lessons/042/03-add-elm-to-source.sql) |

Those procedures require previously absent, newly created, owned mode-700
`.scratch/g029`, `g030`, `g031` or `g042` directories as applicable. Reject even
an empty pre-existing scratch directory for the lesson. Inspect every ancestor and the lexical
route for symlinks, ownership and trusted access; establish exclusive use and
local storage with validated SQLite locking. Mode checks and `df` alone do not
prove these properties. Require at least **10 MiB free**, and every permitted
lesson file **below 1 MiB**. Stop on unexpected entries or growth.

The rollback-lock and WAL examples use distinct foreground SQLite
processes on the same owned file, with `.timeout 0` and fixed
acknowledgments. Wait for the exact result or diagnostic and the
acknowledgment before advancing. Each step has at most 60 seconds
within a 300-second total bound, with 10 seconds reserved for shutdown.
Use the stated release or rollback after each lock boundary. In the
reviewed WAL schedule the stale update and writer contention both
printed `database is locked (5)`, with different transaction states.

Load each numbered phase on its specified handle. Preserve every close, reopen and two-process acknowledgment. For Lesson 042 qualify
`.backup` for the selected CLI and literal destinations. Close the
producing handles before reopening the copy read-only in a separate
process. Check both files after the source change and failed destination.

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
by the [SQLite backup API](https://www.sqlite.org/backup.html).
VACUUM execution is parked. [Maintenance contract and future gate](lessons/043/README.md)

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
[3.43.2 compatibility target and historical binding observations](goals/CONVENTIONS.md)
have separate evidence. Consult each lesson's build and capability gates
before applying either set of observations to another installation.
