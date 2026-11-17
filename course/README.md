# Understanding SQLite

SQLite runs inside its caller's process, but its SQL has its own rules for
values, truth, rows and state. This course builds those rules into a connected
mental model: explain a small observed result, change one feature, and use the
boundary case to discover what the explanation does—and does not—cover.
No database-server, ORM or separate SQL curriculum is required.

Start with [Chapter 01](01-expressions-null-and-errors.md). Chapters explain
mechanisms; the linked lessons retain exact source, measured observations and
complete replay procedures. The [goal index](../goals/README.md) preserves the
original specifications and their actual prerequisites, rather than requiring
every earlier goal for every later topic.

## Values and relational reasoning

1. [Expressions, NULL and errors](01-expressions-null-and-errors.md) — distinguish
   a value, a zero-row result and a failed statement; reason through SQL truth,
   integer/real arithmetic and scalar functions. Covers Goals 001–005.
2. [Storage, affinity and comparison](02-storage-affinity-and-comparison.md) —
   separate stored value kinds, column conversion preferences and text comparison
   rules. Covers Goals 006–007.
3. [Rows, sets and joins](03-rows-sets-and-joins.md) — account for duplicates,
   explicit ordering, matching pairs and outer-join NULL rows. Covers Goals 008–010.
4. [Subqueries and aggregation](04-subqueries-and-aggregation.md) — choose between
   existence, one selected value and a group summary; handle empty inputs without
   erasing NULL. Covers Goals 011–012.

## Where the course will go

The opening chapters are available above. The remaining progression is planned;
these are not links to unwritten chapters:

- **Tables and controlled change (05–09):** schema identity and constraints;
  transactions and failure scopes; foreign keys and UPSERT; views, triggers and
  schema evolution; STRICT and generated-column contracts. Conditional syntax
  branches from the essential path rather than becoming a universal prerequisite.
- **Composition and engine behavior (10–12):** CTEs and window frames; pages,
  file persistence, locking and WAL snapshots; indexes, plans and VDBE programs.
  Logical query meaning comes before physical execution explanations, and clean
  reopen evidence must not be mistaken for crash-durability proof.
- **Capabilities and boundaries (13–16):** conditional JSON, FTS5 and R*Tree;
  prepared statements, extensions and VFS responsibilities; integrity, backup
  and VACUUM; ATTACH and defensive connection policy. Optional modules and native
  execution are separate branches, not hidden setup requirements.

The existing [lesson topic guide](../README.md#find-a-topic) remains available
for those subjects while their course chapters are being written.

## Read evidence before replaying

The opening chapters use historical observations through Python **3.12.7** with
standard-library `sqlite3` linked to SQLite **3.43.2**. SQL results and errors
come from SQLite; lists, tuples, `None`, stream labels and process statuses are
host presentation. In particular, SQL NULL inside a row is displayed as `None`,
whereas `[]` means zero fetched rows. The CLI's startup, formatting, diagnostics
and exit behavior remain unverified.

Reading requires no execution. For replay, review the exact lesson source and
follow its complete procedure plus the shared
[runtime and isolation instructions](../goals/CONVENTIONS.md#host-binding-fallback).
Use an existing reviewed Python 3.11+ executable linked to SQLite >=3.43.2; no
installation is supplied. The opening fixed cases use fresh literal `:memory:`
connections and explicit closure. SQL excerpts in chapters are not standalone
runners, and one lesson never inherits another lesson's database.

The repository's wider evidence has different limits: executable host-binding
lessons cover 001–037, 041–042 and 044; 038–040 and 045 are documentary native
contracts, not executed C traces. Goal 043 has partial documentary coverage;
**VACUUM execution remains parked** because actual temporary-file containment
was not established. File and concurrency lessons need their own complete
ownership, wait and cleanup protocols, not the memory examples' procedure.
See the [evidence overview](../README.md#what-the-evidence-establishes) and
[shared conventions](../goals/CONVENTIONS.md) for those distinctions.

Official SQLite links in chapters are live documents that can describe newer
versions. Their presence does not establish a new experiment or universal
capability: the opening explanations use the fixed source syntax and the
recorded 3.43.2 observations, with any reasoning beyond them labeled as such.
