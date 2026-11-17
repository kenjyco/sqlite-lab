"""Goal 014: HOST-BINDING FALLBACK; constraint truth and uniqueness."""

import sys

try:
    import sqlite3
except ImportError as error:
    print("sqlite3 import gate:", str(error), file=sys.stderr)
    sys.exit(2)

if len(sys.argv) != 2 or sys.argv[1] not in (
    "runtime", "baseline", "variation", "check", "not-null", "unique"
):
    print("usage: lesson.py runtime|baseline|variation|check|not-null|unique", file=sys.stderr)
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

negative_statement = None
if case == "runtime":
    sys.exit(0)
elif case == "baseline":
    statements = (
        "CREATE TABLE score(x INTEGER CHECK(x>0), tag TEXT UNIQUE);",
        "INSERT INTO score VALUES(1,'a');",
        "SELECT x,tag FROM score;",
    )
elif case == "variation":
    statements = (
        "CREATE TABLE score(x INTEGER CHECK(x>0), tag TEXT UNIQUE);",
        "INSERT INTO score VALUES(NULL,NULL),(NULL,NULL);",
        "SELECT count(*) FROM score;",
    )
elif case == "check":
    statements = (
        "CREATE TABLE score(x INTEGER CHECK(x>0));",
        "INSERT INTO score VALUES(0);",
    )
    negative_statement = 2
elif case == "not-null":
    statements = (
        "CREATE TABLE score(x INTEGER NOT NULL);",
        "INSERT INTO score VALUES(NULL);",
    )
    negative_statement = 2
else:
    statements = (
        "CREATE TABLE score(tag TEXT UNIQUE);",
        "INSERT INTO score VALUES('a');",
        "INSERT INTO score VALUES('a');",
    )
    negative_statement = 3

status = 0
connection = None
number = None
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
    if negative_statement is not None:
        print(f"unexpected negative success: {case} statement {negative_statement}", file=sys.stderr)
        status = 2
except sqlite3.Error as error:
    if negative_statement is not None and number == negative_statement and phase.endswith("execute (includes prepare)"):
        print("error position: intended negative INSERT; verify category independently", file=sys.stderr)
    elif negative_statement is not None:
        print("error position: unexpected setup/host/fetch failure", file=sys.stderr)
    else:
        print("error position: unexpected failure", file=sys.stderr)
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
