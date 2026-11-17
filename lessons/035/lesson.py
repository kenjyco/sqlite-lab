"""Goal 035: HOST-BINDING FALLBACK; JSON text and SQL values."""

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
    # Imported metadata only; no connection or SQL.
    print("Python:", sys.version)
    print("linked SQLite:", sqlite3.sqlite_version)
if sys.version_info < (3, 11) or sqlite3.sqlite_version_info < (3, 43, 2):
    print("Requires Python >=3.11 and linked SQLite >=3.43.2", file=sys.stderr)
    sys.exit(2)
if case == "runtime":
    sys.exit(0)

if case == "baseline":
    statements = (
        "SELECT json_valid('{\"n\":1}');",
        "SELECT json_extract('{\"n\":1}','$.n'),typeof(json_extract('{\"n\":1}','$.n'));",
    )
    expected_rows = ([(1,)], [(1, "integer")])
elif case == "variation":
    statements = (
        "SELECT '{\"n\":2}' -> '$.n', typeof('{\"n\":2}' -> '$.n'), '{\"n\":2}' ->> '$.n', typeof('{\"n\":2}' ->> '$.n');",
        "SELECT key,value FROM json_each('[4,7]') ORDER BY CAST(key AS INTEGER);",
    )
    expected_rows = ([("2", "text", 2, "integer")], [(0, 4), (1, 7)])
else:
    statements = (
        "SELECT json_extract('{\"n\":null}','$.n'),json_extract('{}','$.n'),json_valid('bad');",
        "SELECT json_extract('bad','$.n');",
    )
    expected_rows = ([(None, None, 0)],)
    print("expected boundary: statement 2 execute (includes prepare and initial step); "
          "OperationalError / 1 / SQLITE_ERROR; malformed JSON evaluation; "
          "no fetch or later SQL")

status = 0
connection = None
sql = None
phase = "connection"
try:
    connection = sqlite3.connect(":memory:")
    phase = "host transaction configuration"
    connection.isolation_level = None
    for number, sql in enumerate(statements, 1):
        cursor = None
        phase = f"statement {number}: cursor creation"
        try:
            cursor = connection.cursor()
            print("SQL:", sql)
            phase = f"statement {number}: execute (includes prepare and initial step)"
            print("phase:", phase, flush=True)
            cursor.execute(sql)
            columns = (None if cursor.description is None else
                       tuple(column[0] for column in cursor.description))
            print("columns:", repr(columns))
            if case == "boundary" and number == 2:
                print("rows: not fetched (unexpected boundary success)")
                print("unexpected boundary success; stopping", file=sys.stderr)
                status = 2
                break
            if columns is None:
                print("no result set; no fetch")
                print("missing result metadata; stopping", file=sys.stderr)
                status = 2
                break
            phase = f"statement {number}: fetchall"
            print("phase:", phase, flush=True)
            rows = cursor.fetchall()
            print("rows:", repr(rows))
            valid = rows == expected_rows[number - 1]
            if case == "variation" and number == 2:
                valid = valid and columns == ("key", "value")
            if not valid:
                print("unexpected result or metadata; stopping", file=sys.stderr)
                status = 2
                break
            if case == "baseline" and number == 1:
                print("JSON capability gate: passed (json_valid returned [(1,)])")
        except sqlite3.Error as error:
            expected = (
                case == "boundary" and number == 2
                and phase == "statement 2: execute (includes prepare and initial step)"
                and isinstance(error, sqlite3.OperationalError)
                and getattr(error, "sqlite_errorcode", None) == 1
                and getattr(error, "sqlite_errorname", None) == "SQLITE_ERROR"
                and "malformed json" in str(error).lower()
            )
            print("error phase:", phase, file=sys.stderr)
            print("error SQL:", repr(sql), file=sys.stderr)
            print("error class:", type(error).__name__, file=sys.stderr)
            print("error code:", repr(getattr(error, "sqlite_errorcode", None)), file=sys.stderr)
            print("error name:", repr(getattr(error, "sqlite_errorname", None)), file=sys.stderr)
            print("error message:", repr(str(error)), file=sys.stderr)
            if (case == "baseline" and number == 1
                    and "no such function" in str(error).lower()
                    and "json_valid" in str(error).lower()):
                print("JSON unavailable: park conditional branch; do not install", file=sys.stderr)
            else:
                print("expected boundary rejection; stopping" if expected else
                      "unexpected failure; stopping", file=sys.stderr)
            status = 1 if expected else 2
            break
        finally:
            if cursor is not None:
                cursor.close()
except sqlite3.Error as error:
    print("error phase:", phase, file=sys.stderr)
    print("error SQL:", repr(sql), file=sys.stderr)
    print("error class:", type(error).__name__, file=sys.stderr)
    print("error code:", repr(getattr(error, "sqlite_errorcode", None)), file=sys.stderr)
    print("error name:", repr(getattr(error, "sqlite_errorname", None)), file=sys.stderr)
    print("error message:", repr(str(error)), file=sys.stderr)
    status = 2
finally:
    if connection is not None:
        connection.close()

# Host policy, not CLI status or independent acceptance of diagnostic meaning.
sys.exit(status)
