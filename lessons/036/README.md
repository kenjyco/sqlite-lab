# FTS5 token matching

Open [setup.sql](setup.sql) and the numbered SQL files. One note says `blue lake`. Predict what a search for the token `blue` will find and what whole-body equality with `blue` will find.

Require built-in FTS5 with the unicode61 tokenizer. On each fresh connection check that setup creates the virtual table without a diagnostic. Complete the first MATCH and check its rowid before opening the later branches. An unavailable tokenizer or module parks this elective. Leave FTS5’s module-owned shadow tables alone.

From the clone root, qualify the input route with the [native startup guide](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). For file loading, use a confined non-safe shell without `-bail` and the literal `.read` commands below. For typed input, use the same qualified confined **non-safe** shell and type the complete fixture followed by the complete numbered file in order; do not type `.read`. Typed diagnostic line numbers may differ. The accepted module runs did not use safe mode. Safe-mode execution is unverified and needs separate local qualification; typing the SQL alone does not establish it.

Use a fresh literal `:memory:` connection for each numbered file. Set `.mode box`, `.headers on` and `.nullvalue NULL` on separate lines. Use `.show` to verify the display settings and literal memory filename. Set `.bail off` directly; `.show` does not report it. The recovery rows and returned prompt separately verify continuation after an error. Keep the fixture and its numbered file on the same connection. Continue after an intentional error to the next in-file statement.

## [01-match-green.sql](01-match-green.sql)

MATCH finds token green in rowid 1. Require this baseline hit before continuing to the other files.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/036/setup.sql
.read lessons/036/01-match-green.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-match-versus-equality.sql](02-match-versus-equality.sql)

MATCH finds blue in rowid 2. Equality against the whole body finds zero rows.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/036/setup.sql
.read lessons/036/02-match-versus-equality.sql
```

The MATCH query returns **2** under `rowid` because the second note contains the token `blue`. The equality query returns zero rows because the entire body is `blue lake`. In box mode a zero-row SELECT can return directly to the prompt. MATCH interprets a full-text query using tokens and its own grammar. FTS5 maintains its internal shadow tables itself.

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-malformed-match.sql](03-malformed-match.sql)

The malformed MATCH string fails. The valid green query still returns rowid 1.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/036/setup.sql
.read lessons/036/03-malformed-match.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

Prerequisites: [Count inner and outer join rows](../010/README.md) · [Separate index eligibility from results and enforcement](../032/README.md).

[Course chapter](../../course/13-json-fts5-and-rtree.md) · [Lesson 037](../037/README.md)
