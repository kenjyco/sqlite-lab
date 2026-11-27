# CTEs and bounded recursion

The first two queries both return the numbers 1 through 3. Where do the rows come from in each query, and which row does the recursive WHERE test before adding its successor?

Use a build supporting recursive CTEs (3.8.3+). The recursive term adds one to n and stops at its stated bound.

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:`. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

## [01-bounded-recursion.sql](01-bounded-recursion.sql)

The ordinary CTE returns 1, 2, 3. Changing the recursion bound shortens the second sequence to 1, 2. The recursive aggregate fails preparation. The ordinary CTE then returns 1, 2, 3 again.

Run the whole file on the empty connection.

```text
.read lessons/027/01-bounded-recursion.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

Prerequisites: [Predict scalar and correlated subquery results](../011/README.md) · [Trace compound-query multiplicities](../009/README.md).

[Course chapter](../../course/10-ctes-and-window-frames.md) · [Lesson 028](../028/README.md)
