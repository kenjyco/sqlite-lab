"""Goal 033: HOST-BINDING FALLBACK; index eligibility and statistics."""

import sys

try:
    import sqlite3
except ImportError as error:
    print("sqlite3 import gate:", str(error), file=sys.stderr)
    sys.exit(2)

if len(sys.argv) != 2 or sys.argv[1] not in (
    "runtime", "baseline", "variation", "boundary"
):
    print("usage: lesson.py runtime|baseline|variation|boundary", file=sys.stderr)
    sys.exit(2)

case = sys.argv[1]
print("HOST-BINDING FALLBACK")
if case == "runtime":
    # Imported metadata only; no connection or SQL.
    print("Python:", sys.version)
    print("linked SQLite:", sqlite3.sqlite_version)
if sys.version_info < (3, 11) or sqlite3.sqlite_version_info < (3, 43, 2):
    print("Requires Python >=3.11 and linked SQLite >=3.43.2", file=sys.stderr)
    sys.exit(2)
if case == "runtime":
    sys.exit(0)

statements = (
    "PRAGMA temp_store=MEMORY;",
    "CREATE TABLE points(id INTEGER PRIMARY KEY,x INTEGER,y INTEGER,active INTEGER);",
    "INSERT INTO points VALUES(1,1,2,1),(2,2,1,0),(3,4,5,1);",
    "CREATE INDEX points_expr ON points(x+y);",
    "CREATE INDEX points_live ON points(x) WHERE active=1;",
)
select = "SELECT id FROM points WHERE x+y=3 ORDER BY id;"
join = "SELECT a.id,b.id FROM points a JOIN points b ON a.y=b.x ORDER BY a.id,b.id;"
if case == "baseline":
    statements += (
        select,
        "EXPLAIN QUERY PLAN SELECT id FROM points WHERE x+y=3 ORDER BY id;",
        "EXPLAIN QUERY PLAN SELECT id FROM points WHERE active=1 AND x=1;",
        "ANALYZE;",
        "SELECT tbl,idx FROM sqlite_stat1 ORDER BY tbl,idx;",
    )
elif case == "variation":
    statements += (
        "INSERT INTO points VALUES(4,1,2,1),(5,1,2,1);",
        "ANALYZE;",
        select,
        "EXPLAIN QUERY PLAN SELECT id FROM points WHERE y+x=3 ORDER BY id;",
        "EXPLAIN QUERY PLAN SELECT id FROM points WHERE x=1;",
        "PRAGMA automatic_index=OFF;",
        "PRAGMA automatic_index;",
        join,
        "PRAGMA automatic_index=ON;",
        "PRAGMA automatic_index;",
        join,
        "EXPLAIN QUERY PLAN SELECT a.id,b.id FROM points a JOIN points b ON a.y=b.x ORDER BY a.id,b.id;",
    )
else:
    statements += ("CREATE INDEX impossible ON points(random());",)
    print("expected boundary: statement 6 execute (includes prepare); "
          "OperationalError / 1 / SQLITE_ERROR; non-deterministic index definition; "
          "no fetch or later SQL")

status = 0
connection = None
sql = None
phase = "connection"
try:
    connection = sqlite3.connect(":memory:")
    phase = "host transaction configuration"
    connection.isolation_level = None
    for number, sql in enumerate(statements, 1):
        cursor = None
        phase = f"statement {number}: cursor creation"
        try:
            cursor = connection.cursor()
            print("SQL:", sql)
            phase = f"statement {number}: execute (includes prepare)"
            print("phase:", phase, flush=True)
            cursor.execute(sql)
            columns = (None if cursor.description is None else
                       tuple(column[0] for column in cursor.description))
            print("columns:", repr(columns))
            if case == "boundary" and number == 6:
                print("rows: not fetched (unexpected boundary success)")
                print("unexpected boundary success; stopping", file=sys.stderr)
                status = 2
                break
            if cursor.description is None:
                print("no result set; no fetch")
                if sql == "PRAGMA automatic_index;" or sql.startswith(("SELECT", "EXPLAIN")):
                    print("missing result metadata; stopping", file=sys.stderr)
                    status = 2
                    break
                continue
            phase = f"statement {number}: fetchall"
            print("phase:", phase, flush=True)
            rows = cursor.fetchall()
            print("rows:", repr(rows))
            if sql == select:
                expected_ids = [(1,), (2,)] if case == "baseline" else [(1,), (2,), (4,), (5,)]
                valid = columns == ("id",) and rows == expected_ids
            elif sql == join:
                # Check each join against the fixture, not just against the other join.
                valid = columns == ("id", "id") and rows == [
                    (1, 2), (2, 1), (2, 4), (2, 5), (4, 2), (5, 2),
                ]
            elif sql == "PRAGMA automatic_index;":
                valid = columns == ("automatic_index",) and rows == (
                    [(0,)] if number == 12 else [(1,)]
                )
            elif sql == "SELECT tbl,idx FROM sqlite_stat1 ORDER BY tbl,idx;":
                valid = columns == ("tbl", "idx") and {
                    ("points", "points_expr"), ("points", "points_live")
                }.issubset(rows)
            elif sql.startswith("EXPLAIN QUERY PLAN"):
                # Full actual labels/rows are observations, not planner assertions.
                valid = True
            else:
                valid = False
            if not valid:
                print("unexpected result or metadata; stopping", file=sys.stderr)
                status = 2
                break
        except sqlite3.Error as error:
            expected = (
                case == "boundary" and number == 6
                and phase == "statement 6: execute (includes prepare)"
                and isinstance(error, sqlite3.OperationalError)
                and getattr(error, "sqlite_errorcode", None) == 1
                and getattr(error, "sqlite_errorname", None) == "SQLITE_ERROR"
            )
            print("error phase:", phase, file=sys.stderr)
            print("error SQL:", repr(sql), file=sys.stderr)
            print("error class:", type(error).__name__, file=sys.stderr)
            print("error code:", repr(getattr(error, "sqlite_errorcode", None)), file=sys.stderr)
            print("error name:", repr(getattr(error, "sqlite_errorname", None)), file=sys.stderr)
            print("error message:", repr(str(error)), file=sys.stderr)
            print("expected boundary rejection; stopping" if expected else
                  "unexpected failure; stopping", file=sys.stderr)
            status = 1 if expected else 2
            break
        finally:
            if cursor is not None:
                cursor.close()
except sqlite3.Error as error:
    print("error phase:", phase, file=sys.stderr)
    print("error SQL:", repr(sql), file=sys.stderr)
    print("error class:", type(error).__name__, file=sys.stderr)
    print("error code:", repr(getattr(error, "sqlite_errorcode", None)), file=sys.stderr)
    print("error name:", repr(getattr(error, "sqlite_errorname", None)), file=sys.stderr)
    print("error message:", repr(str(error)), file=sys.stderr)
    status = 2
finally:
    if connection is not None:
        connection.close()

# Host policy, not the SQLite CLI's exit status or independent acceptance.
sys.exit(status)
