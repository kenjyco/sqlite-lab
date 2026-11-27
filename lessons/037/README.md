# R*Tree spatial bounds

Open [setup.sql](setup.sql) and the numbered SQL files. Two boxes cover different parts of a plane. Predict which box contains the point `(1,1)` and whether the answer changes if you move that box.

Require successful built-in R*Tree creation on each fresh connection and the baseline hit in file 01 before advancing. Park the exercise if the module is unavailable. Address the virtual table through its declared columns and leave module-owned shadow tables alone.

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:` for each numbered file. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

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

R*Tree stores 64-bit integer IDs and 32-bit floating-point coordinates. Where rounding is needed, lower bounds round down and upper bounds round up. A slightly larger stored box can add candidates to an overlap query. A containment query may need a small outward tolerance on the query bounds to include boxes rounded outward. The small integers here are exactly representable. The separate `rtree_i32` module uses 32-bit signed integer coordinates. [R*Tree documentation](https://www.sqlite.org/rtree.html)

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
