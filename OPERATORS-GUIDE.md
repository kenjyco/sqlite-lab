# Operating the SQLite course

Start at the standalone clone root, the directory containing this file and
`lessons/`. Each runnable lesson supplies numbered SQL experiments, a fixture where
needed, and a procedure. The [course](course/README.md) connects the
concepts. Documentary lessons can be read directly.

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
