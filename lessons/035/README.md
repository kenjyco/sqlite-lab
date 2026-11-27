# JSON text and SQL values

Two expressions can display the same `2`. Use `typeof` to predict which expression produces JSON text and which produces an SQL integer.

Use a build qualified for json_valid, json_extract, both arrow operators and json_each on valid input. SQLite 3.38.0 introduced the arrows and made JSON default-on. A build may omit these features. Keep the whole route as a prediction if any is unavailable.

From the clone root, qualify the input route with the [native startup guide](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). For file loading, use a confined non-safe shell without `-bail` and the literal `.read` commands below. For safe typed input, use the separately qualified safe shell and type the complete fixture, when required, followed by the complete numbered file in order; do not type `.read`. Typed diagnostic line numbers may differ.

Use a fresh literal `:memory:` connection for the numbered file. Set `.mode box`, `.headers on` and `.nullvalue NULL` on separate lines. Use `.show` to verify the display settings and literal memory filename. Set `.bail off` directly; `.show` does not report it. The recovery rows and returned prompt separately verify continuation after an error. This lesson has no fixture. Continue after an intentional error to the next in-file statement.

## [01-json-values-and-malformed-input.sql](01-json-values-and-malformed-input.sql)

JSON validation gives 1 and extraction gives an integer. The arrows give text 2 and integer 2. Array expansion preserves the ordered 4, 7. JSON null and a missing path each extract as SQL NULL. Malformed extraction fails, then json_valid('bad') returns 0.

Run the whole file on the empty connection.

```text
.read lessons/035/01-json-values-and-malformed-input.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

Prerequisites: [Predict scalar and correlated subquery results](../011/README.md) · [Predict unknown in a predicate](../003/README.md) · [Derive column affinity and identify stored types](../006/README.md).

[Course chapter](../../course/13-json-fts5-and-rtree.md) · [Lesson 036](../036/README.md)
