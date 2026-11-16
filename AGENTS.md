# SQLite learner repository — stage-neutral agent guidance

## Identity and portability

This repository studies SQLite, the embedded relational database engine and its dialect, using independent minimal observations. It is not an ORM/web-app sample, SQL-standard compatibility suite, SQLite source fork, production operations repository or custom teaching framework.

This child must function alone after cloning. Required README, goal text, SQL/host snippets, links, tests and Git messages may reference **only material available in the clone** or clearly documented optional native tooling. Do not require any surrounding private workspace, personal absolute locations, private checkpoints, undocumented shell functions, credential files, local caches, or pre-existing database resources. Relative Markdown links must resolve within this repository. Use repository-relative commands and version/feature gates. Do not create machine-specific setup instructions that quietly become prerequisites.

## Authority by stage

- **Stage A:** Read-only planning. Inspect metadata and docs safely; do not write learner files, run experiments, build, create runtime output, dispatch workers or commit.
- **Stage B, only after separate owner authorization:** Author/review portable prerequisite-ordered goal specifications; no implementations or commits.
- **Stage C, only after separate bounded owner authorization:** Implement goals, independently verify them, and make only reviewed local commits within the explicit authorized set. A pilot may be limited to Goals 001–002; that does not authorize 003. Earlier stage restrictions do not permanently block a later valid stage.
- Later teaching, host operators guide, and core-coverage audit require distinct authorization. **Never push** without explicit additional permission.

An owner kickoff may authorize its complete bounded lifecycle (reviewed workers, repairs, verification, local commits, OAuth renewal and replay) without repeated redundant confirmations. Actual tool/platform restrictions, consent boundaries and owner pause remain binding. If a controlling workspace has `PAUSE_LOOP`, dispatch no new goal; do not alter the pause marker. Reconcile real Git status and authorization after a context reset rather than inferring state from prior narration.

## SQLite-specific proof and safety

Identify which evidence is SQL result, CLI presentation, parse/prepare error, VDBE execution, query-plan prediction, file effect, OS lock behavior or host binding behavior. Capture SQLite version and compile-feature assumptions. A successful query on an ephemeral connection does **not** prove durability, concurrent safety, crash recovery or that an uninstalled extension works. `EXPLAIN QUERY PLAN` is not a stable performance guarantee; unspecified row order is not deterministic.

Use toy inputs only. Opening a database path, executing a PRAGMA, enabling extension loading, using `ATTACH`, applying a migration, invoking `VACUUM`, or calling a CLI dot command may write files or invoke host behavior. Respect the active stage's permissions. For future accepted tests, isolate scratch state, account for WAL/journal sidecars, verify targeted cleanup, and never operate on private data or unknown files. Consider SQL injection and user-defined SQL functions/virtual tables as real trust boundaries.

Review every planned change and all untracked files, inspect internal links and portability before any local commit, then replay from a clean clone/checkout when authorized. No implementation worker stages or commits; only an authorized reviewed commit executor does. Small, inspectable changes beat generic orchestration.
