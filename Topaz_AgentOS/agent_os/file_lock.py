"""
Portable file locking — works on Windows, Linux, and Mac.

Takes an exclusive operating-system lock on a `.lock` sidecar file:
fcntl.flock on Linux and Mac, msvcrt.locking on Windows.

Design:
- The operating system owns the lock, so it is released as soon as the holder
  exits or crashes. There is no stale lock to detect and no PID to check.
- What is inside the .lock file does not matter. An empty file, or one left
  behind by a crash or by an older version, is simply locked again.
- The .lock file stays on disk after release. Do not delete it while anything
  may be using it: a process holding the old file and a process locking a new
  one would both be let in.
- Exponential backoff reduces CPU spin under high contention

Usage:
    from .file_lock import portable_lock

    with portable_lock(path):
        with open(path, "a", encoding="utf-8") as f:
            f.write(...)
            f.flush()
"""

import os
import pathlib
import time
from contextlib import contextmanager

try:
    import fcntl
except ImportError:  # Windows
    fcntl = None
    import msvcrt

_DEFAULT_TIMEOUT = 10    # seconds before raising TimeoutError
_INITIAL_WAIT    = 0.02  # 20ms starting retry interval
_MAX_WAIT        = 0.20  # 200ms max retry interval (exponential backoff cap)


def _try_lock(fd: int) -> bool:
    """Try to lock the open file without waiting. False if someone else holds it."""
    try:
        if fcntl is not None:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        else:
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        return True
    except (BlockingIOError, PermissionError):
        return False


def _unlock(fd: int) -> None:
    """Release the lock taken by _try_lock."""
    if fcntl is not None:
        fcntl.flock(fd, fcntl.LOCK_UN)
    else:
        msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)


@contextmanager
def portable_lock(path, timeout: float = _DEFAULT_TIMEOUT):
    """
    Acquire an exclusive lock on `path` before entering the block.
    Releases automatically on exit (even on exception or KeyboardInterrupt).

    Behaviour:
    - Opens `path.lock`, creating it if needed, and locks it
    - If someone else holds the lock: waits and retries
      (exponential backoff: 20ms → 40ms → … → 200ms)
    - Raises TimeoutError after `timeout` seconds
    - Not re-entrant: taking the same lock twice in one thread times out
    """
    lock_path = pathlib.Path(str(path) + ".lock")
    deadline  = time.monotonic() + timeout
    wait      = _INITIAL_WAIT

    # Opened for writing because NFS refuses an exclusive lock on a file opened read-only.
    fd = os.open(str(lock_path), os.O_CREAT | os.O_RDWR, 0o666)
    try:
        while not _try_lock(fd):
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError(
                    f"portable_lock: could not acquire lock on {path} after {timeout}s. "
                    f"Another process or thread is holding {lock_path}"
                )
            time.sleep(min(wait, remaining))
            wait = min(wait * 2, _MAX_WAIT)
        try:
            yield
        finally:
            _unlock(fd)
    finally:
        os.close(fd)
