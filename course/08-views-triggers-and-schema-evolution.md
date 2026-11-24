# 08 — Views, triggers and schema evolution

[Course index](README.md) · Previous: [Foreign keys and UPSERT](07-foreign-keys-and-upsert.md) · Next: [STRICT and generated columns](09-strict-and-generated-columns.md)

A schema contains more than column names. It can store a query, attach behavior
to a change, and evolve transactionally. These mechanisms reuse ideas already
learned: a view depends on query meaning, a trigger acts within a statement's
scope, and ALTER TABLE participates in transaction state.

Views need subqueries and data changes;
triggers additionally need conflict actions; schema evolution brings transactions,
views and foreign keys together. UPSERT is not a prerequisite.

In the native trigger exercise, a successful gauge UPDATE records `(1,2,3)` in the log. The rejected negative UPDATE leaves gauge `(1,2)` and zero log rows. Read both after the diagnostic to see the statement's scope.

The numbered lesson files were verified with native SQLite 3.49.2 on Linux/ARM64. The detailed tuples and binding error metadata below come from the historical Python 3.12.7 / SQLite 3.43.2 observations.

## A view stores a question, not yesterday's answer

The view example begins:

```sql
CREATE TABLE paint(id INTEGER PRIMARY KEY,shade TEXT);
INSERT INTO paint VALUES(1,'ochre');
CREATE VIEW palette AS SELECT id,shade FROM paint;
SELECT id,shade FROM palette ORDER BY id;
```

The result is `[(1, 'ochre')]`. The view gives the SELECT a reusable schema
name. It has not copied its result into a separate snapshot table. In a fresh
variation with the same setup, the source executes
`UPDATE paint SET shade='teal' WHERE id=1;`, then the same ordered view SELECT.
The result is `[(1, 'teal')]` without recreating palette. Reading the view asks
its stored question of the current base-table state.

That read relationship does not automatically define a write mapping. The
boundary attempts `UPDATE palette SET shade='teal' WHERE id=1;`. It fails with
`OperationalError`, code 1 / `SQLITE_ERROR`, observed message
`cannot modify palette because it is a view`. The following
`SELECT id,shade FROM paint ORDER BY id;` returns `[(1, 'ochre')]` on the same
connection. The error is a view-write rejection, not a successful zero-match
UPDATE or an empty SELECT.

An INSTEAD OF trigger can define view-write behavior according to SQLite's
contract, but none is installed or tested here. Updating the base table directly
is the simple demonstrated alternative; a readable view alone is not a writable
interface.

## A trigger expands the effects of one statement

The trigger example supplies two tables and two triggers of different timing:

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

Each complete CREATE TRIGGER is one statement, including its internal semicolons.
The historical Python run passed each complete definition to one execute call. OLD and NEW
refer to the old and proposed new row, not to two independently queried tables.

The baseline then executes:

```sql
UPDATE gauge SET n=3 WHERE id=1;
SELECT id,n FROM gauge ORDER BY id;
SELECT id,old_n,new_n FROM changes ORDER BY id;
```

The results are `[(1, 3)]` and `[(1, 2, 3)]`. Updating the base table invokes
the AFTER trigger's INSERT within the invoking statement. Inspecting only gauge
would miss a real additional effect. The variation starts afresh at 2, assigns
4 instead of 3, and records `[(1, 4)]` and `[(1, 2, 4)]`. Its log begins at 2,
not 3, because the cases do not share state.

## Rejection prevents this update and its AFTER effect

The negative case uses the same setup, then:

```sql
UPDATE gauge SET n=-1 WHERE id=1;
SELECT id,n FROM gauge ORDER BY id;
SELECT count(*) FROM changes;
```

The BEFORE guard's condition is true for the proposed negative value. Its
RAISE(ABORT) rejects the invoking statement with `IntegrityError`, 1811 /
`SQLITE_CONSTRAINT_TRIGGER`, and the deliberate message `negative gauge`.
After the host catches this specific expected error, the SELECTs yield
`[(1, 2)]` and `[(0,)]`. The original row remains, and no log row exists.

This is **not** a trace of a log INSERT followed by its rollback: the BEFORE
guard prevents the update and AFTER logging. It illustrates statement scope
without inventing an internal sequence contradicted by trigger timing. Nor does
it establish same-timing trigger order, recursion or native callback behavior.
The fixture sets recursive_triggers OFF but contains no recursive trigger test.
The RAISE argument is a string literal compatible with 3.43.2, not a newer
expression-valued error-message feature.

For a simple value rule, an ordinary CHECK constraint can often express intent
more directly; a trigger is useful when the required behavior genuinely includes
row-aware side effects. That is a design comparison, not a measured replacement
schema. In either case, inspect every affected table after success or rejection.

## Schema changes have transactional state too

The schema evolution example shows ALTER TABLE changing the row contract within a transaction:

```sql
CREATE TABLE labels(id INTEGER PRIMARY KEY,name TEXT);
INSERT INTO labels VALUES(1,'north');
BEGIN;
ALTER TABLE labels ADD COLUMN rank INTEGER NOT NULL DEFAULT 0;
SELECT id,name,rank FROM labels ORDER BY id;
ROLLBACK;
SELECT name FROM pragma_table_info('labels') ORDER BY cid;
```

Inside the transaction, the row reads as `[(1, 'north', 0)]`. ROLLBACK removes
the schema change: the ordered column-name query returns `[('id',), ('name',)]`.
The rollback is observed before connection closure; simply closing an in-memory
database would not be evidence that this particular schema change rolled back.
The default/read result also does not measure whether physical row bytes were
rewritten.

The separate variation commits a rename:

```sql
CREATE TABLE labels(id INTEGER PRIMARY KEY,name TEXT);
INSERT INTO labels VALUES(1,'north');
BEGIN;
ALTER TABLE labels RENAME COLUMN name TO title;
COMMIT;
SELECT id,title FROM labels ORDER BY id;
```

The result is `[(1, 'north')]`, with cursor columns `('id', 'title')`. The value
survives under its new schema name in this connection. This is not a persistent
migration/reopen test.

The boundary attempts `ALTER TABLE labels DROP COLUMN id;` after the same
original CREATE and INSERT. It fails with code 1 / `SQLITE_ERROR`, message
`cannot drop PRIMARY KEY column: "id"`. The subsequent original-name SELECT
returns `[(1, 'north')]`. The diagnostic matters: an older build rejecting DROP
syntax would not establish the PRIMARY KEY restriction. Table-valued PRAGMAs,
RENAME COLUMN and DROP COLUMN have respective minima 3.16.0, 3.25.0 and 3.35.0;
these exact cases were observed on 3.43.2.

For changes beyond supported ALTER operations, SQLite documents table
reconstruction with careful preservation of data and dependent schema objects.
Views and foreign keys explain why a column is not merely a display heading:
other definitions may depend on it. Reconstruction is documentary background
here, not an executed migration or a reason to edit sqlite_schema directly.
No writable_schema, dependency experiment or general migration framework is
part of these lessons.

## Reasoning checkpoint

Identify what each schema object stores or controls:

- Why does palette show teal after a base-table UPDATE without being recreated?
- Why does a successful gauge UPDATE require checking changes too?
- Why is log count 0 evidence of prevented AFTER work, rather than a measured
  insert-and-undo trace?
- Which query shows that rank disappeared after ROLLBACK, and why is closing
  the memory connection not an equivalent check?

The common theme is to distinguish a definition, the effects it causes and the
state that remains after a boundary.

## Replay and sources

Start each independent branch in a fresh literal `:memory:` session from the [native startup guide](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). Load its fixture once where directed, then run the named file in full. Compare each diagnostic and its recovery with the lesson. Quit and wait before opening a fresh branch.

Keep each schema change on its branch's connection. Lesson 024 verifies DROP COLUMN syntax in its own probe before attempting the rejected primary-key drop.

- [Views](../lessons/022/README.md) · [setup.sql](../lessons/022/setup.sql) · [01-read-view.sql](../lessons/022/01-read-view.sql) · [02-update-base-table.sql](../lessons/022/02-update-base-table.sql) · [03-rejected-view-update.sql](../lessons/022/03-rejected-view-update.sql)
- [Triggers](../lessons/023/README.md) · [setup.sql](../lessons/023/setup.sql) · [01-log-update-to-three.sql](../lessons/023/01-log-update-to-three.sql) · [02-log-update-to-four.sql](../lessons/023/02-log-update-to-four.sql) · [03-reject-negative-gauge.sql](../lessons/023/03-reject-negative-gauge.sql)
- [Schema evolution](../lessons/024/README.md) · [setup.sql](../lessons/024/setup.sql) · [01-rollback-added-column.sql](../lessons/024/01-rollback-added-column.sql) · [02-commit-column-rename.sql](../lessons/024/02-commit-column-rename.sql) · [03-drop-nonkey-column.sql](../lessons/024/03-drop-nonkey-column.sql) · [04-reject-primary-key-drop.sql](../lessons/024/04-reject-primary-key-drop.sql)

Official background: [CREATE VIEW](https://www.sqlite.org/lang_createview.html),
[CREATE TRIGGER](https://www.sqlite.org/lang_createtrigger.html),
[ALTER TABLE](https://www.sqlite.org/lang_altertable.html) and
[PRAGMA](https://www.sqlite.org/pragma.html). These live references may contain
post-3.43.2 syntax; the fixed examples and labeled documentary boundaries above
do not depend on those additions.

**Takeaway:** stored definitions participate in reads, statement effects and
transactional change. Next, the conditional branch on
[STRICT and generated columns](09-strict-and-generated-columns.md) refines what
values a table may accept and which values must be derived rather than supplied.
Readers ready to return to queries can go directly to [CTEs and window frames](10-ctes-and-window-frames.md).
