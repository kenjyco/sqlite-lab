"""Arithmetic and explicit conversion: HOST-BINDING FALLBACK; one fixed case per fresh invocation."""

import sys

try:
    import sqlite3
except ImportError as error:
    print("sqlite3 import gate:", str(error), file=sys.stderr)
    sys.exit(2)

if sys.version_info < (3, 11) or sqlite3.sqlite_version_info < (3, 43, 2):
    print("Requires Python >=3.11 and linked SQLite >=3.43.2", file=sys.stderr)
    sys.exit(2)

if len(sys.argv) != 2:
    print("usage: lesson.py runtime|baseline|variation|boundary", file=sys.stderr)
    sys.exit(2)

case = sys.argv[1]
if case == "runtime":
    # Import/version reporting only: no connection or SQL.
    print("HOST-BINDING FALLBACK")
    print("Python:", sys.version)
    print("linked SQLite:", sqlite3.sqlite_version)
    sys.exit(0)
elif case == "baseline":
    statements = ("SELECT 5/2, typeof(5/2), CAST('12x' AS INTEGER);",)
elif case == "variation":
    statements = ("SELECT 5/2.0, typeof(5/2.0), typeof(9223372036854775807+1);",)
elif case == "boundary":
    statements = (
        "SELECT 1/0, CAST('x' AS INTEGER);",
        "SELECT abs(-9223372036854775808);",
    )
else:
    print("unknown case", file=sys.stderr)
    sys.exit(2)

print("HOST-BINDING FALLBACK")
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
            print("Unexpected success for SELECT abs(-9223372036854775808);", file=sys.stderr)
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
