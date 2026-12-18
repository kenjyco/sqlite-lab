# ATTACH changes the database boundary

Prerequisites: [Count inner and outer join rows](../010/README.md) · [Trace explicit commit, rollback and statement failure](../017/README.md) · [Distinguish WAL snapshots, one writer and checkpoint progress](../031/README.md).

What happens to a qualified name when the connection detaches its schema?

## Open a fresh memory connection for each branch

Start with the supplied course folder and use the operators guide to [identify your SQLite executable](../../OPERATORS-GUIDE.md#identify-and-inspect-your-sqlite-build) and follow the [runtime and startup gate](../../OPERATORS-GUIDE.md#runtime-and-startup-gate). Before opening a prompt, choose an input route and qualify the selected executable and exact launch. The main-only baseline (01) may use separately qualified safe typed input. Using `.read` for the exact reviewed literal inputs below always requires separately qualified confined non-safe startup. Keep your chosen route throughout the session. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

Complete the main-only baseline before trying an attachment. The reviewed safe-mode launch rejects ATTACH. For 02 and 03, separately qualify the confined non-safe launch for the exact literal-memory attachment `ATTACH DATABASE ':memory:' AS aux;`, even when typing the SQL. Expose only the trusted runtime, synthetic startup and history, and reviewed read-only SQL inputs. Exclude persistent files, personal data, loader access, shell escapes and the network.

Use the qualified launch for each numbered file on its own fresh connection, with the literal database argument `:memory:` and without `-bail`. At the prompt, set `.mode box`, `.headers on`, `.nullvalue NULL` and `.bail off` directly, each on its own line. On the recorded build, use `.show` to check the display settings and `filename: :memory:`.

If you chose typed input, do not use `.read`. For 01 and 02, type the complete fixture once on that branch’s connection. Setup prints no rows. Wait for the prompt to return and stop on any error or unexpected output. Only then type the complete reviewed numbered SQL in order on the same connection. For 03, type the complete reviewed numbered SQL on the fresh connection without a fixture. If you chose `.read` instead, follow the literal commands and setup pauses under the numbered headings below.

## [01-read-main.sql](01-read-main.sql)

The main schema contains `(1,main)`.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/044/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/044/01-read-main.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-rollback-across-schemas.sql](02-rollback-across-schemas.sql)

The qualified join reads `(main,aux)` before and after rollback. The file detaches the literal memory database when finished.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/044/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/044/02-rollback-across-schemas.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-read-after-detach.sql](03-read-after-detach.sql)

The [recorded result in Chapter 16](../../course/16-attach-and-defensive-connections.md#a-rollback-spans-both-memory-databases-without-proving-disk-atomicity) shows `no such table: aux.items` when the SELECT runs after DETACH. If ATTACH failed earlier, the branch did not work as intended, even if the SELECT reports a missing table. On the same connection, the following `PRAGMA database_list` returns just `(0, main, empty string)`. The `file` column contains an empty string, not SQL NULL.

Run the whole file on the empty connection without loading the fixture.

```text
.read lessons/044/03-read-after-detach.sql
```

## What rollback here can show

These two databases show logical transaction rollback within one connection.
For crash-atomic commits across attached database files, SQLite's documented
conditions include a file-backed main database and rollback journaling with
the required lock, synchronization and storage guarantees. The
rollback-journal protocol can use a super-journal to coordinate files. WAL
provides atomic transactions per database, with no corresponding guarantee
across all attached files. Those disk protocols are separate from this
literal-memory exercise. A file attachment would also expand which resources
the connection can access. [ATTACH contract](https://www.sqlite.org/lang_attach.html) ·
[DETACH](https://www.sqlite.org/lang_detach.html) ·
[Atomic commit](https://www.sqlite.org/atomiccommit.html)

On 2026-11-17, the historical Python program observed both joins,
rollback and the detached-name failure on Python 3.12.7 linked to SQLite
3.43.2. Its host binding reported `SQLITE_ERROR` (1) and a combined
prepare/initial-step phase. The same-connection `database_list` readback
is part of the native teaching route.

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

[Course chapter](../../course/16-attach-and-defensive-connections.md) · [Lesson 045](../045/README.md)
