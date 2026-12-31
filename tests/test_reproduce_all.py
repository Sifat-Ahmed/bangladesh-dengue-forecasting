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


def test_assert_csv_close_rejects_issue14_negative_controls(tmp_path: Path) -> None:
    """Reject reversed contrast, changed zero crossing, and altered counts (issue #14)."""
    # 1. Reversed development delta_index_history (-0.033516 -> +0.033516).
    mw_exp = tmp_path / "r2_matched_windows.csv"
    mw_bad = tmp_path / "r2_matched_windows_bad.csv"
    mw_exp.write_text(
        "section,window,h,admissions,delta_index_history\n"
        "matched_window,dev_2024_2025,1,171076,-0.033516\n",
        encoding="utf8",
    )
    mw_bad.write_text(
        "section,window,h,admissions,delta_index_history\n"
        "matched_window,dev_2024_2025,1,171076,0.033516\n",
        encoding="utf8",
    )
    with pytest.raises(AssertionError):
        assert_csv_close(mw_exp, mw_bad)

    # 2. Changed zero-crossing lower endpoint on holdout_2026_paired (metric=macro).
    p_exp = tmp_path / "holdout_2026_paired.csv"
    p_bad = tmp_path / "holdout_2026_paired_bad.csv"
    p_exp.write_text(
        "model,base,h,metric,length,delta,lower,upper,wins\n"
        "index,history,1,macro,3,0.020224,-0.025807,0.059985,5\n",
        encoding="utf8",
    )
    p_bad.write_text(
        "model,base,h,metric,length,delta,lower,upper,wins\n"
        "index,history,1,macro,3,0.020224,0.005000,0.059985,5\n",
        encoding="utf8",
    )
    with pytest.raises(AssertionError):
        assert_csv_close(p_exp, p_bad)

    # 3. Altered exact observation/win count must fail strictly.
    p_bad_wins = tmp_path / "holdout_2026_paired_bad_wins.csv"
    p_bad_wins.write_text(
        "model,base,h,metric,length,delta,lower,upper,wins\n"
        "index,history,1,macro,3,0.020224,-0.025807,0.059985,6\n",
        encoding="utf8",
    )
    with pytest.raises(AssertionError):
        assert_csv_close(p_exp, p_bad_wins)

    # 4. Count-scale metric=wis row permits tiny 1/176 (0.0057) discrete boundary shift.
    c_exp = tmp_path / "contrasts.csv"
    c_ok = tmp_path / "contrasts_ok.csv"
    c_exp.write_text(
        "model,base,h,metric,length,delta,lower,upper\n"
        "rate1_index,raw1_index,2,median_mae,3,-32.1875,-90.0,10.0\n",
        encoding="utf8",
    )
    c_ok.write_text(
        "model,base,h,metric,length,delta,lower,upper\n"
        "rate1_index,raw1_index,2,median_mae,3,-32.1818,-90.0,10.0\n",
        encoding="utf8",
    )
    assert_csv_close(c_exp, c_ok)
