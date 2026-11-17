"""Goal 031: fixed two-process HOST-BINDING FALLBACK. Review before running."""

import json
import os
from pathlib import Path
import select
import sqlite3
import stat
import subprocess
import sys
import time


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


require(len(sys.argv) == 2 and sys.argv[1] in ("runtime", "experiment", "A", "B"),
        "usage: lesson.py runtime|experiment (A/B are internal fixed roles)")
if sys.argv[1] == "runtime":
    # Metadata only: no connection or filesystem inspection.
    print("HOST-BINDING FALLBACK; Python:", sys.version)
    print("linked SQLite:", sqlite3.sqlite_version)
require(sys.version_info >= (3, 11) and sqlite3.sqlite_version_info >= (3, 43, 2),
        "Requires Python >=3.11 and linked SQLite >=3.43.2")
if sys.argv[1] == "runtime":
    sys.exit(0)

ROOT = Path.cwd()
SCRIPT = ROOT / "lessons/031/lesson.py"
DIRECTORY = ROOT / ".scratch/g031"
DATABASE = DIRECTORY / "snap.db"
NAMES = {"snap.db", "snap.db-journal", "snap.db-wal", "snap.db-shm"}
LIMIT = 1024 * 1024
END = time.monotonic() + 300
identities = {}


def inventory(empty=False, database_only=False):
    require(Path(__file__).absolute() == SCRIPT,
            "Run literal lessons/031/lesson.py from clone root")
    require(hasattr(os, "O_NOFOLLOW") and hasattr(os, "getuid"), "POSIX required")
    for path in reversed((DIRECTORY, *DIRECTORY.parents)):
        info = path.lstat()
        require(stat.S_ISDIR(info.st_mode) and info.st_uid in (0, os.getuid()),
                f"Unsafe directory/owner: {path}")
        require(not info.st_mode & 0o002 or
                (info.st_uid == 0 and info.st_mode & stat.S_ISVTX),
                f"World-writable ancestor: {path}")
        if path in (ROOT, ROOT / ".scratch", DIRECTORY):
            require(info.st_uid == os.getuid(), f"Not current-user-owned: {path}")
        if path == DIRECTORY:
            require(stat.S_IMODE(info.st_mode) == 0o700, "g031 must have mode 700")
        identity = (info.st_dev, info.st_ino, info.st_uid, info.st_mode)
        require(identities.setdefault(path, identity) == identity,
                f"Directory identity/permissions changed: {path}")
    space = os.statvfs(DIRECTORY)
    require(space.f_bavail * space.f_frsize >= 10 * LIMIT, "Need 10 MiB free")
    found = set()
    for path in sorted(DIRECTORY.iterdir()):
        require(path.name in NAMES, f"Unexpected file: {path}")
        info = path.lstat()
        require(stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid()
                and info.st_nlink == 1 and info.st_size < LIMIT,
                f"Unsafe file or size >=1 MiB: {path}")
        if path == DATABASE:
            identity = (info.st_dev, info.st_ino, info.st_uid, info.st_mode)
            require(identities.setdefault(path, identity) == identity,
                    "Database identity/permissions changed")
        found.add(path.name)
        # stderr is inherited, not a pipe that could fill unnoticed.
        print("inventory:", path.name, "bytes:", info.st_size, file=sys.stderr, flush=True)
    require(not empty or not found, "Refusing existing database/companions")
    require(empty or "snap.db" in found, "Missing owned snap.db")
    require(not database_only or found == {"snap.db"}, "Expected owned snap.db only")


# Each tuple: SQL, expected rows (None means no result set), transaction after,
# expected extended error code (zero means success). Checkpoint rows are validated
# structurally, with no prescribed frame counts. One execute per statement.
STEPS = (
    ("A", "A-snapshot", (("BEGIN;", None, True, 0),
                          ("SELECT n FROM counter;", [[0]], True, 0))),
    ("B", "B-committed", (("BEGIN IMMEDIATE;", None, True, 0),
                           ("UPDATE counter SET n=1;", None, True, 0),
                           ("COMMIT;", None, False, 0),
                           ("SELECT n FROM counter;", [[1]], False, 0))),
    ("A", "A-old", (("SELECT n FROM counter;", [[0]], True, 0),)),
    ("B", "B-checkpoint-tried", (("PRAGMA wal_checkpoint(FULL);", "busy", False, 0),)),
    ("A", "A-promotion-tried", (("UPDATE counter SET n=2;", None, True, 517),)),
    ("A", "A-new", (("ROLLBACK;", None, False, 0),
                     ("BEGIN;", None, True, 0),
                     ("SELECT n FROM counter;", [[1]], True, 0),
                     ("COMMIT;", None, False, 0))),
    ("B", "B-checkpoint-done", (("PRAGMA wal_checkpoint(FULL);", "done", False, 0),)),
    ("A", "A-writer", (("BEGIN IMMEDIATE;", None, True, 0),)),
    ("B", "B-writer-tried", (("BEGIN IMMEDIATE;", None, False, 5),)),
    ("A", "A-released", (("ROLLBACK;", None, False, 0),)),
    ("B", "B-released", (("BEGIN IMMEDIATE;", None, True, 0),
                          ("ROLLBACK;", None, False, 0))),
)


def emit(record):
    print(json.dumps(record, sort_keys=True), flush=True)


def statement(connection, sql, rows=None, transaction=False, error_code=0):
    record = {"sql": sql, "phase": "execute (includes prepare)",
              "columns": None, "rows": None, "error": None}
    cursor = connection.cursor()
    try:
        try:
            cursor.execute(sql)
            record["columns"] = (None if cursor.description is None else
                                 [column[0] for column in cursor.description])
            if cursor.description is not None:
                record["phase"] = "fetchall"
                record["rows"] = [list(row) for row in cursor.fetchall()]
        except sqlite3.Error as error:
            record["error"] = {"class": type(error).__name__,
                               "code": getattr(error, "sqlite_errorcode", None),
                               "name": getattr(error, "sqlite_errorname", None),
                               "message": str(error), "phase": record["phase"]}
        record["in_transaction"] = connection.in_transaction
        emit({"role": sys.argv[1], "pid": os.getpid(), "result": record})
        if error_code:
            error = record["error"]
            name = "SQLITE_BUSY_SNAPSHOT" if error_code == 517 else "SQLITE_BUSY"
            require(error is not None and error["class"] == "OperationalError"
                    and error["code"] == error_code and error["name"] == name
                    and error["phase"] == "execute (includes prepare)"
                    and record["columns"] is None and record["rows"] is None,
                    "Expected execute " + name + ", no row")
        else:
            require(record["error"] is None, "Unexpected SQL error")
            if sql == "PRAGMA wal_checkpoint(FULL);":
                actual = record["rows"]
                require(isinstance(actual, list) and len(actual) == 1
                        and len(actual[0]) == 3
                        and all(type(value) is int and value >= 0 for value in actual[0]),
                        "Expected nonnegative WAL checkpoint tuple")
                busy, log, checkpointed = actual[0]
                require(rows in ("busy", "done") and checkpointed <= log
                        and busy == (1 if rows == "busy" else 0),
                        "Unexpected checkpoint progress/busy indicator")
                require(rows != "done" or log == checkpointed,
                        "Expected complete idle checkpoint")
                expected_columns = ["busy", "log", "checkpointed"]
            else:
                require(record["rows"] == rows, "Unexpected SQL results/mode; park")
                expected_columns = (
                    ["journal_mode"] if sql.startswith("PRAGMA journal_mode") else
                    ["wal_autocheckpoint"] if sql == "PRAGMA wal_autocheckpoint=0;" else
                    ["n"] if sql.startswith("SELECT") else None)
            require(record["columns"] == expected_columns, "Unexpected columns")
        require(connection.in_transaction == transaction, "Unexpected transaction state")
    finally:
        cursor.close()


def close(connection):
    if connection is not None:
        try:
            if connection.in_transaction:
                emit({"role": sys.argv[1], "pid": os.getpid(), "cleanup": "ROLLBACK"})
                connection.rollback()
        finally:
            connection.close()


def read_line(fd, pending, deadline):
    # Never combine readiness with a potentially blocking buffered readline.
    while b"\n" not in pending:
        remaining = deadline - time.monotonic()
        require(remaining > 0, "Protocol deadline")
        ready, _, _ = select.select([fd], [], [], remaining)
        require(ready, "Protocol deadline")
        data = os.read(fd, 4096)
        require(data, "Unexpected protocol EOF")
        pending += data
        require(len(pending) <= 65536, "Protocol line too large")
    line, pending = pending.split(b"\n", 1)
    return line.decode("utf-8"), pending


def child(role):
    connection = None
    pending = b""
    status = 2
    try:
        # WAL/SHM may already exist from the other ready connection.
        inventory()
        connection = sqlite3.connect(DATABASE.as_uri() + "?mode=rw", uri=True,
                                     timeout=0, isolation_level=None)
        statement(connection, "PRAGMA journal_mode;", [["wal"]])
        statement(connection, "PRAGMA wal_autocheckpoint=0;", [[0]])
        emit({"role": role, "pid": os.getpid(), "ack": "session-ready"})
        own_steps = [index for index, step in enumerate(STEPS, 1) if step[0] == role]
        position = 0
        # Only this role's finite steps plus quit; pipe supplies no SQL or paths.
        for _ in range(len(own_steps) + 1):
            command, pending = read_line(0, pending, min(END, time.monotonic() + 60))
            if command == "quit":
                close(connection)
                connection = None
                emit({"role": role, "pid": os.getpid(), "ack": "quit-closed"})
                status = 0
                break
            require(position < len(own_steps) and command == str(own_steps[position]),
                    "Out-of-order fixed step")
            number = own_steps[position]
            inventory()
            for arguments in STEPS[number - 1][2]:
                statement(connection, *arguments)
            emit({"role": role, "pid": os.getpid(), "step": number,
                  "ack": STEPS[number - 1][1]})
            position += 1
    finally:
        close(connection)
    return status


def parent():
    children = {}
    buffers = {}
    connection = None
    status = 2

    def receive(role, ack, deadline, step=None):
        process = children[role]
        # Finite SQL records followed by exactly one acknowledgment.
        expected = (2 if ack == "session-ready" else
                    len(STEPS[step - 1][2]) if step is not None else 0)
        for index in range(6):
            line, buffers[role] = read_line(process.stdout.fileno(), buffers[role], deadline)
            print("child:", line, flush=True)
            record = json.loads(line)
            require(record.get("role") == role and record.get("pid") == process.pid,
                    "Wrong role/PID")
            if "ack" in record:
                require(record["ack"] == ack and record.get("step") == step,
                        "Wrong acknowledgment")
                require(index == expected, "Wrong result count before acknowledgment")
                require(not buffers[role], "Unexpected output after acknowledgment")
                return
            if ack == "quit-closed" and "cleanup" in record:
                require(index == 0 and record["cleanup"] == "ROLLBACK",
                        "Unexpected cleanup record")
                expected = 1
            else:
                require(index < expected and "result" in record, "Unexpected child record")
        raise RuntimeError("Missing acknowledgment")

    try:
        inventory(empty=True)
        # Exclusively reserve a new file; never open a pre-existing database.
        fd = os.open(DATABASE, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        os.close(fd)
        inventory(database_only=True)
        try:
            connection = sqlite3.connect(DATABASE.as_uri() + "?mode=rw", uri=True,
                                         timeout=0, isolation_level=None)
            statement(connection, "PRAGMA journal_mode=WAL;", [["wal"]])
            statement(connection, "CREATE TABLE counter(n INTEGER);")
            statement(connection, "INSERT INTO counter VALUES(0);")
        finally:
            close(connection)
            connection = None
        for role in ("A", "B"):
            inventory()  # Never require database-only between WAL connections.
            children[role] = subprocess.Popen(
                [sys.executable, "-I", "-S", "-B", str(SCRIPT), role],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0)
            buffers[role] = b""
            receive(role, "session-ready", min(END - 10, time.monotonic() + 60))
        require(children["A"].pid != children["B"].pid, "Distinct processes required")
        for number, (role, ack, _) in enumerate(STEPS, 1):
            deadline = min(END - 10, time.monotonic() + 60)
            require(deadline > time.monotonic(), "Total deadline")
            inventory()
            print("dispatch:", number, role, "pid:", children[role].pid, flush=True)
            children[role].stdin.write((str(number) + "\n").encode("ascii"))
            receive(role, ack, deadline, number)
        for role in ("A", "B"):
            children[role].stdin.write(b"quit\n")
            receive(role, "quit-closed", min(END, time.monotonic() + 5))
        for role, process in children.items():
            code = process.wait(timeout=max(0.001, min(5, END - time.monotonic())))
            print("child exit:", role, "pid:", process.pid, "status:", code, flush=True)
            require(code == 0, "Child nonzero exit")
            require(process.stdout.read(1) == b"", "Unexpected trailing child output")
        inventory()
        require(time.monotonic() < END, "Total deadline before independent reopen")
        try:
            connection = sqlite3.connect(DATABASE.as_uri() + "?mode=ro", uri=True,
                                         timeout=0, isolation_level=None)
            statement(connection, "SELECT n FROM counter;", [[1]])
        finally:
            close(connection)
            connection = None
        # A read-only WAL open can create allowed WAL/SHM companions.
        inventory()
        require(time.monotonic() < END, "Total deadline")
        print("Checks complete; independent acceptance and cleanup pending", flush=True)
        status = 0
    except (OSError, RuntimeError, sqlite3.Error, ValueError, subprocess.TimeoutExpired) as error:
        print("STOP:", type(error).__name__, str(error), file=sys.stderr, flush=True)
    finally:
        close(connection)
        # Failure drain only; no SQL retry and no artifact removal.
        for role, process in children.items():
            if process.poll() is None:
                try:
                    process.stdin.write(b"quit\n")
                    receive(role, "quit-closed", min(END, time.monotonic() + 2))
                except (OSError, RuntimeError, ValueError) as error:
                    print("shutdown:", role, str(error), file=sys.stderr, flush=True)
        for role, process in children.items():
            try:
                process.wait(timeout=max(0.001, min(2, END - time.monotonic())))
            except subprocess.TimeoutExpired:
                status = 2
                print("FAILED orderly shutdown; terminate owned child:", role,
                      file=sys.stderr, flush=True)
                try:
                    process.terminate()
                    try:
                        process.wait(timeout=1)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait(timeout=1)
                except (OSError, subprocess.TimeoutExpired) as error:
                    # Drain the other child too; uncertainty blocks all cleanup.
                    print("TERMINATION UNCONFIRMED:", role, str(error),
                          file=sys.stderr, flush=True)
            print("termination:", role, "pid:", process.pid,
                  "status:", process.returncode, flush=True)
            process.stdin.close()
            process.stdout.close()
        try:
            inventory()
        except (OSError, RuntimeError) as error:
            print("final inventory:", str(error), file=sys.stderr)
            status = 2
    return status


if __name__ == "__main__":
    try:
        sys.exit(parent() if sys.argv[1] == "experiment" else child(sys.argv[1]))
    except (OSError, RuntimeError, sqlite3.Error, ValueError) as error:
        print("STOP:", type(error).__name__, str(error), file=sys.stderr, flush=True)
        sys.exit(2)
