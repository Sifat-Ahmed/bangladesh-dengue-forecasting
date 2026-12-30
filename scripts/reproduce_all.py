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
    verify_digests(root, input_hashes)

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


def verify_portable_tables(root: Path = ROOT) -> None:
    """Rebuild Round 1, Round 2, and 2026 holdout CSVs/manifests without OS-font PDF byte checks."""
    round2_dir = str((root / "research" / "path_a_round2_2026_12_29").resolve())
    src_dir = str((root / "src").resolve())
    for entry in (round2_dir, src_dir):
        if entry not in sys.path:
            sys.path.insert(0, entry)

    from extension import run as run_round2
    from holdout_2026 import run as run_holdout
    from overlap import check as check_archived
    from paper import article, validate, workshop
    from previous import FROZEN, HERE, T, check_previous, first_round

    frozen = json.loads((FROZEN / "manifest.json").read_text(encoding="utf8"))
    verify_digests(root, frozen["inputs_and_code"])
    verify_digests(FROZEN, frozen["outputs"])
    verify_digests(
        root,
        json.loads((root / "config" / "input_hashes.json").read_text(encoding="utf8")),
    )
    check_previous()
    check_archived()

    old = json.loads((T / "manifest.json").read_text(encoding="utf8"))
    new = HERE / "tables"
    manifest = json.loads((new / "manifest.json").read_text(encoding="utf8"))
    verify_digests(root, manifest["inputs"])
    verify_digests(new, manifest["outputs"])

    holdout_manifest = json.loads(
        (new / "holdout_manifest.json").read_text(encoding="utf8")
    )
    verify_digests(HERE, holdout_manifest["inputs"])
    verify_digests(new, holdout_manifest["outputs"])

    with TemporaryDirectory() as scratch:
        temp = Path(scratch)
        first_round(temp / "previous")
        for key in [*old["tables"], "manifest.json"]:
            if (T / key).read_bytes() != (temp / "previous" / key).read_bytes():
                raise ValueError(f"Round-1 reproduction mismatch: {key}")

        run_round2(temp / "tables")
        for key in [*manifest["outputs"], "manifest.json"]:
            if (new / key).read_bytes() != (temp / "tables" / key).read_bytes():
                raise ValueError(f"Round-2 reproduction mismatch: {key}")

        run_holdout(temp / "holdout")
        for key in [*holdout_manifest["outputs"], "holdout_manifest.json"]:
            if (new / key).read_bytes() != (temp / "holdout" / key).read_bytes():
                raise ValueError(f"2026 holdout reproduction mismatch: {key}")

        body = article()
        validate(body)
        for name, text in [("manuscript.md", body), ("AI4DPH.md", workshop())]:
            if (HERE / name).read_text(encoding="utf8") != text:
                raise ValueError(f"Manuscript text mismatch: {name}")

    print(
        "Verified all 25 CSVs, three manifests, archived scores, and manuscript text."
    )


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
        help="Verify all CSVs, manifests, and manuscript text without OS-font PDF byte checks.",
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
    run_step(
        [
            py,
            "-m",
            "pytest",
            "-q",
            "-p",
            "no:cacheprovider",
            "tests",
            "research/review_2026_12_28/test_comparison.py",
            "research/paper_2026_12_28",
            "research/path_a_2026_12_29",
            "research/path_a_round2_2026_12_29",
        ],
        ROOT,
    )
    if args.skip_pdf_bytes:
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
