# R*Tree spatial bounds

Open [setup.sql](setup.sql) and the numbered SQL files. Two boxes cover different parts of a plane. Predict which box contains the point `(1,1)` and whether the answer changes if you move that box.

Require successful built-in R*Tree creation on each fresh connection and the baseline hit in file 01 before advancing. Park the exercise if the module is unavailable. Address the virtual table through its declared columns and leave module-owned shadow tables alone.

From the clone root, qualify the input route with the [native startup guide](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). For file loading, use a confined non-safe shell without `-bail` and the literal `.read` commands below. For typed input, use the same qualified confined **non-safe** shell and type the complete fixture followed by the complete numbered file in order; do not type `.read`. Typed diagnostic line numbers may differ. The accepted module runs did not use safe mode. Safe-mode execution is unverified and needs separate local qualification; typing the SQL alone does not establish it.

Use a fresh literal `:memory:` connection for each numbered file. Set `.mode box`, `.headers on` and `.nullvalue NULL` on separate lines. Use `.show` to verify the display settings and literal memory filename. Set `.bail off` directly; `.show` does not report it. The recovery rows and returned prompt separately verify continuation after an error. Keep the fixture and its numbered file on the same connection. Continue after an intentional error to the next in-file statement.

## [01-point-containment.sql](01-point-containment.sql)

The point lies inside box 1. Require ID 1 before continuing.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/037/setup.sql
.read lessons/037/01-point-containment.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-move-box.sql](02-move-box.sql)

Moving box 1 away leaves zero boxes containing the point.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/037/setup.sql
.read lessons/037/02-move-box.sql
```

R*Tree stores 64-bit integer IDs and 32-bit floating-point coordinates. Where rounding is needed, lower bounds round down and upper bounds round up. A slightly larger stored box can add candidates to an overlap query. When searching for stored boxes wholly inside a query region, the query region's bounds may need a small outward tolerance to include boxes rounded outward during storage. The small integers here are exactly representable. The separate `rtree_i32` module uses 32-bit signed integer coordinates. [R*Tree documentation](https://www.sqlite.org/rtree.html)

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-reject-reversed-bounds.sql](03-reject-reversed-bounds.sql)

The module rejects reversed minimum and maximum bounds. The box count remains 0.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/037/setup.sql
.read lessons/037/03-reject-reversed-bounds.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

Prerequisites: [Count inner and outer join rows](../010/README.md) · [Separate index eligibility from results and enforcement](../032/README.md).

[Course chapter](../../course/13-json-fts5-and-rtree.md) · [Lesson 038](../038/README.md)
