"""Goal 008: HOST-BINDING FALLBACK; duplicate rows, DISTINCT and slicing."""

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
        "SELECT column1 AS n FROM (VALUES(2),(1),(2)) ORDER BY n;",
    )
elif case == "variation":
    statements = (
        "SELECT DISTINCT column1 AS n FROM (VALUES(2),(1),(2)) ORDER BY n LIMIT 1 OFFSET 1;",
    )
else:
    statements = (
        "SELECT column1 AS n FROM (VALUES(1)) LIMIT 0;",
        "SELECT column1 AS n, n+1 FROM (VALUES(1));",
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
        print("unexpected boundary statement 2 success: sibling alias resolved", file=sys.stderr)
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

# Host policy, applied after explicit closure; not an SQLite CLI exit status.
sys.exit(status)
