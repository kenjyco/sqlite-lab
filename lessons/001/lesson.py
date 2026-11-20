"""One SQLite expression and its result: HOST-BINDING FALLBACK; run one fixed case per invocation."""

import sqlite3
import sys

if sys.version_info < (3, 11) or sqlite3.sqlite_version_info < (3, 43, 2):
    print("Requires Python >=3.11 and linked SQLite >=3.43.2", file=sys.stderr)
    sys.exit(2)

if len(sys.argv) != 2:
    print("usage: lesson.py runtime|baseline|variation|malformed", file=sys.stderr)
    sys.exit(2)

case = sys.argv[1]
if case == "runtime":
    # Import-only gate: no connection and no SQL.
    print("HOST-BINDING FALLBACK")
    print("Python:", sys.version)
    print("linked SQLite:", sqlite3.sqlite_version)
    sys.exit(0)
elif case == "baseline":
    sql = "SELECT 1 AS answer;"
elif case == "variation":
    sql = "SELECT 1 + 1 AS answer;"
elif case == "malformed":
    sql = "SELEC 1 AS answer;"
else:
    print("unknown case", file=sys.stderr)
    sys.exit(2)

print("HOST-BINDING FALLBACK")
status = 0
connection = sqlite3.connect(":memory:")
try:
    cursor = connection.execute(sql)
    print("columns:", repr(tuple(column[0] for column in cursor.description)))
    print("rows:", repr(cursor.fetchall()))
    if case == "malformed":
        print("Unexpected success for malformed case", file=sys.stderr)
        status = 2
except sqlite3.Error as error:
    print("error class:", type(error).__name__, file=sys.stderr)
    print("error code:", repr(error.sqlite_errorcode), file=sys.stderr)
    print("error name:", repr(error.sqlite_errorname), file=sys.stderr)
    print("error message:", repr(str(error)), file=sys.stderr)
    status = 1
finally:
    connection.close()

# Process status is a host policy, applied only after connection closure.
sys.exit(status)
