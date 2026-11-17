"""Goal 032: HOST-BINDING FALLBACK; index paths versus constraints."""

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
    "CREATE TABLE chips(id INTEGER PRIMARY KEY,color TEXT,n INTEGER);",
    "INSERT INTO chips VALUES(1,'red',2),(2,'blue',1),(3,'red',1);",
)
select = "SELECT color,n FROM chips WHERE color='red' ORDER BY n,id;"
plan = "EXPLAIN QUERY PLAN SELECT color,n FROM chips WHERE color='red' ORDER BY n,id;"
if case == "baseline":
    statements += (select, plan)
elif case == "variation":
    statements += (
        "CREATE INDEX chips_color ON chips(color);",
        select,
        plan,
        "DROP INDEX chips_color;",
        "CREATE INDEX chips_color_n ON chips(color,n);",
        select,
        plan,
        "PRAGMA index_xinfo(chips_color_n);",
    )
else:
    statements += (
        "CREATE UNIQUE INDEX chips_unique ON chips(color,n);",
        "INSERT INTO chips VALUES(4,'red',1);",
        "SELECT id FROM chips ORDER BY id;",
    )
    print("expected boundary: statement 5 execute (includes prepare); "
          "IntegrityError / 2067 / SQLITE_CONSTRAINT_UNIQUE; "
          "then verify surviving IDs")

status = 0
expected_failure = False
connection = None
sql = None
phase = "connection"
try:
    connection = sqlite3.connect(":memory:")
    phase = "host transaction configuration"
    connection.isolation_level = None
    for number, sql in enumerate(statements, 1):
        cursor = None
        phase = f"statement {number}: execute (includes prepare)"
        print("SQL:", sql)
        print("phase:", phase, flush=True)
        try:
            cursor = connection.execute(sql)
            columns = (None if cursor.description is None else
                       tuple(column[0] for column in cursor.description))
            print("columns:", repr(columns))
            if case == "boundary" and number == 5:
                print("rows: not fetched (unexpected boundary success)")
                print("unexpected boundary success; stopping", file=sys.stderr)
                status = 2
                break
            if cursor.description is None:
                print("no result set; no fetch")
                continue
            phase = f"statement {number}: fetchall"
            print("phase:", phase, flush=True)
            rows = cursor.fetchall()
            print("rows:", repr(rows))
            if sql == select:
                valid = columns == ("color", "n") and rows == [('red', 1), ('red', 2)]
            elif sql == "SELECT id FROM chips ORDER BY id;":
                valid = expected_failure and columns == ("id",) and rows == [(1,), (2,), (3,)]
            elif sql == "PRAGMA index_xinfo(chips_color_n);":
                valid = columns == ("seqno", "cid", "name", "desc", "coll", "key") and rows == [
                    (0, 1, 'color', 0, 'BINARY', 1),
                    (1, 2, 'n', 0, 'BINARY', 1),
                    (2, -1, None, 0, 'BINARY', 0),
                ]
            else:
                # Full actual EQP rows are observations, not planner assertions.
                valid = True
            if not valid:
                print("unexpected result or metadata; stopping", file=sys.stderr)
                status = 2
                break
        except sqlite3.Error as error:
            expected = (
                case == "boundary" and number == 5
                and phase == "statement 5: execute (includes prepare)"
                and isinstance(error, sqlite3.IntegrityError)
                and getattr(error, "sqlite_errorcode", None) == 2067
                and getattr(error, "sqlite_errorname", None) == "SQLITE_CONSTRAINT_UNIQUE"
            )
            print("error phase:", phase, file=sys.stderr)
            print("error SQL:", repr(sql), file=sys.stderr)
            print("error class:", type(error).__name__, file=sys.stderr)
            print("error code:", repr(getattr(error, "sqlite_errorcode", None)), file=sys.stderr)
            print("error name:", repr(getattr(error, "sqlite_errorname", None)), file=sys.stderr)
            print("error message:", repr(str(error)), file=sys.stderr)
            if not expected:
                print("unexpected failure; stopping", file=sys.stderr)
                status = 2
                break
            expected_failure = True
            print("expected unique rejection; continuing only to final state check")
        finally:
            if cursor is not None:
                cursor.close()
    if case == "boundary" and status == 0:
        status = 1 if expected_failure else 2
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
