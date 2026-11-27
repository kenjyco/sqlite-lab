# ATTACH changes the database boundary

What happens to a qualified name when the connection detaches its schema?

## Open a fresh memory connection for each branch

Qualify the confined non-safe shell separately for the exact `ATTACH DATABASE ':memory:' AS aux;` operand. The reviewed safe-mode launch rejects ATTACH. Expose only the trusted runtime, synthetic startup and history, and reviewed read-only SQL inputs. Exclude persistent files, personal data, loader access, shell escapes and the network. Complete the main-only baseline before trying an attachment.

From the clone root, use a fresh qualified connection with literal database argument `:memory:` for each numbered file. The main-only baseline may use separately qualified safe typed input; safe mode cannot execute the attachment branches on the reviewed build. For those branches, typing the complete reviewed SQL still requires the confined non-safe ATTACH qualification above. The `.read` route always needs separately qualified non-safe startup and only the literal operands below. For typed replay, enter the complete fixture where required, then the whole numbered file in order. Set `.mode box`, `.headers on`, `.nullvalue NULL` and `.bail off` on separate lines. Use `.show` to check the display settings and database name. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

## [01-read-main.sql](01-read-main.sql)

The main schema contains `(1,main)`.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/044/setup.sql
.read lessons/044/01-read-main.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-rollback-across-schemas.sql](02-rollback-across-schemas.sql)

The qualified join reads `(main,aux)` before and after rollback. The file detaches the literal memory database when finished.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/044/setup.sql
.read lessons/044/02-rollback-across-schemas.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-read-after-detach.sql](03-read-after-detach.sql)

Reading aux.items after DETACH fails name resolution. The following database list contains only main.

Run the whole file on the empty connection.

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

Prerequisites: [Count inner and outer join rows](../010/README.md) · [Trace explicit commit, rollback and statement failure](../017/README.md) · [Distinguish WAL snapshots, one writer and checkpoint progress](../031/README.md).

[Course chapter](../../course/16-attach-and-defensive-connections.md) · [Lesson 045](../045/README.md)
