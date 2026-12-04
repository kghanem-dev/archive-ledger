"""Fail when a data file or an oversized file is tracked by git.

MODE: Build (AI-written, owner-reviewed).

WHY
    The source archive's licence forbids hosting its data, so raw or cleaned trade data
    must never be committed (CLAUDE.md rule 4). This is the automated check for that
    rule. It runs in CI on every pull request and can be run locally:

        uv run python tools/data_guard.py

WHAT IT CHECKS, on the files git tracks
    1. No data-like file (archive, CSV, Parquet, database, checksum file) outside
       tests/fixtures/ and ledger/.
    2. Inside ledger/, the only data-like format allowed is Parquet.
    3. No single file over MAX_FILE_BYTES, anywhere.
    4. tests/fixtures/ stays under MAX_FIXTURES_TOTAL_BYTES in total.

WHAT IT CANNOT CATCH
    Data pasted into a file with an innocent extension (.json, .txt, .py), or real data
    copied into tests/fixtures/. The size limits bound the damage; review catches the rest.

EXIT CODES
    0 no violations, 1 violations found, 2 the check itself could not run.
"""

from __future__ import annotations

import os
import subprocess
import sys
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

MAX_FILE_BYTES = 1_000_000
MAX_FIXTURES_TOTAL_BYTES = 5_000_000

FIXTURES_DIR = PurePosixPath("tests/fixtures")
LEDGER_DIR = PurePosixPath("ledger")

# Compared in lower case, so ".CHECKSUM" and ".ZIP" are caught too.
DATA_SUFFIXES = frozenset(
    {
        ".7z",
        ".arrow",
        ".avro",
        ".bz2",
        ".checksum",
        ".csv",
        ".db",
        ".duckdb",
        ".feather",
        ".gz",
        ".orc",
        ".parquet",
        ".rar",
        ".sqlite",
        ".tar",
        ".tgz",
        ".tsv",
        ".xz",
        ".zip",
        ".zst",
    }
)
LEDGER_DATA_SUFFIXES = frozenset({".parquet"})

EXIT_OK = 0
EXIT_VIOLATIONS = 1
EXIT_COULD_NOT_RUN = 2


@dataclass(frozen=True)
class TrackedFile:
    """A file git tracks: its path from the repository root (forward slashes) and size."""

    path: str
    size: int


@dataclass(frozen=True)
class Violation:
    path: str
    reason: str


def _is_under(path: PurePosixPath, directory: PurePosixPath) -> bool:
    return directory in path.parents


def find_violations(files: Iterable[TrackedFile]) -> list[Violation]:
    """Return every rule breach in `files`. Pure: reads no disk, runs no command."""
    violations: list[Violation] = []
    fixtures_total = 0

    for file in files:
        path = PurePosixPath(file.path)
        suffix = path.suffix.lower()
        in_fixtures = _is_under(path, FIXTURES_DIR)
        in_ledger = _is_under(path, LEDGER_DIR)

        if in_fixtures:
            fixtures_total += file.size

        if suffix in DATA_SUFFIXES:
            if in_ledger and suffix not in LEDGER_DATA_SUFFIXES:
                violations.append(
                    Violation(file.path, f"{suffix} files are not allowed in {LEDGER_DIR}/")
                )
            elif not in_fixtures and not in_ledger:
                violations.append(
                    Violation(
                        file.path,
                        f"data-like file ({suffix}) outside {FIXTURES_DIR}/ and {LEDGER_DIR}/",
                    )
                )

        if file.size > MAX_FILE_BYTES:
            violations.append(
                Violation(file.path, f"{file.size:,} bytes is over the {MAX_FILE_BYTES:,} limit")
            )

    if fixtures_total > MAX_FIXTURES_TOTAL_BYTES:
        violations.append(
            Violation(
                f"{FIXTURES_DIR}/",
                f"{fixtures_total:,} bytes in total is over the {MAX_FIXTURES_TOTAL_BYTES:,} limit",
            )
        )

    return violations


def tracked_files(repo_root: Path) -> list[TrackedFile]:
    """List the files git tracks under `repo_root`, with their sizes on disk.

    Raises CalledProcessError if git fails and FileNotFoundError if git is missing.
    The caller turns both into EXIT_COULD_NOT_RUN: a guard that cannot run must not pass.
    """
    result = subprocess.run(
        ["git", "-C", str(repo_root), "ls-files", "-z"],
        check=True,
        capture_output=True,
    )
    files: list[TrackedFile] = []
    for raw_name in result.stdout.split(b"\0"):
        if not raw_name:
            continue
        name = os.fsdecode(raw_name)
        on_disk = repo_root / name
        # A tracked file deleted from the working tree but not yet committed has no
        # size to measure. It cannot add data, so it is skipped, not treated as an error.
        if not on_disk.is_file():
            continue
        files.append(TrackedFile(path=name, size=on_disk.lstat().st_size))
    return files


def main(argv: Sequence[str]) -> int:
    repo_root = Path(argv[0]) if argv else Path.cwd()
    try:
        files = tracked_files(repo_root)
    except (subprocess.CalledProcessError, FileNotFoundError) as error:
        print(f"data guard could not run: {error}", file=sys.stderr)
        return EXIT_COULD_NOT_RUN

    violations = find_violations(files)
    if violations:
        print(f"data guard: {len(violations)} violation(s)", file=sys.stderr)
        for violation in violations:
            print(f"  {violation.path}: {violation.reason}", file=sys.stderr)
        return EXIT_VIOLATIONS

    print(f"data guard: {len(files)} tracked files checked, no violations")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
