"""The raw data must pass, and changed data must fail."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import reference_totals
import verify_raw_data

PROJECT = Path(__file__).resolve().parent.parent
SALE_LINE = "B000003,2024-01-01,S01,P058,2,699.00,209.70,438.94"


@pytest.fixture
def raw_copy(tmp_path, monkeypatch):
    """Use a copy of the raw files, so that a test never changes the project."""
    folder = tmp_path / "raw"
    shutil.copytree(PROJECT / "data" / "raw", folder)
    monkeypatch.setattr(verify_raw_data, "RAW_FOLDER", folder)
    return folder


def change_line(path, old, new):
    """Replace one text that must occur exactly once in the file."""
    data = path.read_bytes().decode("utf-8")
    assert data.count(old) == 1
    path.write_bytes(data.replace(old, new).encode("utf-8"))


def test_real_data_passes(raw_copy, capsys):
    verify_raw_data.main()
    assert "\n49 PASS, 0 FAIL" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("file_name", "old", "new", "failed_check"),
    [
        ("sales.csv", SALE_LINE, SALE_LINE.replace("699.00", "999999.00"), "Net Sales"),
        ("sales.csv", SALE_LINE, SALE_LINE.replace("438.94", "438.95"), "Total Cost"),
        ("sales.csv", SALE_LINE + "\n", "", "sales.csv"),
        ("targets.csv", "S01,2024-01-01,204500.00", "S01,2024-01-01,204501.00", "Sales Target"),
    ],
)
def test_wrong_value_fails(raw_copy, capsys, file_name, old, new, failed_check):
    change_line(raw_copy / file_name, old, new)
    with pytest.raises(SystemExit) as error:
        verify_raw_data.main()
    assert error.value.code
    assert f"FAIL  {failed_check}  " in capsys.readouterr().out


@pytest.mark.parametrize(
    "content",
    [
        None,
        b"",
        b"\xef\xbb\xbfstore_id,target_month,sales_target\n",
        b"\xef\xbb\xbfstore,month,target\nS01,2024-01-01,1.00\n",
        b"\xff\xfe",
    ],
    ids=["missing", "empty", "only a header", "wrong columns", "wrong encoding"],
)
def test_unusable_file_fails(raw_copy, capsys, content):
    path = raw_copy / "targets.csv"
    if content is None:
        path.unlink()
    else:
        path.write_bytes(content)
    with pytest.raises(SystemExit, match="cannot be used"):
        verify_raw_data.main()
    assert "FAIL  File format of targets.csv" in capsys.readouterr().out
    with pytest.raises(SystemExit, match="targets.csv cannot be used"):
        reference_totals.load_clean_tables()


def test_unknown_format_fails(raw_copy):
    change_line(raw_copy / "sales.csv", "B000003,2024-01-01,S01,P058", "B000003,2024/01/01,S01,P058")
    with pytest.raises(SystemExit) as error:
        verify_raw_data.main()
    assert error.value.code


def test_failed_check_gives_an_error_code(tmp_path):
    """GitHub sees only the error code, so run the script like GitHub does."""
    shutil.copytree(PROJECT / "scripts", tmp_path / "scripts")
    shutil.copytree(PROJECT / "data", tmp_path / "data")
    command = [sys.executable, str(tmp_path / "scripts" / "verify_raw_data.py")]
    assert subprocess.run(command, capture_output=True).returncode == 0
    change_line(tmp_path / "data" / "raw" / "targets.csv", "S01,2024-01-01,204500.00", "S01,2024-01-01,204501.00")
    assert subprocess.run(command, capture_output=True).returncode == 1
