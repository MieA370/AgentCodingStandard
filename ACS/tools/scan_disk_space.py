"""Measure the working volume's free space and the workspace's allocated bytes."""

import argparse
import json
import os
import shutil
import stat
from pathlib import Path


def _scope_path(value: str) -> Path:
    """Accept only paths relative to the workspace root."""
    path = Path(value)
    if path.anchor or ".." in path.parts:
        raise argparse.ArgumentTypeError("expected a path relative to the workspace root")
    return path


def _directory(path: Path) -> Path:
    """Resolve an existing directory before measuring its volume or tree."""
    directory = path.resolve(strict=True)
    if not directory.is_dir():
        raise NotADirectoryError(str(directory))
    return directory


def _windows_allocation_reader():
    """Bind the Windows API for reading allocation sizes without opening file data."""
    import ctypes
    from ctypes import wintypes

    class FileStandardInfo(ctypes.Structure):
        """Represent the native FILE_STANDARD_INFO structure."""

        _fields_ = [
            ("allocation_size", ctypes.c_longlong),
            ("end_of_file", ctypes.c_longlong),
            ("number_of_links", wintypes.DWORD),
            ("delete_pending", wintypes.BYTE),
            ("directory", wintypes.BYTE),
        ]

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    open_file = kernel.CreateFileW
    open_file.argtypes = [
        wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
        wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE,
    ]
    open_file.restype = wintypes.HANDLE
    get_info = kernel.GetFileInformationByHandleEx
    get_info.argtypes = [
        wintypes.HANDLE, ctypes.c_int, ctypes.POINTER(FileStandardInfo), wintypes.DWORD,
    ]
    get_info.restype = wintypes.BOOL
    close_file = kernel.CloseHandle
    close_file.argtypes = [wintypes.HANDLE]
    close_file.restype = wintypes.BOOL
    invalid_handle = wintypes.HANDLE(-1).value

    def allocation_bytes(path: Path, _metadata: os.stat_result) -> int:
        """Read the entry's allocated bytes and release the metadata handle."""
        share_read_write_delete = 7
        open_existing = 3
        # Backup semantics allow directory handles. Open the entry itself at reparse points.
        open_directory_or_reparse_point = 0x02000000 | 0x00200000
        handle = open_file(str(path), 0, share_read_write_delete, None, open_existing,
                           open_directory_or_reparse_point, None)
        if handle == invalid_handle:
            raise OSError(f"{path}: {ctypes.WinError(ctypes.get_last_error())}")
        try:
            info = FileStandardInfo()
            file_standard_info = 1
            if not get_info(handle, file_standard_info, ctypes.byref(info), ctypes.sizeof(info)):
                raise OSError(f"{path}: {ctypes.WinError(ctypes.get_last_error())}")
            return info.allocation_size
        finally:
            close_file(handle)

    return allocation_bytes


def _posix_allocation_bytes(_path: Path, metadata: os.stat_result) -> int:
    """Convert the filesystem's allocated blocks into bytes."""
    return metadata.st_blocks * 512


def _within(path: Path, scopes: list[Path]) -> bool:
    """Tell whether a workspace-relative path belongs to a configured scope."""
    return any(path.is_relative_to(scope) for scope in scopes)


def _entries(root: Path, includes: list[Path], excludes: list[Path]):
    """Yield included files and directories on the workspace filesystem."""
    pending = [Path(".")]
    device = root.stat().st_dev
    while pending:
        relative = pending.pop()
        included = not includes or _within(relative, includes)
        has_included_child = any(scope.is_relative_to(relative) for scope in includes)
        if _within(relative, excludes) or not (included or has_included_child):
            continue
        path = root / relative
        metadata = path.lstat()
        # Windows mounts and junctions are reparse points, even when marked as directories.
        is_junction = os.name == "nt" and metadata.st_reparse_tag == stat.IO_REPARSE_TAG_MOUNT_POINT
        if metadata.st_dev != device or is_junction or stat.S_ISLNK(metadata.st_mode):
            continue
        is_directory = stat.S_ISDIR(metadata.st_mode)
        if is_directory:
            pending.extend(child.relative_to(root) for child in path.iterdir())
        if included and (is_directory or stat.S_ISREG(metadata.st_mode)):
            yield path, metadata


def _workspace_bytes(root: Path, includes: list[Path], excludes: list[Path]) -> int:
    """Sum allocated bytes, counting a multiply linked file only once."""
    read_allocation = _windows_allocation_reader() if os.name == "nt" else _posix_allocation_bytes
    counted_links = set()
    total = 0
    for path, metadata in _entries(_directory(root), includes, excludes):
        if stat.S_ISREG(metadata.st_mode) and metadata.st_nlink > 1:
            if metadata.st_ino in counted_links:
                continue
            counted_links.add(metadata.st_ino)
        total += read_allocation(path, metadata)
    return total


def _measure(workspace: Path, working: Path, includes: list[Path], excludes: list[Path]) -> dict:
    """Read both measurements independently so either can survive a read failure."""
    result = {"workspace_root": str(workspace), "working_directory": str(working)}
    errors = {}
    try:
        result["disk_free_bytes"] = shutil.disk_usage(_directory(working)).free
    except (OSError, RuntimeError) as error:
        errors["disk_free_bytes"] = str(error)
    try:
        result["workspace_used_bytes"] = _workspace_bytes(workspace, includes, excludes)
    except (OSError, RuntimeError) as error:
        errors["workspace_used_bytes"] = str(error)
    return {**result, "errors": errors}


def main() -> int:
    """Parse the scan scope, print a JSON reading, and indicate read failures."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path, nargs="?", default=Path.cwd())
    parser.add_argument("--working-directory", type=Path, help="directory on the volume to measure")
    parser.add_argument("--include", type=_scope_path, action="append", default=[],
                        help="count this path relative to the workspace (repeatable)")
    parser.add_argument("--exclude", type=_scope_path, action="append", default=[],
                        help="skip this path relative to the workspace (repeatable)")
    args = parser.parse_args()
    workspace = args.workspace.absolute()
    working = args.working_directory.absolute() if args.working_directory else workspace
    result = _measure(workspace, working, args.include, args.exclude)
    print(json.dumps(result, indent=2))
    return int(bool(result["errors"]))


if __name__ == "__main__":
    raise SystemExit(main())
