# Indexes as access paths and constraints

Open [setup.sql](setup.sql) and the numbered SQL files. The red chip with the lower `n` was inserted last. Predict the order of the two red chips, then ask SQLite how it plans to find and order them.

From the clone root, qualify the input route with the [native startup guide](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). For file loading, use a confined non-safe shell without `-bail` and the literal `.read` commands below. For safe typed input, use the separately qualified safe shell and type the complete fixture, when required, followed by the complete numbered file in order; do not type `.read`. Typed diagnostic line numbers may differ.

Use a fresh literal `:memory:` connection for each numbered file. Set `.mode box`, `.headers on` and `.nullvalue NULL` on separate lines. Use `.show` to verify the display settings and literal memory filename (and `.explain off` after setting it below). Set `.bail off` directly; `.show` does not report it. The recovery rows and returned prompt separately verify continuation after an error. Keep the fixture and its numbered file on the same connection. Continue after an intentional error to the next in-file statement.

At each fresh prompt, enter `.explain off` with headers on to see the raw plan or instruction columns. Record the actual plan on your build.

## [01-scan-and-sort.sql](01-scan-and-sort.sql)

The sorted red-chip rows are `(red,1), (red,2)`. Compare them with the separate scan and sort described by the observed plan.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/032/setup.sql
.read lessons/032/01-scan-and-sort.sql
```

Look for a scan and a separate sort. `SCAN` describes traversal, `SEARCH` describes an access path restricted to a subset of candidates, and `USE TEMP B-TREE FOR ORDER BY` describes separate ordering work. The plan describes a strategy. The preceding SELECT supplies the data and order you can check against the fixture.

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-compare-indexes.sql](02-compare-indexes.sql)

Both indexes yield the same ordered red rows. Compare the search and sort details and the key columns in index_xinfo. A covering index can satisfy the projection and order. Actual plan choice depends on cost.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/032/setup.sql
.read lessons/032/02-compare-indexes.sql
```

The simple color index can find the red range. The composite index also has both selected columns, making a covering search possible. Its leftmost key `color` supports the equality lookup, and here both the predicate and index use BINARY collation. Within a fixed color the keys are ordered by `n`, with rowid breaking ties. Because `id INTEGER PRIMARY KEY` aliases rowid, that order fits `ORDER BY n,id`. Compare these possibilities with each actual plan. The cost-based choice can change with the build and data.

The final `index_xinfo` readout should contain these three rows.

| seqno | cid | name | desc | coll | key |
| --- | --- | --- | --- | --- | --- |
| 0 | 1 | color | 0 | BINARY | 1 |
| 1 | 2 | n | 0 | BINARY | 1 |
| 2 | -1 | NULL | 0 | BINARY | 0 |

`seqno` is the position in the index and `cid` identifies a table column. A `cid` of −1 means rowid. `name` gives the column name, `desc=0` means ascending, and `coll` names the collation. `key=1` marks the declared keys and `key=0` marks the auxiliary rowid.

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-unique-index-conflict.sql](03-unique-index-conflict.sql)

The duplicate red/1 pair violates the unique index. The ordered IDs remain 1, 2, 3.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/032/setup.sql
.read lessons/032/03-unique-index-conflict.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

Prerequisites: [Count inner and outer join rows](../010/README.md) · [Identify constraint truth and rejection](../014/README.md) · [Relate clean reopens, page metadata and the pager](../029/README.md).

[Course chapter](../../course/12-indexes-query-plans-and-vdbe.md) · [Lesson 033](../033/README.md)
