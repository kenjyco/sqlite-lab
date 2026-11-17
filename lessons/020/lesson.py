"""Goal 020: HOST-BINDING FALLBACK; foreign-key activation and deferral."""

import sys

try:
    import sqlite3
except ImportError as error:
    print("sqlite3 import gate:", str(error), file=sys.stderr)
    sys.exit(2)

if len(sys.argv) != 2 or sys.argv[1] not in (
    "runtime", "baseline", "variation", "boundary", "repair"
):
    print("usage: lesson.py runtime|baseline|variation|boundary|repair", file=sys.stderr)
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
        "PRAGMA foreign_keys=ON;",
        "PRAGMA foreign_keys;",
        "CREATE TABLE parent(id INTEGER PRIMARY KEY);",
        "CREATE TABLE child(id INTEGER PRIMARY KEY,pid INTEGER REFERENCES parent(id));",
        "INSERT INTO parent VALUES(1);",
        "INSERT INTO child VALUES(1,1);",
        "SELECT id,pid FROM child ORDER BY id;",
    )
elif case == "variation":
    statements = (
        "PRAGMA foreign_keys=ON;",
        "PRAGMA foreign_keys;",
        "CREATE TABLE parent(id INTEGER PRIMARY KEY);",
        "CREATE TABLE child(id INTEGER PRIMARY KEY,pid INTEGER REFERENCES parent(id));",
        "INSERT INTO parent VALUES(1);",
        "INSERT INTO child VALUES(1,9);",
        "SELECT count(*) FROM child;",
    )
elif case == "boundary":
    statements = (
        "PRAGMA foreign_keys=ON;",
        "PRAGMA foreign_keys;",
        "CREATE TABLE parent(id INTEGER PRIMARY KEY);",
        "CREATE TABLE child(pid INTEGER REFERENCES parent(id) DEFERRABLE INITIALLY DEFERRED);",
        "BEGIN;",
        "INSERT INTO child VALUES(9);",
        "COMMIT;",
        "SELECT count(*) FROM child;",
        "ROLLBACK;",
        "SELECT count(*) FROM child;",
    )
else:
    statements = (
        "PRAGMA foreign_keys=ON;",
        "CREATE TABLE parent(id INTEGER PRIMARY KEY);",
        "CREATE TABLE child(pid INTEGER REFERENCES parent(id) DEFERRABLE INITIALLY DEFERRED);",
        "BEGIN;",
        "PRAGMA foreign_keys=OFF;",
        "PRAGMA foreign_keys;",
        "INSERT INTO child VALUES(9);",
        "INSERT INTO parent VALUES(9);",
        "COMMIT;",
        "SELECT pid FROM child;",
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
        expected_error = (case == "variation" and number == 6) or (
            case == "boundary" and number == 7
        )
        phase = f"statement {number}: execute (includes prepare)"
        print("SQL:", sql)
        print("phase:", phase, flush=True)
        try:
            cursor = connection.execute(sql)
        except sqlite3.Error as error:
            if not (
                expected_error
                and isinstance(error, sqlite3.IntegrityError)
                and getattr(error, "sqlite_errorcode", None) == 787
                and getattr(error, "sqlite_errorname", None) == "SQLITE_CONSTRAINT_FOREIGNKEY"
            ):
                raise
            print("error position: expected FK failure; continuing same connection", file=sys.stderr)
            report_error(error)
            status = 1
            continue
        if expected_error:
            print("unexpected success: expected-error statement; stopping", file=sys.stderr)
            status = 2
            break
        if cursor.description is None:
            print("success: PRAGMA set/DDL/DML/transaction control; no result set")
            print("columns: None")
            print("rows: not fetched (no result set)")
            if sql == "PRAGMA foreign_keys;":
                print("foreign_keys readback gate: requires fetched [(1,)]; stopping", file=sys.stderr)
                status = 2
                break
        else:
            print("columns:", repr(tuple(column[0] for column in cursor.description)))
            phase = f"statement {number}: fetchall"
            print("phase:", phase, flush=True)
            rows = cursor.fetchall()
            print("rows:", repr(rows))
            if sql == "PRAGMA foreign_keys;" and rows != [(1,)]:
                print("foreign_keys readback gate: requires fetched [(1,)]; stopping", file=sys.stderr)
                status = 2
                break
except sqlite3.Error as error:
    print("error position: unexpected failure; stopping", file=sys.stderr)
    report_error(error)
    status = 1
finally:
    if connection is not None:
        connection.close()

# Explicit host policy, not an SQLite CLI exit status.
sys.exit(status)
