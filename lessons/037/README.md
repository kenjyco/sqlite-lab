# R*Tree spatial bounds

Prerequisites: [Count inner and outer join rows](../010/README.md) · [Separate index eligibility from results and enforcement](../032/README.md).

From the supplied course folder, use the [native startup guide](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt) to choose one input route and qualify the selected executable and exact launch before starting SQLite. Both typed SQL and file loading require qualified confined **non-safe** startup here. Qualify file loading separately for the exact reviewed literal `.read` inputs. Stay on the chosen route for the session. The recorded module runs did not use safe mode. Safe-mode execution remains unverified and would need separate local qualification. Typing the SQL alone does not establish it.

Read [setup.sql](setup.sql) and the numbered SQL files. Two boxes cover different parts of a plane. Predict which box contains the point `(1,1)` and whether the answer changes if you move that box. Park the exercise if built-in R*Tree is unavailable. Address the virtual table through its declared columns and leave module-owned shadow tables alone.

For each numbered file, open a fresh literal `:memory:` connection using the qualified launch without `-bail`. At the prompt, enter `.mode box`, `.headers on` and `.nullvalue NULL` on separate lines. Use `.show` to check the display settings and `filename: :memory:` as on the recorded build. Set `.bail off` directly because `.show` does not report it.

Once those checks are complete, either type the complete reviewed setup SQL without `.read`, or load it with the fixture’s literal `.read` command for that branch below. Use setup exactly once on each connection. Wait for the prompt to return and require successful creation of the R*Tree virtual table. Setup prints no rows, so stop on any error or unexpected output. Only then type or load the complete numbered SQL on the same connection, following the same route. The literal `.read` commands below are for file loading only.

Require the actual `id` 1 hit in file 01 before opening the later branches. Continue after an intentional error to the next in-file statement. The recovery rows and returned prompt verify continuation. Typed diagnostic line numbers may differ.

## [01-point-containment.sql](01-point-containment.sql)

The point lies inside box 1. Require ID 1 before continuing.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/037/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/037/01-point-containment.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-move-box.sql](02-move-box.sql)

Moving box 1 away leaves zero boxes containing the point.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/037/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/037/02-move-box.sql
```

R*Tree stores 64-bit integer IDs and 32-bit floating-point coordinates. Where rounding is needed, lower bounds round down and upper bounds round up. A slightly larger stored box can add candidates to an overlap query. When searching for stored boxes wholly inside a query region, the query region's bounds may need a small outward tolerance to include boxes rounded outward during storage. The small integers here are exactly representable. The separate `rtree_i32` module uses 32-bit signed integer coordinates. [R*Tree documentation](https://www.sqlite.org/rtree.html)

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-reject-reversed-bounds.sql](03-reject-reversed-bounds.sql)

The module rejects reversed minimum and maximum bounds. The box count remains 0.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/037/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/037/03-reject-reversed-bounds.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

[Course chapter](../../course/13-json-fts5-and-rtree.md) · [Lesson 038](../038/README.md)
