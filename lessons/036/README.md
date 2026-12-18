# FTS5 token matching

Prerequisites: [Count inner and outer join rows](../010/README.md) · [Separate index eligibility from results and enforcement](../032/README.md).

From the supplied course folder, use the [native startup guide](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt) to choose one input route and qualify the selected executable and exact launch before starting SQLite. Both typed SQL and file loading require qualified confined **non-safe** startup here. Qualify file loading separately for the exact reviewed literal `.read` inputs. Stay on the chosen route for the session. The recorded module runs did not use safe mode. Safe-mode execution remains unverified and would need separate local qualification. Typing the SQL alone does not establish it.

Read [setup.sql](setup.sql) and the numbered SQL files. One note says `blue lake`. Predict what a search for the token `blue` will find and what whole-body equality with `blue` will find. Require built-in FTS5 with the unicode61 tokenizer. An unavailable tokenizer or module parks this elective. Leave FTS5’s module-owned shadow tables alone.

For each numbered file, open a fresh literal `:memory:` connection using the qualified launch without `-bail`. At the prompt, enter `.mode box`, `.headers on` and `.nullvalue NULL` on separate lines. Use `.show` to check the display settings and `filename: :memory:` as on the recorded build. Set `.bail off` directly because `.show` does not report it.

Once those checks are complete, either type the complete reviewed setup SQL without `.read`, or load it with the fixture’s literal `.read` command for that branch below. Use setup exactly once on each connection. Wait for the prompt to return and require successful creation of the virtual table without a diagnostic. Setup prints no rows, so stop on any error or unexpected output. Only then type or load the complete numbered SQL on the same connection, following the same route. The literal `.read` commands below are for file loading only.

Complete the first MATCH and require rowid 1 before opening the later branches. Continue after an intentional error to the next in-file statement. The recovery rows and returned prompt verify continuation. Typed diagnostic line numbers may differ.

## [01-match-green.sql](01-match-green.sql)

MATCH finds token green in rowid 1. Require this baseline hit before continuing to the other files.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/036/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/036/01-match-green.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-match-versus-equality.sql](02-match-versus-equality.sql)

MATCH finds blue in rowid 2. Equality against the whole body finds zero rows.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/036/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/036/02-match-versus-equality.sql
```

The MATCH query returns **2** under `rowid` because the second note contains the token `blue`. The equality query returns zero rows because the entire body is `blue lake`. In box mode a zero-row SELECT can return directly to the prompt. MATCH interprets a full-text query using tokens and its own grammar. FTS5 maintains its internal shadow tables itself.

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-malformed-match.sql](03-malformed-match.sql)

The malformed MATCH string fails. The valid green query still returns rowid 1.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/036/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/036/03-malformed-match.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

[Course chapter](../../course/13-json-fts5-and-rtree.md) · [Lesson 037](../037/README.md)
