"""Goal 042: fixed owned-file backup; source review before execution."""

import os
from pathlib import Path
import stat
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
print("HOST-BINDING FALLBACK", flush=True)
if case == "runtime":
    # Imported metadata only: no path inspection, connection or SQL.
    print("Python:", sys.version)
    print("linked SQLite:", sqlite3.sqlite_version)
if sys.version_info < (3, 11) or sqlite3.sqlite_version_info < (3, 43, 2):
    print("Requires Python >=3.11 and linked SQLite >=3.43.2", file=sys.stderr)
    sys.exit(2)
if case == "runtime":
    sys.exit(0)

ROOT = Path.cwd()
DIRECTORY = ROOT / ".scratch/g042"
SOURCE = DIRECTORY / "source.db"
COPY = DIRECTORY / "copy.db"
MAINS = {"source.db", "copy.db"}
NAMES = {name + suffix for name in MAINS
         for suffix in ("", "-journal", "-wal", "-shm")}
phase = "owned-directory preflight"
sql = None
status = 2


def inventory(expected):
    # Physical cwd cannot prove the lexical route was symlink-free: driver gate.
    uid = os.getuid()
    for path in reversed((DIRECTORY, *DIRECTORY.parents)):
        info = path.lstat()
        if (not stat.S_ISDIR(info.st_mode) or info.st_uid not in (0, uid)
                or (info.st_mode & 0o002 and not
                    (info.st_uid == 0 and info.st_mode & stat.S_ISVTX))):
            raise RuntimeError("Unsafe ancestor directory; stop")
        if path in (ROOT, ROOT / ".scratch", DIRECTORY) and info.st_uid != uid:
            raise RuntimeError("Repository/scratch/goal must be current-user-owned")
    if Path(__file__).absolute() != ROOT / "lessons/042/lesson.py":
        raise RuntimeError("Run the literal lesson path from clone root")
    if stat.S_IMODE(DIRECTORY.lstat().st_mode) != 0o700:
        raise RuntimeError("Goal directory must have been created mode 700")
    found = set()
    for path in sorted(DIRECTORY.iterdir()):
        if path.name not in NAMES:
            raise RuntimeError("Unexpected goal-directory entry; stop")
        info = path.lstat()
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != uid
                or info.st_nlink != 1 or info.st_size >= 1024 * 1024):
            raise RuntimeError("Unsafe owned file: " + path.name)
        found.add(path.name)
        print("inventory:", path.name, "bytes:", info.st_size, flush=True)
    if found != expected:
        raise RuntimeError("Unexpected inventory; do not reuse or clear files")
    # Local filesystem, >=10 MiB, creation history and exclusive use: driver.


def query(connection, statement, expected_columns=None, expected_rows=None):
    global phase, sql
    sql = statement
    cursor = None
    try:
        phase = "cursor creation"
        cursor = connection.cursor()
        phase = "execute (includes prepare and initial step)"
        print("SQL:", sql, flush=True)
        print("phase:", phase, flush=True)
        cursor.execute(sql)
        description = cursor.description
        columns = None if description is None else tuple(c[0] for c in description)
        print("description:", repr(description))
        print("columns:", repr(columns))
        rows = None
        if description is None:
            print("no result set; no fetch", flush=True)
        else:
            phase = "fetchall"
            rows = cursor.fetchall()
            print("rows:", repr(rows), flush=True)
        if columns != expected_columns or rows != expected_rows:
            raise RuntimeError("Unexpected metadata or rows")
        if connection.in_transaction:
            raise RuntimeError("Unexpected active transaction")
    finally:
        if cursor is not None:
            cursor.close()


def readback(path, rows, integrity=False):
    global phase, sql
    inventory(MAINS)
    connection = None
    try:
        sql = None
        phase = "readonly reopen " + path.name
        print("phase:", phase, flush=True)
        connection = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True,
                                     timeout=0, isolation_level=None)
        query(connection, "SELECT id,label FROM tokens ORDER BY id;",
              ("id", "label"), rows)
        if integrity:
            query(connection, "PRAGMA integrity_check;",
                  ("integrity_check",), [("ok",)])
    finally:
        if connection is not None:
            connection.close()
    inventory(MAINS)


def diagnostic(error):
    print("error phase:", phase, file=sys.stderr)
    print("error SQL:", repr(sql), file=sys.stderr)
    print("error class:", type(error).__name__, file=sys.stderr)
    print("error code:", repr(getattr(error, "sqlite_errorcode", None)), file=sys.stderr)
    print("error name:", repr(getattr(error, "sqlite_errorname", None)), file=sys.stderr)
    # OSError filenames can expose a private absolute cwd; report strerror only.
    message = error.strerror if isinstance(error, OSError) else str(error)
    print("error message:", repr(message), file=sys.stderr)


try:
    inventory(set() if case == "baseline" else MAINS)
    if case == "baseline":
        source = destination = None
        steps = []

        def progress(code, remaining, total):
            global phase, sql
            phase = "backup progress callback"
            sql = None
            steps.append((code, remaining, total))
            print("backup progress status/remaining/total:", steps[-1], flush=True)
            if code in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
                raise RuntimeError("Backup BUSY/LOCKED: stop immediately, no retry")
            if code not in (sqlite3.SQLITE_OK, sqlite3.SQLITE_DONE):
                raise RuntimeError("Unexpected backup progress status")
            if len(steps) > 256 or (len(steps) == 256 and code != sqlite3.SQLITE_DONE):
                raise RuntimeError("Backup exhausted finite 256-step bound")

        try:
            phase = "initial absent source open"
            source = sqlite3.connect(SOURCE.as_uri() + "?mode=rwc", uri=True,
                                     timeout=0, isolation_level=None)
            query(source, "PRAGMA journal_mode=DELETE;", ("journal_mode",), [("delete",)])
            query(source, "CREATE TABLE tokens(id INTEGER PRIMARY KEY,label TEXT);")
            query(source, "INSERT INTO tokens VALUES(1,'oak');")
            inventory({"source.db"})
            phase = "initial absent destination open"
            sql = None
            destination = sqlite3.connect(COPY.as_uri() + "?mode=rwc", uri=True,
                                          timeout=0, isolation_level=None)
            inventory(MAINS)
            if source.in_transaction or destination.in_transaction:
                raise RuntimeError("Backup requires no active transaction")
            phase = "source.backup(destination)"
            source.backup(destination, pages=1, progress=progress, sleep=0)
            phase = "backup returned after finish"
            if not steps or steps[-1][0] != sqlite3.SQLITE_DONE:
                raise RuntimeError("Backup returned without observed DONE")
            print("backup returned normally; final callback DONE", flush=True)
        finally:
            try:
                if destination is not None:
                    destination.close()
            finally:
                if source is not None:
                    source.close()
        inventory(MAINS)
        readback(COPY, [(1, "oak")], integrity=True)
        status = 0
    elif case == "variation":
        connection = None
        try:
            phase = "owned source readwrite reopen"
            connection = sqlite3.connect(SOURCE.as_uri() + "?mode=rw", uri=True,
                                         timeout=0, isolation_level=None)
            query(connection, "INSERT INTO tokens VALUES(2,'elm');")
        finally:
            if connection is not None:
                connection.close()
        readback(SOURCE, [(1, "oak"), (2, "elm")])
        readback(COPY, [(1, "oak")])
        status = 0
    else:
        # Inventory rejects any 'missing' entry, including a dangling symlink.
        connection = None
        sql = None
        phase = "destination open missing/copy.db; backup not called"
        print("phase:", phase, flush=True)
        try:
            connection = sqlite3.connect(
                (DIRECTORY / "missing/copy.db").as_uri() + "?mode=rwc",
                uri=True, timeout=0, isolation_level=None)
        except sqlite3.OperationalError as error:
            diagnostic(error)
            if (getattr(error, "sqlite_errorcode", None) != 14
                    or getattr(error, "sqlite_errorname", None) != "SQLITE_CANTOPEN"):
                raise RuntimeError("Expected primary CANTOPEN 14 at destination open")
        else:
            raise RuntimeError("Unexpected destination open; stop without backup")
        finally:
            if connection is not None:
                connection.close()
        inventory(MAINS)
        readback(SOURCE, [(1, "oak"), (2, "elm")])
        readback(COPY, [(1, "oak")])
        status = 1  # Expected caught open failure plus successful preservation checks.
except (sqlite3.Error, RuntimeError, OSError) as error:
    diagnostic(error)
    print("unexpected failure/gate; stop and preserve artifacts", file=sys.stderr)
    status = 2

# No directory creation or deletion, retries, sleep, CLI or raw file copying.
sys.exit(status)
