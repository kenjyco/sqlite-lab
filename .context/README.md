# SQLite learner starting point

Begin with the [learner introduction](../README.md), the
[16-chapter course](../course/README.md), and the
[45 numbered lessons and prerequisites](../goals/README.md#goal-index).
The native route uses `sqlite3` and inspectable SQL. Forty lessons are
runnable and five are documentary. Native results were observed on
Linux/ARM64 SQLite 3.49.2. The course retains historical Python 3.12.7 /
SQLite 3.43.2 observations and uses 3.43.2 as its compatibility target.
VACUUM execution in Lesson 043 is parked. See the [evidence conventions](../goals/CONVENTIONS.md)
and [repository guidance](../AGENTS.md).

## Mental model

SQLite is a SQL engine *inside* an application process; `sqlite3` is a command-line program using the engine, not a remote database server. Future studies should distinguish SQL expressions and statements from `sqlite3` dot commands; SQL values and declared type names; prepared statements and result iteration; transactions and durable files; planner explanations and actual results; source-level engine behavior and OS/filesystem guarantees.

## Learning workflow

Begin a fresh qualified literal `:memory:` session with
[Lesson 001](../lessons/001/README.md) and its [01-select-literals.sql](../lessons/001/01-select-literals.sql).
Predict the query, try the manual typo and correct it at the same prompt.
Start another session for [Lesson 002](../lessons/002/README.md), its
[setup](../lessons/002/setup.sql) and [queries](../lessons/002/01-order-and-filter.sql).
Use the [startup and input routes](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt).
Follow each lesson's prerequisites, fixture and safe reset boundaries.
Keep predictions, actual native results and documentary deductions distinct.
Use the canonical goals for each numbered file, its execution boundary and expected evidence.
