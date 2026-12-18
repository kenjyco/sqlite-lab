# Integrity checks and PRAGMA scope

Prerequisites: [Activate foreign keys and locate the enforcement boundary](../020/README.md) · [Relate clean reopens, page metadata and the pager](../029/README.md).

Can a structurally sound database contain a child whose parent is missing?

Start with the supplied course folder and use the operators guide to [identify your SQLite executable](../../OPERATORS-GUIDE.md#identify-and-inspect-your-sqlite-build) and follow the [runtime and startup gate](../../OPERATORS-GUIDE.md#runtime-and-startup-gate). Before opening a prompt, choose an input route and qualify the selected executable and exact launch. Typed SQL is eligible for separately qualified safe mode in these SQL-only cases. Using `.read` for the exact reviewed literal inputs below requires separately qualified confined non-safe startup. Keep your chosen route throughout the session. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

Use the qualified launch for each numbered file on its own fresh connection, with the literal database argument `:memory:` and without `-bail`. No fixture is needed. At the prompt, set `.mode box`, `.headers on`, `.nullvalue NULL` and `.bail off` directly, each on its own line. On the recorded build, use `.show` to check the display settings and `filename: :memory:`. Before either input method, complete the foreign-key gate below outside a transaction on that same fresh handle.

Before loading a file, qualify switching on its fresh, empty autocommit connection. Enter `PRAGMA foreign_keys=ON;` and `PRAGMA foreign_keys;` and require 1. Set OFF and query again for 0. For file 01 restore ON and require 1. For files 02 and 03 the recorded gate set OFF again and read back 0. Stop before file loading on any absent or incorrect readback. Each file also sets and reads its own enforcement state.

Once the gate passes, type the complete reviewed numbered SQL in order without `.read`, or use the literal `.read` command under the numbered heading if you chose that route.

## [01-check-valid-relationship.sql](01-check-valid-relationship.sql)

With enforcement at 1 and a matching parent, integrity_check returns ok and foreign_key_check returns zero rows.

Run the whole file on the empty connection.

```text
.read lessons/041/01-check-valid-relationship.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-detect-orphan.sql](02-detect-orphan.sql)

With enforcement initially at 0, the orphan is admitted. After switching ON outside a transaction, read back 1. Structural integrity still returns ok while the relationship check returns `(child,1,parent,0)`.

Run the whole file on the empty connection.

```text
.read lessons/041/02-detect-orphan.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-misspelled-pragma.sql](03-misspelled-pragma.sql)

The misspelled assignment produces no diagnostic. Reading the real setting returns 0 and the shell exits successfully.

Run the whole file on the empty connection.

```text
.read lessons/041/03-misspelled-pragma.sql
```

## PRAGMA scope

These classifications concern the named forms and their scope, not permission
to execute them. Even observation requires opening a database, which can have
host effects. PRAGMA syntax is not a read-only safety rule.

| PRAGMA | Scope / source contract |
| --- | --- |
| `table_info`, `page_count` | Observations of schema/page metadata on an opened database; they do not authorize opening arbitrary files. |
| `foreign_keys`, `busy_timeout` | Connection configuration. foreign_keys controls enforcement for that connection and cannot be changed effectively inside a transaction; busy_timeout sets the connection's busy handler and can replace a previous handler. |
| `journal_mode`, `user_version` | Potentially persistent state changes, not generic observations when assigned. WAL journal mode persists; not every mode/assignment has identical persistence. user_version sets an application-controlled database-header integer. |
| `wal_checkpoint`, `incremental_vacuum` | Actions: checkpoint WAL content or perform incremental free-page reclamation under the documented preconditions. Not harmless metadata probes. |

Some PRAGMAs act during **prepare**, others during execution; behavior can vary
by PRAGMA and release. “Starts with PRAGMA” neither proves read-only behavior
nor tells when an effect occurs. No classification-row SQL is added to this
lesson's exact supplied cases.

Official source contracts:
[PRAGMA overview](https://www.sqlite.org/pragma.html),
[integrity_check](https://www.sqlite.org/pragma.html#pragma_integrity_check),
[foreign_key_check](https://www.sqlite.org/pragma.html#pragma_foreign_key_check),
[foreign_keys](https://www.sqlite.org/pragma.html#pragma_foreign_keys), and
[foreign-key support and activation](https://www.sqlite.org/foreignkeys.html#fk_enable).
The overview also documents the named classification entries and silent handling
of unknown PRAGMAs. These contracts target syntax available in **3.43.2**;
live pages may describe newer releases. Foreign keys require build support
(no relevant OMIT_FOREIGN_KEY/OMIT_TRIGGER omissions), not merely a sufficient
version number. Actual readbacks are mandatory, with baseline ON gating DDL.
Official PRAGMA and foreign-key references were accessed and independently
reviewed on **2026-11-17** for these target-compatible contracts. The
classification table is source evidence only; no extra SQL was executed.

## Historical observation

On 2026-11-17, the historical Python program observed all three
predicted outcomes using Python 3.12.7 linked to SQLite 3.43.2. Both FK queries
reported the same four column names, including the zero-row result. The
unrecognized PRAGMA reported no result metadata. The host binding's metadata,
combined prepare/initial-step phase and exit statuses belong to that historical
route. The outcomes above are also the predictions to compare at a native prompt.

At the returned prompt, enter `.quit` and wait for exit. Expect status 0 for this file. Closing the connection discards its memory database.

[Course chapter](../../course/15-integrity-backup-and-vacuum.md) · [Lesson 042](../042/README.md)
