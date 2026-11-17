"""Goal 028: HOST-BINDING FALLBACK; window frames and peers."""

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
    # Imported metadata only: no connection and no SQL.
    print("Python:", sys.version)
    print("linked SQLite:", sqlite3.sqlite_version)

# Basic windows require 3.25.0; the shared compatibility gate is stricter.
if sys.version_info < (3, 11) or sqlite3.sqlite_version_info < (3, 43, 2):
    print("Requires Python >=3.11 and linked SQLite >=3.43.2 "
          "(windows require >=3.25.0)", file=sys.stderr)
    sys.exit(2)
if case == "runtime":
    sys.exit(0)

if case == "boundary":
    statements = (
        "SELECT column1 FROM (VALUES(1),(2)) WHERE row_number() OVER(ORDER BY column1)=1;",
    )
    print("expected boundary: statement 1 execute (includes prepare); "
          "OperationalError / 1 / SQLITE_ERROR; window placement misuse in WHERE")
else:
    statements = (
        "CREATE TABLE steps(id INTEGER,k INTEGER,v INTEGER);",
        "INSERT INTO steps VALUES(1,1,1),(2,1,2),(3,2,3);",
        (
            "SELECT id,sum(v) OVER(ORDER BY id ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) FROM steps ORDER BY id;"
            if case == "baseline" else
            "SELECT id,sum(v) OVER(ORDER BY k RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW),rank() OVER(ORDER BY k),row_number() OVER(ORDER BY k,id) FROM steps ORDER BY id;"
        ),
    )

status = 0
connection = None
sql = None
phase = "connection"
try:
    connection = sqlite3.connect(":memory:")
    phase = "host transaction configuration"
    connection.isolation_level = None
    for number, sql in enumerate(statements, 1):
        phase = f"statement {number}: execute (includes prepare)"
        print("SQL:", sql)
        print("phase:", phase, flush=True)
        cursor = connection.execute(sql)
        print("columns:", repr(
            None if cursor.description is None
            else tuple(column[0] for column in cursor.description)
        ))
        if case == "boundary":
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
        expected_rows = (
            [(1, 1), (2, 3), (3, 6)] if case == "baseline"
            else [(1, 3, 1, 1), (2, 3, 1, 2), (3, 6, 3, 3)]
        )
        if rows != expected_rows:
            print("unexpected rows; stopping", file=sys.stderr)
            status = 2
            break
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

# Host policy, not an SQLite CLI exit status or independent acceptance verdict.
sys.exit(status)
