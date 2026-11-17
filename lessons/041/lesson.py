"""Goal 041: HOST-BINDING FALLBACK; integrity checks and PRAGMA scope."""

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
        "PRAGMA foreign_keys=ON;",
        "PRAGMA foreign_keys;",
        "CREATE TABLE parent(id INTEGER PRIMARY KEY);",
        "CREATE TABLE child(id INTEGER PRIMARY KEY,pid INTEGER REFERENCES parent(id));",
        "INSERT INTO parent VALUES(1);",
        "INSERT INTO child VALUES(1,1);",
        "PRAGMA integrity_check;",
        "PRAGMA foreign_key_check;",
    )
    expected = (
        (None, None), (("foreign_keys",), [(1,)]),
        (None, None), (None, None), (None, None), (None, None),
        (("integrity_check",), [("ok",)]),
        (("table", "rowid", "parent", "fkid"), []),
    )
elif case == "variation":
    statements = (
        "PRAGMA foreign_keys=OFF;",
        "PRAGMA foreign_keys;",
        "CREATE TABLE parent(id INTEGER PRIMARY KEY);",
        "CREATE TABLE child(id INTEGER PRIMARY KEY,pid INTEGER REFERENCES parent(id));",
        "INSERT INTO child VALUES(1,9);",
        "PRAGMA foreign_keys=ON;",
        "PRAGMA foreign_keys;",
        "PRAGMA integrity_check;",
        "PRAGMA foreign_key_check;",
    )
    expected = (
        (None, None), (("foreign_keys",), [(0,)]),
        (None, None), (None, None), (None, None), (None, None),
        (("foreign_keys",), [(1,)]),
        (("integrity_check",), [("ok",)]),
        (("table", "rowid", "parent", "fkid"), [("child", 1, "parent", 0)]),
    )
else:
    statements = (
        "PRAGMA foreign_keys=OFF;",
        "PRAGMA foreign_keyz=ON;",
        "PRAGMA foreign_keys;",
    )
    expected = (
        (None, None), (None, None), (("foreign_keys",), [(0,)]),
    )

print("Run and independently verify baseline before variation or boundary; "
      "no cross-process gate state is stored.")
status = 0
connection = None
sql = None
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
            if sql == "PRAGMA foreign_keys;":
                print("foreign_keys readback gate: passed")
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
    print("unexpected failure; stopping", file=sys.stderr)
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
