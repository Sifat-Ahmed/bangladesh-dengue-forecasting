"""Build the revision in temporary directories and compare every analytical output."""

import hashlib
import json
import tempfile
from pathlib import Path

from article import article, validate
from artwork import draw
from build_revision import run
from design import FROZEN, HERE, ROOT
from typeset import render


def verify_files(root: Path, entries: dict[str, str]) -> None:
    for name, expected in entries.items():
        f = root / name
        if hashlib.sha256(f.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Checksum mismatch: {f}")


def same(original: Path, new: Path) -> None:
    if original.read_bytes() != new.read_bytes():
        raise ValueError(f"Different output: {original.name}")


def verify() -> None:
    supplied = ROOT / "CHECKSUMS.sha256"
    if supplied.exists():
        lines = supplied.read_text(encoding="utf8").splitlines()
        entries = {name: sha for sha, name in (line.split("  ", 1) for line in lines)}
        verify_files(ROOT, entries)
        print(f"Verified {len(entries)} archive entries.")
    old = json.loads((FROZEN / "manifest.json").read_text())
    verify_files(ROOT, old["inputs_and_code"])
    verify_files(FROZEN, old["outputs"])
    verify_files(ROOT, json.loads((ROOT / "config/input_hashes.json").read_text()))
    manifest = json.loads((HERE / "tables/manifest.json").read_text())
    verify_files(ROOT, manifest["files"])
    verify_files(HERE / "tables", manifest["tables"])
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        run(work / "tables")
        for key in [*manifest["tables"], "manifest.json"]:
            same(HERE / "tables" / key, work / "tables" / key)
        draw(work / "figures")
        for image in (HERE / "figures").iterdir():
            if image.suffix in {".png", ".svg"}:
                same(image, work / "figures" / image.name)
        body = article()
        validate(body)
        (work / "manuscript.md").write_text(body, encoding="utf8", newline="\n")
        same(HERE / "manuscript.md", work / "manuscript.md")
        render(work / "manuscript.md", work / "manuscript.pdf")
        same(HERE / "manuscript.pdf", work / "manuscript.pdf")
    print("Verified historical inputs, all CSVs, manifest, figures, Markdown and PDF.")


if __name__ == "__main__":
    verify()
