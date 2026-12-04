"""Tests for tools/data_guard.py. AI-written (Build mode)."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from tools import data_guard
from tools.data_guard import TrackedFile, find_violations

SMALL = 100


def paths(files: list[TrackedFile]) -> list[str]:
    return [violation.path for violation in find_violations(files)]


def test_no_files_means_no_violations() -> None:
    assert find_violations([]) == []


def test_ordinary_source_files_pass() -> None:
    files = [TrackedFile("src/ledger_core/sizing.py", SMALL), TrackedFile("README.md", SMALL)]
    assert find_violations(files) == []


@pytest.mark.parametrize(
    "path",
    [
        "BTCUSDT-trades-2024-01.zip",
        "out/sizing/spot.csv",
        "src/ledger_core/sample.parquet",
        "docs/BTCUSDT-trades-2024-01.zip.CHECKSUM",
        "notes/TRADES.CSV",
        "data.tar.gz",
        "cache.duckdb",
    ],
)
def test_data_like_file_outside_allowed_folders_is_rejected(path: str) -> None:
    assert paths([TrackedFile(path, SMALL)]) == [path]


@pytest.mark.parametrize(
    "path",
    ["tests/fixtures/trades_gap.csv", "tests/fixtures/spot/tiny.zip", "ledger/v1/defects.parquet"],
)
def test_data_like_file_in_an_allowed_folder_passes(path: str) -> None:
    assert find_violations([TrackedFile(path, SMALL)]) == []


def test_only_parquet_is_allowed_in_ledger() -> None:
    assert paths([TrackedFile("ledger/v1/trades.csv", SMALL)]) == ["ledger/v1/trades.csv"]


def test_allowed_folder_must_be_at_the_repository_root() -> None:
    # A look-alike folder deeper in the tree must not open a hole in the rule.
    nested = "src/tests/fixtures/real_trades.csv"
    assert paths([TrackedFile(nested, SMALL)]) == [nested]


def test_folder_name_prefix_is_not_enough() -> None:
    assert paths([TrackedFile("ledger_dump/trades.parquet", SMALL)]) == [
        "ledger_dump/trades.parquet"
    ]


def test_file_at_the_size_limit_passes_and_one_byte_over_fails() -> None:
    at_limit = TrackedFile("docs/big.md", data_guard.MAX_FILE_BYTES)
    over = TrackedFile("docs/bigger.md", data_guard.MAX_FILE_BYTES + 1)
    assert paths([at_limit, over]) == ["docs/bigger.md"]


def test_oversized_file_is_rejected_even_in_fixtures() -> None:
    big = TrackedFile("tests/fixtures/huge.csv", data_guard.MAX_FILE_BYTES + 1)
    assert paths([big]) == ["tests/fixtures/huge.csv"]


def test_fixtures_total_over_the_limit_is_rejected() -> None:
    each = data_guard.MAX_FILE_BYTES
    count = data_guard.MAX_FIXTURES_TOTAL_BYTES // each + 1
    files = [TrackedFile(f"tests/fixtures/f{i}.csv", each) for i in range(count)]
    assert paths(files) == ["tests/fixtures/"]


def test_a_wrong_file_reports_both_of_its_problems() -> None:
    big_csv = TrackedFile("dump.csv", data_guard.MAX_FILE_BYTES + 1)
    assert paths([big_csv]) == ["dump.csv", "dump.csv"]


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    git(tmp_path, "init", "--quiet")
    return tmp_path


def test_main_passes_on_a_clean_repository(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (repo / "README.md").write_text("hello\n")
    git(repo, "add", "README.md")
    assert data_guard.main([str(repo)]) == data_guard.EXIT_OK
    assert "1 tracked files checked" in capsys.readouterr().out


def test_main_fails_on_a_tracked_data_file(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (repo / "trades.csv").write_text("1,2,3\n")
    git(repo, "add", "--force", "trades.csv")
    assert data_guard.main([str(repo)]) == data_guard.EXIT_VIOLATIONS
    assert "trades.csv" in capsys.readouterr().err


def test_main_ignores_untracked_files(repo: Path) -> None:
    # The guard protects the repository, not the working folder: a local download that
    # was never added must not fail it.
    (repo / "local-download.zip").write_bytes(b"not tracked")
    assert data_guard.main([str(repo)]) == data_guard.EXIT_OK


def test_main_fails_closed_when_the_folder_is_not_a_repository(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert data_guard.main([str(tmp_path)]) == data_guard.EXIT_COULD_NOT_RUN
    assert "could not run" in capsys.readouterr().err
