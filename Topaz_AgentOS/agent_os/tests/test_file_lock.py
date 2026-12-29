"""Tests for portable_lock.

The same lock lives in three places (agent_os, iaf_agent_skills, and the
standalone fallback in the Studio's shared/file_utils.py), so every test runs
against all three.
"""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SOURCES = {
    "agent_os": ROOT / "agent_os" / "file_lock.py",
    "skills": ROOT / "IAF-Agent-Skills" / "iaf_agent_skills" / "file_lock.py",
    "studio_fallback": ROOT / "IAF-Agent-Studio" / "shared" / "file_utils.py",
}


def load_lock(name: str):
    """Load one copy of portable_lock from its file, without importing its package."""
    # Makes `from iaf_agent_skills.file_lock import ...` fail, so that the Studio
    # module uses its own fallback.
    sys.modules["iaf_agent_skills"] = None
    try:
        spec = importlib.util.spec_from_file_location(f"lock_{name}", SOURCES[name])
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.portable_lock
    finally:
        del sys.modules["iaf_agent_skills"]


HOLD = """
import os, sys, time
sys.path.insert(0, sys.argv[1])
from test_file_lock import load_lock
if sys.argv[4]:
    os.getpid = lambda: int(sys.argv[4])
with load_lock(sys.argv[2])(sys.argv[3]):
    print("locked", flush=True)
    time.sleep(60)
"""

RACE = """
import os, random, sys, time
sys.path.insert(0, sys.argv[1])
from test_file_lock import load_lock
lock, folder, rounds = load_lock(sys.argv[2]), sys.argv[3], int(sys.argv[4])
print("ready", flush=True)
start, entered = float(sys.stdin.readline()), 0
for i in range(rounds):
    # Arrive a few milliseconds apart, so that some find the leftover lock just removed.
    time.sleep(max(0, start + i * 0.12 + random.random() * 0.003 - time.time()))
    target = os.path.join(folder, f"{i}.yaml")
    try:
        with lock(target, timeout=0.06):
            entered += 1
            try:
                os.close(os.open(target + ".inside", os.O_CREAT | os.O_EXCL))
            except FileExistsError:
                print("two holders", flush=True)
                continue
            time.sleep(0.03)
            os.unlink(target + ".inside")
    except TimeoutError:
        pass
print("entered", entered, flush=True)
"""


def spawn(code: str, *args) -> subprocess.Popen:
    return subprocess.Popen(
        [sys.executable, "-c", code, str(Path(__file__).parent), *map(str, args)],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
    )


def hold(name: str, target: Path, reported_pid: int | str = "") -> subprocess.Popen:
    """Start a process that holds the lock, and return once it has it."""
    proc = spawn(HOLD, name, target, reported_pid)
    assert proc.stdout.readline().strip() == "locked"
    return proc


@pytest.fixture(params=SOURCES)
def name(request):
    if request.param == "studio_fallback":
        pytest.importorskip("yaml")
    return request.param


@pytest.fixture
def dead_pid() -> int:
    proc = subprocess.Popen([sys.executable, "-c", ""])
    proc.wait()
    return proc.pid


@pytest.mark.parametrize("content", ["", "12", "not a pid", "own pid"])
def test_leftover_lock_file_does_not_block(name, tmp_path, content):
    """A crash can leave an empty or cut-short file, or a PID that is in use again."""
    target = tmp_path / "a.yaml"
    Path(f"{target}.lock").write_text(str(os.getpid()) if content == "own pid" else content)
    with load_lock(name)(target, timeout=1):
        pass


def test_lock_is_free_after_holder_is_killed(name, tmp_path):
    target = tmp_path / "a.yaml"
    proc = hold(name, target)
    proc.kill()
    proc.wait()
    with load_lock(name)(target, timeout=5):
        pass


def test_running_holder_keeps_lock_when_its_pid_is_not_visible(name, tmp_path, dead_pid):
    """Two containers, or two servers, share the folder but not their process IDs."""
    target = tmp_path / "a.yaml"
    proc = hold(name, target, reported_pid=dead_pid)
    try:
        with pytest.raises(TimeoutError):
            with load_lock(name)(target, timeout=0.5):
                pass
    finally:
        proc.kill()
        proc.wait()


def test_waiting_does_not_harm_or_release_the_holder(name, tmp_path):
    target = tmp_path / "a.yaml"
    proc = hold(name, target)
    try:
        for _ in range(2):
            with pytest.raises(TimeoutError):
                with load_lock(name)(target, timeout=0.3):
                    pass
        assert proc.poll() is None
    finally:
        proc.kill()
        proc.wait()


def test_one_holder_at_a_time_after_a_crash(name, tmp_path, dead_pid):
    """Many processes find the same leftover lock at the same moment."""
    rounds = 40
    for i in range(rounds):
        (tmp_path / f"{i}.yaml.lock").write_text(str(dead_pid))
    procs = [spawn(RACE, name, tmp_path, rounds) for _ in range(6)]
    for proc in procs:
        assert proc.stdout.readline().strip() == "ready"
    start = time.time() + 0.2
    for proc in procs:
        proc.stdin.write(f"{start}\n")
        proc.stdin.flush()
    outputs = [proc.communicate(timeout=60)[0] for proc in procs]
    assert "two holders" not in "".join(outputs)
    assert sum(int(out.split()[-1]) for out in outputs) >= rounds


def test_threads_exclude_each_other(name, tmp_path):
    lock, target, inside, seen = load_lock(name), tmp_path / "a.yaml", [], []

    def work():
        with lock(target):
            inside.append(1)
            seen.append(len(inside))
            time.sleep(0.01)
            inside.pop()

    threads = [threading.Thread(target=work) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert seen == [1] * 8


def test_lock_is_released_when_the_block_raises(name, tmp_path):
    lock, target = load_lock(name), tmp_path / "a.yaml"
    with pytest.raises(RuntimeError):
        with lock(target):
            raise RuntimeError
    with lock(target, timeout=0.5):
        pass
