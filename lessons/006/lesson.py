"""Goal 006: HOST-BINDING FALLBACK; storage classes and column affinity."""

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
        "SELECT typeof(NULL),typeof(3),typeof(3.5),typeof('3'),typeof(x'33');",
        "CREATE TABLE jars(id INTEGER, n INTEGER, t TEXT, b BLOB);",
        "INSERT INTO jars VALUES(1,'003','003',x'303033');",
        "SELECT n,typeof(n),t,typeof(t),hex(b),typeof(b) FROM jars ORDER BY id;",
    )
elif case == "variation":
    statements = (
        "CREATE TABLE jars(id INTEGER, n INTEGER, t TEXT, b BLOB);",
        "INSERT INTO jars VALUES(1,'003','003',x'303033');",
        "INSERT INTO jars VALUES(2,'x','x','x');",
        "SELECT n,typeof(n),typeof(b) FROM jars WHERE id=2;",
    )
else:
    statements = (
        "CREATE TABLE odd(a FLOATING POINT, b STRING);",
        "INSERT INTO odd VALUES('003','003');",
        "SELECT typeof(a),typeof(b) FROM odd;",
    )

status = 0
connection = None
phase = "connection"
sql = None
try:
    connection = sqlite3.connect(":memory:")
    phase = "host transaction configuration"
    # No implicit host BEGIN: native SQLite controls transactions.
    connection.isolation_level = None
    for number, sql in enumerate(statements, 1):
        phase = f"statement {number}: execute (includes prepare)"
        print("statement:", number)
        print("SQL:", sql, flush=True)
        cursor = connection.execute(sql)
        if cursor.description is not None:
            print("columns:", repr(tuple(column[0] for column in cursor.description)))
            phase = f"statement {number}: fetchall"
            print("rows:", repr(cursor.fetchall()))
        else:
            print("success: no result columns (DDL/DML)")
except sqlite3.Error as error:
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

# Host policy, not an engine/CLI status; applied only after closure.
sys.exit(status)
