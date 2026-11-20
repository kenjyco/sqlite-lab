"""Ordering and filtering two rows: HOST-BINDING FALLBACK; one fresh fixed case per invocation."""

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
    print("usage: lesson.py runtime|baseline|filter|empty|notnull", file=sys.stderr)
    sys.exit(2)

case = sys.argv[1]
if case == "runtime":
    # Import-only gate: no connection and no SQL.
    print("HOST-BINDING FALLBACK")
    print("Python:", sys.version)
    print("linked SQLite:", sqlite3.sqlite_version)
    sys.exit(0)
elif case in ("baseline", "notnull"):
    sql = "SELECT label FROM sample ORDER BY n;"
elif case == "filter":
    sql = "SELECT label FROM sample WHERE n > 1 ORDER BY n;"
elif case == "empty":
    sql = "SELECT label FROM sample WHERE n > 2 ORDER BY n;"
else:
    print("unknown case", file=sys.stderr)
    sys.exit(2)


def report_error(phase, error):
    print("error phase:", phase, file=sys.stderr)
    print("error class:", type(error).__name__, file=sys.stderr)
    print("error code:", repr(error.sqlite_errorcode), file=sys.stderr)
    print("error name:", repr(error.sqlite_errorname), file=sys.stderr)
    print("error message:", repr(str(error)), file=sys.stderr)


print("HOST-BINDING FALLBACK")
status = 0
connection = None
phase = "connection/setup"
try:
    connection = sqlite3.connect(":memory:")
    connection.execute("CREATE TABLE sample(n INTEGER NOT NULL, label TEXT NOT NULL);")
    connection.execute("INSERT INTO sample VALUES (2,'beta'),(1,'alpha');")
    if case == "notnull":
        try:
            connection.execute("INSERT INTO sample VALUES (NULL,'bad');")
        except sqlite3.Error as error:
            report_error("notnull INSERT", error)
            status = 1
        else:
            print("Unexpected success for notnull INSERT", file=sys.stderr)
            status = 2
    # Also observe surviving state after rejection, before closing this connection.
    phase = "surviving-state SELECT" if case == "notnull" else "SELECT"
    cursor = connection.execute(sql)
    print("columns:", repr(tuple(column[0] for column in cursor.description)))
    print("rows:", repr(cursor.fetchall()))
except sqlite3.Error as error:
    report_error(phase, error)
    status = 1
finally:
    if connection is not None:
        connection.close()

# Host-selected status, applied after surviving-state observation and closure.
sys.exit(status)
