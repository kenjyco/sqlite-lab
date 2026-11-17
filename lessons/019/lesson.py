"""Goal 019: HOST-BINDING FALLBACK; conflict actions and rollback scope."""

import sys

try:
    import sqlite3
except ImportError as error:
    print("sqlite3 import gate:", str(error), file=sys.stderr)
    sys.exit(2)

if len(sys.argv) != 2 or sys.argv[1] not in (
    "runtime", "baseline", "variation", "rollback", "boundary"
):
    print("usage: lesson.py runtime|baseline|variation|rollback|boundary", file=sys.stderr)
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
        "CREATE TABLE stamps(id INTEGER PRIMARY KEY,code TEXT UNIQUE);",
        "INSERT INTO stamps VALUES(1,'a');",
        "BEGIN;",
        "INSERT INTO stamps VALUES(2,'b');",
        "INSERT OR ABORT INTO stamps VALUES(3,'c'),(4,'a');",
        "SELECT id,code FROM stamps ORDER BY id;",
        "ROLLBACK;",
    )
elif case == "variation":
    statements = (
        "CREATE TABLE stamps(id INTEGER PRIMARY KEY,code TEXT UNIQUE);",
        "INSERT INTO stamps VALUES(1,'a');",
        "BEGIN;",
        "INSERT INTO stamps VALUES(2,'b');",
        "INSERT OR FAIL INTO stamps VALUES(3,'c'),(4,'a');",
        "SELECT id,code FROM stamps ORDER BY id;",
        "ROLLBACK;",
    )
elif case == "rollback":
    statements = (
        "CREATE TABLE stamps(id INTEGER PRIMARY KEY,code TEXT UNIQUE);",
        "INSERT INTO stamps VALUES(1,'a');",
        "BEGIN;",
        "INSERT INTO stamps VALUES(2,'b');",
        "INSERT OR ROLLBACK INTO stamps VALUES(3,'c'),(4,'a');",
        "SELECT id,code FROM stamps ORDER BY id;",
    )
else:
    statements = (
        "CREATE TABLE stamps(id INTEGER PRIMARY KEY,code TEXT UNIQUE);",
        "INSERT INTO stamps VALUES(1,'a');",
        "INSERT OR IGNORE INTO stamps VALUES(2,'a');",
        "SELECT id,code FROM stamps ORDER BY id;",
        "INSERT OR REPLACE INTO stamps VALUES(2,'a');",
        "SELECT id,code FROM stamps ORDER BY id;",
    )


def report_error(error):
    print("error phase:", phase, file=sys.stderr)
    print("error SQL:", repr(sql), file=sys.stderr)
    print("error class:", type(error).__name__, file=sys.stderr)
    print("error code:", repr(getattr(error, "sqlite_errorcode", None)), file=sys.stderr)
    print("error name:", repr(getattr(error, "sqlite_errorname", None)), file=sys.stderr)
    print("error message:", repr(str(error)), file=sys.stderr)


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
        try:
            cursor = connection.execute(sql)
        except sqlite3.Error as error:
            if not (
                case in ("baseline", "variation", "rollback")
                and number == 5
                and isinstance(error, sqlite3.IntegrityError)
                and getattr(error, "sqlite_errorcode", None) == 2067
                and getattr(error, "sqlite_errorname", None) == "SQLITE_CONSTRAINT_UNIQUE"
            ):
                raise
            print("error position: expected UNIQUE failure; continuing same connection", file=sys.stderr)
            report_error(error)
            status = 1
            continue
        if case in ("baseline", "variation", "rollback") and number == 5:
            print("unexpected success: expected-error statement 5; stopping", file=sys.stderr)
            status = 2
            break
        if cursor.description is None:
            print("success: DDL/DML/transaction control; no result set")
            print("columns: None")
            print("rows: not fetched (no result set)")
        else:
            print("columns:", repr(tuple(column[0] for column in cursor.description)))
            phase = f"statement {number}: fetchall"
            print("phase:", phase, flush=True)
            print("rows:", repr(cursor.fetchall()))
except sqlite3.Error as error:
    print("error position: unexpected failure; stopping", file=sys.stderr)
    report_error(error)
    status = 1
finally:
    if connection is not None:
        connection.close()

# Explicit host policy, not an SQLite CLI exit status.
sys.exit(status)
