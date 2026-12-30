import shutil
from pathlib import Path
from typing import Any, cast

import pytest


def test_artwork(tmp_path: Path) -> None:
    from figures import draw

    draw(tmp_path)
    for name in ["trajectory", "paired_changes"]:
        assert (tmp_path / (name + ".png")).stat().st_size > 25000
        assert "<svg" in (tmp_path / (name + ".svg")).read_text(encoding="utf-8")


def test_formats(tmp_path: Path) -> None:
    from layout import render
    from pypdf import PdfReader

    home = Path(__file__).resolve().parent
    for name, pages in [("manuscript", 10), ("AI4DPH", 2)]:
        render(home / (name + ".md"), tmp_path / (name + ".pdf"))
        # Keep the binary stable even if the bundle is copied elsewhere.
        copy = tmp_path / "copy"
        copy.mkdir(exist_ok=True)
        if name == "manuscript":
            shutil.copytree(home / "figures", copy / "figures")
        shutil.copyfile(home / (name + ".md"), copy / (name + ".md"))
        render(copy / (name + ".md"), copy / (name + ".pdf"))
        assert (tmp_path / (name + ".pdf")).read_bytes() == (
            copy / (name + ".pdf")
        ).read_bytes()
        doc = PdfReader(tmp_path / (name + ".pdf"))
        assert len(doc.pages) == pages
        assert doc.metadata is not None and not doc.metadata.author
        text = " ".join(p.extract_text() for p in doc.pages)
        assert "0.638" in text and "0.672" in text and "sifat" not in text.lower()
        if name == "AI4DPH":
            assert len(text.split("References")[0].split()) < 1000
            assert "Table 1" in text
            assert all(
                "TimesNewRoman" in font.get_object()["/BaseFont"]
                for page in doc.pages
                for font in cast(dict[str, Any], page["/Resources"])["/Font"]
                .get_object()
                .values()
            )


def test_numerical_claims() -> None:
    from check_text import check, validate_references

    check()
    with pytest.raises(ValueError):
        validate_references("No callouts.\n## References\n\n1. Only one.")
