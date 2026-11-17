"""Goal 037: HOST-BINDING FALLBACK; R*Tree spatial bounds."""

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

if case == "baseline":
    statements = (
        "CREATE VIRTUAL TABLE boxes USING rtree(id,minx,maxx,miny,maxy);",
        "INSERT INTO boxes VALUES(1,0,2,0,2),(2,5,6,5,6);",
        "SELECT id FROM boxes WHERE minx<=1 AND maxx>=1 AND miny<=1 AND maxy>=1 ORDER BY id;",
    )
    expected_rows = (None, None, [(1,)])
elif case == "variation":
    statements = (
        "CREATE VIRTUAL TABLE boxes USING rtree(id,minx,maxx,miny,maxy);",
        "INSERT INTO boxes VALUES(1,0,2,0,2),(2,5,6,5,6);",
        "UPDATE boxes SET minx=3,maxx=4,miny=3,maxy=4 WHERE id=1;",
        "SELECT id FROM boxes WHERE minx<=1 AND maxx>=1 AND miny<=1 AND maxy>=1 ORDER BY id;",
    )
    expected_rows = (None, None, None, [])
else:
    statements = (
        "CREATE VIRTUAL TABLE boxes USING rtree(id,minx,maxx,miny,maxy);",
        "INSERT INTO boxes VALUES(1,2,1,0,1);",
    )
    expected_rows = (None,)
    print("expected boundary: statement 2 execute (includes prepare and initial step); "
          "IntegrityError / primary SQLITE_CONSTRAINT (19); invalid min/max bounds; "
          "record actual extended code/name; no fetch or later SQL; "
          "diagnostic meaning requires independent review")

print("Run and verify baseline before variation or boundary; no cross-process gate state is stored.")
status = 0
connection = None
sql = None
phase = "connection"
module_ready = False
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
            phase = f"statement {number}: execute (includes prepare and initial step)"
            print("phase:", phase, flush=True)
            cursor.execute(sql)
            columns = (None if cursor.description is None else
                       tuple(column[0] for column in cursor.description))
            print("columns:", repr(columns))
            if case == "boundary" and number == 2:
                print("rows: not fetched (unexpected boundary success)")
                print("unexpected boundary success; stopping", file=sys.stderr)
                status = 2
                break
            if expected_rows[number - 1] is None:
                if columns is not None:
                    print("unexpected result metadata; stopping", file=sys.stderr)
                    status = 2
                    break
                print("no result set; no fetch")
            else:
                if columns != ("id",):
                    print("unexpected result metadata; stopping", file=sys.stderr)
                    status = 2
                    break
                phase = f"statement {number}: fetchall"
                print("phase:", phase, flush=True)
                rows = cursor.fetchall()
                print("rows:", repr(rows))
                if rows != expected_rows[number - 1]:
                    print("unexpected rows; stopping", file=sys.stderr)
                    status = 2
                    break
            if number == 1:
                module_ready = True
                print("R*Tree capability gate: passed (CREATE succeeded)")
        except sqlite3.Error as error:
            code = getattr(error, "sqlite_errorcode", None)
            expected = (
                case == "boundary" and number == 2 and module_ready
                and phase == "statement 2: execute (includes prepare and initial step)"
                and isinstance(error, sqlite3.IntegrityError)
                and isinstance(code, int) and (code & 0xff) == 19
            )
            print("error phase:", phase, file=sys.stderr)
            print("error SQL:", repr(sql), file=sys.stderr)
            print("error class:", type(error).__name__, file=sys.stderr)
            print("error code:", repr(code), file=sys.stderr)
            print("error name:", repr(getattr(error, "sqlite_errorname", None)), file=sys.stderr)
            print("error message:", repr(str(error)), file=sys.stderr)
            if number == 1 and "no such module" in str(error).lower():
                print("R*Tree unavailable: park conditional branch; do not load/install", file=sys.stderr)
            else:
                print("boundary category matched; independently verify invalid min/max diagnostic; stopping"
                      if expected else "unexpected failure; stopping", file=sys.stderr)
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

# Host policy, not CLI status or independent acceptance of diagnostic meaning.
sys.exit(status)
