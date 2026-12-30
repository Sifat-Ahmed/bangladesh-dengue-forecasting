"""Check the editorial changes against the publication and archived weather results."""

from pathlib import Path

import pandas as pd
from paper import article, workshop
from press import render_both
from previous import HERE
from pypdf import PdfReader


def test_brazil_and_genomic_version() -> None:
    text = article()
    discussion = text.split("## Discussion")[1].split("## Conclusion")[0]
    assert "Roster" in discussion and "234 Brazilian municipalities" in discussion
    assert "10.1093/aje/kwac090" in text
    assert "Preprint, v2. doi:10.64898/2026.12.24.26371404" in text


def test_archived_lag_and_tree_results() -> None:
    part = article().split("**Table 7.")[1].split("<!-- page -->")[0]
    assert "forecast origin" in part and "T = t − h" in part and "T − 2" in part
    archived = pd.read_csv(HERE / "evidence" / "matched_scores.csv")
    one = archived.query(
        "h==1 and outcome=='archive' and climate!='none' and "
        "(stage=='S10' or climate=='area MERRA-2, lags 0-2')"
    )
    trees = one[one.model != "Ridge"]
    assert len(trees) == 6 and (trees.delta_mae > 0).all()
    assert "both tree models" in part and "all three" in part
    panel = trees.query("model=='XGBoost' and climate=='Mendeley'").iloc[0]
    assert panel.delta < 0 and f"{-panel.delta:.3f}" in part
    other = one.query("model=='Ridge' and climate!='ERA5'")
    assert len(other) == 2 and (other[["delta", "delta_mae"]] < 0).all().all()


def test_balanced_summaries() -> None:
    abstract = article().split("## Abstract")[1].split("**Conclusions.**")[0]
    results, conclusion = (
        workshop()
        .split("## Results")[1]
        .split("## References")[0]
        .split("## Conclusion")
    )
    assert "122 admissions" in results and "0.028" in results
    assert "122" not in conclusion and "0.028" not in conclusion
    for summary in (abstract, results):
        assert "ERA5" in summary and "both errors" in summary
        assert "tree models" in summary


def test_workshop_reference_spacing(tmp_path: Path) -> None:
    (tmp_path / "manuscript.md").write_text("# Test", encoding="utf8")
    (tmp_path / "AI4DPH.md").write_text(workshop(), encoding="utf8")
    render_both(tmp_path)
    pdf = PdfReader(tmp_path / "AI4DPH.pdf")
    assert len(pdf.pages) == 2
    page = pdf.pages[1].get_contents()
    assert page is not None
    # ReportLab emits PDF word spacing (Tw) to justify lines. Keep that
    # behavior in prose but never stretch author names in the bibliography.
    prose, references = page.get_data().split(b"(References) Tj")
    assert b" Tw" in prose and b"Fuad" in references
    assert b" Tw" not in references
