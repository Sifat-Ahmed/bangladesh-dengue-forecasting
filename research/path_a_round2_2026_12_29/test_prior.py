"""Guard the actual cited comparisons as well as numbering."""

import re

import pytest
from paper import article, workshop


def test_relevant_comparisons() -> None:
    for doc in (article(), workshop()):
        body, bib = doc.split("## References", 1)
        for key, doi in [
            ("Fuad", "10.1371/journal.pone.0353069"),
            ("Shafin", "10.21203/rs.3.rs-9022720/v1"),
            ("Islam", "10.1186/s12889-026-30602-7"),
            ("Rahman", "10.5281/zenodo.25581820"),
            ("Khondaker", "10.1098/rsos.260746"),
        ]:
            assert key in body
            assert bib.count(doi + ".") == 1
            n = next(l.split(".")[0] for l in bib.splitlines() if doi in l)
            assert re.search(rf"{key}(?: et al\.)?[^.\n]{{0,160}}\[{n}\]", body)
        assert "2604.18642" not in doc
        assert "preprint" in body.lower()
    text = article().split("## Discussion")[1].split("## References")[0]
    assert "Fuad" in text and "Shafin" in text and "Rahman" in text
    assert "10.1371/journal.pcbi.1010592" in article()


def test_invalid_citations() -> None:
    from literature import check_references

    valid = "A [1,2]. B [1–2].\n\n## References\n\n1. First. doi:10.1111/abc.\n2. Second. doi:10.1111/xyz."
    check_references(valid)
    for bad in [
        valid.replace("[1,2]", "[2,1]"),
        valid.replace("2. Second", "1. Second"),
        valid.replace("/xyz", "/abc"),
        valid.replace("[1,2]", "[3]"),
        valid.replace("1–2", "2–1"),
    ]:
        with pytest.raises(ValueError):
            check_references(bad)
