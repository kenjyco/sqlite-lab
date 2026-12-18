# Trigger side effects and rejection

Prerequisites: [Trace a view back to its base table](../022/README.md) · [Distinguish the five conflict policies](../019/README.md).

Inspect the two triggers in [setup.sql](setup.sql). The fixture starts with gauge quantity 2 in each branch. Predict the stored gauge value and the audit entry when the proposed value is 3, 4 or −1.

The fixture sets recursive_triggers and installs two complete triggers. Observe their distinct AFTER and BEFORE effects on fresh data.

From the course folder, [qualify one input route](../../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt)
before starting. Type reviewed SQL in safe mode, or use the literal `.read`
commands below in a separately confined non-safe shell. Stay on that route.

Start a fresh `:memory:` connection without `-bail` for each numbered file.
[Set the display once](../../OPERATORS-GUIDE.md#set-the-display-once-per-connection)
with `.mode box`, `.headers on` and `.nullvalue NULL`. Set `.bail off` directly.
Use `.show` to check the display and `filename: :memory:`.

Keep each `CREATE TRIGGER` together through `END`.
For safe typing, enter the complete [fixture](setup.sql) once. Wait for the
prompt and stop on any error or unexpected output. Then type the whole
numbered file on that connection.

## [01-log-update-to-three.sql](01-log-update-to-three.sql)

The base value changes from 2 to 3. The log records `(1,2,3)`.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/023/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/023/01-log-update-to-three.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [02-log-update-to-four.sql](02-log-update-to-four.sql)

The fresh fixture starts at 2. Updating to 4 produces a single log row `(1,2,4)`.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/023/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/023/02-log-update-to-four.sql
```

Enter `.quit` and wait for status 0 before opening the next connection.

## [03-reject-negative-gauge.sql](03-reject-negative-gauge.sql)

The trigger raises `negative gauge`. The gauge stays at 2 and the log count is 0.

On the `.read` route, load the [fixture](setup.sql) once.

```text
.read lessons/023/setup.sql
```

Wait for the prompt to return. Setup prints no rows. Stop on any error or unexpected output. Only then run the whole numbered file on the same connection.

```text
.read lessons/023/03-reject-negative-gauge.sql
```

At the returned prompt, enter `.quit` and wait for exit. Expect status 1 for this file. Check the diagnostic and the subsequent readback. Closing the connection discards its memory database.

[Course chapter](../../course/08-views-triggers-and-schema-evolution.md) · [Lesson 024](../024/README.md)
