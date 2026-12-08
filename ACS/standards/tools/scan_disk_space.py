"""Report free space on the filesystem containing the current working directory."""

import json
import platform
import shutil
from pathlib import Path


def scan(directory: Path) -> dict:
    """Read available bytes for the given directory and identify the OS."""
    system = platform.system()
    result = {
        "system": system,
        "release": platform.release(),
        "version": platform.version(),
        "working_directory": str(directory),
    }
    if system == "Windows":
        result["drive"] = directory.drive
    try:
        result["disk_free_bytes"] = shutil.disk_usage(directory).free
    except OSError as error:
        result["error"] = str(error)
    return result


def main() -> int:
    """Print the current directory's free-space reading as JSON."""
    result = scan(Path.cwd())
    print(json.dumps(result, indent=2))
    return int("error" in result)


if __name__ == "__main__":
    raise SystemExit(main())
