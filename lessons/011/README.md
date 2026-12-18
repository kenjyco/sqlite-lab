# Scalar and correlated subqueries

One bin has two values and the other is empty. Predict what the empty bin contributes when you ask whether it has contents, then when you ask for its smallest value.

Prerequisites: [Lesson 010](../010/README.md).

From the course folder, [qualify one input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before starting. Type reviewed SQL in safe mode, or use the literal `.read`
commands below in a separately confined non-safe shell. Stay on that route.

Start a fresh `:memory:` connection without `-bail`.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off` directly.
Use `.show` to check the display and `filename: :memory:`.

For safe typing, enter the complete [fixture](setup.sql) once. Wait for the
prompt and stop on any error or unexpected output. Then type the whole
numbered file on that connection.
After a deliberate error, check the recovery result and the returned prompt.

## [01-scalar-subquery-shapes.sql](01-scalar-subquery-shapes.sql)

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/011/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/011/01-scalar-subquery-shapes.sql
```

## Ask whether each bin contains anything

Check the first result for one row per bin. The two existence flags are 1 and 0. See [Test for a match](../../course/04-subqueries-and-aggregation.md#test-for-a-match) for its prediction and recorded rows.

## Choose one value per bin

Check the second result for 4 in bin 1 and NULL in bin 2. See [Choose a value](../../course/04-subqueries-and-aggregation.md#choose-a-value) for the inner and outer ordering and the empty-bin NULL.

## Try multiple rows, then multiple columns

The remaining statements are already inside the file. Expect the two-column scalar at source line 4 to fail preparation, then the final scalar query to return 4 on the same connection. Do not type a separate recovery query. See [Count rows and columns separately](../../course/04-subqueries-and-aggregation.md#count-rows-and-columns-separately) for the exact inputs, diagnostic and interpretation.

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

The separate whole-file batch exited 1 at EOF. These observations used Linux/ARM64 SQLite 3.49.2. The compatibility target is 3.43.2. Ordinary macOS replay remains unverified.

[Course chapter](../../course/04-subqueries-and-aggregation.md) · [Lesson 012](../012/README.md)
