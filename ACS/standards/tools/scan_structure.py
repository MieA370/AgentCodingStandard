"""Scan a directory and emit line-level ACS structure results as JSON."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import suppress
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from fnmatch import fnmatchcase
import json
import os
from pathlib import Path
from typing import Iterator

from rules import Result


_CONFIG_NAME = ".acs-structure.json"
_REPORT_ROOT = Path(__file__).resolve().parent / "report"
_SUFFIXES = {
    ".js": "javascript", ".cjs": "javascript", ".mjs": "javascript", ".jsx": "javascript",
    ".ts": "typescript", ".cts": "typescript", ".mts": "typescript", ".tsx": "tsx",
    ".java": "java", ".go": "go", ".rs": "rust", ".c": "c", ".cs": "csharp",
    ".cc": "cpp", ".cpp": "cpp", ".cxx": "cpp", ".c++": "cpp",
    ".hh": "cpp", ".hpp": "cpp", ".hxx": "cpp",
}
_HEADER_LANGUAGES = ("c", "cpp")


@dataclass
class HeaderSettings:
    """Define a project's C/C++ header mappings, in configured priority order."""

    default: str | None
    patterns: dict[str, str]

    def language_for(self, path: str) -> str | None:
        """Return the first matching header mapping or the configured default."""

        return next(
            (language for pattern, language in self.patterns.items() if fnmatchcase(path, pattern)),
            self.default,
        )


@dataclass(frozen=True)
class Job:
    """Capture the absolute input and its relative report path and grammar."""

    absolute: Path
    path: str
    language: str | None


@dataclass
class FileReport:
    """Carry one file's scan status and line-level results."""

    path: str
    language: str | None
    status: str
    results: list[Result] = field(default_factory=list)


def _header_settings(data: object) -> HeaderSettings:
    """Validate the settings used for ambiguous .h files."""

    match data:
        case dict() if data.keys() <= {"header_language", "header_languages"}:
            default = data.get("header_language")
            patterns = data.get("header_languages", {})
        case _:
            raise ValueError("expected a JSON object with header_language or header_languages")
    valid_patterns = isinstance(patterns, dict) and all(language in _HEADER_LANGUAGES for language in patterns.values())
    if default not in (*_HEADER_LANGUAGES, None) or not valid_patterns:
        raise ValueError("header_language and header_languages entries must use c or cpp")
    return HeaderSettings(default, patterns)


def _load_settings(root: Path, config: Path | None) -> HeaderSettings:
    """Read explicit settings or the optional project configuration at the scan root."""

    path = root / _CONFIG_NAME if config is None else config
    if config is None and not path.exists():
        return HeaderSettings(None, {})
    return _header_settings(json.loads(path.read_text(encoding="utf-8-sig")))


def _job(path: Path, root: Path, settings: HeaderSettings) -> Job | None:
    """Select a grammar by suffix while retaining unresolved .h candidates."""

    relative = path.relative_to(root).as_posix()
    match path.suffix:
        case ".C":
            return Job(path, relative, "cpp")
        case suffix if suffix.lower() == ".h":
            return Job(path, relative, settings.language_for(relative))
        case suffix if suffix.lower() in _SUFFIXES:
            return Job(path, relative, _SUFFIXES[suffix.lower()])
        case _:
            return None


def _directory_error(root: Path, error: OSError) -> dict:
    """Create a locationless result for a directory that could not be traversed."""

    path = Path(error.filename or root).relative_to(root).as_posix()
    return {
        "path": path, "line": None, "column": None, "rule": None,
        "status": "failed", "label": "directory_unreadable",
        "observed": {"error": error.strerror},
    }


def _discover(root: Path, settings: HeaderSettings, errors: list[dict]) -> Iterator[Job]:
    """Traverse the project top-down and yield supported source candidates."""

    for directory, subdirectories, filenames in os.walk(
        root, followlinks=False, onerror=lambda error: errors.append(_directory_error(root, error)),
    ):
        parent = Path(directory)
        # Skip Git metadata and the tool's own generated reports.
        subdirectories[:] = sorted(
            name for name in subdirectories if name != ".git" and parent / name != _REPORT_ROOT
        )
        for filename in sorted(filenames):
            job = _job(parent / filename, root, settings)
            if job is not None:
                yield job


def _unavailable(job: Job, status: str, label: str, **observed: object) -> FileReport:
    """Return a labeled file-level result when a line-level finding is unavailable."""

    return FileReport(job.path, job.language, status, [Result(None, None, None, status, label, observed)])


def _read_source(path: Path) -> bytes:
    """Read UTF-8 source and strip an optional BOM before parsing."""

    source = path.read_bytes()
    source.decode("utf-8")
    return source.removeprefix(b"\xef\xbb\xbf")


def _scan_source(job: Job, source: bytes, language: str) -> FileReport:
    """Extract and review source through the installed parser."""

    try:
        # Loading here lets the entry point report missing dependencies per file.
        from syntax import inspect_source

        results, incomplete = inspect_source(source, language)
        status = "incomplete" if incomplete else "scanned"
        return FileReport(job.path, job.language, status, results)
    except ImportError as error:
        return _unavailable(job, "failed", "parser_unavailable", error=str(error))
    except (OSError, RuntimeError, ValueError) as error:
        return _unavailable(job, "failed", "parser_failed", error=str(error))


def _scan_file(job: Job) -> FileReport:
    """Read and scan one source file or report its unavailable input."""

    match job:
        case Job(absolute=path) if path.is_symlink():
            return _unavailable(job, "skipped", "symbolic_link")
        case Job(language=None):
            return _unavailable(job, "skipped", "header_language_undetermined")
        case Job(language=language):
            try:
                source = _read_source(job.absolute)
            except OSError as error:
                return _unavailable(job, "failed", "source_unreadable", error=error.strerror)
            except UnicodeError:
                return _unavailable(job, "failed", "source_encoding_unsupported")
            return _scan_source(job, source, language)


def _scan_files(jobs: Iterator[Job], threads: int) -> list[FileReport]:
    """Share the same scanning operation across serial and threaded execution."""

    if threads == 1:
        return list(map(_scan_file, jobs))
    with ThreadPoolExecutor(max_workers=threads) as executor:
        return list(executor.map(_scan_file, jobs))


def _result_order(result: dict) -> tuple:
    """Sort results by relative path and source location independently of workers."""

    return result["path"], result["line"] or 0, result["column"] or 0, result["rule"] or 0, result["label"]


def _make_report(files: list[FileReport], directory_errors: list[dict]) -> dict:
    """Aggregate file statuses and results in a deterministic JSON structure."""

    files.sort(key=lambda file: file.path)
    summary = dict.fromkeys(("scanned", "incomplete", "skipped", "failed"), 0)
    file_entries = []
    results = directory_errors.copy()
    for file in files:
        summary[file.status] += 1
        file_entries.append({"path": file.path, "language": file.language, "status": file.status})
        results.extend({"path": file.path, **asdict(result)} for result in file.results)
    summary["directory_errors"] = len(directory_errors)
    return {"summary": summary, "files": file_entries, "results": sorted(results, key=_result_order)}


def scan(root: Path, settings: HeaderSettings, threads: int) -> dict:
    """Discover, scan, and report source files under one root directory."""

    directory_errors = []
    files = _scan_files(_discover(root, settings, directory_errors), threads)
    return _make_report(files, directory_errors)


def _reserve_report_directory() -> Path:
    """Allocate a UTC timestamp directory without sharing it between runs."""

    _REPORT_ROOT.mkdir(exist_ok=True)
    timestamp = datetime.now(timezone.utc)
    while True:
        directory = _REPORT_ROOT / timestamp.strftime("%Y%m%dT%H%M%S.%fZ")
        try:
            directory.mkdir()
        except FileExistsError:
            # Concurrent commands can observe the same clock tick.
            timestamp += timedelta(microseconds=1)
        else:
            return directory


def _save_report(report: dict) -> str:
    """Publish the complete JSON report and return the directory identifier."""

    directory = _reserve_report_directory()
    path = directory / f"{directory.name}-{os.getpid()}.json"
    pending = path.with_suffix(".tmp")
    try:
        with pending.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(report, stream, indent=2)
            stream.write("\n")
        # Readers only see the final filename after a complete write.
        pending.replace(path)
    except OSError:
        with suppress(OSError):
            pending.unlink(missing_ok=True)
            directory.rmdir()
        raise
    return directory.name


def _positive_threads(value: str) -> int:
    """Convert the CLI worker count to a positive integer."""

    threads = int(value)
    if threads < 1:
        raise argparse.ArgumentTypeError("expected at least one thread")
    return threads


def main() -> int:
    """Run a scan and write the saved report's directory ID to standard output."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="project directory to scan")
    parser.add_argument("--threads", type=_positive_threads, default=min(8, os.cpu_count() or 1))
    parser.add_argument("--config", type=Path, help=f"project settings file, defaults to {_CONFIG_NAME} under root")
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        parser.error(f"expected an accessible directory: {root}")
    try:
        settings = _load_settings(root, args.config)
    except (OSError, ValueError) as error:
        parser.error(f"could not read project settings: {error}")
    report = scan(root, settings, args.threads)
    try:
        directory_id = _save_report(report)
    except OSError as error:
        parser.error(f"could not save report: {error}")
    print(directory_id)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
