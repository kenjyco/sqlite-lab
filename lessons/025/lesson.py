"""Goal 025: HOST-BINDING FALLBACK; STRICT and WITHOUT ROWID contracts."""

import sys

try:
    import sqlite3
except ImportError as error:
    print("sqlite3 import gate:", str(error), file=sys.stderr)
    sys.exit(2)

if len(sys.argv) != 2 or sys.argv[1] not in (
    "runtime", "baseline", "strict", "without-rowid", "type-boundary"
):
    print("usage: lesson.py runtime|baseline|strict|without-rowid|type-boundary", file=sys.stderr)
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
        "CREATE TABLE loose(n INTEGER,a ANY);",
        "INSERT INTO loose VALUES('x','003');",
        "SELECT n,typeof(n),a,typeof(a) FROM loose;",
    )
    expected_errors = {}
elif case == "strict":
    statements = (
        "CREATE TABLE tight(n INTEGER,a ANY) STRICT;",
        "INSERT INTO tight VALUES('3','003');",
        "SELECT n,typeof(n),a,typeof(a) FROM tight;",
        "INSERT INTO tight VALUES('x','003');",
        "SELECT count(*) FROM tight;",
    )
    expected_errors = {
        4: (sqlite3.IntegrityError, 3091, "SQLITE_CONSTRAINT_DATATYPE"),
    }
elif case == "without-rowid":
    statements = (
        "CREATE TABLE grid(x TEXT,y INTEGER,PRIMARY KEY(x,y)) WITHOUT ROWID;",
        "INSERT INTO grid VALUES('a',1);",
        "SELECT x,y FROM grid ORDER BY x,y;",
        "INSERT INTO grid VALUES(NULL,2);",
        "SELECT rowid FROM grid;",
    )
    expected_errors = {
        4: (sqlite3.IntegrityError, 1299, "SQLITE_CONSTRAINT_NOTNULL"),
        5: (sqlite3.OperationalError, 1, "SQLITE_ERROR"),
    }
else:
    statements = ("CREATE TABLE tight(n VARCHAR(10)) STRICT;",)
    expected_errors = {
        1: (sqlite3.OperationalError, 1, "SQLITE_ERROR"),
    }


def report_error(error):
    print("error phase:", phase, file=sys.stderr)
    print("error SQL:", repr(sql), file=sys.stderr)
    print("error class:", type(error).__name__, file=sys.stderr)
    print("error code:", repr(getattr(error, "sqlite_errorcode", None)), file=sys.stderr)
    print("error name:", repr(getattr(error, "sqlite_errorname", None)), file=sys.stderr)
    print("error message:", repr(str(error)), file=sys.stderr)
    print("columns: unavailable (operation failed)", file=sys.stderr)
    print("rows: not fetched (operation failed)", file=sys.stderr)


status = 0
connection = None
sql = None
phase = "connection"
try:
    connection = sqlite3.connect(":memory:")
    phase = "host transaction configuration"
    connection.isolation_level = None
    for number, sql in enumerate(statements, 1):
        expected_error = expected_errors.get(number)
        phase = f"statement {number}: execute (includes prepare)"
        print(f"SQL {number}:", sql)
        print("phase:", phase, flush=True)
        try:
            cursor = connection.execute(sql)
        except sqlite3.Error as error:
            if not (
                expected_error is not None
                and type(error) is expected_error[0]
                and getattr(error, "sqlite_errorcode", None) == expected_error[1]
                and (
                    getattr(error, "sqlite_errorname", None) == expected_error[2]
                    # Some Python bindings omit this newer extended-code name.
                    or (case == "strict" and number == 4
                        and getattr(error, "sqlite_errorname", None) == "unknown")
                )
            ):
                raise
            # Position/metadata match is not independent diagnostic classification.
            print("error position: expected metadata matched; driver must verify category", file=sys.stderr)
            report_error(error)
            status = 1
            continue
        if expected_error is not None:
            print("unexpected success: expected-error statement; stopping", file=sys.stderr)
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
