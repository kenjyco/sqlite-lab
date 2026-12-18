# Window frames and peers

Prerequisites: [Compute aggregates over NULLs, groups and empty input](../012/README.md) · [Predict ordered multiplicity and LIMIT](../008/README.md).

Inspect [setup.sql](setup.sql). Rows 1 and 2 share `k=1` but have different values. Predict what happens to their running sums when both peers enter the frame together.

Basic frames and ranking require SQLite 3.25.0+. Check the two peer rows against their explicit sort keys.

From the course folder, [qualify one input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before starting. Type reviewed SQL in safe mode, or use the literal `.read`
commands below in a separately confined non-safe shell. Stay on that route.

Start a fresh `:memory:` connection without `-bail`.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off` directly.
Use `.show` to check the display and `filename: :memory:`.

## [01-window-frames-and-placement.sql](01-window-frames-and-placement.sql)

For safe typing, enter the complete fixture once. Wait for the prompt and
stop on any error or unexpected output. Then type the whole numbered file
on that connection, continuing after the deliberate error on line 3.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/028/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/028/01-window-frames-and-placement.sql
```

## Baseline · Accumulate values by row position

Start with line 1. In `id` order, add one `v` at a time. The `ROWS` frame
starts at the first row and ends at the current position. The three sums
are `1`, `1 + 2 = 3` and `1 + 2 + 3 = 6`. The ids are distinct in this
fixture, though the schema does not require that.

## Compare a position with a peer group

Which sum changes if the first frame has to include everyone tied on `k`?
Match lines 1 and 2 by `id`. This comparison combines the fixture with both
results. The final `ORDER BY id` in each query controls display.

| id | k | v | ROWS by id | RANGE by k | rank by k | row number by k, id |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 1 | 3 | 1 | 1 |
| 2 | 1 | 2 | 3 | 3 | 1 | 2 |
| 3 | 2 | 3 | 6 | 6 | 3 | 3 |

At id 1, `RANGE` already includes id 2 because the two rows are peers on
`k`. Both get sum 3 and rank 1. Two rows precede the next group, so its
rank is 3. Only `row_number()` uses `id` to break the tie on `k`.

## Check what survived the error

Line 3 puts `row_number()` in `WHERE`. Expect a window function misuse
diagnostic. A window result can appear in the result list or `ORDER BY`,
but it is unavailable when `WHERE` selects the input rows.

Line 4 returns `1` and `2` in order. Like line 3, it creates its own
`VALUES(1),(2)` row source. Those rows and the returned prompt show that
the same session continued. Neither statement reads `steps`, so the
recovery cannot tell you what remains in that table.

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Closing the connection discards its memory database.

[Course chapter](../../course/10-ctes-and-window-frames.md) · [Lesson 029, the separate file branch](../029/README.md)

Lesson 029 builds on [row identity in Lesson 013](../013/README.md) and
[explicit transactions in Lesson 017](../017/README.md). You can learn those
concepts and follow Lesson 029 by reading. Live file work still requires
explicit authorization and the lesson’s owned-file checks.
