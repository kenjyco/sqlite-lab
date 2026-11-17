"""Goal 012: HOST-BINDING FALLBACK; aggregation and group boundaries."""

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
        "SELECT g,count(*),count(x),sum(x),total(x) FROM readings GROUP BY g ORDER BY g;",
    )
elif case == "variation":
    queries = (
        "SELECT g,sum(x) FROM readings GROUP BY g HAVING count(x)>0 ORDER BY g;",
        "SELECT count(*),sum(x) FROM readings WHERE 0;",
        "SELECT g,label,count(*) FROM readings GROUP BY g ORDER BY g;",
    )
else:
    queries = (
        "SELECT x FROM readings WHERE sum(x)>0;",
    )

fixture = (
    "CREATE TABLE readings(g TEXT,x INTEGER,label TEXT);",
    "INSERT INTO readings VALUES('a',1,'first'),('a',NULL,'middle'),('a',1,'last'),('b',NULL,'only');",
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
        print("unexpected boundary query 1 success: aggregate in WHERE accepted", file=sys.stderr)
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
