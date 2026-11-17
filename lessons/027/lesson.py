"""Goal 027: HOST-BINDING FALLBACK; statement-local CTEs and bounded recursion."""

import sys

try:
    import sqlite3
except ImportError as error:
    print("sqlite3 import gate:", str(error), file=sys.stderr)
    sys.exit(2)

if len(sys.argv) != 2 or sys.argv[1] not in (
    "runtime", "baseline", "variation", "shorter", "boundary"
):
    print("usage: lesson.py runtime|baseline|variation|shorter|boundary", file=sys.stderr)
    sys.exit(2)

case = sys.argv[1]
print("HOST-BINDING FALLBACK")
if case == "runtime":
    # Imported metadata only: no connection and no SQL.
    print("Python:", sys.version)
    print("linked SQLite:", sqlite3.sqlite_version)

if sys.version_info < (3, 11) or sqlite3.sqlite_version_info < (3, 43, 2):
    print("Requires Python >=3.11 and linked SQLite >=3.43.2", file=sys.stderr)
    sys.exit(2)

if case == "runtime":
    sys.exit(0)
elif case == "baseline":
    sql = "WITH small(n) AS (VALUES(1),(2),(3)) SELECT n FROM small ORDER BY n;"
    expected_rows = [(1,), (2,), (3,)]
elif case == "variation":
    sql = "WITH RECURSIVE seq(n) AS (VALUES(1) UNION ALL SELECT n+1 FROM seq WHERE n<3) SELECT n FROM seq ORDER BY n;"
    expected_rows = [(1,), (2,), (3,)]
elif case == "shorter":
    sql = "WITH RECURSIVE seq(n) AS (VALUES(1) UNION ALL SELECT n+1 FROM seq WHERE n<2) SELECT n FROM seq ORDER BY n;"
    expected_rows = [(1,), (2,)]
else:
    sql = "WITH RECURSIVE seq(n) AS (VALUES(1) UNION ALL SELECT sum(n) FROM seq WHERE n<3) SELECT n FROM seq;"
    print("expected boundary: statement 1 execute (includes prepare); "
          "OperationalError / 1 / SQLITE_ERROR; recursive aggregate prohibition")

status = 0
connection = None
phase = "connection"
try:
    connection = sqlite3.connect(":memory:")
    phase = "host transaction configuration"
    connection.isolation_level = None
    phase = "statement 1: execute (includes prepare)"
    print("SQL:", sql)
    print("phase:", phase, flush=True)
    cursor = connection.execute(sql)
    print("columns:", repr(
        None if cursor.description is None
        else tuple(column[0] for column in cursor.description)
    ))
    if case == "boundary":
        # Never fetch the prohibited statement, even if unexpectedly accepted.
        print("rows: not fetched (unexpected boundary success)")
        print("unexpected boundary success; stopping", file=sys.stderr)
        status = 2
    else:
        phase = "statement 1: fetchall"
        print("phase:", phase, flush=True)
        rows = cursor.fetchall()
        print("rows:", repr(rows))
        if tuple(column[0] for column in cursor.description) != ("n",) or rows != expected_rows:
            print("unexpected columns/rows; stopping", file=sys.stderr)
            status = 2
except sqlite3.Error as error:
    expected = (
        case == "boundary"
        and phase == "statement 1: execute (includes prepare)"
        and isinstance(error, sqlite3.OperationalError)
        and getattr(error, "sqlite_errorcode", None) == 1
        and getattr(error, "sqlite_errorname", None) == "SQLITE_ERROR"
    )
    print("error position:",
          "expected boundary metadata; independently review category; stopping"
          if expected else "unexpected failure; stopping", file=sys.stderr)
    print("error phase:", phase, file=sys.stderr)
    print("error SQL:", repr(sql), file=sys.stderr)
    print("error class:", type(error).__name__, file=sys.stderr)
    print("error code:", repr(getattr(error, "sqlite_errorcode", None)), file=sys.stderr)
    print("error name:", repr(getattr(error, "sqlite_errorname", None)), file=sys.stderr)
    print("error message:", repr(str(error)), file=sys.stderr)
    status = 1 if expected else 2
finally:
    if connection is not None:
        connection.close()

# Host policy after explicit closure, not an SQLite CLI exit status.
sys.exit(status)
