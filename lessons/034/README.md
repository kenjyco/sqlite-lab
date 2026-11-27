# VDBE programs and engine layers

What rows describe the computation `1+2`, and what row contains its result? Before running the variation, predict what happens to a stored value when you ask SQLite to explain an UPDATE.

From the clone root, qualify the input route with the [native startup guide](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). For file loading, use a confined non-safe shell without `-bail` and the literal `.read` commands below. For safe typed input, use the separately qualified safe shell and type the complete fixture, when required, followed by the complete numbered file in order; do not type `.read`. Typed diagnostic line numbers may differ.

Use a fresh literal `:memory:` connection for each numbered file. Set `.mode box`, `.headers on` and `.nullvalue NULL` on separate lines. Use `.show` to verify the display settings and literal memory filename (and `.explain off` after setting it below). Set `.bail off` directly; `.show` does not report it. The recovery rows and returned prompt separately verify continuation after an error. This lesson has no separate fixture. Continue after an intentional error to the next in-file statement.

At each fresh prompt, enter `.explain off` with headers on to see the raw plan or instruction columns. Record the actual plan on your build.

## [01-explain-arithmetic.sql](01-explain-arithmetic.sql)

EXPLAIN emits an instruction program. Executing the ordinary expression separately gives 3.

Run the whole file on the empty connection.

```text
.read lessons/034/01-explain-arithmetic.sql
```

Look for the instruction that adds the two values and the instruction that emits a result row. Names such as `Add` and `ResultRow` help identify their roles. Use the source for the running SQLite version to interpret individual operands. The ordinary SELECT separately returns **3** under `n`.

During preparation the parser reads the SQL and the resolver binds names. The planner and code generator choose access paths and emit instructions for the Virtual Database Engine (VDBE), which executes the program when the prepared statement is stepped.

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-explain-lookup-and-update.sql](02-explain-lookup-and-update.sql)

The indexed lookup returns ID 2. EXPLAIN of an UPDATE emits a program and leaves the stored value at 7. Opcode choices depend on the build.

Run the whole file on the empty connection.

```text
.read lessons/034/02-explain-lookup-and-update.sql
```

The table B-tree here uses rowid keys and holds the rows. The index B-tree uses indexed values with rowid to distinguish entries and locate their rows. The VDBE uses these structures through B-tree cursors. The pager manages lower-level database pages and transactions. For file-backed work, rollback journals preserve original page content for recovery, while WAL records changed pages before checkpointing. The VFS provides operating-system interfaces such as file access and locking. These are engine responsibilities described in [Chapter 12](../../course/12-indexes-query-plans-and-vdbe.md).

Compare the UPDATE program with the lookup program. A write cursor instruction describes access the UPDATE would need. The final ordinary SELECT returns **7** under `n`, so explaining the UPDATE left the stored value alone. Instruction choices and addresses can differ by version and plan. The listing provides neither file activity nor measured timings.

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-explain-unresolved-name.sql](03-explain-unresolved-name.sql)

EXPLAIN still has to resolve names. The missing name fails preparation. The ordinary expression that follows gives 3.

Run the whole file on the empty connection.

```text
.read lessons/034/03-explain-unresolved-name.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

Prerequisites: [Trace explicit commit, rollback and statement failure](../017/README.md) · [Relate clean reopens, page metadata and the pager](../029/README.md) · [Separate index eligibility from results and enforcement](../032/README.md).

[Course chapter](../../course/12-indexes-query-plans-and-vdbe.md) · [Lesson 035](../035/README.md)
