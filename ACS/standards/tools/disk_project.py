"""Provide the local project marker and locks shared by ACS disk tools."""

import json
import os
import shutil
import time
from contextlib import contextmanager
from errno import EEXIST, ENOTEMPTY
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from threading import Event, Thread

MARKER = Path("standards/ACS_PROJECT.json")
RUNTIME = Path("standards/.acs-runtime")
LEASE_SECONDS = 8


class LockBusy(Exception):
    """Indicate that another process owns the project lock."""


def _release(owner: Path) -> None:
    """Release only this token, leaving a new owner's directory alone."""
    try:
        owner.unlink()
        owner.parent.rmdir()
    except FileNotFoundError:
        return
    except OSError as error:
        if error.errno not in (EEXIST, ENOTEMPTY):
            raise


def _remove_expired(lock: Path) -> bool:
    """Recover a lock left by a process whose heartbeat has expired."""
    try:
        owners = list(lock.iterdir())
        if not owners:
            lock.rmdir()
            return True
        owner, = owners
        if time.time() - owner.stat().st_mtime > LEASE_SECONDS:
            _release(owner)
            return True
    except FileNotFoundError:
        return True
    except OSError as error:
        if error.errno not in (EEXIST, ENOTEMPTY):
            raise
    return False


def _renew(owner: Path, done: Event) -> None:
    """Refresh the live token without recreating it after a takeover."""
    while not done.wait(1):
        try:
            os.utime(owner)
        except FileNotFoundError:
            return


@contextmanager
def project_lock(root: Path, name: str, timeout: float = 5):
    """Reserve a nonempty directory atomically on native Windows, WSL or Unix."""
    directory = root / RUNTIME
    directory.mkdir(parents=True, exist_ok=True)
    lock = directory / (name + ".lock")
    with TemporaryDirectory(dir=directory, prefix=".claim-") as claim:
        candidate = Path(claim)
        token = candidate.name
        deadline = time.monotonic() + timeout
        while True:
            # Publish the token together with its directory. Another live claim is nonempty.
            (candidate / token).touch()
            try:
                candidate.rename(lock)
                break
            except OSError as error:
                if error.errno not in (EEXIST, ENOTEMPTY):
                    raise
            if _remove_expired(lock):
                continue
            if time.monotonic() >= deadline:
                raise LockBusy(name)
            time.sleep(0.05)
    owner = lock / token
    done = Event()
    heartbeat = Thread(target=_renew, args=(owner, done), daemon=True)
    heartbeat.start()
    try:
        yield owner
    finally:
        done.set()
        heartbeat.join()
        _release(owner)


def lock_held(root: Path, name: str) -> bool:
    """Check for a live owner without creating a claim to probe the lock."""
    lock = root / RUNTIME / (name + ".lock")
    return lock.is_dir() and not _remove_expired(lock)


def read_marker(root: Path) -> dict:
    """Read the target project's generated settings and latest measurements."""
    marker = json.loads((root / MARKER).read_bytes())
    if not isinstance(marker, dict):
        raise ValueError("ACS_PROJECT.json must contain a JSON object.")
    return marker


def replace_file(path: Path, content: bytes, *, original: bytes | None = None) -> bool:
    """Replace the file atomically, optionally rejecting intervening edits."""
    with NamedTemporaryFile(dir=path.parent, prefix=".acs-", delete=False) as stream:
        temporary = Path(stream.name)
    try:
        temporary.write_bytes(content)
        if path.exists():
            shutil.copymode(path, temporary)
        if original is not None and path.read_bytes() != original:
            return False
        os.replace(temporary, path)
        return True
    finally:
        temporary.unlink(missing_ok=True)


def write_marker(root: Path, marker: dict) -> None:
    """Write complete JSON so readers never see a partial measurement."""
    content = json.dumps(marker, ensure_ascii=False, indent=4, allow_nan=False) + "\n"
    replace_file(root / MARKER, content.encode("utf-8"))
