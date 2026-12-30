"""Source normalization must refuse missing values and incomplete histories."""

import json
from pathlib import Path

import pytest

from dengue.source_verification import normalize

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "research/source_audit/power_dhaka_2018_2025.json"


def test_saved_primary_climate_has_complete_coverage():
    frame = normalize(SOURCE)
    assert len(frame) == 2861
    assert frame.index.min().strftime("%Y-%m-%d") == "2018-01-01"
    assert frame.index.max().strftime("%Y-%m-%d") == "2025-10-31"


@pytest.mark.parametrize("error", ["sentinel", "unit", "missing_day"])
def test_primary_source_rejects_invalid_response(tmp_path, error):
    data = json.loads(SOURCE.read_text())
    if error == "sentinel":
        data["properties"]["parameter"]["T2M"]["20180101"] = -999
    elif error == "unit":
        data["parameters"]["PRECTOTCORR"]["units"] = "mm/month"
    else:
        for parameter in data["properties"]["parameter"].values():
            parameter.pop("20180101")
    path = tmp_path / "response.json"
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        normalize(path)
