"""One-command reconstruction of all current result tables and figures."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .data import fetch, load_panel, sha256
from .earlier import earlier_benchmarks
from .experiments import (
    kernel_sensitivity,
    memory_reconstruction,
    national_reconstruction,
    panel_reconstruction,
    panel_switch,
    save,
)
from .reporting import comparison, figures, manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path, default=Path("results"))
    parser.add_argument(
        "--fetch",
        action="store_true",
        help="Fetch missing pinned development climate inputs",
    )
    args = parser.parse_args()
    root = args.root.resolve()
    out = args.output if args.output.is_absolute() else root / args.output
    out.mkdir(parents=True, exist_ok=True)
    if args.fetch:
        fetch(root)
    lock = root / "config/input_hashes.json"
    expected = json.loads(lock.read_text(encoding="utf-8"))
    for name, checksum in expected.items():
        if sha256(root / name) != checksum:
            raise ValueError(f"Input hash mismatch: {name}")
    panel, qa = load_panel(root)
    save(qa, out, "source_qa_v0_4.csv")
    for label, action in (
        ("v0.2/v0.3", lambda: earlier_benchmarks(root, out)),
        ("v0.4", lambda: panel_reconstruction(panel, out)),
        ("v0.5", lambda: memory_reconstruction(panel, out)),
        ("v0.6", lambda: national_reconstruction(root, out)),
        ("panel switch", lambda: panel_switch(panel, out)),
        ("kernel sensitivity", lambda: kernel_sensitivity(panel, out)),
    ):
        print(f"Running {label}", flush=True)
        action()
    comparison(root, out)
    figures(out)
    manifest(root, out)
    print(f"Reconstructed artifacts: {out}", flush=True)


if __name__ == "__main__":
    main()
