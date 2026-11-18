# One Technology Deep — SQLite

Learn SQLite through small, independent examples: predict a result, change one
input, and explain what the difference reveals. Start with a single expression,
then explore values and queries, schema and transactions, files and concurrency,
query plans, and native API contracts.

This repository is for readers who want to understand SQLite itself. SQLite
runs inside its caller's process; no database server, web application, ORM,
cloud account or shared sample database is required. The examples teach
SQLite's SQL dialect. CLI dot commands, Python presentation and C API resource
lifetimes are separate layers.

For connected explanations of why the examples behave as they do, read the
[16-chapter SQLite course](course/README.md). It links exact lessons and sources,
keeps optional branches optional, and distinguishes measured behavior from
unexecuted native contracts and parked maintenance.

For runtime selection, platform setup and safe replay, use the
[operators guide](OPERATORS-GUIDE.md).

## Start with one result

Read [One SQLite expression and its result](lessons/001/README.md) and its
[source](lessons/001/lesson.py). The baseline is `SELECT 1 AS answer;`:
one column named `answer`, one row containing `1`.

To replay, use an existing **Python 3.11+** executable with standard-library
`sqlite3` linked to **SQLite 3.43.2 or later**, in a POSIX shell. Follow the
[shared interpreter discovery and isolation instructions](goals/CONVENTIONS.md#host-binding-fallback)
to set `PYTHON_BIN` to the reviewed direct interpreter. No installation is
included. From this repository's root, first check the runtime:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/001/lesson.py runtime
printf 'exit=%s\n' "$?"
```

This reports Python and linked SQLite versions without opening a database.
A missing module or failed version gate stops replay. After source review and
within your execution scope, run the first memory-only case:

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C "$PYTHON_BIN" -I -S -B lessons/001/lesson.py baseline
printf 'exit=%s\n' "$?"
```

On the recorded Python 3.12.7 / SQLite 3.43.2 runtime, stdout was
`HOST-BINDING FALLBACK`, `columns: ('answer',)`, then `rows: [(1,)]`;
stderr was empty and the host exit status was 0. The connection closes before
exit and leaves no database file. Continue with the lesson's changed expression
and deliberate syntax error, then [ordering and filtering two rows](lessons/002/README.md).

## Find a topic

The [goal index](goals/README.md#goal-index) links all 45 specifications and
lessons, with prerequisites for each. Follow those prerequisites rather than
assuming every lower-numbered topic is required. Each example starts with its
own toy state.

| Study area | Entry points |
|---|---|
| Expressions, NULL, types and comparisons | [First result](lessons/001/README.md), [NULL](lessons/003/README.md), [affinity](lessons/006/README.md) |
| Relational queries | [Row sources](lessons/008/README.md), [joins](lessons/010/README.md), [aggregation](lessons/012/README.md) |
| Schema, changes and transactions | [Row identity](lessons/013/README.md), [transactions](lessons/017/README.md), [foreign keys](lessons/020/README.md) |
| SQL composition | [Views](lessons/022/README.md), [CTEs](lessons/027/README.md), [windows](lessons/028/README.md) |
| Files, concurrency and plans | [Persistence](lessons/029/README.md), [rollback locks](lessons/030/README.md), [WAL](lessons/031/README.md), [indexes](lessons/032/README.md) |
| Conditional modules | [JSON](lessons/035/README.md), [FTS5](lessons/036/README.md), [R*Tree](lessons/037/README.md) |
| Native interfaces and maintenance | [Statements](lessons/038/README.md), [VFS](lessons/040/README.md), [backup](lessons/042/README.md), [VACUUM](lessons/043/README.md), [defensive policy](lessons/045/README.md) |

## What the evidence establishes

- **Python host-binding observations:** lessons 001–037, 041–042 and 044 were
  independently verified on Python 3.12.7 / SQLite 3.43.2. Their output is Python
  presentation. Apple's SQLite CLI startup, formatting, diagnostics and process
  statuses remain unverified; a binding's version does not identify the CLI.
- **Documentary studies:** lessons 038–040 and 045 contain source-backed API,
  VFS and security contracts. Their call/state tables are reasoning from
  sources, not executed C traces.
- **Parked execution:** lesson 043 explains VACUUM's rewrite and maintenance
  contract. No VACUUM experiment ran: actual vendor-runtime temporary-file
  containment remains unverified. Its predictions are not measured results.

Read the [execution and evidence conventions](goals/CONVENTIONS.md) before
replaying. Memory examples do not prove durability. File lessons require their
complete owned-file, lock/wait and cleanup procedures; never substitute a
personal database or remove live journal/WAL/SHM files. Optional features have
individual version and build gates. Query plans do not promise performance.

The [specifications](goals/README.md) retain the original contracts and predicted
observations; each lesson explains the evidence actually available. These are
not 45 fully executed CLI or native-runtime contracts. All required navigation
and source live in this standalone repository.
