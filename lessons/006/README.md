# Storage classes and column affinity

How can inserting `'003'` into two columns produce integer `3` in one and text `003` in the other? Open the numbered SQL files and [setup.sql](setup.sql) and look at the declarations for `n` and `t`.

Prerequisites: [Lesson 004](../004/README.md).

From the course folder, [qualify one input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before starting. Type reviewed SQL in safe mode, or use the literal `.read`
commands below in a separately confined non-safe shell. Stay on that route.

Start a fresh `:memory:` connection without `-bail` for each numbered file.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off` directly.
Use `.show` to check the display and `filename: :memory:`.

Use three connections in order. Only file 02 needs [setup](setup.sql).
On that connection, enter the complete fixture once and wait for the
prompt. Stop on any error or unexpected output. Then run the whole file
on that same connection.

The whole-file observations used Linux/ARM64 SQLite 3.49.2. Ordinary macOS replay remains unverified. [Recorded teaching and interpretation](../../course/02-storage-affinity-and-comparison.md)

## [01-literal-storage-classes.sql](01-literal-storage-classes.sql)

Run the whole file on the empty connection. Type all statements in order,
or use this command only on the file-loading route.

```text
.read lessons/006/01-literal-storage-classes.sql
```

Check the one-row result: `null, integer, real, text, blob`. [Literal storage classes](../../course/02-storage-affinity-and-comparison.md#ask-a-value-for-its-storage-class)

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-stored-affinities.sql](02-stored-affinities.sql)

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/006/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/006/02-stored-affinities.sql
```

Check the first row: `3, integer, 003, text, 303033, blob`. The file then inserts row 2 and reads `x, text, text`. Do not reload the fixture between these statements. [Stored spelling and nonnumeric text](../../course/02-storage-affinity-and-comparison.md#store-a-spelling-in-jars)

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-type-name-affinity.sql](03-type-name-affinity.sql)

Run the whole file on the empty connection. Type all statements in order,
or use this command only on the file-loading route.

```text
.read lessons/006/03-type-name-affinity.sql
```

Check the final row: `integer, integer`. This file creates and populates its own table on the third fresh connection. [Type-name rules](../../course/02-storage-affinity-and-comparison.md#read-an-unfamiliar-declaration)

At the returned prompt, enter `.quit` and wait for exit. Expect status 0 for this file. Closing the connection discards its memory database.

Each separately qualified whole-file batch also exits 0. Use a fresh process for each file and include setup only for file 02.

[Course chapter](../../course/02-storage-affinity-and-comparison.md) · [Lesson 007](../007/README.md)
