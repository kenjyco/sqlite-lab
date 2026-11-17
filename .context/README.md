# SQLite learner starting point

This repository contains **45 numbered SQLite goal specifications**. Goals 001–037, 041–042 and 044 have independently verified **HOST-BINDING FALLBACK** lessons through Python, linked from the [goal index](../goals/README.md). CLI-specific criteria remain unverified. Goals 038–040 and 045 have independently reviewed **DOCUMENTARY** native API, architecture and defensive-policy contracts; optional executable traces are not run. Goal 043 has a reviewed documentary maintenance fallback; VACUUM execution is **parked** because actual temporary-file containment is unverified. The bounded implementation sequence ends at Goal 045; these evidence classes do not establish full CLI or runtime verification of all 45 goals. Begin with the [learner introduction](../README.md), [goal index](../goals/README.md), [evidence conventions](../goals/CONVENTIONS.md) and [repository guidance](../AGENTS.md). These links stay within this independent repository.

## Mental model

SQLite is a SQL engine *inside* an application process; `sqlite3` is a command-line program using the engine, not a remote database server. Future studies should distinguish SQL expressions and statements from `sqlite3` dot commands; SQL values and declared type names; prepared statements and result iteration; transactions and durable files; planner explanations and actual results; source-level engine behavior and OS/filesystem guarantees.

## Learning workflow

Follow each specification's listed prerequisites; the numbered index is a reading order, not a requirement to finish every earlier goal. The opening pilot covered [Goal 001](../goals/001.md) followed by [Goal 002](../goals/002.md); their replay still requires the startup and execution gates. Accepted lessons and observations are now linked from the goal index. The [16-chapter SQLite course](../course/README.md) connects their concepts and explains the observed and documentary evidence boundaries. An example should teach a concept even when its toy labels/data change. Keep predictions separate from measured behavior, and apply each goal's safe runtime, version/build gates, controlled variation, negative case and cleanup without assuming an outside workspace or a particular person's computer.

Development plans, worker logs, approval decisions and full private QA records are **not learner prerequisites**. This repo must remain useful when cloned by itself. Specifications alone do not authorize execution or establish runtime acceptance.
