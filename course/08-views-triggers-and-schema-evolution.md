# 08 — Views, triggers and schema evolution

[Course index](README.md) · Previous: [Foreign keys and UPSERT](07-foreign-keys-and-upsert.md) · Next: [STRICT and generated columns](09-strict-and-generated-columns.md)

How do stored definitions change the way SQL reads and modifies data? Chapter 07 traced a relationship check through a write and its transaction. Here a schema definition can name a query, cause another write, or change the columns a later statement can read. We will distinguish the definition from its result and inspect the state left after success, rejection and rollback.

Views use queries and data changes; triggers add conflict handling; schema evolution brings in transactions and dependencies. UPSERT is not required.

The result boxes and diagnostics come from separate stdout and stderr captures of SQLite 3.49.2 on Linux/ARM64. Diagnostic line numbers count the complete batch input, including its shell settings and any fixture. The compatibility target is 3.43.2. Ordinary macOS replay remains unverified.

## A view stores a question, not yesterday's answer

A **view** names a SELECT in the schema. Its rows come from evaluating that query. The **base table** owns the stored rows that the query reads. This is the whole [Lesson 022 fixture](../lessons/022/setup.sql):

```sql
CREATE TABLE paint(id INTEGER PRIMARY KEY,shade TEXT);
INSERT INTO paint VALUES(1,'ochre');
CREATE VIEW palette AS SELECT id,shade FROM paint;
```

Each numbered file in this lesson receives this fixture on a separate fresh memory connection. The whole [read-view file](../lessons/022/01-read-view.sql) asks:

```sql
SELECT id,shade FROM palette ORDER BY id;
```

**Predict.** Which object supplies `shade`, and what row will the named query read?

**Recorded rows (stdout)**

```text
┌────┬───────┐
│ id │ shade │
├────┼───────┤
│ 1  │ ochre │
└────┴───────┘
```

The SELECT reads the stored ochre row through `palette`. Now inspect the whole [base-table update file](../lessons/022/02-update-base-table.sql), on its own fresh fixture:

```sql
UPDATE paint SET shade='teal' WHERE id=1;
SELECT id,shade FROM palette ORDER BY id;
```

**Predict.** Does the view need rebuilding after this write? What would distinguish current base data from a copied snapshot?

**Recorded rows (stdout)**

```text
┌────┬───────┐
│ id │ shade │
├────┼───────┤
│ 1  │ teal  │
└────┴───────┘
```

The same view definition now reads teal. No statement inserted a second copy into `palette`. The changed base row changes the answer to its stored query. [SQLite view contract](https://www.sqlite.org/lang_createview.html)

### What happens when the view is the target?

The whole [direct view-update file](../lessons/022/03-rejected-view-update.sql) again starts with ochre:

```sql
UPDATE palette SET shade='teal' WHERE id=1;
SELECT id,shade FROM paint ORDER BY id;
```

**Predict.** No trigger defines a write through this view. Will the UPDATE change the base table, do nothing successfully, or report a boundary? Use the next SELECT to check.

**Recorded diagnostic (stderr)**

```text
Parse error near line 6: cannot modify palette because it is a view
```

**Recorded rows (stdout)**

```text
┌────┬───────┐
│ id │ shade │
├────┼───────┤
│ 1  │ ochre │
└────┴───────┘
```

The diagnostic identifies an unsupported view write. The base row survives unchanged. An INSTEAD OF trigger can supply a view's write behavior, according to SQLite's documented contract; this lesson installs none. Updating the base table is the demonstrated route.

## A trigger expands the effects of one statement

A **trigger** is stored SQL activated by a specified table event. `OLD` names the row before an update; `NEW` names its proposed replacement. An AFTER trigger acts after the row change, while a BEFORE trigger can reject it first. Read the whole [Lesson 023 fixture](../lessons/023/setup.sql):

```sql
PRAGMA recursive_triggers=OFF;
CREATE TABLE gauge(id INTEGER PRIMARY KEY,n INTEGER);
CREATE TABLE changes(id INTEGER,old_n INTEGER,new_n INTEGER);
INSERT INTO gauge VALUES(1,2);
CREATE TRIGGER log_gauge AFTER UPDATE ON gauge BEGIN
 INSERT INTO changes VALUES(NEW.id,OLD.n,NEW.n);
END;
CREATE TRIGGER guard_gauge BEFORE UPDATE ON gauge WHEN NEW.n<0 BEGIN
 SELECT RAISE(ABORT,'negative gauge');
END;
```

The complete CREATE TRIGGER includes its internal semicolons through END. `log_gauge` writes a second table as part of the invoking UPDATE. `guard_gauge` uses a literal message with `RAISE(ABORT,...)` when the proposed value is negative. The fixture disables recursive triggers; it tests no recursion or same-timing trigger order. [SQLite trigger contract](https://www.sqlite.org/lang_createtrigger.html)

The whole [update-to-three file](../lessons/023/01-log-update-to-three.sql) reads both affected tables:

```sql
UPDATE gauge SET n=3 WHERE id=1;
SELECT id,n FROM gauge ORDER BY id;
SELECT id,old_n,new_n FROM changes ORDER BY id;
```

**Predict.** What are OLD.n and NEW.n? How many log rows should this single UPDATE produce?

**Recorded rows (stdout)**

```text
┌────┬───┐
│ id │ n │
├────┼───┤
│ 1  │ 3 │
└────┴───┘
┌────┬───────┬───────┐
│ id │ old_n │ new_n │
├────┼───────┼───────┤
│ 1  │ 2     │ 3     │
└────┴───────┴───────┘
```

The log's `(1,2,3)` belongs to that UPDATE: the fixture starts at 2 and its AFTER action inserts OLD and NEW. The log is an additional effect of the original write, not an independent learner INSERT.

The whole [update-to-four file](../lessons/023/02-log-update-to-four.sql) uses another fresh fixture:

```sql
UPDATE gauge SET n=4 WHERE id=1;
SELECT id,n FROM gauge ORDER BY id;
SELECT id,old_n,new_n FROM changes ORDER BY id;
```

**Predict.** Is its old quantity 2 or 3? Trace connection ownership before calculating the entry.

**Recorded rows (stdout)**

```text
┌────┬───┐
│ id │ n │
├────┼───┤
│ 1  │ 4 │
└────┴───┘
┌────┬───────┬───────┐
│ id │ old_n │ new_n │
├────┼───────┼───────┤
│ 1  │ 2     │ 4     │
└────┴───────┴───────┘
```

It logs 2 to 4. File numbering does not imply that this branch inherits the previous connection's 3.

## Follow the negative update through both triggers

The whole [negative-gauge file](../lessons/023/03-reject-negative-gauge.sql) also starts at 2 with an empty log:

```sql
UPDATE gauge SET n=-1 WHERE id=1;
SELECT id,n FROM gauge ORDER BY id;
SELECT count(*) FROM changes;
```

**Predict.** Which trigger condition is met? What two readbacks distinguish rejection from a stored negative value with a log entry?

**Recorded diagnostic (stderr)**

```text
Runtime error near line 13: negative gauge (19)
```

**Recorded rows (stdout)**

```text
┌────┬───┐
│ id │ n │
├────┼───┤
│ 1  │ 2 │
└────┴───┘
┌──────────┐
│ count(*) │
├──────────┤
│ 0        │
└──────────┘
```

Start at gauge id 1 in each path and follow the proposed `NEW.n` through `BEFORE`. At the point where the paths differ, decide whether to follow a row change into `AFTER` or go straight to the survivor reads.

![Two gauge updates reach the log while the negative proposal stops at BEFORE](figures/trigger-effects.svg)

*Each path starts with gauge id 1 at 2 and an empty log. The dashed path leads from the rejection to the survivor reads.*

The solid arrows in 01 and 02 pass through the stored gauge change before reaching `AFTER`. The log takes `NEW.id`, `OLD.n` and `NEW.n` from that update, giving the recorded `(1,2,3)` and `(1,2,4)` on their respective connections. In 03, the stop bar marks where `BEFORE` raises `ABORT` with `negative gauge`, before the row changes. There is no path into `AFTER`, so there is no log insertion to undo. The dashed arrows lead to what the reads found on that connection, gauge id 1 still at 2 and zero rows in `changes`. The native shell exposes primary code 19, rather than the historical binding's extended trigger code.

For a simple value rule, a CHECK constraint can be clearer. The trigger example teaches row-aware side effects and statement scope. No replacement CHECK schema was executed. Which tables need checking after an accepted update or a rejection, and what does each read tell you that the other cannot?

## Schema changes have transactional state too

ALTER TABLE changes a table definition. An explicit transaction can include such a change, and its rollback can restore the earlier schema. Files 01, 02 and 04 in [Lesson 024](../lessons/024/README.md) each load this whole [fixture](../lessons/024/setup.sql) on a fresh connection:

```sql
CREATE TABLE labels(id INTEGER PRIMARY KEY,name TEXT);
INSERT INTO labels VALUES(1,'north');
```

The whole [add-and-rollback file](../lessons/024/01-rollback-added-column.sql) reads the row before rollback and the column names afterward:

```sql
BEGIN;
ALTER TABLE labels ADD COLUMN rank INTEGER NOT NULL DEFAULT 0;
SELECT id,name,rank FROM labels ORDER BY id;
ROLLBACK;
SELECT name FROM pragma_table_info('labels') ORDER BY cid;
```

**Predict.** What value does the default supply inside the transaction? Which column names will remain after ROLLBACK?

**Recorded rows (stdout)**

```text
┌────┬───────┬──────┐
│ id │ name  │ rank │
├────┼───────┼──────┤
│ 1  │ north │ 0    │
└────┴───────┴──────┘
┌──────┐
│ name │
├──────┤
│ id   │
│ name │
└──────┘
```

The first query reads a data row with the default value 0 in the new `rank` column. After `ROLLBACK`, the second query reads metadata about the table’s ordinary columns from `pragma_table_info('labels')`. It selects their names and sorts them by `cid`, the column’s position in that result. That position is not a persistent column ID. The list contains only `id` and `name`, showing that rollback removed `rank` from the schema on the still-open connection. Closing an in-memory database would discard everything and would not establish this rollback. The default result does not measure physical row rewriting. [SQLite table metadata](https://www.sqlite.org/pragma.html#pragma_table_info)

### Commit a rename, then compare a drop

The whole [rename file](../lessons/024/02-commit-column-rename.sql) starts over:

```sql
BEGIN;
ALTER TABLE labels RENAME COLUMN name TO title;
COMMIT;
SELECT id,title FROM labels ORDER BY id;
```

**Predict.** Does changing the column name remove north? Which result heading should the SELECT have after COMMIT?

**Recorded rows (stdout)**

```text
┌────┬───────┐
│ id │ title │
├────┼───────┤
│ 1  │ north │
└────┴───────┘
```

North survives under title. This is a committed schema change read back on one memory connection, not a persistent migration/reopen experiment.

The whole [nonkey-drop file](../lessons/024/03-drop-nonkey-column.sql) has **no fixture**. It creates its own probe on an empty connection:

```sql
CREATE TABLE probe(keep INTEGER, discard TEXT);
ALTER TABLE probe DROP COLUMN discard;
SELECT name FROM pragma_table_info('probe') ORDER BY cid;
```

**Predict.** Which column should the metadata query find if this build supports DROP COLUMN?

**Recorded rows (stdout)**

```text
┌──────┐
│ name │
├──────┤
│ keep │
└──────┘
```

Only keep remains. This successful syntax probe matters before the whole [primary-key-drop file](../lessons/024/04-reject-primary-key-drop.sql), which instead loads the original labels fixture:

```sql
ALTER TABLE labels DROP COLUMN id;
SELECT id,name FROM labels ORDER BY id;
```

**Predict.** Is removing a key equivalent to removing the unused probe column? Which readback will tell you whether the table survived?

**Recorded diagnostic (stderr)**

```text
Parse error near line 5: cannot drop PRIMARY KEY column: "id"
```

**Recorded rows (stdout)**

```text
┌────┬───────┐
│ id │ name  │
├────┼───────┤
│ 1  │ north │
└────┴───────┘
```

The diagnostic names the key restriction, and the original row is readable with its original names. An older build's syntax rejection would prove a different boundary. Table-valued PRAGMAs require 3.16.0+, RENAME COLUMN 3.25.0+, and DROP COLUMN 3.35.0+.

More complex changes can need documented table reconstruction with preservation of data and dependent objects. Views and foreign keys help explain those dependencies. Reconstruction is background here: no writable-schema manipulation or general migration is executed. [ALTER TABLE](https://www.sqlite.org/lang_altertable.html)

## Reasoning checkpoint

Without rerunning anything, trace one view read, one trigger write and one schema rollback. Identify the stored definition, the statement that uses it, and the read that proves the surviving state. Explain why the log for file 023/02 begins at 2, why zero log rows after 023/03 does not prove insert-and-undo, and why the metadata read after 024/01 is stronger evidence of rollback than connection closure.

## Replay and sources

Use the complete [Views](../lessons/022/README.md), [Triggers](../lessons/023/README.md) and [Schema evolution](../lessons/024/README.md) procedures, with the [native startup guide](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). A qualified non-safe `.read` route loads each exact fixture once, then its complete numbered file. Every file has a fresh literal `:memory:` connection; 024/03 starts empty. SQL blocks above are complete linked files, not a sequence to concatenate across branches.

`.bail off` allows the deliberate errors to reach their in-file readbacks. All three rejected branches returned to the prompt and exited 1 after `.quit`; their separate batch runs also exited 1. Other branches exited 0 on both routes. No manual recovery input is added. Check results and diagnostics as well as status.

Next, [STRICT and generated columns](09-strict-and-generated-columns.md) separates type acceptance, row identity and derived values. You can instead return to queries in [CTEs and window frames](10-ctes-and-window-frames.md).
