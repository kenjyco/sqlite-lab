# STRICT and WITHOUT ROWID table contracts

Compare what happens to text `'003'` under ordinary and STRICT `ANY`, then look at which columns identify a row in the WITHOUT ROWID table.

STRICT requires SQLite 3.37.0+ and WITHOUT ROWID requires 3.8.2+. Qualify each supported declaration before interpreting its negative cases.

From the clone root, use a fresh literal `:memory:` connection for each numbered file. Set `.mode box`, `.headers on`, `.nullvalue NULL` and `.bail off` on separate lines. Use `.show` to check the display settings and database name. [Startup and confinement checks](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

For typed input, qualify a safe-mode prompt and enter the reviewed SQL directly. Enter the entire numbered file on its empty connection. For file loading, qualify a separate confined non-safe launch and use the literal `.read` commands below. The diagnostic line numbers can differ with the delivery method.

## [01-ordinary-affinity.sql](01-ordinary-affinity.sql)

Ordinary affinity yields `x, text, 3, integer`. The spelling 003 is converted in an ordinary ANY column.

Run the whole file on the empty connection.

```text
.read lessons/025/01-ordinary-affinity.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-strict-coercion.sql](02-strict-coercion.sql)

STRICT converts the lossless integer and preserves the ANY text, giving `3, integer, 003, text`. The later x insert fails its datatype constraint and the count is 1.

Run the whole file on the empty connection.

```text
.read lessons/025/02-strict-coercion.sql
```

The historical Python 3.12.7 binding on SQLite 3.43.2 reported extended code 3091 and the symbolic name `unknown`. SQLite names that code `SQLITE_CONSTRAINT_DATATYPE`. The native exercise establishes the rejection through the diagnostic and surviving count.

Enter `.quit` and wait for status 1 before opening the next connection.

## [03-without-rowid-key.sql](03-without-rowid-key.sql)

Expect `(a,1)`, then a NOT NULL failure for the key, then an unresolved rowid. The final ordered SELECT still returns `(a,1)`.

Run the whole file on the empty connection.

```text
.read lessons/025/03-without-rowid-key.sql
```

Enter `.quit` and wait for status 1 before opening the next connection.

## [04-invalid-strict-type.sql](04-invalid-strict-type.sql)

The STRICT declaration using VARCHAR(10) fails with an unknown datatype. The catalog count for tight is 0.

Run the whole file on the empty connection.

```text
.read lessons/025/04-invalid-strict-type.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

Prerequisites: [Identify constraint truth and rejection](../014/README.md) · [Separate comparison affinity from collation](../007/README.md).

[Course chapter](../../course/09-strict-and-generated-columns.md) · [Lesson 026](../026/README.md)
