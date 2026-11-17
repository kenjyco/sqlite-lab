"""Goal 022: HOST-BINDING FALLBACK; views as stored queries."""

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
        "CREATE TABLE paint(id INTEGER PRIMARY KEY,shade TEXT);",
        "INSERT INTO paint VALUES(1,'ochre');",
        "CREATE VIEW palette AS SELECT id,shade FROM paint;",
        "SELECT id,shade FROM palette ORDER BY id;",
    )
elif case == "variation":
    statements = (
        "CREATE TABLE paint(id INTEGER PRIMARY KEY,shade TEXT);",
        "INSERT INTO paint VALUES(1,'ochre');",
        "CREATE VIEW palette AS SELECT id,shade FROM paint;",
        "UPDATE paint SET shade='teal' WHERE id=1;",
        "SELECT id,shade FROM palette ORDER BY id;",
    )
else:
    statements = (
        "CREATE TABLE paint(id INTEGER PRIMARY KEY,shade TEXT);",
        "INSERT INTO paint VALUES(1,'ochre');",
        "CREATE VIEW palette AS SELECT id,shade FROM paint;",
        "UPDATE palette SET shade='teal' WHERE id=1;",
        "SELECT id,shade FROM paint ORDER BY id;",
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
        expected_error = case == "boundary" and number == 4
        phase = f"statement {number}: execute (includes prepare)"
        print(f"SQL {number}:", sql)
        print("phase:", phase, flush=True)
        try:
            cursor = connection.execute(sql)
        except sqlite3.Error as error:
            if not (
                expected_error
                and isinstance(error, sqlite3.OperationalError)
                and getattr(error, "sqlite_errorcode", None) == 1
                and getattr(error, "sqlite_errorname", None) == "SQLITE_ERROR"
            ):
                raise
            # Generic SQLITE_ERROR needs independent review of the actual category.
            print("error position: expected view-write rejection; continuing same connection", file=sys.stderr)
            report_error(error)
            status = 1
            continue
        if expected_error:
            print("unexpected success: boundary statement 4; stopping", file=sys.stderr)
            status = 2
            break
        if cursor.description is None:
            print("success: no result set")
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
