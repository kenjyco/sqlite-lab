"""Goal 026: HOST-BINDING FALLBACK; generated values and schema restrictions."""

import sys

try:
    import sqlite3
except ImportError as error:
    print("sqlite3 import gate:", str(error), file=sys.stderr)
    sys.exit(2)

if len(sys.argv) != 2 or sys.argv[1] not in (
    "runtime", "baseline", "variation", "write-boundary", "definition-boundary"
):
    print(
        "usage: lesson.py runtime|baseline|variation|write-boundary|definition-boundary",
        file=sys.stderr,
    )
    sys.exit(2)

case = sys.argv[1]
print("HOST-BINDING FALLBACK")
if case == "runtime":
    # Imported metadata only: no connection or SQL.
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
        "CREATE TABLE parcel(n INTEGER, doubled INTEGER GENERATED ALWAYS AS(n*2) VIRTUAL);",
        "INSERT INTO parcel(n) VALUES(3);",
        "SELECT n,doubled FROM parcel;",
        "UPDATE parcel SET n=4;",
        "SELECT n,doubled FROM parcel;",
    )
elif case == "variation":
    statements = (
        "CREATE TABLE parcel(n INTEGER, doubled INTEGER GENERATED ALWAYS AS(n*2) STORED);",
        "INSERT INTO parcel(n) VALUES(3);",
        "UPDATE parcel SET n=4;",
        "SELECT n,doubled FROM parcel;",
    )
elif case == "write-boundary":
    statements = (
        "CREATE TABLE parcel(n INTEGER,doubled INTEGER AS(n*2));",
        "INSERT INTO parcel(n,doubled) VALUES(3,6);",
    )
    negative_statement = 2
else:
    # Only the specified rejected schema expression; never evaluate/probe random().
    statements = (
        "CREATE TABLE parcel(n INTEGER,r INTEGER AS(random()));",
    )
    negative_statement = 1

status = 0
connection = None
number = None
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
        if cursor.description is None:
            print("success: DDL/DML; no result set")
            print("columns: None")
            print("rows: not fetched (no result set)")
        else:
            print("columns:", repr(tuple(column[0] for column in cursor.description)))
            phase = f"statement {number}: fetchall"
            print("phase:", phase, flush=True)
            print("rows:", repr(cursor.fetchall()))
        if number == negative_statement:
            print(f"unexpected success: {case} statement {number}; stopping", file=sys.stderr)
            status = 2
            break
except sqlite3.Error as error:
    if (
        negative_statement is not None
        and number == negative_statement
        and phase.endswith("execute (includes prepare)")
        and isinstance(error, sqlite3.OperationalError)
        and getattr(error, "sqlite_errorcode", None) == 1
        and getattr(error, "sqlite_errorname", None) == "SQLITE_ERROR"
    ):
        print("error position: expected boundary metadata; verify category independently; stopping", file=sys.stderr)
    else:
        print("error position: unexpected failure; stopping", file=sys.stderr)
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

# Explicit host policy after closure, not an SQLite CLI exit status.
sys.exit(status)
