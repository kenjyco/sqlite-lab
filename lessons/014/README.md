# Constraint truth and uniqueness

In [Lesson 003](../003/README.md), a WHERE predicate discarded a row when its condition evaluated to NULL. Will the same predicate in a CHECK reject a row?

Prerequisites: [Lesson 013](../013/README.md) and [Lesson 003](../003/README.md).

From the clone root, qualify one interactive input route for each numbered file using the [native startup guide](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). For file loading, start a confined non-safe shell without `-bail` and use the literal `.read` commands below. For safe typed input, start the separately qualified safe shell and enter the complete SQL from each indicated file in order. Typed diagnostics can have different line numbers.

Use a fresh literal `:memory:` connection for each numbered file. Start empty. Each file creates its own tables. Set `.mode box`, `.headers on`, `.nullvalue NULL` and `.bail off` on separate lines. Check the settings and memory database name with `.show`. After an intentional error, continue from the next statement.

## [01-check-and-unique.sql](01-check-and-unique.sql)

A true CHECK and a new unique tag admit `(1,a)`.

Run the whole file on the empty connection.

```text
.read lessons/014/01-check-and-unique.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-null-constraints.sql](02-null-constraints.sql)

NULL makes the CHECK unknown. UNIQUE admits both NULL tags, giving a count of 2.

Run the whole file on the empty connection.

```text
.read lessons/014/02-null-constraints.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-false-check.sql](03-false-check.sql)

Zero makes the CHECK false. The insert fails and the count is 0.

Run the whole file on the empty connection.

```text
.read lessons/014/03-false-check.sql
```

Enter `.quit` and wait for status 1 before opening the next connection.

## [04-not-null.sql](04-not-null.sql)

NOT NULL rejects the missing value and the count is 0.

Run the whole file on the empty connection.

```text
.read lessons/014/04-not-null.sql
```

Enter `.quit` and wait for status 1 before opening the next connection.

## [05-duplicate-tag.sql](05-duplicate-tag.sql)

A second a violates UNIQUE. Only the first a remains.

Run the whole file on the empty connection.

```text
.read lessons/014/05-duplicate-tag.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

In file order, the separate whole-file batch processes exited 0, 0, 1, 1, 1 at EOF. These observations used Linux/ARM64 SQLite 3.49.2. The compatibility target is 3.43.2. Ordinary macOS replay remains unverified.

[Course chapter](../../course/05-schema-identity-and-constraints.md) · [Lesson 015](../015/README.md)
