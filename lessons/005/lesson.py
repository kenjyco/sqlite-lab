"""Scalar functions and fixed date inputs: HOST-BINDING FALLBACK; fixed scalar functions and date inputs."""

import sys

try:
    import sqlite3
except ImportError as error:
    print("sqlite3 import gate:", str(error), file=sys.stderr)
    sys.exit(2)

if len(sys.argv) != 2:
    print("usage: lesson.py runtime|baseline|variation|boundary", file=sys.stderr)
    sys.exit(2)

case = sys.argv[1]
if case not in ("runtime", "baseline", "variation", "boundary"):
    print("unknown case", file=sys.stderr)
    sys.exit(2)

print("HOST-BINDING FALLBACK")
if case == "runtime":
    # Import/version reporting only: no connection or SQL.
    print("Python:", sys.version)
    print("linked SQLite:", sqlite3.sqlite_version)

if sys.version_info < (3, 11) or sqlite3.sqlite_version_info < (3, 43, 2):
    print("Requires Python >=3.11 and linked SQLite >=3.43.2", file=sys.stderr)
    sys.exit(2)

if case == "runtime":
    sys.exit(0)
elif case == "baseline":
    statements = (
        "SELECT length('map'), substr('planet',2,3), lower('ABC');",
        "SELECT date('2020-02-28','+1 day'), typeof(date('2020-02-28'));",
    )
elif case == "variation":
    statements = (
        "SELECT date('2020-02-28','+2 days'), strftime('%Y','2020-02-28');",
    )
else:
    statements = (
        "SELECT date('not-a-date');",
        "SELECT missing_scalar(1);",
    )

status = 0
connection = None
phase = "connection"
sql = None
try:
    connection = sqlite3.connect(":memory:")
    for number, sql in enumerate(statements, 1):
        phase = f"statement {number}: execute (includes prepare)"
        print("statement:", number)
        print("SQL:", sql, flush=True)
        cursor = connection.execute(sql)
        print("columns:", repr(tuple(column[0] for column in cursor.description)))
        phase = f"statement {number}: fetchall"
        print("rows:", repr(cursor.fetchall()))
        if case == "boundary" and number == 2:
            print("Unexpected success for SELECT missing_scalar(1);", file=sys.stderr)
            status = 2
except sqlite3.Error as error:
    print("error phase:", phase, file=sys.stderr)
    print("error SQL:", repr(sql), file=sys.stderr)
    print("error class:", type(error).__name__, file=sys.stderr)
    print("error code:", repr(error.sqlite_errorcode), file=sys.stderr)
    print("error name:", repr(error.sqlite_errorname), file=sys.stderr)
    print("error message:", repr(str(error)), file=sys.stderr)
    status = 1
finally:
    if connection is not None:
        connection.close()

# Host policy, not an engine/CLI status; applied only after closure.
sys.exit(status)
