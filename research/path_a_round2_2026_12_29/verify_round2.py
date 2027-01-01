"""Rebuild each round of the analysis in scratch space, including current PDFs."""

import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from diagnostics_r2 import run as run_r2
from extension import run
from holdout_2026 import run as run_holdout
from overlap import check as check_archived
from paper import article, validate, workshop
from plots import draw
from press import render_both
from previous import FROZEN, HERE, ROOT, T, check_previous, first_round
from pypdf import PdfReader
from pypdf.generic import DictionaryObject


def digests(root: Path, entries: dict[str, str]) -> None:
    for name, expected in entries.items():
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Checksum mismatch in {name}")


def compare(a: Path, b: Path) -> None:
    if a.read_bytes() != b.read_bytes():
        raise ValueError(f"Reproduction mismatch in {a}")


def verify() -> None:
    checks = ROOT / "CHECKSUMS.sha256"
    if checks.exists():
        items = {
            name: sha
            for sha, name in (
                line.split("  ", 1)
                for line in checks.read_text(encoding="utf8").splitlines()
            )
        }
        digests(ROOT, items)
        print(f"Verified {len(items)} archive entries.")
    frozen = json.loads((FROZEN / "manifest.json").read_text())
    digests(ROOT, frozen["inputs_and_code"])
    digests(FROZEN, frozen["outputs"])
    input_hashes = json.loads((ROOT / "config/input_hashes.json").read_text())
    digests(
        ROOT,
        {
            k: v
            for k, v in input_hashes.items()
            if not k.startswith("archive/") or (ROOT / k).is_file()
        },
    )
    check_previous()
    check_archived()
    old = json.loads((T / "manifest.json").read_text())
    new = HERE / "tables"
    manifest = json.loads((new / "manifest.json").read_text())
    digests(ROOT, manifest["inputs"])
    digests(new, manifest["outputs"])
    holdout_manifest = json.loads((new / "holdout_manifest.json").read_text())
    digests(HERE, holdout_manifest["inputs"])
    digests(new, holdout_manifest["outputs"])
    r2_manifest = json.loads((new / "r2_manifest.json").read_text())
    digests(
        HERE,
        {k: v for k, v in r2_manifest["inputs"].items() if k.endswith(".py")},
    )
    digests(
        new, {"holdout_manifest.json": r2_manifest["inputs"]["holdout_manifest.json"]}
    )
    digests(new, r2_manifest["outputs"])
    with TemporaryDirectory() as scratch:
        temp = Path(scratch)
        first_round(temp / "previous")
        for key in [*old["tables"], "manifest.json"]:
            compare(T / key, temp / "previous" / key)
        run(temp / "tables")
        for key in [*manifest["outputs"], "manifest.json"]:
            compare(new / key, temp / "tables" / key)
        run_holdout(temp / "holdout")
        for key in [*holdout_manifest["outputs"], "holdout_manifest.json"]:
            compare(new / key, temp / "holdout" / key)
        run_r2(temp / "holdout")
        for key in [*r2_manifest["outputs"], "r2_manifest.json"]:
            compare(new / key, temp / "holdout" / key)
        draw(temp / "figures")
        for fig in ["paired", "trajectories", "calibration", "holdout_2026"]:
            for ext in [".svg", ".png"]:
                compare(HERE / "figures" / (fig + ext), temp / "figures" / (fig + ext))
        body = article()
        validate(body)
        for name, text in [("manuscript", body), ("AI4DPH", workshop())]:
            src = temp / (name + ".md")
            src.write_text(text, encoding="utf8", newline="\n")
            compare(HERE / src.name, src)
        render_both(temp)
        for label, pages in [("manuscript", 27), ("AI4DPH", 2)]:
            pdf = temp / (label + ".pdf")
            compare(HERE / pdf.name, pdf)
            reader = PdfReader(pdf)
            assert len(reader.pages) == pages and all(
                pg.extract_text().strip() for pg in reader.pages
            )
            if label == "AI4DPH":
                assert reader.metadata and not reader.metadata.author
                for pg in reader.pages:
                    resources = pg["/Resources"]
                    assert isinstance(resources, DictionaryObject)
                    fonts = resources["/Font"]
                    assert isinstance(fonts, DictionaryObject)
                    assert all(
                        "TimesNewRoman" in font.get_object()["/BaseFont"]
                        for font in fonts.values()
                    )
                assert "Author" not in workshop()
                print(
                    f"Workshop, {len(workshop().split('## References')[0].split())} words including table markup."
                )
    total_csvs = (
        len(old["tables"])
        + len(manifest["outputs"])
        + len(holdout_manifest["outputs"])
        + len(r2_manifest["outputs"])
    )
    print(
        f"Verified source hashes, {total_csvs} CSVs, four manifests, eight graphics, both manuscripts and both PDFs."
    )


if __name__ == "__main__":
    verify()
