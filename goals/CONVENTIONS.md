# Reading and executing the goal contracts

The [goal index](README.md) pairs each canonical goal with its lesson and SQL. A numbered file is one complete input. The lesson specifies which connection owns it and when a fixture must be loaded. Linux/ARM64 SQLite 3.49.2 is the verified native environment. Ordinary macOS replay remains pending. [Operators guide](../OPERATORS-GUIDE.md)

## Runtime and startup gate

The compatibility target is SQLite 3.43.2. Version minima on individual features are screening information, not claims that every older build works. Use an existing native CLI; discover it with `command -v sqlite3` from the clone root and inspect that the result is an executable rather than an alias/function. Set `SQLITE_BIN` to the discovered and reviewed executable path (for a plain executable discovery, `SQLITE_BIN=$(command -v sqlite3)`). Establish startup isolation before invoking it, including for version/help output; after that gate passes, record its version using the verified isolation flags (the POSIX candidate is `"$SQLITE_BIN" -init /dev/null --version`). Do not install software. A host binding has its own library version and is not evidence for the CLI.

For an original batch comparison after qualifying the selected binary, a POSIX launch can use:

```sh
"$SQLITE_BIN" -init /dev/null -batch -bail -header -list :memory: 'SELECT 1 AS answer;'
```

Source inspection of the [upstream 3.43.2 distribution](https://www.sqlite.org/2023/sqlite-amalgamation-3430200.zip), `shell.c`, shows that the first argument pass sets `zInitFile`; `process_sqliterc` receives that override and only searches default configuration when the override is null. Thus an explicit readable empty file replaces default startup input in that source. `/dev/null` is the POSIX empty-file candidate. Startup processing precedes the second-pass handling of `--version` and `--help`, so those options alone do not bypass startup files. The default path search checks XDG configuration and can use the account home from `getpwuid()` before `HOME`; changing `HOME` alone is insufficient isolation. This is source evidence, not a runtime test of a vendor build. The [CLI documentation](https://www.sqlite.org/cli.html) is live and may describe newer shells.

Startup isolation was verified on the reviewed Linux/ARM64 SQLite 3.49.2 launches. Vendor-specific startup isolation, including the Apple 3.43.2 shell, remains unverified. Resolve it through matching vendor source or a separately authorized startup-only test inside a fully isolated disposable account/container with no personal startup files accessible. Test benign synthetic default initialization with and without `-init /dev/null`, covering every default location found in that shell's source, and require that the override suppresses the synthetic marker. Merely changing HOME is insufficient evidence if fallback home lookup or other configuration paths remain possible. Never read personal initialization files.

On non-POSIX hosts, independently establish the native empty-file equivalent and command quoting before execution; do not assume `/dev/null` exists. If the startup boundary remains uncertain, study the captured results and source. Qualify interactive and batch startup separately. On the verified build, safe mode denies both `.read` and ATTACH. The [input routes](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt) and [Lesson 044](../lessons/044/README.md) specify the separately confined non-safe routes.

## Historical binding evidence

The original 40 executable lessons used Python 3.12.7 linked to SQLite
3.43.2. Their independent observations retain the engine results and
binding-specific presentation. Python `None` represents SQL NULL and
`[]` represents zero fetched rows. Exception classes, extended code
metadata, output labels and exit conventions describe that binding.

In the historical procedures, `connection.isolation_level = None`
suppressed the binding's implicit BEGIN so that the recorded
explicit and SQLite implicit transactions retained their intended scopes.
A combined prepare and initial-step call could report both categories
through one interface. The numbered files exercise the corresponding
SQL with the shell's own presentation and process behavior. Read native
C pointer and callback ownership in the documentary API lessons.

## Memory command and evidence conventions

Work from the standalone clone root when following a repository-relative
input path. Start a fresh CLI with the literal database argument
`:memory:` for each independent branch. Keep setup and subsequent
statements on the same connection where the lesson specifies it.
Load the fixture once where specified, then run the entire numbered file. Set `.bail off` before a file with an intentional error. Check the diagnostic, subsequent state and returned prompt, then quit and wait for exit. The manual exercises in 001–003 and 010 follow a successful file. The four file lessons have separate handle schedules.

Batch input ends at EOF. Keep the exact whole-file bytes, fixture where applicable, separate stdout and stderr, and the waited status. A deliberate error can give status 1 after a successful recovery query. FK qualification in 020 and 041 requires checking the setting on the actual handle before loading the file. Follow the interactive procedure there. [Native input routes](../OPERATORS-GUIDE.md#replay-a-fixed-memory-case)

Default original batch display is headings off, list mode with pipe
separators and explicit NULL where specified. The opening goals use
headings, and the current interactive files usually use box mode,
headings and literal NULL display. A NULL cell belongs to a row.
A successful empty result can print no heading or data line, depending
on the shell. A session can return the expected recovery rows and still
exit nonzero after a deliberate error. At POSIX shell return, record
status immediately with `printf 'exit=%s\n' "$?"`.

Write predictions before running. Record actual observations and identify
unexecuted or blocked branches. The reviewer compares actual results,
diagnostic categories, survivor state, request-specific formatting and
closure against each contract. Engine results, exact version-dependent
plan text, CLI presentation and process status are distinct evidence.
Source completion, native verification or documentary review, owner
acceptance and historical-source retirement are separate states.

## Resource and trust limits

Memory procedures use only the supplied toy data, one connection, at most 100 rows (normally fewer than ten), no network, file functions, arbitrary SQL, extension loading or external attachments. Never use personal databases. No clock-dependent inputs, randomness, unbounded recursion or performance benchmarks. Keep temporary work in memory where a goal introduces sorting/large expressions; do not increase the fixture to provoke disk spill. Stop on an unexpected file, feature gap, diagnostic, resource growth or permission denial. Close connections to discard memory state. Do not manufacture a replacement result or silently install a feature.

File and concurrency goals override only explicitly named restrictions. SQLite opens can create files, recover journals and obtain locks. A read-only connection is not a blanket no-filesystem-effects guarantee. Only new, locally owned disposable files qualify.

## Owned file protocol

For each file goal, use its unique directory `.scratch/gNNN` and no other database location. Before creation, inspect the clone root, `.scratch` if present, and every ancestor for symlinks or unexpected ownership. Reject a pre-existing goal directory, even if empty; do not reuse or clear it. If `.scratch` is absent, create it with `mkdir -m 700 .scratch`; otherwise require an owned ordinary directory. Follow the lesson for private mode checks and create the goal directory with `mkdir -m 700 .scratch/gNNN` (no `-p`). These steps require file authorization. An existing goal directory blocks the trial. Preserve it. These exercises use only the literal paths specified by the lesson.

Use a local filesystem with supported locks, at least 10 MiB available, and no other users of the goal directory. Check free space with `df -k .scratch` and inventory with `ls -la .scratch/gNNN`. Every permitted file must stay below 1 MiB. Follow the lesson to reserve the required files and keep any intentionally absent destination absent. Check regular-file type, current owner, private mode and single link. Record and recheck file identity before opens, reopens and cleanup. Never open a pre-existing database. Enumerate owned database names before starting. Possible companions are exactly each owned basename plus `-journal`, `-wal`, and `-shm`. Unexpected files, including a super-journal, require investigation; do not sweep them away.

Before cleanup, finish or roll back all transactions, finalize statements, close all handles and exit every owned CLI. Inspect the directory again. Only then remove each enumerated owned regular non-symlink file with an explicit `rm -- path` command; include a sidecar only if present and proven to belong to this run. Do not use recursive deletion or globbing. Remove the empty goal directory with `rmdir .scratch/gNNN`. Leave `.scratch` itself alone. A live journal/WAL/SHM file must never be deleted. Record before/after inventory; unexpected artifacts block acceptance, not justify broader deletion.

## Concurrency protocol

Concurrency goals use two manually controlled CLI sessions A and B, both launched from the clone root with the exact listed path and startup flags. No background jobs or arbitrary sleeps. Use `.timeout 0`, `.bail off`, and the printed acknowledgments in the lesson schedule. Verify distinct foreground processes on the same owned file. Advance only after the prior operation returns the expected result or error, acknowledgment and prompt. Allow 60 seconds per step and 300 seconds total, reserving the final 10 seconds for shutdown. On timeout, interrupt only the owned sessions, roll back where responsive, close and establish handle termination; never clean up uncertain live files. No automated controller framework is part of these goals. `SQLITE_BUSY` is a boundary observation, not an instruction to retry indefinitely.

## Documentation contracts

Some native API and hazardous-system goals are explicitly inspectable contracts. Open the cited official pages, record their access date and version applicability, and fill the specified call/state table. This satisfies only documentary acceptance. Compiling callbacks, loading extensions, altering VFS implementations, crash testing and host setup are not required. Optional executable traces need a separately bounded procedure, existing toolchain discovery and library-version evidence. Do not fabricate build/run commands for absent artifacts.
