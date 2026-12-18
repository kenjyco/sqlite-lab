# Indexes as access paths and constraints

Prerequisites: [Count inner and outer join rows](../010/README.md) · [Identify constraint truth and rejection](../014/README.md) · [Relate clean reopens, page metadata and the pager](../029/README.md).

Read [setup.sql](setup.sql) and the numbered SQL files. The red chip with the lower `n` was inserted last. Predict the order of the two red chips, then ask SQLite how it plans to find and order them.

From the course folder, [qualify one input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before starting. Type reviewed SQL in safe mode, or use the literal `.read`
commands below in a separately confined non-safe shell. Stay on that route.

Start a fresh `:memory:` connection without `-bail` for each numbered file.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off` directly.
Enter `.explain off` for raw plan or instruction columns, then use `.show` to check the display and `filename: :memory:`.

For safe typing, enter the complete [fixture](setup.sql) once. Wait for the
prompt and stop on any error or unexpected output. Then type the whole
numbered file on that connection.

Record the actual plan on your build. Continue after an intentional error to the next in-file statement. Check the recovery rows and the returned prompt.

## [01-scan-and-sort.sql](01-scan-and-sort.sql)

The sorted red-chip rows are `(red,1), (red,2)`. Compare them with the separate scan and sort described by the observed plan.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/032/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/032/01-scan-and-sort.sql
```

Look for a scan and a separate sort. `SCAN` describes traversal, `SEARCH` describes an access path restricted to a subset of candidates, and `USE TEMP B-TREE FOR ORDER BY` describes separate ordering work. The plan describes a strategy. The preceding SELECT supplies the data and order you can check against the fixture.

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-compare-indexes.sql](02-compare-indexes.sql)

Both SELECTs return the same ordered red rows. Compare the search and sort details and the key columns in `index_xinfo`.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/032/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/032/02-compare-indexes.sql
```

The scan in file 01 reads the values from the table. The `chips_color` search in file 02 narrows the lookup to red, and the corresponding table rows supply `n`. Both recorded plans show a separate sort.

The covering `chips_color_n` search supplies both selected columns from the index. Its first key, `color`, supports the equality lookup with BINARY collation. Within red, the index orders entries by `n` and then by auxiliary rowid, which `id` aliases. That order fits `ORDER BY n,id`, so this plan needs no separate sort. Compare these strategies with the plans on your build. The cost-based choice can change with the build and data.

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

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/032/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/032/03-unique-index-conflict.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

[Course chapter](../../course/12-indexes-query-plans-and-vdbe.md) · [Lesson 033](../033/README.md)
