"""Create the ACS project marker after confirming the project's disk quota."""

import argparse
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

from disk_project import MARKER, RUNTIME, LockBusy, project_lock, read_marker, write_marker

DEFAULT_QUOTA = 16 * 1024**3
UNITS = {"": 1, "b": 1, "k": 1024, "m": 1024**2, "g": 1024**3, "t": 1024**4,
         "kib": 1024, "mib": 1024**2, "gib": 1024**3, "tib": 1024**4,
         "kb": 1000, "mb": 1000**2, "gb": 1000**3, "tb": 1000**4}
PROMPTS = {
    "en": ("Keep the disk quota at {default} bytes? Enter to keep, or enter a value (e.g. 20 GiB): ",
           "Enter a positive whole number of bytes, optionally with a supported unit."),
    "cn": ("是否保留默认磁盘配额 {default} 字节？回车保留，或填写新值（例如 20 GiB）：",
           "请输入正整数个字节，或在数字后附上有效的容量单位。"),
}
SETTINGS = {
    "DiskQuotaRoot": (".", "Measurement root, relative to the project root or absolute."),
    "DiskQuotaIncludedPaths": ([], "Paths to count, relative to the measurement root."),
    "DiskQuotaExcludedPaths": ([], "Paths to skip, relative to the measurement root."),
    "DiskQuotaSuggestedCleanupPercent": (20, "Suggest cleanup at or below this remaining percentage."),
    "DiskQuotaRequiredCleanupPercent": (10, "Require cleanup at or below this remaining percentage."),
}


def _git(root: Path, *arguments: str) -> str:
    """Read Git metadata from the specified checkout."""
    return subprocess.check_output(
        ["git", "-C", str(root), *arguments], stderr=subprocess.PIPE
    ).decode("utf-8").strip()


def _source_information(source: Path) -> tuple[str, str]:
    """Get the deployed revision and the repository URL or its local source path."""
    revision = _git(source, "rev-parse", "HEAD")
    try:
        location = _git(source, "remote", "get-url", "origin")
    except subprocess.CalledProcessError:
        location = str(source.resolve())
    return location, revision


def _exclude_local_files(root: Path) -> None:
    """Exclude generated per-machine state through the target repository's local rules."""
    git_root = Path(_git(root, "rev-parse", "--show-toplevel")).resolve()
    exclude = Path(_git(root, "rev-parse", "--path-format=absolute", "--git-path", "info/exclude"))
    target = root.relative_to(git_root)
    paths = (MARKER, RUNTIME, Path("standards/tools/__pycache__"), Path("standards/tools/report"))
    patterns = ["/" + (target / path).as_posix() + ("/" if path != MARKER else "") for path in paths]
    previous = exclude.read_bytes() if exclude.exists() else b""
    encoded = [pattern.encode("utf-8") for pattern in patterns]
    missing = [pattern for pattern in encoded if pattern not in previous.splitlines()]
    if missing:
        exclude.parent.mkdir(parents=True, exist_ok=True)
        with exclude.open("ab") as stream:
            separator = b"\n" if previous and not previous.endswith(b"\n") else b""
            stream.write(separator + b"\n".join(missing) + b"\n")


def _quota_bytes(answer: str) -> int:
    """Parse a positive whole number of bytes, with an optional capacity unit."""
    match = re.fullmatch(r"(\d+(?:\.\d+)?)\s*([a-z]*)", answer.lower())
    if match is None or match[2] not in UNITS:
        raise ValueError(answer)
    value = Fraction(match[1]) * UNITS[match[2]]
    if value <= 0 or value.denominator != 1:
        raise ValueError(answer)
    return int(value)


def _confirm_quota(default: int, language: str) -> int:
    """Ask for the quota until the user confirms a valid value."""
    prompt, invalid = PROMPTS[language]
    while True:
        answer = input(prompt.format(default=default)).strip()
        if not answer:
            return default
        try:
            return _quota_bytes(answer)
        except ValueError:
            print(invalid)


def _existing_marker(root: Path) -> dict:
    """Allow first deployment to start without a marker."""
    try:
        return read_marker(root)
    except FileNotFoundError:
        return {}


def _field(value, description: str) -> dict:
    """Represent a documented setting in the project marker."""
    return {"val": value, "description": description}


def _setting(previous: dict, name: str, default):
    """Keep a value of the expected type when upgrading an installed marker."""
    field = previous.get(name)
    value = field.get("val") if isinstance(field, dict) else None
    if type(value) is not type(default):
        return default
    if isinstance(value, str) and not value.strip():
        return default
    if isinstance(value, list) and any(not isinstance(path, str) for path in value):
        return default
    return value


def _save(root: Path, location: str, revision: str, quota: int) -> None:
    """Update the settings under the same lock used by the listener."""
    with project_lock(root, "settings"):
        previous = _existing_marker(root)
        marker = {
            "ACSSource": _field(location, "Repository from which ACS was deployed."),
            "AdoptedRevision": _field(revision, "Git revision deployed to this project."),
            "DiskQuotaLimitBytes": _field(quota, "Project quota in bytes."),
            **{name: _field(_setting(previous, name, value), description)
               for name, (value, description) in SETTINGS.items()},
        }
        required = marker["DiskQuotaRequiredCleanupPercent"]["val"]
        suggested = marker["DiskQuotaSuggestedCleanupPercent"]["val"]
        if not 0 < required < suggested <= 100:
            for field in ("DiskQuotaRequiredCleanupPercent", "DiskQuotaSuggestedCleanupPercent"):
                marker[field]["val"] = SETTINGS[field][0]
        # Keep the last confirmed level until the listener refreshes the readings.
        status = _setting(previous, "DiskQuotaStatus", {"level": "unavailable"})
        marker["DiskQuotaStatus"] = _field(status, "Latest local disk quota reading.")
        write_marker(root, marker)
        if read_marker(root) != marker:
            raise OSError("Unable to verify the saved ACS project marker.")


def main() -> int:
    """Scan first, prompt for one setting, and write the target project's marker."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True, help="ACS source Git checkout")
    parser.add_argument("--lang", choices=PROMPTS, default="en", help="prompt language")
    arguments = parser.parse_args()
    root = Path.cwd().resolve()
    try:
        if root == arguments.source.resolve():
            raise ValueError("Run initialization from the target project, using a separate ACS checkout.")
        subprocess.run([sys.executable, str(Path(__file__).with_name("scan_disk_space.py"))], check=False)
        location, revision = _source_information(arguments.source)
        default = _setting(_existing_marker(root), "DiskQuotaLimitBytes", DEFAULT_QUOTA)
        quota = _confirm_quota(default if default > 0 else DEFAULT_QUOTA, arguments.lang)
        _exclude_local_files(root)
        _save(root, location, revision, quota)
    except (EOFError, KeyboardInterrupt):
        print("ACS initialization cancelled.", file=sys.stderr)
        return 1
    except (OSError, ValueError, LockBusy, subprocess.CalledProcessError) as error:
        print(f"ACS initialization failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
