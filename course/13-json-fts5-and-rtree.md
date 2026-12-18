# 13 — JSON, FTS5 and R*Tree

[Course index](README.md) · Previous: [Indexes, query plans and VDBE](12-indexes-query-plans-and-vdbe.md) · Next: [Prepared statements, extensions and VFS](14-prepared-statements-extensions-and-vfs.md)

How do structured text, token searches and spatial bounds change what a SQL
expression or row source means? JSON functions transform values; FTS5 and
R*Tree expose virtual tables whose modules implement specialized behavior.
They do not create three new SQLite storage classes.

This is an **optional capability branch**. Bring
[NULL and storage classes](02-storage-affinity-and-comparison.md),
[subqueries](04-subqueries-and-aggregation.md),
[joins](03-rows-sets-and-joins.md) and
[index concepts](12-indexes-query-plans-and-vdbe.md). If a capability is absent,
read its source and reason about the contract. No extension loading or
installation is a fallback; this branch does not gate essential API/VFS study.

The observations below come from native **SQLite 3.49.2 on Linux/ARM64**,
with JSON, built-in FTS5/unicode61 and R*Tree successfully qualified.
The compatibility target remains 3.43.2. Historical Python 3.12.7 / SQLite 3.43.2
binding observations are separate; ordinary macOS replay remains unverified.

Every numbered branch uses a **fresh literal `:memory:` connection**, box mode,
headers, visible NULL and `.bail off`. Load the linked fixture once where needed,
then execute the complete file, including its recovery query. The
[native startup guide](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt) and
lesson READMEs own the input routes. JSON has qualified safe typed input.
For FTS5 and R*Tree, the accepted typed and `.read` routes both use a confined
**non-safe** shell; safe-mode module execution is unverified and requires its
own local qualification. Typing SQL does not remove that capability boundary.
The excerpts here preserve source order; do not append them as extra commands
after running the file. Quit and wait before a new branch.

## JSON representation and SQL value are not interchangeable

[Lesson 035](../lessons/035/README.md) has one file and no fixture. For safe
typing, [check the four valid statements](../lessons/035/README.md#check-json-support-with-safe-typing)
first. Close that session before trying the whole file on a fresh connection.
File loading requires its own qualification. JSON became default-on and arrows were introduced in
3.38.0, but builds may omit support. An unsupported route remains a prediction.

The first two lines of [01-json-values-and-malformed-input.sql](../lessons/035/01-json-values-and-malformed-input.sql) are exactly:

```sql
SELECT json_valid('{"n":1}');
SELECT json_extract('{"n":1}','$.n'),typeof(json_extract('{"n":1}','$.n'));
```

**Predict.** What does validation answer? When a single path selects a JSON
number, which SQLite storage class will extraction return?

**Recorded observation.** Validation returned **1**. Extraction returned
**1, integer** under the two expression headings. The first cell is an SQL
INTEGER; the second cell is TEXT spelling `integer`, returned by `typeof`.
JSON text is a representation, not a sixth storage class.

The same complete file continues with these two lines:

```sql
SELECT '{"n":2}' -> '$.n', typeof('{"n":2}' -> '$.n'), '{"n":2}' ->> '$.n', typeof('{"n":2}' ->> '$.n');
SELECT key,value FROM json_each('[4,7]') ORDER BY CAST(key AS INTEGER);
```

**Predict.** Can the displayed characters `2` establish equal types? What does
each `typeof` distinguish? How many array rows should expansion supply, and
which clause establishes their order?

**Recorded observation.** The arrows/types row was **2, text, 2, integer**.
The array query returned `(0,4)`, `(1,7)` under `key,value`.

`->` supplies JSON text, whereas `->>` supplies an SQL scalar in this example.
The array keys identify element indices. Numeric ORDER BY fixes displayed
order independently of traversal. See the official
[JSON functions and operators](https://www.sqlite.org/json1.html) for these
contracts; JSONB and newer validation/operator features are outside this file.

The remaining three lines are the complete error-and-recovery group:

```sql
SELECT json_extract('{"n":null}','$.n'),json_extract('{}','$.n'),json_valid('bad');
SELECT json_extract('bad','$.n');
SELECT json_valid('bad');
```

**Predict.** Distinguish JSON null, a missing path and malformed input. Which
statement can produce a row containing NULLs, which should fail, and which
query follows that failure on the same handle?

**Recorded observation.** The first row was **NULL, NULL, 0**. Extraction from
`bad` then printed `malformed JSON`. The final in-file validation still
returned **0**. The returned prompt and waited status **1** recorded continuation
and the earlier error; the qualified batch also exited **1**.

The two successful NULL extractions discard the difference between explicit
JSON null and absence. An invalid document is different again: a failed
extraction does not become an empty result or a NULL row. The shell labels this
a runtime error; it does not provide an instrumented native prepare/step trace.
A normal relational column may express the needed data more directly than JSON.

## MATCH asks about tokens, equality about the whole value

[Lesson 036](../lessons/036/README.md) requires successful built-in FTS5 with
`unicode61`. Each branch first loads this complete
[setup.sql](../lessons/036/setup.sql):

```sql
CREATE VIRTUAL TABLE notes USING fts5(body,tokenize='unicode61');
```

If CREATE reports a missing module/tokenizer, park execution. With successful
creation, the complete baseline [01-match-green.sql](../lessons/036/01-match-green.sql) is:

```sql
INSERT INTO notes(rowid,body) VALUES(1,'green hill'),(2,'blue lake');
SELECT rowid FROM notes WHERE notes MATCH 'green' ORDER BY rowid;
```

**Predict.** Tokenize the two fixed ASCII bodies. Which row contains the search
token? Does table creation alone establish a successful search?

**Recorded observation.** CREATE succeeded and the query returned **1** under
`rowid`. Require that baseline hit before moving to later branches. In this
fixture `unicode61` separates the fixed words into green/hill and blue/lake.
The result proves this search, not arbitrary Unicode behavior or speed.

The next fresh fixture receives complete [02-match-versus-equality.sql](../lessons/036/02-match-versus-equality.sql):

```sql
INSERT INTO notes(rowid,body) VALUES(1,'green hill'),(2,'blue lake');
SELECT rowid FROM notes WHERE notes MATCH 'blue' ORDER BY rowid;
SELECT rowid FROM notes WHERE body='blue' ORDER BY rowid;
```

**Predict.** Does token matching ask the same question as whole-body equality?
Predict the rows from each query separately. Could a successful query return
zero rows, and how would that differ from a row containing NULL?

**Recorded observation.** MATCH returned **2** under `rowid`. Equality returned
**zero rows**: in box mode it added no result box before the next prompt.
The second body is `blue lake`. A token hit does not make the whole value equal
to `blue`, and an empty result is not a NULL-containing row.

On a third fresh fixture, complete [03-malformed-match.sql](../lessons/036/03-malformed-match.sql) is:

```sql
INSERT INTO notes VALUES('green hill');
SELECT rowid FROM notes WHERE notes MATCH '"';
SELECT rowid FROM notes WHERE notes MATCH 'green' ORDER BY rowid;
```

**Predict.** Is the single double quote valid inside an SQL string? Could that
string still be malformed in FTS5's separate query grammar? What can the next
query establish after the diagnostic?

**Recorded observation.** The malformed MATCH printed `unterminated string`.
The following in-file valid MATCH returned **1** under `rowid`. Both waited
statuses were **1**. FTS5 creation had already succeeded: an unavailable module
would be a different boundary from an invalid full-text query.

SQL quoting delivers a string to another interpreter; it does not validate
that interpreter's grammar. MATCH also differs from arbitrary substring search.
FTS5 maintains module-owned shadow tables; these lessons do not inspect or
edit them. FTS5 dates from 3.9.0, commonly with SQLITE_ENABLE_FTS5, but actual
creation and the baseline hit qualify this route, not a version string or
compile-option label alone. See [FTS5](https://www.sqlite.org/fts5.html).

## Spatial predicates describe a region, not exact arbitrary real storage

[Lesson 037](../lessons/037/README.md) requires built-in R*Tree creation on
each fresh connection. Load its complete [setup.sql](../lessons/037/setup.sql):

```sql
CREATE VIRTUAL TABLE boxes USING rtree(id,minx,maxx,miny,maxy);
```

Park execution if creation fails. The complete [01-point-containment.sql](../lessons/037/01-point-containment.sql) is:

```sql
INSERT INTO boxes VALUES(1,0,2,0,2),(2,5,6,5,6);
SELECT id FROM boxes WHERE minx<=1 AND maxx>=1 AND miny<=1 AND maxy>=1 ORDER BY id;
```

**Predict.** Sketch both boxes and the point `(1,1)`. Which of the four closed
inequalities tests each edge? Does contact with an edge count? Pick the IDs
you expect the SELECT to return before checking the result.

Mark `(1,1)` on your paper sketch with a diamond, as in the drawing. Trace
its x and y positions against both ends of each box's span. A box needs all
four tests to pass. Once you've checked your prediction, compare what changes
when you move box 1 and when you keep the original boxes and put the point
exactly on the edge.

<!-- interactive:sqlite.box-bounds.primary -->

**Recorded observation.** In 037/01, creation succeeded and the SELECT with
the original boxes returned **1** under `id`. Box 1 spans 0..2 in both directions; box 2 spans 5..6. The
inclusive inequalities describe containment of this point. They do not trace
a tree traversal or measure its benefit. Require this hit before later branches.

The next fresh fixture receives complete [02-move-box.sql](../lessons/037/02-move-box.sql):

```sql
INSERT INTO boxes VALUES(1,0,2,0,2),(2,5,6,5,6);
UPDATE boxes SET minx=3,maxx=4,miny=3,maxy=4 WHERE id=1;
SELECT id FROM boxes WHERE minx<=1 AND maxx>=1 AND miny<=1 AND maxy>=1 ORDER BY id;
```

**Predict.** After moving box 1, does either box contain the point? Is an empty
answer a successful query or evidence of an unavailable module?

**Recorded observation.** The final SELECT returned **zero rows**, with no
result box. Both native statuses were **0**. The module was available and the
predicates were valid; neither stored box now covers `(1,1)`.

A third fresh fixture runs complete [03-reject-reversed-bounds.sql](../lessons/037/03-reject-reversed-bounds.sql):

```sql
INSERT INTO boxes VALUES(1,2,1,0,1);
SELECT count(*) FROM boxes;
```

**Predict.** Which bound pair is invalid? If the insertion fails, what should
the count query reveal about this otherwise empty table?

**Recorded observation.** The shell printed
`rtree constraint failed: boxes.(minx<=maxx) (19)`. The following in-file count
returned **0**. Both waited statuses were **1**. This is a constraint error,
followed by a successful survivor check; it is neither a NULL row nor an empty
SELECT substituted for the failure.

![Original (1,1) returns id 1, moved box returns no rows, hypothetical edge (2,1) still matches box 1, and reversed x bounds give an INSERT error followed by count 0](figures/box-bounds.svg)

*Follow the diamond across the three containment drawings, then read the proposed endpoints separately from the stored count.*

For each stored box, compare the point's x with `minx <= x` and `maxx >= x`,
then compare its y with `miny <= y` and `maxy >= y`. At `(1,1)` all four pass
for original box 1. The lower bounds of box 2 are both 5, so that box misses.
After the move, even box 1's lower bounds are above the point. In the
hypothetical drawing, only the point changes. At `(2,1)`, box 1 still matches
because `maxx >= 2` accepts equality. That edge result is derived, not recorded.
The reversed endpoints belong to a separate proposal for an empty table.
There is no rectangle to test in that case. The INSERT fails before the
successful count query reads zero stored boxes on the same connection.

**Transfer.** If a reader reports only “nothing matched,” which output would
let you tell whether a containment SELECT succeeded or an INSERT was rejected?

Ordinary [SQLite REAL values](https://www.sqlite.org/floatingpoint.html)
use 64-bit floating point. R*Tree uses 64-bit integer IDs and 32-bit
floating-point coordinates. Both floating-point formats can approximate
a value. When a coordinate needs rounding, lower bounds round down and upper
bounds round up. That can add overlap candidates; contained-within searches
may need expanded query bounds to avoid excluding candidates through roundoff.
Our small integer coordinates are exactly representable, so this is a
[source-backed rounding contract](https://www.sqlite.org/rtree.html), not a
measured tolerance experiment. `rtree_i32` is an unexecuted integer-coordinate
alternative. Likewise, documented live-cursor update conflicts were not tested.

Actual creation qualifies the module, commonly built with SQLITE_ENABLE_RTREE.
Use its declared interface and leave shadow structures alone. Ordinary columns
and explicit predicates may suffice for simple bounds; module availability
itself proves no performance advantage.

## Reasoning checkpoint

Compare three kinds of absence: a JSON missing path produces a row containing
SQL NULL; FTS equality produces zero rows; invalid R*Tree bounds produce an
error followed by count zero. Identify the exact source statement behind each.
Why does correct SQL quoting leave a malformed FTS expression possible?
Which rounding conclusions come from documentation rather than these coordinates?

## Replay and sources

[JSON replay](../lessons/035/README.md), [FTS5 replay](../lessons/036/README.md)
and [R*Tree replay](../lessons/037/README.md) retain capability gates, fixtures,
complete-file order and closure. The native recordings include all recovery
queries shown above **inside their numbered files**, with no manual SQL added.
The JSON file and each module's third file exited **1** after expected errors;
the four successful module branches exited **0**. Closing discarded the memory
databases. No disk, concurrency or benchmark evidence follows.

The official [JSON](https://www.sqlite.org/json1.html),
[FTS5](https://www.sqlite.org/fts5.html) and [R*Tree](https://www.sqlite.org/rtree.html)
manuals are live and may contain newer features. Read those contracts separately
from the fixed 3.49.2 observations and the original 3.43.2 compatibility target.

Next, [prepared statements, extensions and VFS](14-prepared-statements-extensions-and-vfs.md)
examines ownership and host responsibilities beneath SQL. This optional module
branch can be skipped without blocking that conceptual study.
