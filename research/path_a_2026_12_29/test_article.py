from pathlib import Path


def test_plots(tmp_path: Path) -> None:
    from artwork import draw

    draw(tmp_path)
    for name in ["trajectories", "paired", "calibration"]:
        assert (tmp_path / (name + ".png")).stat().st_size > 45000
        assert "<svg" in (tmp_path / (name + ".svg")).read_text(encoding="utf8")


def test_paper(tmp_path: Path) -> None:
    from article import article, validate
    from pypdf import PdfReader
    from typeset import render

    here = Path(__file__).resolve().parent
    body = article()
    assert body == (here / "manuscript.md").read_text(encoding="utf8")
    validate(body)
    render(here / "manuscript.md", tmp_path / "paper.pdf")
    doc = PdfReader(tmp_path / "paper.pdf")
    assert len(doc.pages) == body.count("<!-- page -->") + 1
    text = " ".join(p.extract_text() for p in doc.pages)
    for value in [
        "0.638",
        "1.313",
        "0.672",
        "171,076",
        "0.717",
        "References",
        "3,433,457",
        "0.0000665",
    ]:
        assert value in text, value
    assert not doc.metadata or not doc.metadata.author


def test_verify_files(tmp_path: Path) -> None:
    import hashlib

    import pytest
    from verify import verify_files

    file = tmp_path / "sample.csv"
    file.write_bytes(b"primary")
    manifest = {"sample.csv": hashlib.sha256(b"primary").hexdigest()}
    verify_files(tmp_path, manifest)
    file.write_bytes(b"changed")
    with pytest.raises(ValueError):
        verify_files(tmp_path, manifest)
