# CTEs and bounded recursion

Prerequisites: [Predict scalar and correlated subquery results](../011/README.md) · [Trace compound-query multiplicities](../009/README.md).

The first two queries both return the numbers 1 through 3. Where do the rows come from in each query, and which row does the recursive WHERE test before adding its successor?

Use a build supporting recursive CTEs (3.8.3+). The recursive term adds one to n and stops at its stated bound.

From the course folder, [qualify one input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before starting. Type reviewed SQL in safe mode, or use the literal `.read`
commands below in a separately confined non-safe shell. Stay on that route.

Start a fresh `:memory:` connection without `-bail`.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off` directly.
Use `.show` to check the display and `filename: :memory:`.

Start empty. Run the complete SQL in order. No fixture is needed.

## [01-bounded-recursion.sql](01-bounded-recursion.sql)

The ordinary CTE returns 1, 2, 3. The second statement returns the same 1, 2, 3 recursively; changing the bound in the third statement shortens that result to 1, 2. The recursive aggregate fails preparation. The ordinary CTE then returns 1, 2, 3 again.

Run the full file on the empty connection. For file loading, use this command.

```text
.read lessons/027/01-bounded-recursion.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

[Course chapter](../../course/10-ctes-and-window-frames.md) · [Lesson 028](../028/README.md)
