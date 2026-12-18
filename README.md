# One Technology Deep — SQLite

Imagine a notes app that needs to save, search and sort entries on your
device. SQLite gives the app a relational database inside its own process.
It can keep the data in a local file, and it needs no separate database
server. Readers can share a database, but writers take turns. If many
writers must change the same database at once and cannot wait, consider
a client/server engine. [When SQLite fits](https://www.sqlite.org/whentouse.html)

Start in the supplied folder containing this `README.md`, `OPERATORS-GUIDE.md`,
`course/` and `lessons/`. When a lesson says “clone root,” “repository root,”
“course folder” or “course root,” it means this folder. The `course/`
subfolder is one level too deep for lesson paths. You can start reading right
here without installing anything, and using the supplied folder does not
require Git.

## Start with one result

For `SELECT 1 AS answer;`, predict the heading, the number of data rows and
the value. Then [see the first recorded result](course/01-expressions-null-and-errors.md#try-a-literal).
The SQLite engine evaluates the expression. The `sqlite3` command-line shell
shows the result as a box on the recorded Linux/ARM64 SQLite 3.49.2 build.
Its dot commands control things like display. The earlier Python binding had
its own way of presenting rows and errors, and the native C studies explain
what a caller must open and release.

For live practice, [choose and qualify a native shell](OPERATORS-GUIDE.md#start-at-the-sqlite-prompt).
The [setup guide](OPERATORS-GUIDE.md#before-you-begin) also covers optional
installation, a public clone and a ZIP. Those copies can differ from the
supplied folder. You can follow every chapter using the recorded results.

### Inspect SQL, then practice

Open the two statements in [Lesson 001 SQL](lessons/001/01-select-literals.sql) and follow
[Lesson 001](lessons/001/README.md). Predict one named row, change one literal,
then try a separate typo and correction. Continue to
[Lesson 002](lessons/002/README.md), its [setup](lessons/002/setup.sql) and
[queries](lessons/002/01-order-and-filter.sql) to predict two, one and zero rows and inspect
what survives a rejected insertion.

For each of these lessons, start a fresh qualified `:memory:` connection.
Load any setup once, run the complete numbered file, then keep that
connection open for the manual error and recovery.

For connected explanations of why the examples behave as they do, read
[Understanding SQLite](course/README.md). It links exact lessons and sources,
keeps optional branches optional, and distinguishes measured behavior from
unexecuted native contracts and parked maintenance.

## Find a topic

Choose a topic below, follow the [course reading order](course/README.md), or find a specific number in the [complete lesson index](course/README.md#lesson-index). Each lesson starts with its own toy state.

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

- **40 runnable lessons, 113 numbered SQL files and 23 fixtures.**
  Linux/ARM64 SQLite 3.49.2 observations cover the whole files and the
  [seven separate list-mode cases](OPERATORS-GUIDE.md#seven-separate-batch-cases)
  for 001 and 002. Ordinary macOS shell startup and replay remain unverified.
- **Five documentary lessons.** 038–040 and 045 explain API lifetimes,
  extension dispatch, VFS and defensive policy from source. 043 covers
  maintenance with **VACUUM execution parked** at the temporary-file
  containment gate. These studies report source contracts and predictions.
- **Earlier host evidence.** The original 40 runnable examples used
  Python 3.12.7 linked to SQLite 3.43.2. Chapters preserve that
  evidence where it explains a result, diagnostic or binding behavior.
  SQLite 3.43.2 remains the compatibility target. The native lessons
  record the distinct shell results, capabilities and statuses. The 3.43.2
  target and binding observations do not establish native CLI replay on 3.43.2.

Use each lesson's version and build gate. File lessons require complete
owned-file, lock/wait and cleanup procedures. Clean reopen establishes
which rows survived those closes. Planner output describes a selected
strategy. See the [operator guide](OPERATORS-GUIDE.md#runtime-and-startup-gate)
for execution and evidence limits.
