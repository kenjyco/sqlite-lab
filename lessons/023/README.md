# Trigger side effects and rejection

Inspect the two triggers in [setup.sql](setup.sql). The fixture starts with gauge quantity 2 in each branch. Predict the stored gauge value and the audit entry when the proposed value is 3, 4 or −1.

The fixture sets recursive_triggers and installs two complete triggers. Observe their distinct AFTER and BEFORE effects on fresh data.

From the clone root, use a fresh literal `:memory:` connection for each numbered file. Set `.mode box`, `.headers on`, `.nullvalue NULL` and `.bail off` on separate lines. Use `.show` to check the display settings and database name. [Startup and confinement checks](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)

For typed input, qualify a safe-mode prompt and enter the reviewed SQL directly. Enter the fixture where specified, followed by the entire numbered file on the same connection. Keep each CREATE TRIGGER definition together through END. For file loading, qualify a separate confined non-safe launch and use the literal `.read` commands below. The diagnostic line numbers can differ with the delivery method.

## [01-log-update-to-three.sql](01-log-update-to-three.sql)

The base value changes from 2 to 3. The log records `(1,2,3)`.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/023/setup.sql
.read lessons/023/01-log-update-to-three.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-log-update-to-four.sql](02-log-update-to-four.sql)

The fresh fixture starts at 2. Updating to 4 produces a single log row `(1,2,4)`.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/023/setup.sql
.read lessons/023/02-log-update-to-four.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-reject-negative-gauge.sql](03-reject-negative-gauge.sql)

The trigger raises `negative gauge`. The gauge stays at 2 and the log count is 0.

Load the [fixture](setup.sql) once, then run the whole file on that connection.

```text
.read lessons/023/setup.sql
.read lessons/023/03-reject-negative-gauge.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

Prerequisites: [Trace a view back to its base table](../022/README.md) · [Distinguish the five conflict policies](../019/README.md).

[Course chapter](../../course/08-views-triggers-and-schema-evolution.md) · [Lesson 024](../024/README.md)
