# Constraint truth and uniqueness

In [Lesson 003](../003/README.md), a WHERE predicate discarded a row when its condition evaluated to NULL. Will the same predicate in a CHECK reject a row?

From the clone root, open a fresh, qualified non-safe SQLite prompt with the literal database argument `:memory:` for each numbered file. Use box mode, headers, visible NULL and `.bail off`. [Startup and file input](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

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

[Goal 014](../../goals/014.md) · [Course chapter](../../course/05-schema-identity-and-constraints.md) · [Lesson 015](../015/README.md)
