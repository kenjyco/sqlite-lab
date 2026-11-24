# 13 — JSON, FTS5 and R*Tree

[Course index](README.md) · Previous: [Indexes, query plans and VDBE](12-indexes-query-plans-and-vdbe.md) · Next: [Prepared statements, extensions and VFS](14-prepared-statements-extensions-and-vfs.md)

SQLite can interpret structured text, search tokens and index spatial bounds,
but these are three different contracts, not three new storage classes. JSON
functions transform values; FTS5 and R*Tree expose virtual tables implemented by
modules. Ordinary SQL still supplies projection, predicates and final ordering.
Understanding what a query means comes before asking whether its specialized
access machinery is useful.

This is an **optional capability branch**. JSON needs subqueries, NULL and
storage classes. FTS5 and R*Tree need joins and index
concepts. None gates essential prepared-statement or storage study.

The Linux/ARM64 SQLite 3.49.2 build accepted JSON, FTS5 and R*Tree. In the native fixtures compare a JSON missing-path NULL, zero rows from FTS equality and an R*Tree constraint diagnostic. Start each module at its capability check.

The numbered lesson files were verified with native SQLite 3.49.2 on Linux/ARM64. The detailed tuples and binding error metadata below come from the historical Python 3.12.7 / SQLite 3.43.2 observations.

## JSON representation and SQL value are not interchangeable

The JSON example's baseline is exactly:

```sql
SELECT json_valid('{"n":1}');
SELECT json_extract('{"n":1}','$.n'),typeof(json_extract('{"n":1}','$.n'));
```

The first result is `[(1,)]`: the text is valid JSON, and this result also gates
JSON capability before the second statement. Extraction then returns
`[(1, 'integer')]`. The path selects a JSON number and this single-path
extraction supplies a SQL integer. JSON is not a sixth SQLite storage class.

The variation makes the representation distinction explicit:

```sql
SELECT '{"n":2}' -> '$.n', typeof('{"n":2}' -> '$.n'), '{"n":2}' ->> '$.n', typeof('{"n":2}' ->> '$.n');
SELECT key,value FROM json_each('[4,7]') ORDER BY CAST(key AS INTEGER);
```

The first query returned `[('2', 'text', 2, 'integer')]`. The characters can look
the same in a flat display, but `->` supplies JSON text `'2'` while `->>` supplies
SQL integer 2. The two `typeof` calls inspect SQLite values rather than trusting
host printing. The second query turns the immediate array elements into rows:
`[(0, 4), (1, 7)]`, with columns `('key', 'value')`. Keys are the array indices;
the explicit numeric ORDER BY establishes their output order, not an assumed
traversal order.

Now distinguish missing information from invalid input:

```sql
SELECT json_extract('{"n":null}','$.n'),json_extract('{}','$.n'),json_valid('bad');
SELECT json_extract('bad','$.n');
```

The first boundary statement returned `[(None, None, 0)]`. JSON null and an
absent path both become SQL NULL in these single-path extractions, although
the original documents differ. The projection has discarded that distinction;
one cannot reconstruct it from these two NULL values alone. Invalid text is
different again: validation returns 0, but the following extraction fails with
`OperationalError`, code **1 / SQLITE_ERROR**, message `malformed JSON`.
There is no result metadata or fetch for the failed statement, and no later SQL.

The observed host phase is `execute (includes prepare and initial step)`.
That is not an instrumented native prepare failure: JSON evaluation can already
happen before Python returns from execute. A successful NULL result must not be
substituted for this evaluation error.

JSON functions are default-on since 3.38.0 but may be omitted; the arrow
operators were introduced in 3.38.0. JSON functions themselves predate that release. Actual baseline
success, not a version string alone, establishes this build's support. JSONB,
newer validation flags and newer operator indexing rules are not part of these
3.43.2 examples. When a few ordinary columns express the data naturally, a
relational table remains a simple alternative; JSON extraction is not required
just because values arrived as text.

## MATCH asks about tokens, equality about the whole value

The FTS5 example's baseline establishes its module and tokenizer before searching:

```sql
CREATE VIRTUAL TABLE notes USING fts5(body,tokenize='unicode61');
INSERT INTO notes(rowid,body) VALUES(1,'green hill'),(2,'blue lake');
SELECT rowid FROM notes WHERE notes MATCH 'green' ORDER BY rowid;
```

CREATE succeeded on the tested build. For these fixed ASCII words, unicode61
produces the tokens green/hill and blue/lake. The query returned `[(1,)]`.
The variation recreates that fixture in a fresh connection, then compares:

```sql
SELECT rowid FROM notes WHERE notes MATCH 'blue' ORDER BY rowid;
SELECT rowid FROM notes WHERE body='blue' ORDER BY rowid;
```

MATCH returned `[(2,)]`; equality returned `[]`. The second stored body is
`blue lake`, not `blue`. Both SELECTs retain the `rowid` column metadata even
when equality fetches zero rows. Neither outcome means NULL, nor does CREATE's
lack of a result set mean an empty SELECT.

MATCH is not arbitrary substring matching either. Its query text is interpreted
by an additional grammar after SQL has supplied the string value. The boundary
creates the same virtual-table definition, inserts only `green hill`, then uses:

```sql
SELECT rowid FROM notes WHERE notes MATCH '"';
```

This is valid SQL quoting: the string contains one double quote. It is an
unterminated quoted **FTS query**, and the recorded error is `OperationalError`,
**1 / SQLITE_ERROR**, message `unterminated string`, at host execute including
initial step. Module creation had already succeeded. Missing FTS5 would be a
capability failure at CREATE, not successful evidence of this grammar boundary.
No metadata, fetch or later SQL follows the malformed MATCH.

A virtual table delegates behavior to its module. FTS5 maintains internal shadow
structures; these examples neither inspect nor mutate them. Creation proves
module/tokenizer availability here, not a planner choice, benchmark or general
Unicode-tokenization claim. FTS5 dates from 3.9.0 and commonly needs
SQLITE_ENABLE_FTS5; a missing compile-option label alone is not decisive.
For exact whole-value matching, ordinary equality already states the simpler
question. Use token search only when token semantics are actually desired.

## Spatial predicates describe a region, not exact arbitrary real storage

The R*Tree example uses a different virtual-table contract:

```sql
CREATE VIRTUAL TABLE boxes USING rtree(id,minx,maxx,miny,maxy);
INSERT INTO boxes VALUES(1,0,2,0,2),(2,5,6,5,6);
SELECT id FROM boxes WHERE minx<=1 AND maxx>=1 AND miny<=1 AND maxy>=1 ORDER BY id;
```

The four closed inequalities ask whether point **(1,1)** falls inside each
box, including contact with a boundary. Box 1 spans 0..2 in both directions;
box 2 spans 5..6. Thus the actual result `[(1,)]` follows from the coordinates,
not a claim about tree traversal or speed.

The fresh variation repeats CREATE and INSERT, then executes:

```sql
UPDATE boxes SET minx=3,maxx=4,miny=3,maxy=4 WHERE id=1;
SELECT id FROM boxes WHERE minx<=1 AND maxx>=1 AND miny<=1 AND maxy>=1 ORDER BY id;
```

Now neither box covers the point, so the SELECT returns `[]`, still with column
`id`. The separate boundary executes CREATE followed by
`INSERT INTO boxes VALUES(1,2,1,0,1);`. Its x lower bound exceeds its upper
bound. It fails with `IntegrityError`, actual **19 / SQLITE_CONSTRAINT**, message
`rtree constraint failed: boxes.(minx<=maxx)`. No more-specific extended category
was reported on this build. This is a rejected INSERT at execute including
initial step, **not** a post-error survivor SELECT; none was run.

The documented representation uses 64-bit integer IDs and 32-bit floating-point
coordinates. Where rounding is necessary, lower bounds round down and upper
bounds round up. This can add overlap candidates; containment queries may need
expanded bounds to avoid exclusions caused by rounding. Our small integers
0..6 are exactly representable, so no rounding experiment or tolerance was
measured. `rtree_i32` is a documentary integer-coordinate alternative, not a
module created here. Ordinary columns and explicit predicates may suffice for
simple bounds; R*Tree support does not by itself establish a benefit.

R*Tree commonly needs SQLITE_ENABLE_RTREE or equivalent built-in registration.
Actual CREATE success is the capability gate. As with FTS5, shadow structures
are not an application editing interface. The documented live-cursor update
restriction can produce SQLITE_LOCKED; these cases close each cursor before
later SQL, so they do not demonstrate that conflict or concurrency behavior.

## Reasoning checkpoint

Explain three superficially similar absences: a JSON missing path yields a
NULL-containing row; FTS equality yields zero rows; invalid R*Tree bounds yield
an error with no result. Then locate the extra interpreter in each case: JSON
path/representation rules, FTS query grammar, or spatial-module constraints.
Why does correct SQL quoting not make the FTS search expression valid? Why do
exact integer coordinates tell us nothing measured about rounding tolerances?

## Replay and sources

Start each independent branch in a fresh literal `:memory:` session from the [native startup guide](../OPERATORS-GUIDE.md#start-at-the-sqlite-prompt). Load its fixture once where directed, then run the named file in full. Compare each diagnostic and its recovery with the lesson. Quit and wait before opening a fresh branch.

Gate JSON on the literal function probe, and FTS5 and R*Tree on the successful virtual-table declaration in each branch. If a module is missing, continue by reading. After malformed JSON or MATCH input, retry the specific valid query. After rejected bounds, check that the table count is zero.

- [JSON values](../lessons/035/README.md) · [01-json-values-and-malformed-input.sql](../lessons/035/01-json-values-and-malformed-input.sql)
- [FTS5 tokens](../lessons/036/README.md) · [setup.sql](../lessons/036/setup.sql) · [01-match-green.sql](../lessons/036/01-match-green.sql) · [02-match-versus-equality.sql](../lessons/036/02-match-versus-equality.sql) · [03-malformed-match.sql](../lessons/036/03-malformed-match.sql)
- [Spatial bounds](../lessons/037/README.md) · [setup.sql](../lessons/037/setup.sql) · [01-point-containment.sql](../lessons/037/01-point-containment.sql) · [02-move-box.sql](../lessons/037/02-move-box.sql) · [03-reject-reversed-bounds.sql](../lessons/037/03-reject-reversed-bounds.sql)

Official background: [JSON](https://www.sqlite.org/json1.html),
[FTS5](https://www.sqlite.org/fts5.html) and
[R*Tree](https://www.sqlite.org/rtree.html). These live pages may describe newer
features; only contracts applicable to the fixed 3.43.2 examples are used here.

**Takeaway:** capability, representation, query meaning and failure phase are
separate questions. Next, [prepared statements, extensions and VFS](14-prepared-statements-extensions-and-vfs.md)
looks at the native ownership and host responsibilities beneath SQL. The module
branch can be skipped without blocking that essential conceptual study.
