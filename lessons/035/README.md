# JSON text and SQL values

Prerequisites: [Predict scalar and correlated subquery results](../011/README.md) · [Predict unknown in a predicate](../003/README.md) · [Derive column affinity and identify stored types](../006/README.md).

Two expressions can display the same `2`. Predict which one produces JSON
text and which produces an SQL integer. How could `typeof` settle it?

From the course folder, [qualify the executable and your input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt).
SQLite 3.38.0 introduced the arrows and made JSON available by default.
Builds can omit support. If you cannot qualify startup or the check below fails,
[follow the recorded example](../../course/13-json-fts5-and-rtree.md#json-representation-and-sql-value-are-not-interchangeable)
by reading.

For **each** session here, start a fresh literal `:memory:` connection
without `-bail`. There is no fixture.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off`
directly. Use `.show` to check the display and `filename: :memory:`.

## Check JSON support with safe typing

In a fresh, qualified safe shell, type just lines 1–4 of the
[numbered file](01-json-values-and-malformed-input.sql), shown here in order.

```sql
SELECT json_valid('{"n":1}');
SELECT json_extract('{"n":1}','$.n'),typeof(json_extract('{"n":1}','$.n'));
SELECT '{"n":2}' -> '$.n', typeof('{"n":2}' -> '$.n'), '{"n":2}' ->> '$.n', typeof('{"n":2}' ->> '$.n');
SELECT key,value FROM json_each('[4,7]') ORDER BY CAST(key AS INTEGER);
```

1. `json_valid` returns `1`.
2. `json_extract` returns `1` with type `integer`.
3. `->` returns `2` with type `text`. `->>` returns `2` with type `integer`.
4. `json_each` supplies array indices as keys. Expect `(0,4)` then `(1,7)`
   under `key,value` because the query orders by the numeric key.

Enter `.quit` and wait for status 0. Proceed with safe typing only if all
four results match and there were no diagnostics.

**File loading is separate.** Use it only with a separately confined
non-safe launch and prior local evidence of the same four results for
that build and input route. A safe typing check qualifies only that route.

## [01-json-values-and-malformed-input.sql](01-json-values-and-malformed-input.sql)

Start another fresh session as above. In safe mode, type **all seven
lines** of the linked file once, starting at line 1. Continue after the
deliberate error on line 6. Only on the qualified file-loading route,
use this command instead.

```text
.read lessons/035/01-json-values-and-malformed-input.sql
```

Check the first four results again. Line 5 returns `NULL, NULL, 0`.
Both a JSON null and a missing path give SQL NULL here. The last column
flags invalid text. Line 6 tries to extract from that text and reports
`malformed JSON`. Line 7 calls `json_valid('bad')` again and returns `0`,
showing that this session continued. Diagnostic line numbers can vary.

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Closing the connection discards its memory database.

[Course chapter](../../course/13-json-fts5-and-rtree.md) · [Lesson 036](../036/README.md)
