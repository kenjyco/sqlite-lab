"""Goal 029: owned-file HOST-BINDING FALLBACK; source review before execution."""

import os
from pathlib import Path
import stat
import sys

try:
    import sqlite3
except ImportError as error:
    print("sqlite3 import gate:", str(error), file=sys.stderr)
    sys.exit(2)

if len(sys.argv) != 2 or sys.argv[1] not in ("runtime", "experiment"):
    print("usage: lesson.py runtime|experiment", file=sys.stderr)
    sys.exit(2)

print("HOST-BINDING FALLBACK", flush=True)
if sys.argv[1] == "runtime":
    # Imported metadata only: no filesystem preflight, connection or SQL.
    print("Python:", sys.version)
    print("linked SQLite:", sqlite3.sqlite_version)
if sys.version_info < (3, 11) or sqlite3.sqlite_version_info < (3, 43, 2):
    print("Requires Python >=3.11 and linked SQLite >=3.43.2", file=sys.stderr)
    sys.exit(2)
if sys.argv[1] == "runtime":
    sys.exit(0)

ROOT = Path.cwd()
DIRECTORY = ROOT / ".scratch" / "g029"
DATABASE = DIRECTORY / "state.db"
NAMES = {"state.db", "state.db-journal", "state.db-wal", "state.db-shm"}
LIMIT = 1024 * 1024
connection = None
cursor = None
phase = "owned-directory preflight"
sql = None
status = 2
preflight_done = False


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def directories():
    # lstat each component, not resolve(): do not silently follow symlinks.
    require(hasattr(os, "getuid") and hasattr(os, "O_NOFOLLOW"),
            "Requires POSIX ownership and O_NOFOLLOW")
    uid = os.getuid()
    for path in reversed((DIRECTORY, *DIRECTORY.parents)):
        info = path.lstat()
        require(stat.S_ISDIR(info.st_mode), f"Not an ordinary directory: {path}")
        require(info.st_uid in (0, uid), f"Unexpected ancestor owner: {path}")
        require(not info.st_mode & 0o002 or
                (info.st_uid == 0 and info.st_mode & stat.S_ISVTX),
                f"Unsafe world-writable ancestor: {path}")
        if path in (ROOT, ROOT / ".scratch", DIRECTORY):
            require(info.st_uid == uid, f"Directory not owned by this user: {path}")
    require(Path(__file__).absolute() == ROOT / "lessons/029/lesson.py",
            "Run this literal lesson path from the clone root")
    space = os.statvfs(DIRECTORY)
    require(space.f_bavail * space.f_frsize >= 10 * LIMIT,
            "Less than 10 MiB available")


def inventory(empty=False, clean=False):
    directories()
    found = set()
    for path in sorted(DIRECTORY.iterdir()):
        require(path.name in NAMES, f"Unexpected artifact: {path.name}")
        info = path.lstat()
        require(stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid()
                and info.st_nlink == 1, f"Unsafe owned file: {path.name}")
        require(info.st_size < LIMIT, f"File reached 1 MiB: {path.name}")
        found.add(path.name)
        print("inventory:", path.name, "bytes:", info.st_size, flush=True)
    if empty:
        require(not found, "Refusing existing database or companions")
    if clean:
        require(found == {"state.db"}, "Expected only state.db after clean closure")
    return found


def open_database(mode):
    global connection, phase
    phase = f"connect mode={mode}"
    directories()
    if mode == "rwc":
        inventory(empty=True)
    else:
        inventory(clean=True)
    # This fixed owned URI is the only database opened. No user path or SQL.
    connection = sqlite3.connect(DATABASE.as_uri() + "?mode=" + mode,
                                 uri=True, timeout=0, isolation_level=None)
    connection.isolation_level = None  # Explicit before the first SQL.


def close_database():
    global connection, cursor
    try:
        if cursor is not None:
            try:
                cursor.close()
            finally:
                cursor = None
    finally:
        if connection is not None:
            try:
                if connection.in_transaction:
                    print("host cleanup: rollback open transaction", flush=True)
                    connection.rollback()
            finally:
                try:
                    connection.close()
                finally:
                    connection = None


def execute(statement, expected=None, positive_integer=False):
    global cursor, phase, sql
    sql = statement
    phase = "execute (includes prepare)"
    print("SQL:", sql, flush=True)
    cursor = connection.cursor()
    try:
        cursor.execute(sql)
        print("columns:", repr(None if cursor.description is None else
                               tuple(item[0] for item in cursor.description)))
        if cursor.description is None:
            print("no result set; no fetch", flush=True)
            require(expected is None and not positive_integer, "Missing result set")
            return None
        phase = "fetchall"
        rows = cursor.fetchall()
        print("rows:", repr(rows), flush=True)
        if positive_integer:
            require(len(rows) == 1 and len(rows[0]) == 1
                    and type(rows[0][0]) is int and rows[0][0] > 0,
                    "Expected one positive integer")
        else:
            require(rows == expected, "Unexpected rows")
        return rows
    finally:
        cursor.close()
        cursor = None


def report_error(error):
    print("error phase:", phase, file=sys.stderr)
    print("error SQL:", repr(sql), file=sys.stderr)
    print("error class:", type(error).__name__, file=sys.stderr)
    print("error code:", repr(getattr(error, "sqlite_errorcode", None)), file=sys.stderr)
    print("error name:", repr(getattr(error, "sqlite_errorname", None)), file=sys.stderr)
    print("error message:", repr(str(error)), file=sys.stderr)


try:
    directories()
    inventory(empty=True)
    preflight_done = True
    print("Preflight cannot prove filesystem locality/locking or exclusive use; "
          "operator must establish those before invocation.", flush=True)

    try:
        open_database("rwc")
        execute("PRAGMA journal_mode=DELETE;", [("delete",)])
        execute("PRAGMA synchronous=FULL;")
        # Readbacks verify the requested configuration, not just assignment success.
        execute("PRAGMA journal_mode;", [("delete",)])
        execute("PRAGMA synchronous;", [(2,)])
        execute("CREATE TABLE marker(id INTEGER PRIMARY KEY,n INTEGER);")
        execute("BEGIN;")
        execute("INSERT INTO marker VALUES(1,7);")
        execute("COMMIT;")
        require(not connection.in_transaction, "COMMIT left a transaction open")
    finally:
        close_database()
    inventory(clean=True)

    try:
        open_database("ro")
        execute("SELECT id,n FROM marker ORDER BY id;", [(1, 7)])
    finally:
        close_database()
    inventory(clean=True)

    try:
        open_database("rw")
        execute("BEGIN;")
        execute("INSERT INTO marker VALUES(2,9);")
        execute("ROLLBACK;")
        require(not connection.in_transaction, "ROLLBACK left a transaction open")
    finally:
        close_database()
    inventory(clean=True)

    try:
        open_database("ro")
        execute("SELECT id,n FROM marker ORDER BY id;", [(1, 7)])
        page_size = execute("PRAGMA page_size;", positive_integer=True)[0][0]
        page_count = execute("PRAGMA page_count;", positive_integer=True)[0][0]
    finally:
        close_database()
    inventory(clean=True)

    phase = "read first 18 bytes (no SQLite connection)"
    sql = None
    before = DATABASE.lstat()
    fd = os.open(DATABASE, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        actual = os.fstat(fd)
        require((actual.st_dev, actual.st_ino) == (before.st_dev, before.st_ino)
                and stat.S_ISREG(actual.st_mode) and actual.st_uid == os.getuid()
                and actual.st_nlink == 1 and actual.st_size < LIMIT,
                "Unsafe or replaced header file")
        header = os.read(fd, 18)
    finally:
        os.close(fd)
    print("header first18 hex:", header.hex(" "), flush=True)
    require(len(header) == 18 and header[:16] == b"SQLite format 3\x00",
            "Unexpected SQLite header")
    encoded = int.from_bytes(header[16:18], "big")
    decoded = 65536 if encoded == 1 else encoded
    print("header page size:", decoded, "PRAGMA page_size:", page_size,
          "PRAGMA page_count:", page_count, flush=True)
    require(decoded == page_size and page_size in
            (512, 1024, 2048, 4096, 8192, 16384, 32768, 65536),
            "Header/PRAGMA page-size mismatch or invalid size")

    boundary_seen = False
    try:
        open_database("ro")
        try:
            execute("INSERT INTO marker VALUES(3,11);")
        except sqlite3.Error as error:
            report_error(error)
            require(phase == "execute (includes prepare)"
                    and isinstance(error, sqlite3.OperationalError)
                    and getattr(error, "sqlite_errorcode", None) == 8
                    and getattr(error, "sqlite_errorname", None) == "SQLITE_READONLY",
                    "Unexpected boundary error; stopping")
            boundary_seen = True
            print("boundary host observation: expected rejection metadata; "
                  "review actual message independently", flush=True)
        require(boundary_seen, "Unexpected read-only INSERT success; stopping")
    finally:
        close_database()
    inventory(clean=True)
    # Only the expected boundary permits this new, independent connection.
    try:
        open_database("ro")
        execute("SELECT id,n FROM marker ORDER BY id;", [(1, 7)])
    finally:
        close_database()
    inventory(clean=True)
    print("experiment checks complete; independent acceptance and cleanup pending",
          flush=True)
    status = 0
except (sqlite3.Error, OSError, RuntimeError) as error:
    report_error(error)
    print("unexpected failure: stop; no automatic cleanup or retry", file=sys.stderr)
finally:
    try:
        close_database()
    except (sqlite3.Error, OSError, RuntimeError) as error:
        report_error(error)
        status = 2
    if preflight_done:
        try:
            inventory()
        except (OSError, RuntimeError) as error:
            print("final inventory failed:", str(error), file=sys.stderr)
            status = 2

# Host experiment status, not the boundary's CLI status or acceptance verdict.
sys.exit(status)
