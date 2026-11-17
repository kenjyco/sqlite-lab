"""Goal 016: HOST-BINDING FALLBACK; rowid allocation and AUTOINCREMENT."""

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
    # Imported metadata only: no connection or SQL.
    print("Python:", sys.version)
    print("linked SQLite:", sqlite3.sqlite_version)

if sys.version_info < (3, 11) or sqlite3.sqlite_version_info < (3, 43, 2):
    print("Requires Python >=3.11 and linked SQLite >=3.43.2", file=sys.stderr)
    sys.exit(2)

if case == "runtime":
    sys.exit(0)
elif case == "baseline":
    statements = (
        "CREATE TABLE ticket(id INTEGER PRIMARY KEY);",
        "INSERT INTO ticket VALUES(1),(2);",
        "DELETE FROM ticket WHERE id=2;",
        "INSERT INTO ticket DEFAULT VALUES;",
        "SELECT id FROM ticket ORDER BY id;",
    )
elif case == "variation":
    statements = (
        "CREATE TABLE ticket(id INTEGER PRIMARY KEY AUTOINCREMENT);",
        "INSERT INTO ticket VALUES(1),(2);",
        "DELETE FROM ticket WHERE id=2;",
        "INSERT INTO ticket DEFAULT VALUES;",
        "SELECT id FROM ticket ORDER BY id;",
        "SELECT seq FROM sqlite_sequence WHERE name='ticket';",
    )
else:
    statements = (
        "CREATE TABLE ticket(id INT PRIMARY KEY AUTOINCREMENT);",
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
        if case == "boundary":
            print("unexpected success: boundary statement 1; stopping", file=sys.stderr)
            status = 2
            break
        if cursor.description is None:
            print("success: DDL/DML; no result set")
            print("columns: None")
            print("rows: not fetched (no result set)")
        else:
            print("columns:", repr(tuple(column[0] for column in cursor.description)))
            phase = f"statement {number}: fetchall"
            print("phase:", phase, flush=True)
            print("rows:", repr(cursor.fetchall()))
except sqlite3.Error as error:
    expected = (
        case == "boundary"
        and phase == "statement 1: execute (includes prepare)"
        and isinstance(error, sqlite3.OperationalError)
        and getattr(error, "sqlite_errorcode", None) == 1
        and getattr(error, "sqlite_errorname", None) == "SQLITE_ERROR"
    )
    print(
        "error position:",
        "expected invalid AUTOINCREMENT declaration" if expected else "unexpected failure; stopping",
        file=sys.stderr,
    )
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

# Explicit host policy, not an SQLite CLI exit status.
sys.exit(status)
