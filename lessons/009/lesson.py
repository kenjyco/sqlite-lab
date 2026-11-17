"""Goal 009: HOST-BINDING FALLBACK; compound query multiplicity."""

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
    # Import metadata only: no connection or SQL.
    print("Python:", sys.version)
    print("linked SQLite:", sqlite3.sqlite_version)

if sys.version_info < (3, 11) or sqlite3.sqlite_version_info < (3, 43, 2):
    print("Requires Python >=3.11 and linked SQLite >=3.43.2", file=sys.stderr)
    sys.exit(2)

if case == "runtime":
    sys.exit(0)
elif case == "baseline":
    statements = (
        "SELECT 2 AS n UNION ALL SELECT 1 UNION ALL SELECT 2 ORDER BY n;",
    )
elif case == "variation":
    statements = (
        "SELECT 2 AS n UNION SELECT 1 UNION SELECT 2 ORDER BY n;",
        "SELECT 1 AS n UNION SELECT 2 EXCEPT SELECT 1 ORDER BY n;",
        "SELECT 1 AS n INTERSECT SELECT 1 ORDER BY n;",
    )
else:
    statements = (
        "SELECT 1 UNION SELECT 1,2;",
    )

status = 0
connection = None
phase = "connection"
sql = None
try:
    connection = sqlite3.connect(":memory:")
    phase = "host transaction configuration"
    connection.isolation_level = None
    for number, sql in enumerate(statements, 1):
        phase = f"statement {number}: execute (includes prepare)"
        print("SQL:", sql)
        print("phase:", phase, flush=True)
        cursor = connection.execute(sql)
        print("columns:", repr(tuple(column[0] for column in cursor.description)))
        phase = f"statement {number}: fetchall"
        print("phase:", phase, flush=True)
        print("rows:", repr(cursor.fetchall()))
    if case == "boundary":
        print("unexpected boundary success: mismatched column counts accepted", file=sys.stderr)
        status = 2
except sqlite3.Error as error:
    print("error phase:", phase, file=sys.stderr)
    print("error SQL:", repr(sql), file=sys.stderr)
    print("error class:", type(error).__name__, file=sys.stderr)
    print("error code:", repr(getattr(error, "sqlite_errorcode", None)), file=sys.stderr)
    print("error name:", repr(getattr(error, "sqlite_errorname", None)), file=sys.stderr)
    print("error message:", repr(str(error)), file=sys.stderr)
    status = 1
finally:
    if connection is not None:
        connection.close()

# Host policy after explicit closure, not an SQLite CLI exit status.
sys.exit(status)
