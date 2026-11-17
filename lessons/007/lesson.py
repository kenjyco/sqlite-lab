"""Goal 007: HOST-BINDING FALLBACK; comparison affinity and collations."""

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
        "CREATE TABLE measures(n INTEGER);",
        "INSERT INTO measures VALUES(3);",
        "SELECT n='3', +n='3', 3='3' FROM measures;",
    )
elif case == "variation":
    statements = (
        "SELECT 'a'='A' COLLATE BINARY, 'a'='A' COLLATE NOCASE;",
        "SELECT 'æ'='Æ' COLLATE NOCASE, typeof(x'61'), typeof('a');",
    )
else:
    statements = (
        "SELECT 'a' = 'a' COLLATE absent_collation;",
    )

status = 0
connection = None
phase = "connection"
sql = None
try:
    connection = sqlite3.connect(":memory:")
    phase = "host transaction configuration"
    # Disable implicit host BEGIN before the first SQL statement.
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
    if case == "boundary":
        print("unexpected boundary success: absent_collation did not fail", file=sys.stderr)
        status = 2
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
