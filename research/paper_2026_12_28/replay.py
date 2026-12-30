"""One-step expanding-window replay with a separate diagnostic for annual labels."""

from math import ceil

import numpy as np
import pandas as pd
from numpy.typing import NDArray
from sources import MONTHS

from dengue.data import Series
from dengue.fitting import Spec, fit, predict

Array = NDArray[np.float64]
SPECS = {
    "history": Spec("state_only"),
    "weather": Spec("climate_only"),
    "weather_history": Spec("climate_state"),
    "suitability_history": Spec("climate_kernel_state"),
    "weather_delayed": Spec("climate_state", lags=(2, 2, 2, 3)),
    "suitability_delayed": Spec("climate_kernel_state", lags=(2, 2, 2, 3)),
    "weather_switch": Spec("climate_only_switch"),
    "weather_history_switch": Spec("climate_state_switch"),
    "suitability_history_switch": Spec("climate_kernel_state_switch"),
}


def point(panel: list[Series], i: int) -> pd.DataFrame:
    """One target month. The annual switch variants are retrospective scenarios."""
    if not 12 <= i < len(MONTHS):
        raise ValueError("Expected at least twelve months of history")
    target = str(MONTHS[i].date())
    origin = str(MONTHS[i - 1].date())
    out = pd.DataFrame(
        {
            "last_month": [s.cases[i - 1] for s in panel],
            "last_year": [s.cases[i - 12] for s in panel],
        },
        index=pd.Index([s.division for s in panel], name="division"),
    )
    for name, spec in SPECS.items():
        model = fit(panel, origin, spec)
        pred = predict(model, panel, target, target).set_index("division")
        out[name] = pred.predicted
    if not np.isfinite(out.to_numpy()).all():
        raise ValueError("Incomplete forecasts")
    return out


def intervals(actual: Array, predicted: Array) -> tuple[Array, Array]:
    """Expanding absolute log-residual bands, pooled over past months and divisions."""
    if actual.shape != predicted.shape or actual.ndim != 2:
        raise ValueError("Expected matching time x division arrays")
    error = np.abs(np.log1p(predicted) - np.log1p(actual))
    widths = np.full((len(actual), 1), np.nan)
    for i in range(1, len(actual)):
        past = error[:i].ravel()
        k = min(ceil(0.8 * (len(past) + 1)), len(past))
        widths[i, 0] = np.partition(past, k - 1)[k - 1]
    z = np.log1p(predicted)
    return np.maximum(0, np.expm1(z - widths)), np.expm1(z + widths)


def replay(panel: list[Series], source: str) -> pd.DataFrame:
    predictions = [point(panel, i) for i in range(12, len(MONTHS))]
    actual = np.stack([s.cases[12:] for s in panel], axis=1)
    result = []
    for name in predictions[0].columns:
        values = np.stack([p[name].to_numpy(float) for p in predictions])
        lower, upper = intervals(actual, values)
        result.append(
            pd.DataFrame(
                {
                    "source": source,
                    "model": name,
                    "month": np.repeat(MONTHS[12:].strftime("%Y-%m"), len(panel)),
                    "division": np.tile(predictions[0].index, len(predictions)),
                    "actual": actual.ravel(),
                    "prediction": values.ravel(),
                    "low": lower.ravel(),
                    "high": upper.ravel(),
                    "period": np.repeat(
                        np.where(MONTHS[12:].year == 2023, "calibration", "evaluation"),
                        len(panel),
                    ),
                    "diagnostic": name.endswith("_switch"),
                }
            )
        )
    return pd.concat(result, ignore_index=True)
