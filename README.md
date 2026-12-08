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

## Start with one result

For live practice, start with the [SQLite setup and operators guide](OPERATORS-GUIDE.md).
It shows how to get the shell and course files, identify your build and qualify it for a lesson.

You can also read [Chapter 01, Expressions, NULL and errors](course/01-expressions-null-and-errors.md)
without installing anything. Look at the boxed result of `SELECT 1 AS answer;` and
predict what changes when you replace 1 with 2. The chapter records a Linux/ARM64
SQLite 3.49.2 session. See the [shell launch conditions and settings](OPERATORS-GUIDE.md#start-at-the-sqlite-prompt).

### Inspect SQL, then practice

Open the two statements in [Lesson 001 SQL](lessons/001/01-select-literals.sql) and follow
[Lesson 001](lessons/001/README.md): predict one named row, change one literal,
then try a separate typo and correction. Continue to
[Lesson 002](lessons/002/README.md), its [setup](lessons/002/setup.sql) and
[queries](lessons/002/01-order-and-filter.sql) to predict two, one and zero rows and inspect
what survives a rejected insertion.

Run each numbered file in full on the connection named by its lesson. Start the first file in a fresh native sqlite3 session with the literal database argument `:memory:` after qualifying its startup. Read the expected outcomes on the page if a qualified shell is unavailable. [Native startup and input routes](OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

For connected explanations of why the examples behave as they do, read
[Understanding SQLite](course/README.md). It links exact lessons and sources,
keeps optional branches optional, and distinguishes measured behavior from
unexecuted native contracts and parked maintenance.

## Find a topic

Choose a topic below, follow the [course reading order](course/README.md), or find a specific number in the [complete lesson index](goals/README.md#goal-index). Each lesson starts with its own toy state.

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

- **40 runnable lessons, 113 numbered SQL files and 23 fixtures.** The whole files were exercised on Linux/ARM64 SQLite 3.49.2. The original 001–002 per-invocation batch contracts have separate evidence criteria. Ordinary macOS shell startup and replay remain unverified.
- **Five documentary lessons.** 038–040 and 045 explain API lifetimes,
  extension dispatch, VFS and defensive policy from source. 043 covers
  maintenance with **VACUUM execution parked** at the temporary-file
  containment gate. These studies report source contracts and predictions.
- **Earlier host evidence.** The original 40 runnable examples used
  Python 3.12.7 linked to SQLite 3.43.2. Chapters preserve that
  evidence where it explains a result, diagnostic or binding behavior.
  SQLite 3.43.2 remains the compatibility target. The native lessons
  record the distinct shell results, capabilities and statuses.

Use each lesson's version and build gate. File lessons require complete
owned-file, lock/wait and cleanup procedures. Clean reopen establishes
which rows survived those closes. Planner output describes a selected
strategy. [Execution and evidence conventions](goals/CONVENTIONS.md)
