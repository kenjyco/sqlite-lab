"""Goal 013: HOST-BINDING FALLBACK; schema catalog and row identity."""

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
        "CREATE TABLE cards(id INTEGER PRIMARY KEY, label TEXT DEFAULT 'blank');",
        "INSERT INTO cards(id) VALUES(7);",
        "SELECT rowid,id,label FROM cards;",
        "SELECT type,name FROM sqlite_schema WHERE name='cards' ORDER BY name;",
    )
elif case == "variation":
    statements = (
        "CREATE TABLE cards(id INT PRIMARY KEY);",
        "INSERT INTO cards(id) VALUES(NULL),(NULL);",
        "SELECT rowid,id FROM cards ORDER BY rowid;",
        "CREATE TABLE labels(code TEXT PRIMARY KEY);",
        "INSERT INTO labels VALUES(NULL),(NULL);",
        "SELECT count(*) FROM labels;",
        "CREATE TABLE shadow(rowid TEXT);",
        "INSERT INTO shadow VALUES('label');",
        "SELECT rowid,_rowid_ FROM shadow;",
    )
else:
    statements = (
        "CREATE TABLE cards(id INTEGER PRIMARY KEY);",
        "INSERT INTO cards VALUES(7);",
        "INSERT INTO cards VALUES(7);",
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
        if cursor.description is None:
            print("success: DDL/DML; no result set")
            print("columns: None")
            print("rows: not fetched (no result set)")
        else:
            print("columns:", repr(tuple(column[0] for column in cursor.description)))
            phase = f"statement {number}: fetchall"
            print("phase:", phase, flush=True)
            print("rows:", repr(cursor.fetchall()))
    if case == "boundary":
        print("unexpected boundary statement 3 success: duplicate identity 7 accepted", file=sys.stderr)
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
