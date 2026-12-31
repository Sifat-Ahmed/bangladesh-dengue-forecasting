"""Unit tests for the end-to-end reproducibility runner."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from scripts.reproduce_all import (
    ROOT,
    assert_csv_close,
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
    assert "not journal_only_and_workshop and not test_published_outputs" in public_cmd
    assert "research/paper_2026_12_28/test_replay.py" in public_cmd
    assert "research/path_a_round2_2026_12_29/test_prepare_holdout.py" in public_cmd


def test_assert_csv_close(tmp_path: Path) -> None:
    a = tmp_path / "a.csv"
    b = tmp_path / "b.csv"
    c = tmp_path / "c.csv"
    d = tmp_path / "d.csv"
    e = tmp_path / "e.csv"
    a.write_text("k,q50,pit,flag\nx,7293,0.50000,True\n", encoding="utf8")
    b.write_text("k,q50,pit,flag\nx,7294,0.50001,True\n", encoding="utf8")
    c.write_text("k,q50,pit,flag\nx,7293,0.51000,True\n", encoding="utf8")
    d.write_text("k,q50,pit,flag\nx,7296,0.50000,True\n", encoding="utf8")
    e.write_text("k,q50,pit,flag\nx,7293,0.50000,False\n", encoding="utf8")
    assert_csv_close(a, b)
    with pytest.raises(AssertionError):
        assert_csv_close(a, c)
    with pytest.raises(AssertionError):
        assert_csv_close(a, d)
    with pytest.raises(ValueError, match="Boolean column mismatch"):
        assert_csv_close(a, e)
