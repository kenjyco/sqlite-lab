# Reading and executing the goal contracts

These are specifications; their original CLI contracts remain unverified.
Accepted HOST-BINDING FALLBACK lessons are linked from the [goal index](README.md)
and separately record independently verified engine results through Python.
Execution requires a separately authorized scope. Start at the [goal index](README.md); each goal
names conceptual prerequisites, not databases to carry forward.

## Runtime and startup gate

The compatibility target is SQLite 3.43.2. Version minima on individual features are screening information, not claims that every older build works. Use an existing native CLI; discover it with `command -v sqlite3` from the clone root and inspect that the result is an executable rather than an alias/function. Set `SQLITE_BIN` to the discovered and reviewed executable path (for a plain executable discovery, `SQLITE_BIN=$(command -v sqlite3)`). This is a documented shell variable, not a supplied helper. Establish startup isolation before invoking it, including for version/help output; after that gate passes, record its version using the verified isolation flags (the POSIX candidate is `"$SQLITE_BIN" -init /dev/null --version`). Do not install software. A host binding has its own library version and is not evidence for the CLI.

All commands below are FUTURE procedures. Do not run any SQL until startup isolation is established for the selected binary. The POSIX candidate is:

```sh
"$SQLITE_BIN" -init /dev/null -batch -bail -header -list :memory: 'SELECT 1 AS answer;'
```

Source inspection of the [upstream 3.43.2 distribution](https://www.sqlite.org/2023/sqlite-amalgamation-3430200.zip), `shell.c`, shows that the first argument pass sets `zInitFile`; `process_sqliterc` receives that override and only searches default configuration when the override is null. Thus an explicit readable empty file replaces default startup input in that source. `/dev/null` is the POSIX empty-file candidate. Startup processing precedes the second-pass handling of `--version` and `--help`, so those options alone do not bypass startup files. The default path search checks XDG configuration and can use the account home from `getpwuid()` before `HOME`; changing `HOME` alone is insufficient isolation. This is source evidence, not a runtime test of a vendor build. The [CLI documentation](https://www.sqlite.org/cli.html) is live and may describe newer shells.

Vendor-specific startup isolation, including the Apple 3.43.2 shell, remains pending. Resolve it through matching vendor source or a separately authorized startup-only test inside a fully isolated disposable account/container with no personal startup files accessible. Test benign synthetic default initialization with and without `-init /dev/null`, covering every default location found in that shell's source, and require that the override suppresses the synthetic marker. Merely changing HOME is insufficient evidence if fallback home lookup or other configuration paths remain possible. Never read personal initialization files. No runtime test, container setup, HOME modification, or synthetic initialization file is authorized by this specification stage.

On non-POSIX hosts, independently establish the native empty-file equivalent and command quoting before execution; do not assume `/dev/null` exists. If safe startup cannot be proven, park CLI execution. For separately authorized Goals 001–028, an already installed separately verified host binding may use a literal in-memory connection, no extension loading, explicit result formatting and exception capture; approve its exact entrypoint before use and label it host evidence. A documentation prediction is allowed as a parked learning exercise, never a runtime acceptance pass.

## Host-binding fallback

For separately authorized implementations of Goals 001–045, the host-binding
fallback uses an existing Python standard-library `sqlite3` binding. This route verifies engine semantics; original CLI startup,
headers/empty-result presentation, diagnostics and process statuses remain
unverified. Each lesson records its own acceptance evidence separately.

From the clone root in a POSIX shell, discover an existing interpreter:

```sh
command -v python3
```

Review the result: require a direct Python **3.11+** executable, not an alias,
function, shim or wrapper. Resolve wrappers to the actual interpreter before
execution; otherwise stop. Set this ordinary shell variable to the reviewed
absolute executable path, replacing the placeholder:

```sh
PYTHON_BIN='/absolute/path/to/reviewed/python3'
```

Require standard-library `sqlite3` and linked SQLite **>=3.43.2**. Each lesson's
`runtime` selector reports versions without opening a connection. A missing
module or failed version/capability gate blocks the affected case; do not install
or silently substitute tooling. Record the actual runtime on each host.

The lesson commands use `env -i PATH=/usr/bin:/bin LC_ALL=C` and `-I -S -B`:
cleared environment, isolated import search, no site initialization and no
bytecode writes. This is not an OS sandbox; the reviewed interpreter and
standard library remain trusted host code. No personal startup files are needed.
Review exact source before authorized SQL execution. Run selectors separately
and capture stdout, stderr and immediate status in a shell without `set -e`.

Lessons that set `connection.isolation_level = None` before their first SQL
statement disable the binding's implicit transaction opening. Their fixed SQL
then controls SQLite transaction boundaries; the setting itself is host policy.
Execute statements individually: `executescript()` can introduce host-managed
transaction boundaries and is not a substitute for the specified sequence.

Memory SQL cases use fixed input and a fresh literal `:memory:` connection, closed
explicitly in `finally`. Python `None` represents a returned SQL NULL; `[]` means
zero rows. Tuple/list formatting, output labels, stream selection and process
statuses are host policy. Actual SQLite error class/code/name and phase must
agree with the prediction; a nonzero host status alone is not acceptance.
Unexpected values, diagnostics or artifacts block acceptance. Closure discards
memory state; no durable-file or CLI claim follows.

File lessons 029–031, 042 and any separately gated file maintenance case must
instead follow the owned-file protocol below and their exact lesson procedure.
Only new disposable files in that goal's `.scratch/gNNN` directory qualify.
The lesson must preserve explicit close/reopen transitions, actual journal-mode
readback, bounded lock waits and independent surviving-state checks. A read-only
URI reopen may access only the clean owned file created by that run. File
creation and cleanup require their own preflight and postflight inventories;
in-memory acceptance grants no file access. Native API/VFS documentary lessons
do not imply that Python exposes C pointers, lifetimes or every native API.

## Memory command and evidence conventions

Working directory for every command is the standalone clone root. SQL fences embedded inside shell commands are specification inputs, not files that already exist. Each shell command opens a fresh `:memory:` connection; its setup and checks must remain in the same invocation. Each block is independently runnable. Unless stated otherwise, successful commands have empty stderr and status 0; negative commands produce the stated engine diagnostic category and nonzero CLI status. Record status immediately with `printf 'exit=%s\n' "$?"`; it is an evidence label, not query output. Record stdout, stderr, exact input, selected binary/version and build gate separately. Do not redirect to arbitrary files; later evidence capture needs an explicitly owned location.

Default result presentation is no headers, pipe separators and literal `NULL`; multiple rows in expected text are ordered as specified. The pilot deliberately uses headers. Empty results mean zero data rows, not a NULL row; empty-result header presentation is observed rather than assumed. Never assert incidental error wording, numeric process status, execution timing, exact EXPLAIN text, or planner choice. A deliberate `.bail off` permits inspection after an expected error; still record the final nonzero status and distinguish error statements from successful later statements.

For each goal, write predictions before running and preserve them. Record actual evidence separately as **not run**, **verified**, **unexpected**, or **blocked** for baseline, variation, boundary and cleanup. An independent reviewer must compare actual values/error categories and surviving state against the contract, not simply rerun a test that prints its own expected output. Current CLI status for every goal is **not run**; the linked accepted lessons record host-binding evidence only. Acceptance below means future execution acceptance; authored specifications do not imply it.

## Resource and trust limits

Memory procedures use only the supplied toy data, one connection, at most 100 rows (normally fewer than ten), no network, file functions, arbitrary SQL, extension loading or external attachments. Never use personal databases. No clock-dependent inputs, randomness, unbounded recursion or performance benchmarks. Keep temporary work in memory where a goal introduces sorting/large expressions; do not increase the fixture to provoke disk spill. Stop on an unexpected file, feature gap, diagnostic, resource growth or permission denial. Close connections to discard memory state. Do not manufacture a replacement result or silently install a feature.

File and concurrency goals override only explicitly named restrictions. SQLite opens can create files, recover journals and obtain locks. A read-only connection is not a blanket no-filesystem-effects guarantee. Only new, locally owned disposable files qualify.

## Owned file protocol

For each file goal, use its unique directory `.scratch/gNNN` and no other database location. Before creation, inspect the clone root, `.scratch` if present, and every ancestor for symlinks or unexpected ownership. Reject a pre-existing goal directory, even if empty; do not reuse or clear it. If `.scratch` is absent, create it with `mkdir .scratch`; otherwise require an owned ordinary directory. Create the goal directory with `mkdir .scratch/gNNN` (no `-p`). These commands are future file-authorized actions only. An existing directory blocks that run pending a newly reviewed unused name; substitution must be recorded consistently in every command.

Use a local filesystem with supported locks, at least 10 MiB available, and no other users of the goal directory. Check free space with `df -k .scratch` and inventory with `ls -la .scratch/gNNN`. Toy databases must stay below 1 MiB; stop rather than expanding scope. Never open a pre-existing database. Enumerate owned database names before starting. Possible companions are exactly each owned basename plus `-journal`, `-wal`, and `-shm`. Unexpected files, including a super-journal, require investigation; do not sweep them away.

Before cleanup, finish or roll back all transactions, finalize statements, close all handles and exit every owned CLI. Inspect the directory again. Only then remove each enumerated owned regular non-symlink file with an explicit `rm -- path` command; include a sidecar only if present and proven to belong to this run. Do not use recursive deletion or globbing. Remove the empty goal directory with `rmdir .scratch/gNNN`. Leave `.scratch` itself alone. A live journal/WAL/SHM file must never be deleted. Record before/after inventory; unexpected artifacts block acceptance, not justify broader deletion.

## Concurrency protocol

Concurrency goals use two manually controlled CLI sessions A and B, both launched from the clone root with the exact listed path and startup flags. No background jobs or arbitrary sleeps. Use `.timeout 0`, `.bail off`, and the printed acknowledgments in the goal schedule. Advance only when the prior operation has returned its result/error and acknowledgment. A human or authorized execution controller has a 60-second observation deadline per step and a five-minute total session bound. On timeout, interrupt only the owned sessions, roll back where responsive, close and establish handle termination; never clean up uncertain live files. No automated controller framework is part of these goals. `SQLITE_BUSY` is a boundary observation, not an instruction to retry indefinitely.

## Documentation contracts

Some native API and hazardous-system goals are explicitly inspectable contracts. Open the cited official pages, record their access date and version applicability, and fill the specified call/state table. This satisfies only documentary acceptance. Compiling callbacks, loading extensions, altering VFS implementations, crash testing and host setup are not required. Optional executable traces need a separately bounded procedure, existing toolchain discovery and library-version evidence. Do not fabricate build/run commands for absent artifacts.
