# Constraint truth and uniqueness

In [Lesson 003](../003/README.md), a WHERE predicate discarded a row when its condition evaluated to NULL. Will the same predicate in a CHECK reject a row?

Prerequisites: [Lesson 013](../013/README.md) and [Lesson 003](../003/README.md).

From the course folder, [qualify one input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before starting. Type reviewed SQL in safe mode, or use the literal `.read`
commands below in a separately confined non-safe shell. Stay on that route.

Start a fresh `:memory:` connection without `-bail` for each numbered file.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off` directly.
Use `.show` to check the display and `filename: :memory:`.

Run each file in full on an empty connection. It creates its own tables.
After a deliberate error, check the recovery result and the returned prompt.

## [01-check-and-unique.sql](01-check-and-unique.sql)

A true CHECK and a new unique tag admit `(1,a)`.

Run the full file on the empty connection. For file loading, use this command.

```text
.read lessons/014/01-check-and-unique.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-null-constraints.sql](02-null-constraints.sql)

NULL makes the CHECK unknown. UNIQUE admits both NULL tags, giving a count of 2.

Run the full file on the empty connection. For file loading, use this command.

```text
.read lessons/014/02-null-constraints.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-false-check.sql](03-false-check.sql)

Zero makes the CHECK false. The insert fails and the count is 0.

Run the full file on the empty connection. For file loading, use this command.

```text
.read lessons/014/03-false-check.sql
```

Enter `.quit` and wait for status 1 before opening the next connection.

## [04-not-null.sql](04-not-null.sql)

NOT NULL rejects the missing value and the count is 0.

Run the full file on the empty connection. For file loading, use this command.

```text
.read lessons/014/04-not-null.sql
```

Enter `.quit` and wait for status 1 before opening the next connection.

## [05-duplicate-tag.sql](05-duplicate-tag.sql)

A second a violates UNIQUE. Only the first a remains.

Run the full file on the empty connection. For file loading, use this command.

```text
.read lessons/014/05-duplicate-tag.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

In file order, the separate whole-file batch processes exited 0, 0, 1, 1, 1 at EOF. These observations used Linux/ARM64 SQLite 3.49.2. The compatibility target is 3.43.2. Ordinary macOS replay remains unverified.

[Course chapter](../../course/05-schema-identity-and-constraints.md) · [Lesson 015](../015/README.md)
