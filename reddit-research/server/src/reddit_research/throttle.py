"""Cross-process request throttle.

Every MCP server process and CLI run on the machine shares one lock file and one
timestamp file, so several Claude agents researching at once still hit Reddit
at most once per REDDIT_MIN_INTERVAL seconds in total.
"""
from __future__ import annotations

import os
import time
from pathlib import Path


def state_dir() -> Path:
    base = os.environ.get("REDDIT_RESEARCH_HOME")
    if base:
        d = Path(base)
    elif os.name == "nt":
        d = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "RedditResearch"
    else:
        d = Path.home() / ".cache" / "reddit-research"
    d.mkdir(parents=True, exist_ok=True)
    return d


def min_interval() -> float:
    try:
        return max(1.0, float(os.environ.get("REDDIT_MIN_INTERVAL", "3")))
    except ValueError:
        return 3.0


class _FileLock:
    def __init__(self, path: Path):
        self.path = path
        self.fh = None

    def __enter__(self):
        self.fh = open(self.path, "a+b")
        if os.name == "nt":
            import msvcrt
            while True:
                try:
                    self.fh.seek(0)
                    msvcrt.locking(self.fh.fileno(), msvcrt.LK_LOCK, 1)
                    break
                except OSError:  # LK_LOCK gives up after ~10s; keep waiting
                    continue
        else:
            import fcntl
            fcntl.flock(self.fh.fileno(), fcntl.LOCK_EX)
        return self

    def __exit__(self, *_exc):
        fh = self.fh
        assert fh is not None
        try:
            if os.name == "nt":
                import msvcrt
                fh.seek(0)
                msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
        finally:
            fh.close()


def wait_turn(interval: float | None = None) -> float:
    """Block until this process may send the next request. Returns seconds waited."""
    interval = min_interval() if interval is None else interval
    d = state_dir()
    stamp = d / "last_request"
    with _FileLock(d / "throttle.lock"):
        try:
            last = float(stamp.read_text().strip() or 0)
        except (FileNotFoundError, ValueError):
            last = 0.0
        waited = max(0.0, last + interval - time.time())
        if waited:
            time.sleep(waited)
        stamp.write_text(f"{time.time():.3f}")
    return waited


def push_back(seconds: float) -> None:
    """Delay everyone's next request (used after a 429)."""
    d = state_dir()
    with _FileLock(d / "throttle.lock"):
        (d / "last_request").write_text(f"{time.time() + seconds:.3f}")
