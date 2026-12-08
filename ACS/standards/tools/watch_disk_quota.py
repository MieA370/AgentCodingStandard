"""Run the per-project ACS disk quota listener and manage its lifecycle."""

import argparse
import re
import stat
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from disk_project import RUNTIME, LockBusy, lock_held, project_lock, read_marker, replace_file, write_marker
from scan_disk_space import scan

INTERVAL = 10
BEGIN = b"<!-- BEGIN ACS DISK WARNING -->"
END = b"<!-- END ACS DISK WARNING -->"
TAGS = re.compile(rb"^(?:" + BEGIN + rb"|" + END + rb")\r?$", re.M)
WARNING = re.compile(
    rb"(?P<gap>\r?\n\r?\n)?^" + BEGIN + rb"\r?\n(?:(?!^" + BEGIN + rb").)*?^"
    + END + rb"(?:\r?\n|$)",
    re.M | re.S,
)
MESSAGES = {
    "suggested": b"Workspace disk cleanup is suggested. Notify the user and record the warning.",
    "required": b"Workspace disk cleanup is required. Prioritize cleanup of confirmed regenerable files.",
}
SETTINGS = (
    "DiskQuotaRoot", "DiskQuotaIncludedPaths", "DiskQuotaExcludedPaths", "DiskQuotaLimitBytes",
    "DiskQuotaSuggestedCleanupPercent", "DiskQuotaRequiredCleanupPercent",
)
STOP = RUNTIME / "stop"


def _value(marker: dict, name: str):
    """Read a setting's configured value."""
    return marker[name]["val"]


def _relative_paths(values: list[str]) -> list[Path]:
    """Validate paths relative to the configured measurement root."""
    if not isinstance(values, list) or any(not isinstance(value, str) for value in values):
        raise ValueError("Disk quota paths must be lists of strings.")
    paths = [Path(value) for value in values]
    if any(path.anchor or ".." in path.parts for path in paths):
        raise ValueError("Disk quota paths must stay within their measurement root.")
    return paths


def _configuration(root: Path, marker: dict) -> tuple:
    """Read the workspace scope and ordered quota thresholds."""
    directory, includes, excludes, quota, suggested, required = (
        _value(marker, key) for key in SETTINGS
    )
    if any(type(number) is not int for number in (quota, suggested, required)):
        raise ValueError("The disk quota and cleanup percentages must be integers.")
    if quota <= 0 or not 0 < required < suggested <= 100:
        raise ValueError("The disk quota or cleanup thresholds are invalid.")
    return root / directory, _relative_paths(includes), _relative_paths(excludes), quota, suggested, required


def _within(path: Path, scopes: list[Path]) -> bool:
    """Test whether a relative path belongs to a configured subtree."""
    return any(path.is_relative_to(scope) for scope in scopes)


def _workspace_bytes(root: Path, includes: list[Path], excludes: list[Path]) -> int:
    """Sum logical file sizes within scope without following links or other volumes."""
    if not root.is_dir():
        raise NotADirectoryError(str(root))
    device = root.stat().st_dev
    pending = [Path(".")]
    total = 0
    mount_tag = getattr(stat, "IO_REPARSE_TAG_MOUNT_POINT", -1)
    while pending:
        relative = pending.pop()
        selected = not includes or _within(relative, includes)
        ancestor = any(scope.is_relative_to(relative) for scope in includes)
        if _within(relative, excludes) or not (selected or ancestor):
            continue
        path = root / relative
        try:
            metadata = path.lstat()
            # A directory junction can point outside the measured workspace on Windows.
            if metadata.st_dev != device or getattr(metadata, "st_reparse_tag", 0) == mount_tag:
                continue
            if stat.S_ISDIR(metadata.st_mode):
                pending.extend(child.relative_to(root) for child in path.iterdir())
            elif selected and stat.S_ISREG(metadata.st_mode):
                total += metadata.st_size
        except FileNotFoundError:
            # Builds and atomic replacements can remove entries during a walk.
            if relative == Path("."):
                raise
    return total


def _warning_level(available: int, quota: int, suggested: int, required: int) -> str:
    """Classify remaining bytes at the inclusive percentage boundaries."""
    remaining = available * 100
    if remaining <= quota * required:
        return "required"
    if remaining <= quota * suggested:
        return "suggested"
    return "normal"


def _warning_content(original: bytes, level: str) -> bytes:
    """Return the instructions with only the ACS disk warning section changed."""
    newline = b"\r\n" if b"\r\n" in original else b"\n"

    def remove_warning(match: re.Match) -> bytes:
        """Keep adjacent user text on separate lines if it follows a warning."""
        has_surrounding_text = 0 < match.start() and match.end() < len(original)
        if has_surrounding_text and original[match.start() - 1] != 10:
            return newline
        return b""

    outside = WARNING.sub(remove_warning, original)
    if TAGS.search(outside):
        raise ValueError("The ACS disk warning tags in AGENTS.md are incomplete.")
    if level == "normal":
        return outside
    block = newline.join((BEGIN, MESSAGES[level], END, b""))
    matches = list(WARNING.finditer(original))
    if len(matches) == 1:
        match = matches[0]
        return original[:match.start()] + (match["gap"] or b"") + block + original[match.end():]
    return outside + newline * 2 + block


def _update_warning(root: Path, level: str) -> None:
    """Preserve edits made while the warning was being prepared."""
    instructions = root / "AGENTS.md"
    original = instructions.read_bytes()
    updated = _warning_content(original, level)
    if original != updated and not replace_file(instructions, updated, original=original):
        raise OSError("AGENTS.md changed during the update. Retrying on the next poll.")


def _measure(configuration: tuple, previous_level: str) -> dict:
    """Read disk and workspace figures independently, preserving level on failure."""
    workspace, includes, excludes, quota, suggested, required = configuration
    status = {"checked_at": datetime.now(timezone.utc).isoformat(), "level": previous_level}
    errors = {}
    try:
        workspace = workspace.resolve(strict=True)
        status["workspace_used_bytes"] = _workspace_bytes(workspace, includes, excludes)
    except (OSError, RuntimeError) as error:
        errors["workspace_used_bytes"] = str(error)
    volume = scan(workspace)
    if "error" in volume:
        errors["disk_free_bytes"] = volume["error"]
    else:
        status["disk_free_bytes"] = volume["disk_free_bytes"]
    if "workspace_used_bytes" in status:
        status["disk_quota_remaining_bytes"] = max(0, quota - status["workspace_used_bytes"])
    if not errors:
        available = min(status["disk_quota_remaining_bytes"], status["disk_free_bytes"])
        status["available_bytes"] = available
        status["level"] = _warning_level(available, quota, suggested, required)
    status["errors"] = errors
    return status


def _poll(root: Path, owner: Path | None = None) -> None:
    """Refresh runtime state and reconcile the corresponding AGENTS.md warning."""
    marker = read_marker(root)
    configuration = _configuration(root, marker)
    previous = marker.get("DiskQuotaStatus", {}).get("val", {}).get("level", "unavailable")
    status = _measure(configuration, previous)
    with project_lock(root, "settings"):
        if owner is not None and not owner.is_file():
            return
        latest = read_marker(root)
        if _configuration(root, latest) != configuration:
            return
        if not status["errors"]:
            try:
                _update_warning(root, status["level"])
            except (OSError, ValueError) as error:
                status["errors"]["warning"] = str(error)
        latest["DiskQuotaStatus"] = {"val": status, "description": "Latest local disk quota reading."}
        write_marker(root, latest)


def _worker(root: Path) -> None:
    """Poll serially with one owner per project and release ownership on exit."""
    try:
        with project_lock(root, "listener", timeout=0) as owner:
            while owner.is_file() and not (root / STOP).exists():
                scheduled = time.monotonic() + INTERVAL
                try:
                    _poll(root, owner)
                except (OSError, ValueError, KeyError, TypeError, LockBusy) as error:
                    print(f"ACS disk listener: {error}", file=sys.stderr, flush=True)
                while time.monotonic() < scheduled and not (root / STOP).exists():
                    time.sleep(min(0.25, max(0, scheduled - time.monotonic())))
    except LockBusy:
        return


def _running(root: Path) -> bool:
    """Check the listener's ownership without relying on a stale PID."""
    return lock_held(root, "listener")


def _wait_for(root: Path, running: bool, process: subprocess.Popen | None = None) -> None:
    """Wait briefly for a lifecycle operation to take effect."""
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        if _running(root) == running:
            return
        if process is not None and process.poll() is not None:
            raise OSError("Disk listener exited early. See the local listener log.")
        time.sleep(0.1)
    raise OSError("Timed out while changing the disk listener state.")


def _spawn(root: Path) -> subprocess.Popen:
    """Start a detached, hidden listener with its diagnostics stored locally."""
    options = {"start_new_session": True}
    if sys.platform == "win32":
        options = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW}
    with (root / RUNTIME / "disk-listener.log").open("ab") as log:
        return subprocess.Popen(
            [sys.executable, str(Path(__file__).resolve()), "run"],
            cwd=root, stdin=subprocess.DEVNULL, stdout=log, stderr=log, **options
        )


def _manage(root: Path, action: str) -> None:
    """Serialize start and stop requests and report the project listener state."""
    with project_lock(root, "control"):
        stop = root / STOP
        if action == "stop":
            stop.touch()
            _wait_for(root, running=False)
        else:
            _configuration(root, read_marker(root))
            if stop.exists():
                _wait_for(root, running=False)
                stop.unlink()
            if not _running(root):
                process = _spawn(root)
                _wait_for(root, running=True, process=process)


def main() -> int:
    """Operate on the initialized ACS project in the current directory."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("ensure-running", "status", "stop", "run"))
    arguments = parser.parse_args()
    root = Path.cwd().resolve()
    try:
        if arguments.action == "run":
            _worker(root)
            return 0
        if arguments.action == "status":
            active = _running(root)
            print("running" if active else "stopped")
            return 0 if active else 1
        _manage(root, arguments.action)
        print("running" if arguments.action == "ensure-running" else "stopped")
        return 0
    except (OSError, ValueError, KeyError, TypeError, LockBusy) as error:
        print(f"ACS disk listener: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
