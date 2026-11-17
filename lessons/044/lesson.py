"""Goal 044: HOST-BINDING FALLBACK; literal-memory ATTACH and DETACH."""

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

if case == "baseline":
    statements = (
        "CREATE TABLE main.items(id INTEGER PRIMARY KEY,label TEXT);",
        "INSERT INTO main.items VALUES(1,'main');",
        "SELECT id,label FROM main.items ORDER BY id;",
    )
    expected = (
        (None, None), (None, None), (("id", "label"), [(1, "main")]),
    )
elif case == "variation":
    statements = (
        "CREATE TABLE main.items(id INTEGER PRIMARY KEY,label TEXT);",
        "INSERT INTO main.items VALUES(1,'main');",
        "ATTACH DATABASE ':memory:' AS aux;",
        "CREATE TABLE aux.items(id INTEGER PRIMARY KEY,label TEXT);",
        "INSERT INTO aux.items VALUES(1,'aux');",
        "SELECT m.label,a.label FROM main.items m JOIN aux.items a ON m.id=a.id ORDER BY m.id;",
        "BEGIN;",
        "UPDATE main.items SET label='changed';",
        "UPDATE aux.items SET label='changed';",
        "ROLLBACK;",
        "SELECT m.label,a.label FROM main.items m JOIN aux.items a ON m.id=a.id ORDER BY m.id;",
        "DETACH DATABASE aux;",
    )
    expected = (
        (None, None), (None, None), (None, None), (None, None), (None, None),
        (("label", "label"), [("main", "aux")]),
        (None, None), (None, None), (None, None), (None, None),
        (("label", "label"), [("main", "aux")]), (None, None),
    )
else:
    statements = (
        "ATTACH DATABASE ':memory:' AS aux;",
        "CREATE TABLE aux.items(id INTEGER);",
        "DETACH DATABASE aux;",
        "SELECT id FROM aux.items;",
    )
    # Final entry is never used as result evidence: execute must fail there.
    expected = ((None, None), (None, None), (None, None), (None, None))

print("Run and independently verify baseline before variation or boundary; "
      "no cross-process gate state is stored.")
status = 0
connection = None
sql = None
number = 0
phase = "connection"
try:
    connection = sqlite3.connect(":memory:")
    phase = "host transaction configuration"
    connection.isolation_level = None
    for number, (sql, (expected_columns, expected_rows)) in enumerate(
        zip(statements, expected, strict=True), 1
    ):
        cursor = None
        phase = f"statement {number}: cursor creation"
        try:
            cursor = connection.cursor()
            print("SQL:", sql)
            phase = f"statement {number}: execute (includes prepare and initial step)"
            print("phase:", phase, flush=True)
            cursor.execute(sql)
            if case == "boundary" and number == 4:
                raise RuntimeError("expected detached-table error missing; no fetch or later SQL")
            description = cursor.description
            columns = (None if description is None else
                       tuple(column[0] for column in description))
            print("description:", repr(description))
            print("columns:", repr(columns))
            if description is None:
                print("no result set; no fetch")
                rows = None
            else:
                phase = f"statement {number}: fetchall"
                print("phase:", phase, flush=True)
                rows = cursor.fetchall()
                print("rows:", repr(rows))
            if columns != expected_columns or rows != expected_rows:
                raise RuntimeError("unexpected metadata or rows; stop and park acceptance")
        finally:
            if cursor is not None:
                cursor.close()
except (sqlite3.Error, RuntimeError) as error:
    print("error phase:", phase, file=sys.stderr)
    print("error SQL:", repr(sql), file=sys.stderr)
    print("error class:", type(error).__name__, file=sys.stderr)
    print("error code:", repr(getattr(error, "sqlite_errorcode", None)), file=sys.stderr)
    print("error name:", repr(getattr(error, "sqlite_errorname", None)), file=sys.stderr)
    print("error message:", repr(str(error)), file=sys.stderr)
    if (
        case == "boundary" and number == 4
        and sql == "SELECT id FROM aux.items;"
        and phase == "statement 4: execute (includes prepare and initial step)"
        and type(error) is sqlite3.OperationalError
        and getattr(error, "sqlite_errorcode", None) == 1
        and getattr(error, "sqlite_errorname", None) == "SQLITE_ERROR"
        and str(error) == "no such table: aux.items"
    ):
        print("expected boundary signature matched; independent meaning review required",
              file=sys.stderr)
        status = 1
    else:
        print("unexpected failure; stop and park acceptance (including missing ATTACH capability)",
              file=sys.stderr)
        status = 2
finally:
    if connection is not None:
        try:
            connection.close()
        except sqlite3.Error as error:
            print("error phase: connection close", file=sys.stderr)
            print("error class:", type(error).__name__, file=sys.stderr)
            print("error code:", repr(getattr(error, "sqlite_errorcode", None)), file=sys.stderr)
            print("error name:", repr(getattr(error, "sqlite_errorname", None)), file=sys.stderr)
            print("error message:", repr(str(error)), file=sys.stderr)
            status = 2

# Host policy, not evidence of original CLI process statuses.
sys.exit(status)
