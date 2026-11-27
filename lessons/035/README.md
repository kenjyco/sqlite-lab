# JSON text and SQL values

Two expressions can display the same `2`. Use `typeof` to predict which expression produces JSON text and which produces an SQL integer.

Use a build qualified for json_valid, json_extract, both arrow operators and json_each on valid input. SQLite 3.38.0 introduced the arrows and made JSON default-on. A build may omit these features. Keep the whole route as a prediction if any is unavailable.

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:`. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

## [01-json-values-and-malformed-input.sql](01-json-values-and-malformed-input.sql)

JSON validation gives 1 and extraction gives an integer. The arrows give text 2 and integer 2. Array expansion preserves the ordered 4, 7. JSON null and a missing path each extract as SQL NULL. Malformed extraction fails, then json_valid('bad') returns 0.

Run the whole file on the empty connection.

```text
.read lessons/035/01-json-values-and-malformed-input.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

Prerequisites: [Predict scalar and correlated subquery results](../011/README.md) · [Predict unknown in a predicate](../003/README.md) · [Derive column affinity and identify stored types](../006/README.md).

[Course chapter](../../course/13-json-fts5-and-rtree.md) · [Lesson 036](../036/README.md)
