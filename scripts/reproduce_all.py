"""End-to-end bootstrap and reproducibility verifier for the Bangladesh dengue study."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
ROUND1 = ROOT / "research" / "path_a_2026_12_29"
ROUND2 = ROOT / "research" / "path_a_round2_2026_12_29"
PAPER_DEC28 = ROOT / "research" / "paper_2026_12_28"

UPSTREAM_DAILY_REL = "research/admissions_audit/upstream_daily.csv"
UPSTREAM_DAILY_URL = (
    "https://raw.githubusercontent.com/prottoy94/Machine_Learning_Project/"
    "fdab7e07f8d6c2bf8c1af03f3c3789db4343d161/Dataset.csv"
)
PRIVATE_DRAFT_NAMES = frozenset({"template.md", "workshop.md", "references.txt"})


def sha256_file(path: Path) -> str:
    """Return the lowercase hex SHA-256 digest of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_digests(root: Path, expected: dict[str, str]) -> None:
    """Verify that every relative path under root exists and matches its SHA-256 digest."""
    for rel, digest in expected.items():
        target = root / rel
        if not target.is_file():
            raise FileNotFoundError(
                f"Missing required input: {rel}. Run with --fetch to retrieve pinned inputs."
            )
        actual = sha256_file(target)
        if actual != digest:
            raise ValueError(
                f"Checksum mismatch for {rel}: expected {digest}, got {actual}"
            )


def drafts_present(root: Path = ROOT) -> bool:
    """Return True when unpublished draft manuscript templates exist locally."""
    r2 = root / "research" / "path_a_round2_2026_12_29"
    return (r2 / "template.md").is_file() and (r2 / "manuscript.md").is_file()


def fetch_pinned_inputs(root: Path = ROOT, timeout: float = 30.0) -> None:
    """Download missing pinned external files and verify their SHA-256 digests."""
    src_dir = str(root / "src")
    if src_dir not in sys.path:
        sys.path.insert(0, src_dir)
    from dengue.data import fetch as fetch_raw_panel

    fetch_raw_panel(root)

    daily_path = root / UPSTREAM_DAILY_REL
    if not daily_path.is_file():
        daily_path.parent.mkdir(parents=True, exist_ok=True)
        resp = requests.get(UPSTREAM_DAILY_URL, timeout=timeout)
        resp.raise_for_status()
        daily_path.write_bytes(resp.content)

    input_hashes: dict[str, str] = json.loads(
        (root / "config" / "input_hashes.json").read_text(encoding="utf8")
    )
    required_inputs = {
        key: val for key, val in input_hashes.items() if not key.startswith("archive/")
    }
    verify_digests(root, required_inputs)

    audit_hashes: dict[str, str] = json.loads(
        (root / "config" / "admissions_audit_hashes.json").read_text(encoding="utf8")
    )
    required_audit = {
        key: val
        for key, val in audit_hashes.items()
        if not key.endswith("guideline.pdf")
    }
    verify_digests(root, required_audit)


def build_env(root: Path = ROOT) -> dict[str, str]:
    """Return environment variables with PYTHONPATH and MYPYPATH configured."""
    env = os.environ.copy()
    src = str((root / "src").resolve())
    first = str((root / "research" / "path_a_2026_12_29").resolve())
    second = str((root / "research" / "path_a_round2_2026_12_29").resolve())
    dec28 = str((root / "research" / "paper_2026_12_28").resolve())
    env["PYTHONPATH"] = src
    env["MYPYPATH"] = os.pathsep.join([src, first, second, dec28])
    return env


def run_step(args: Sequence[str], root: Path = ROOT) -> None:
    """Execute a subprocess step and fail fast on non-zero exit."""
    print(f"==> {' '.join(args)}", flush=True)
    subprocess.run(list(args), cwd=root, env=build_env(root), check=True)


def pytest_args(py: str, root: Path = ROOT) -> list[str]:
    """Build pytest arguments, excluding draft-text or legacy-archive checks if absent."""
    base = [py, "-m", "pytest", "-q", "-p", "no:cacheprovider"]
    has_archive = (root / "archive").is_dir()
    if drafts_present(root):
        extra = [] if has_archive else ["-k", "not test_published_outputs"]
        return [
            *base,
            *extra,
            "tests",
            "research/review_2026_12_28/test_comparison.py",
            "research/paper_2026_12_28",
            "research/path_a_2026_12_29",
            "research/path_a_round2_2026_12_29",
        ]
    expr = (
        "not journal_only_and_workshop"
        if has_archive
        else "not journal_only_and_workshop and not test_published_outputs"
    )
    return [
        *base,
        "-k",
        expr,
        "tests",
        "research/review_2026_12_28/test_comparison.py",
        "research/paper_2026_12_28/test_replay.py",
        "research/path_a_2026_12_29/test_counts.py",
        "research/path_a_2026_12_29/test_design.py",
        "research/path_a_2026_12_29/test_eval.py",
        "research/path_a_2026_12_29/inputs/era5/test_prepare_era5.py",
        "research/path_a_round2_2026_12_29/test_nb_modes.py",
        "research/path_a_round2_2026_12_29/test_overlap.py",
        "research/path_a_round2_2026_12_29/test_round2.py",
        "research/path_a_round2_2026_12_29/test_holdout_2026.py",
        "research/path_a_round2_2026_12_29/test_prepare_holdout.py",
        "research/path_a_round2_2026_12_29/test_baselines.py",
    ]


DISCRETE_QUANTILE_COLS = frozenset(
    {"q05", "q10", "q25", "q50", "q75", "q90", "q95", "width", "max_q95"}
)
EXACT_KEY_OR_COUNT_COLS = frozenset(
    {
        "h",
        "length",
        "wins",
        "actual",
        "admissions",
        "burden_rank",
        "admissions_jan_nov_2026",
        "penalty",
        "precision",
        "n_inner",
        "min_ncal_months",
        "max_ncal_months",
        "months",
        "ordered_draws",
        "monthly_sign_changes",
        "uncentered_weather_wins",
        "centered_weather_wins",
        *(f"bin_{i}" for i in range(1, 11)),
    }
)
COUNT_SCALE_COLS = frozenset(
    {
        "wis",
        "mae",
        "median_mae",
        "point",
        "total",
        "history_sep_nov_mae",
        "index_sep_nov_mae",
        "median_term",
        "width_term",
        "overforecast",
        "underforecast",
        "wis_centered_index",
        "wis_centered_history",
        "wis_scaled_index",
        "wis_scaled_history",
        "weather_change_centered",
        "weather_change_uncentered",
        "difference_of_changes",
        "median_mae_centered_index",
        "median_mae_scaled_index",
        "width80_centered_index",
        "width80_scaled_index",
        "dod_lower_3m",
        "dod_upper_3m",
        "uncentered_delta",
        "centered_delta",
        "difference",
        "uncentered",
        "centered",
        "change",
        "shift",
        "resample_mean",
    }
)
MIXED_METRIC_COLS = frozenset({"delta", "lower", "upper"})
COUNT_INTERVAL_FILES = frozenset(
    {"r2_wis_components_2026.csv", "r2_resampling_sensitivity.csv"}
)


def assert_csv_close(
    expected_path: Path, actual_path: Path, rtol: float = 1e-4, atol: float = 1e-4
) -> None:
    """Assert identical CSV schema, exact keys/observations, and scale-aware tolerances.

    Continuous log-scale scores and contrasts use strict tolerances (default 1e-4)
    so sign reversals or zero-crossing changes fail immediately (see issue #14).
    Discrete integer quantiles and count-scale admission totals use explicit scoped
    exceptions for cross-platform 1-count NB2 boundary steps (see issue #12).
    """
    if expected_path.read_bytes() == actual_path.read_bytes():
        return
    exp = pd.read_csv(expected_path)
    act = pd.read_csv(actual_path)
    if list(exp.columns) != list(act.columns) or len(exp) != len(act):
        raise ValueError(f"CSV shape/schema mismatch in {expected_path.name}")
    has_metric = "metric" in exp.columns
    has_section = "section" in exp.columns
    is_count_row = (
        exp["metric"].isin({"wis", "median_mae"}).to_numpy(bool)
        if has_metric
        else (
            (exp["section"] == "exact_wis_2026").to_numpy(bool)
            if has_section and expected_path.name == "r2_resampling_sensitivity.csv"
            else np.zeros(len(exp), dtype=bool)
        )
    )
    mixed_cols = (
        {"observed", "resample_mean", "lower", "upper"}
        if expected_path.name == "r2_resampling_sensitivity.csv"
        else MIXED_METRIC_COLS
    )
    for col in exp.columns:
        if pd.api.types.is_bool_dtype(exp[col]):
            if not exp[col].equals(act[col]):
                raise ValueError(
                    f"Boolean column mismatch in {expected_path.name}:{col}"
                )
        elif pd.api.types.is_numeric_dtype(exp[col]):
            exp_arr = exp[col].to_numpy(float)
            act_arr = act[col].to_numpy(float)
            if col in EXACT_KEY_OR_COUNT_COLS or (
                pd.api.types.is_integer_dtype(exp[col])
                and col not in DISCRETE_QUANTILE_COLS
                and col not in COUNT_SCALE_COLS
            ):
                np.testing.assert_array_equal(
                    act_arr,
                    exp_arr,
                    err_msg=f"Exact integer/observation mismatch in {expected_path.name}:{col}",
                )
            elif col in DISCRETE_QUANTILE_COLS:
                np.testing.assert_allclose(
                    act_arr,
                    exp_arr,
                    rtol=1e-4,
                    atol=1.0,
                    equal_nan=True,
                    err_msg=f"Discrete quantile mismatch in {expected_path.name}:{col}",
                )
            elif col in mixed_cols and (
                has_metric or expected_path.name == "r2_resampling_sensitivity.csv"
            ):
                if is_count_row.any():
                    np.testing.assert_allclose(
                        act_arr[is_count_row],
                        exp_arr[is_count_row],
                        rtol=1e-3,
                        atol=0.05,
                        equal_nan=True,
                        err_msg=f"Count-scale mismatch in {expected_path.name}:{col}",
                    )
                if (~is_count_row).any():
                    np.testing.assert_allclose(
                        act_arr[~is_count_row],
                        exp_arr[~is_count_row],
                        rtol=rtol,
                        atol=atol,
                        equal_nan=True,
                        err_msg=f"Log-scale contrast mismatch in {expected_path.name}:{col}",
                    )
            elif col in COUNT_SCALE_COLS or (
                expected_path.name == "r2_wis_components_2026.csv"
                and col in {"lower_3m", "upper_3m"}
            ):
                np.testing.assert_allclose(
                    act_arr,
                    exp_arr,
                    rtol=1e-3,
                    atol=0.05,
                    equal_nan=True,
                    err_msg=f"Count-scale mismatch in {expected_path.name}:{col}",
                )
            elif expected_path.name == "predictions.csv" and col == "wis_log":
                # Single 1-count NB2 discrete step on small count shifts 1/14784 row by 0.00034.
                np.testing.assert_allclose(
                    act_arr,
                    exp_arr,
                    rtol=1e-3,
                    atol=1e-3,
                    equal_nan=True,
                    err_msg=f"Log-WIS mismatch in {expected_path.name}:{col}",
                )
            elif (
                expected_path.name in {"probabilities.csv", "predictions.csv"}
                and col == "pit"
            ):
                # Original uncentered Round-1 routine (calibration.py) retains exact tie equality;
                # allow a single 1/65 rank-tie step (issue #8) while keeping histogram bins exact.
                np.testing.assert_allclose(
                    act_arr,
                    exp_arr,
                    rtol=rtol,
                    atol=1.0 / 65.0,
                    equal_nan=True,
                    err_msg=f"PIT mismatch in {expected_path.name}:{col}",
                )
            elif expected_path.name == "coverage.csv" and col == "pit_mean":
                # Single 0.5/65 tie in uncentered calibration.py shifts 1 division pit_mean by 0.00055.
                np.testing.assert_allclose(
                    act_arr,
                    exp_arr,
                    rtol=1e-3,
                    atol=1e-3,
                    equal_nan=True,
                    err_msg=f"PIT-mean mismatch in {expected_path.name}:{col}",
                )
            else:
                np.testing.assert_allclose(
                    act_arr,
                    exp_arr,
                    rtol=rtol,
                    atol=atol,
                    equal_nan=True,
                    err_msg=f"Numeric mismatch in {expected_path.name}:{col}",
                )
        elif (
            not exp[col].fillna("").astype(str).equals(act[col].fillna("").astype(str))
        ):
            raise ValueError(f"String column mismatch in {expected_path.name}:{col}")


def verify_portable_tables(root: Path = ROOT) -> None:
    """Rebuild Round 1, Round 2, and 2026 holdout CSVs without requiring OS fonts or draft texts."""
    round2_dir = str((root / "research" / "path_a_round2_2026_12_29").resolve())
    src_dir = str((root / "src").resolve())
    for entry in (round2_dir, src_dir):
        if entry not in sys.path:
            sys.path.insert(0, entry)

    from diagnostics_r2 import run as run_r2
    from extension import run as run_round2
    from holdout_2026 import run as run_holdout
    from overlap import check as check_archived
    from paper import article, validate, workshop
    from previous import FROZEN, HERE, T, check_previous, first_round

    has_drafts = drafts_present(root)
    frozen = json.loads((FROZEN / "manifest.json").read_text(encoding="utf8"))
    verify_digests(root, frozen["inputs_and_code"])
    verify_digests(FROZEN, frozen["outputs"])
    input_hashes: dict[str, str] = json.loads(
        (root / "config" / "input_hashes.json").read_text(encoding="utf8")
    )
    verify_digests(
        root,
        {k: v for k, v in input_hashes.items() if not k.startswith("archive/")},
    )
    check_previous()
    check_archived()

    old = json.loads((T / "manifest.json").read_text(encoding="utf8"))
    new = HERE / "tables"
    manifest = json.loads((new / "manifest.json").read_text(encoding="utf8"))
    expected_inputs = (
        manifest["inputs"]
        if has_drafts
        else {
            k: v
            for k, v in manifest["inputs"].items()
            if Path(k).name not in PRIVATE_DRAFT_NAMES
        }
    )
    verify_digests(root, expected_inputs)
    verify_digests(new, manifest["outputs"])

    holdout_manifest = json.loads(
        (new / "holdout_manifest.json").read_text(encoding="utf8")
    )
    verify_digests(HERE, holdout_manifest["inputs"])
    verify_digests(new, holdout_manifest["outputs"])

    r2_manifest = json.loads((new / "r2_manifest.json").read_text(encoding="utf8"))
    verify_digests(
        HERE,
        {k: v for k, v in r2_manifest["inputs"].items() if k.endswith(".py")},
    )
    verify_digests(
        new, {"holdout_manifest.json": r2_manifest["inputs"]["holdout_manifest.json"]}
    )
    verify_digests(new, r2_manifest["outputs"])

    with TemporaryDirectory() as scratch:
        temp = Path(scratch)
        first_round(temp / "previous")
        for key in old["tables"]:
            assert_csv_close(T / key, temp / "previous" / key)

        try:
            run_round2(temp / "tables")
        except FileNotFoundError:
            if has_drafts:
                raise
        for key in manifest["outputs"]:
            assert_csv_close(new / key, temp / "tables" / key)

        run_holdout(temp / "holdout")
        for key in holdout_manifest["outputs"]:
            assert_csv_close(new / key, temp / "holdout" / key)

        run_r2(temp / "holdout")
        for key in r2_manifest["outputs"]:
            assert_csv_close(new / key, temp / "holdout" / key)

        if has_drafts:
            body = article()
            validate(body)
            for name, text in [("manuscript.md", body), ("AI4DPH.md", workshop())]:
                if (HERE / name).read_text(encoding="utf8") != text:
                    raise ValueError(f"Manuscript text mismatch: {name}")

    total_csvs = (
        len(old["tables"])
        + len(manifest["outputs"])
        + len(holdout_manifest["outputs"])
        + len(r2_manifest["outputs"])
    )
    print(f"Verified all {total_csvs} CSVs, manifests, and archived forecast scores.")


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments."""
    parser = argparse.ArgumentParser(
        description="Fetch pinned inputs and run end-to-end verification and test suites."
    )
    parser.add_argument(
        "--fetch",
        action="store_true",
        help="Download any missing pinned third-party inputs and verify SHA-256 digests.",
    )
    parser.add_argument(
        "--fetch-only",
        action="store_true",
        help="Only fetch and verify external inputs without running rebuilds or tests.",
    )
    parser.add_argument(
        "--skip-pdf-bytes",
        action="store_true",
        help="Verify all CSVs and manifests without OS-font PDF byte checks.",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Run the requested reproducibility workflow."""
    args = parse_args(argv)
    if args.fetch or args.fetch_only:
        fetch_pinned_inputs(ROOT)
    if args.fetch_only:
        return 0

    py = sys.executable
    run_step(pytest_args(py, ROOT), ROOT)
    if args.skip_pdf_bytes or not drafts_present(ROOT):
        verify_portable_tables(ROOT)
    else:
        run_step([py, str(ROUND2 / "verify_round2.py")], ROOT)

    run_step(
        [
            py,
            "-m",
            "ruff",
            "check",
            "src/dengue",
            "scripts/reproduce_all.py",
            "tests/test_reproduce_all.py",
            "research/path_a_round2_2026_12_29",
        ],
        ROOT,
    )
    run_step(
        [
            py,
            "-m",
            "ruff",
            "format",
            "--check",
            "src/dengue",
            "scripts/reproduce_all.py",
            "tests/test_reproduce_all.py",
            "research/path_a_round2_2026_12_29",
        ],
        ROOT,
    )
    run_step(
        [
            py,
            "-m",
            "mypy",
            "src/dengue",
            "scripts/reproduce_all.py",
            "research/path_a_round2_2026_12_29",
        ],
        ROOT,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
