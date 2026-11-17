# SQLite learner starting point

This repository contains **45 numbered SQLite goal specifications**, with a [Goal 001 HOST-BINDING FALLBACK implementation](../lessons/001/README.md) independently verified for engine values and errors through Python. The [Goal 002 HOST-BINDING FALLBACK lesson](../lessons/002/README.md) has independently verified ordering, filtering, empty-result and constraint-rejection evidence through Python. [Goal 003](../lessons/003/README.md) adds verified NULL and three-valued predicate observations. [Goal 004](../lessons/004/README.md) adds verified arithmetic and conversion observations. CLI-specific criteria remain unverified; Goals 005–045 remain specifications. Begin with the [learner introduction](../README.md), then read the [goal index](../goals/README.md), [execution and evidence conventions](../goals/CONVENTIONS.md) and [repository agent guidance](../AGENTS.md). These links stay within this independent repository.

## Mental model

SQLite is a SQL engine *inside* an application process; `sqlite3` is a command-line program using the engine, not a remote database server. Future studies should distinguish SQL expressions and statements from `sqlite3` dot commands; SQL values and declared type names; prepared statements and result iteration; transactions and durable files; planner explanations and actual results; source-level engine behavior and OS/filesystem guarantees.

## Learning workflow

Follow each specification's listed prerequisites; the numbered index is a reading order, not a requirement to finish every earlier goal. The opening pilot is [Goal 001](../goals/001.md) followed by [Goal 002](../goals/002.md), once the startup and execution gates are satisfied. Later, accepted implementations and observations will receive small examples or evidence as each goal requires. An example should teach a concept even when its toy labels/data change. Keep predictions separate from measured behavior, and apply each goal's safe runtime, version/build gates, controlled variation, negative case and cleanup without assuming an outside workspace or a particular person's computer.

Development plans, worker logs, approval decisions and full private QA records are **not learner prerequisites**. This repo must remain useful when cloned by itself. Specifications alone do not authorize execution or establish runtime acceptance.
