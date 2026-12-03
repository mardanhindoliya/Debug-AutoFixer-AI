import ast

import pytest

from utils.patch_function import patch_function_in_file


def test_dry_run_does_not_change_source(tmp_path, monkeypatch):
    source = tmp_path / "sample.py"
    original = "def add(a, b):\n    return a + b\n"
    source.write_text(original, encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    result = patch_function_in_file(
        {"name": "add", "file_path": str(source), "start_line": 1},
        "def add(a, b):\n    return a - b",
    )

    assert result is False
    assert source.read_text(encoding="utf-8") == original


def test_apply_patch_creates_backup_and_valid_python(tmp_path, monkeypatch):
    source = tmp_path / "sample.py"
    original = "def add(a, b):\n    return a + b\n"
    source.write_text(original, encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    result = patch_function_in_file(
        {"name": "add", "file_path": str(source), "start_line": 1},
        "def add(a, b):\n    return a - b",
        dry_run=False,
    )

    updated = source.read_text(encoding="utf-8")
    ast.parse(updated)
    assert result is True
    assert "return a + b" in (tmp_path / "sample.py.bak").read_text()
    assert "return a - b" in updated


def test_duplicate_names_are_rejected_without_line_number(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text(
        "def same():\n    return 1\n\ndef same():\n    return 2\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="multiple functions"):
        patch_function_in_file(
            {"name": "same", "file_path": str(source)},
            "def same():\n    return 3",
            dry_run=False,
        )


def test_invalid_replacement_is_rejected(tmp_path):
    source = tmp_path / "sample.py"
    source.write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
    with pytest.raises(SyntaxError):
        patch_function_in_file(
            {"name": "add", "file_path": str(source), "start_line": 1},
            "def add(:",
            dry_run=False,
        )
