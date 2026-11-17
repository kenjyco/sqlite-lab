"""Goal 034: HOST-BINDING FALLBACK; VDBE programs and engine layers."""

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
        "EXPLAIN SELECT 1+2 AS n;",
        "SELECT 1+2 AS n;",
    )
elif case == "variation":
    statements = (
        "CREATE TABLE bits(id INTEGER PRIMARY KEY,n INTEGER);",
        "INSERT INTO bits VALUES(1,7),(2,9);",
        "CREATE INDEX bits_n ON bits(n);",
        "EXPLAIN SELECT id FROM bits WHERE n=9;",
        "SELECT id FROM bits WHERE n=9 ORDER BY id;",
        "EXPLAIN UPDATE bits SET n=8 WHERE id=1;",
        "SELECT n FROM bits WHERE id=1;",
    )
else:
    statements = ("EXPLAIN SELECT missing_name;",)
    print("expected boundary: statement 1 execute (includes prepare); "
          "OperationalError / 1 / SQLITE_ERROR; unresolved name; "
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
            if case == "boundary":
                print("rows: not fetched (unexpected boundary success)")
                print("unexpected boundary success; stopping", file=sys.stderr)
                status = 2
                break
            if cursor.description is None:
                print("no result set; no fetch")
                if sql.startswith(("SELECT", "EXPLAIN")):
                    print("missing result metadata; stopping", file=sys.stderr)
                    status = 2
                    break
                continue
            phase = f"statement {number}: fetchall"
            print("phase:", phase, flush=True)
            rows = cursor.fetchall()
            print("rows:", repr(rows))
            if sql == "SELECT 1+2 AS n;":
                valid = columns == ("n",) and rows == [(3,)]
            elif sql == "SELECT id FROM bits WHERE n=9 ORDER BY id;":
                valid = columns == ("id",) and rows == [(2,)]
            elif sql == "SELECT n FROM bits WHERE id=1;":
                valid = columns == ("n",) and rows == [(7,)]
            elif sql.startswith("EXPLAIN"):
                # Labels and all program rows are observations, not opcode assertions.
                valid = True
            else:
                valid = False
            if not valid:
                print("unexpected result or metadata; stopping", file=sys.stderr)
                status = 2
                break
        except sqlite3.Error as error:
            expected = (
                case == "boundary" and number == 1
                and phase == "statement 1: execute (includes prepare)"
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

# Host policy, not CLI status or independent acceptance of diagnostic meaning.
sys.exit(status)
