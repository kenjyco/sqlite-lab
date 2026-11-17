"""Goal 010: HOST-BINDING FALLBACK; joins and outer-row filtering."""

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
    queries = (
        "SELECT c.id,c.name,t.flag FROM colors AS c JOIN tags AS t ON t.id=c.id ORDER BY c.id;",
    )
elif case == "variation":
    queries = (
        "SELECT c.id,t.flag FROM colors AS c LEFT JOIN tags AS t ON t.id=c.id AND t.flag=1 ORDER BY c.id;",
        "SELECT c.id,t.flag FROM colors AS c LEFT JOIN tags AS t ON t.id=c.id WHERE t.flag=1 ORDER BY c.id;",
    )
else:
    queries = (
        "SELECT id FROM colors JOIN tags ON colors.id=tags.id;",
    )

fixture = (
    "CREATE TABLE colors(id INTEGER, name TEXT);",
    "CREATE TABLE tags(id INTEGER, flag INTEGER);",
    "INSERT INTO colors VALUES(1,'red'),(2,'blue');",
    "INSERT INTO tags VALUES(1,1);",
)

status = 0
connection = None
phase = "connection"
sql = None
try:
    connection = sqlite3.connect(":memory:")
    phase = "host transaction configuration"
    connection.isolation_level = None
    for number, sql in enumerate(fixture + queries, 1):
        label = (
            f"setup statement {number}" if number <= len(fixture)
            else f"query {number - len(fixture)}"
        )
        phase = f"{label}: execute (includes prepare)"
        print("SQL:", sql)
        print("phase:", phase, flush=True)
        cursor = connection.execute(sql)
        if cursor.description is None:
            print("success: DDL/DML; no result set")
            print("columns: None")
            print("rows: not fetched (no result set)")
        else:
            print("columns:", repr(tuple(column[0] for column in cursor.description)))
            phase = f"{label}: fetchall"
            print("phase:", phase, flush=True)
            print("rows:", repr(cursor.fetchall()))
    if case == "boundary":
        print("unexpected boundary query success: ambiguous id accepted", file=sys.stderr)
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
