"""Goal 023: HOST-BINDING FALLBACK; trigger side effects and rejection."""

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

statements = (
    "PRAGMA recursive_triggers=OFF;",
    "CREATE TABLE gauge(id INTEGER PRIMARY KEY,n INTEGER);",
    "CREATE TABLE changes(id INTEGER,old_n INTEGER,new_n INTEGER);",
    "INSERT INTO gauge VALUES(1,2);",
    "CREATE TRIGGER log_gauge AFTER UPDATE ON gauge BEGIN\n"
    " INSERT INTO changes VALUES(NEW.id,OLD.n,NEW.n);\n"
    "END;",
    "CREATE TRIGGER guard_gauge BEFORE UPDATE ON gauge WHEN NEW.n<0 BEGIN\n"
    " SELECT RAISE(ABORT,'negative gauge');\n"
    "END;",
)
if case == "baseline":
    statements += (
        "UPDATE gauge SET n=3 WHERE id=1;",
        "SELECT id,n FROM gauge ORDER BY id;",
        "SELECT id,old_n,new_n FROM changes ORDER BY id;",
    )
elif case == "variation":
    statements += (
        "UPDATE gauge SET n=4 WHERE id=1;",
        "SELECT id,n FROM gauge ORDER BY id;",
        "SELECT id,old_n,new_n FROM changes ORDER BY id;",
    )
else:
    statements += (
        "UPDATE gauge SET n=-1 WHERE id=1;",
        "SELECT id,n FROM gauge ORDER BY id;",
        "SELECT count(*) FROM changes;",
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
        expected_error = case == "boundary" and number == 7
        phase = f"statement {number}: execute (includes prepare)"
        print("SQL:", sql)
        print("phase:", phase, flush=True)
        try:
            # Each complete CREATE TRIGGER is one statement, internal semicolons included.
            cursor = connection.execute(sql)
        except sqlite3.Error as error:
            if not (
                expected_error
                and isinstance(error, sqlite3.IntegrityError)
                and getattr(error, "sqlite_errorcode", None) == 1811
                and getattr(error, "sqlite_errorname", None) == "SQLITE_CONSTRAINT_TRIGGER"
            ):
                raise
            print("error position: expected trigger rejection; continuing same connection", file=sys.stderr)
            report_error(error)
            status = 1
            continue
        if expected_error:
            print("unexpected success: expected-error statement; stopping", file=sys.stderr)
            status = 2
            break
        if cursor.description is None:
            print("success: PRAGMA set/DDL/DML; no result set")
            print("columns: None")
            print("rows: not fetched (no result set)")
        else:
            print("columns:", repr(tuple(column[0] for column in cursor.description)))
            phase = f"statement {number}: fetchall"
            print("phase:", phase, flush=True)
            rows = cursor.fetchall()
            print("rows:", repr(rows))
except sqlite3.Error as error:
    print("error position: unexpected failure; stopping", file=sys.stderr)
    report_error(error)
    status = 1
finally:
    if connection is not None:
        connection.close()

# Explicit host policy, not an SQLite CLI exit status.
sys.exit(status)
