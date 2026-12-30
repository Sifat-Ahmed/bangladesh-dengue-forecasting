"""Unit tests for the end-to-end reproducibility runner."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from scripts.reproduce_all import (
    ROOT,
    build_env,
    drafts_present,
    parse_args,
    pytest_args,
    sha256_file,
    verify_digests,
)


def test_sha256_and_verify_digests_pass(tmp_path: Path) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_bytes(b"bangladesh-dengue-forecasting\n")
    digest = hashlib.sha256(b"bangladesh-dengue-forecasting\n").hexdigest()
    assert sha256_file(sample) == digest
    verify_digests(tmp_path, {"sample.txt": digest})


def test_verify_digests_raises_on_missing_and_mismatch(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        verify_digests(tmp_path, {"missing.csv": "0" * 64})

    sample = tmp_path / "bad.csv"
    sample.write_bytes(b"corrupted")
    with pytest.raises(ValueError, match="Checksum mismatch"):
        verify_digests(tmp_path, {"bad.csv": "0" * 64})


def test_parse_args_env_and_draft_detection(tmp_path: Path) -> None:
    parsed = parse_args(["--fetch", "--skip-pdf-bytes"])
    assert parsed.fetch is True
    assert parsed.fetch_only is False
    assert parsed.skip_pdf_bytes is True

    env = build_env(ROOT)
    assert str((ROOT / "src").resolve()) == env["PYTHONPATH"]
    assert "path_a_2026_12_29" in env["MYPYPATH"]

    assert drafts_present(tmp_path) is False
    public_cmd = pytest_args("python", tmp_path)
    assert "not journal_only_and_workshop" in public_cmd
    assert "research/paper_2026_12_28/test_replay.py" in public_cmd
