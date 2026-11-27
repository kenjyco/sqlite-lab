# Window frames and peers

Inspect [setup.sql](setup.sql). Rows 1 and 2 share `k=1` but have different values. Predict what happens to their running sums when both peers enter the frame together.

Basic frames and ranking require SQLite 3.25.0+. Check the two peer rows against their explicit sort keys.

From the clone root, use a fresh literal `:memory:` connection for each numbered file. Set `.mode box`, `.headers on`, `.nullvalue NULL` and `.bail off` on separate lines. Use `.show` to check the display settings and database name. [Startup and confinement checks](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

For typed input, qualify a safe-mode prompt and enter the reviewed SQL directly. Enter the fixture where specified, followed by the entire numbered file on the same connection. For file loading, qualify a separate confined non-safe launch and use the literal `.read` commands below. The diagnostic line numbers can differ with the delivery method.

## [01-window-frames-and-placement.sql](01-window-frames-and-placement.sql)

ROWS gives running sums 1, 3, 6. With RANGE, the two peers at k=1 share sum 3 and rank 1. A window call in WHERE fails. The ordered input readback returns 1, 2.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/028/setup.sql
.read lessons/028/01-window-frames-and-placement.sql
```

| id | sum | rank | row number |
|---:|---:|---:|---:|
| 1 | 3 | 1 | 1 |
| 2 | 3 | 1 | 2 |
| 3 | 6 | 3 | 3 |

The `rank()` window orders by `k`, so peers tie at rank 1 and the next rank is 3. The `row_number()` window orders by `k,id`, so each fixture id breaks ties in that window. The final `ORDER BY id` controls display for the whole SELECT.

## Baseline · Accumulate values by row position

The ROWS frame orders by id, whose values are distinct in this fixture; the schema declares no uniqueness constraint. RANGE orders by k and includes peers with the same k. The final ORDER BY id controls presentation.

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

Prerequisites: [Compute aggregates over NULLs, groups and empty input](../012/README.md) · [Predict ordered multiplicity and LIMIT](../008/README.md).

[Course chapter](../../course/10-ctes-and-window-frames.md) · [Lesson 029](../029/README.md)
