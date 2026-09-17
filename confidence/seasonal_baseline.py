"""
confidence/seasonal_baseline.py
OWNER: false-alarm suppression

Builds an expected seasonal NDVI/NDWI envelope per tile footprint from the
multi-year archive (all acquisition dates we have for that footprint,
grouped by month/season), so that a delta between two dates can be judged
against "is this outside the normal seasonal swing for this location" --
not just "is this delta nonzero." This is the core mechanism for treating
seasonal variation as a confound rather than change, per SIH 2.2.3.

Local CPU, simple per-pixel/per-footprint statistics -- no model.
"""
import argparse
import json
from dataclasses import dataclass, asdict

import numpy as np


@dataclass
class SeasonalEnvelope:
    tile_footprint_id: str
    index_name: str  # 'ndvi' | 'ndwi' | 'ndbi'
    month: int
    mean: float
    std: float
    n_observations: int


def build_envelope(footprint_id: str, index_name: str,
                    dated_values: list[tuple[str, np.ndarray]]) -> list[SeasonalEnvelope]:
    """dated_values: list of (acquisition_date_iso, index_array) for ALL
    available usable observations of one tile footprint. Groups by month
    (1-12) and returns per-month mean/std of the tile-mean index value --
    a simple but effective seasonal baseline given our sparse (4-6 dates
    per multi-year window) time series; a smooth harmonic/Fourier fit is a
    reasonable upgrade once more dates are indexed."""
    from collections import defaultdict
    from datetime import datetime

    by_month = defaultdict(list)
    for date_str, arr in dated_values:
        month = datetime.fromisoformat(date_str[:10]).month
        by_month[month].append(float(np.nanmean(arr)))

    envelopes = []
    for month, values in sorted(by_month.items()):
        envelopes.append(SeasonalEnvelope(
            tile_footprint_id=footprint_id,
            index_name=index_name,
            month=month,
            mean=round(float(np.mean(values)), 4),
            std=round(float(np.std(values)), 4) if len(values) > 1 else 0.0,
            n_observations=len(values),
        ))
    return envelopes


def is_within_seasonal_envelope(observed_value: float, envelope: SeasonalEnvelope,
                                 n_std: float = 2.0) -> bool:
    """True if observed_value falls within n_std standard deviations of the
    seasonal mean for that month -- used to downweight a raw index delta
    that's actually just normal seasonal variation."""
    if envelope.n_observations < 2:
        # Not enough history yet for this footprint/month -- can't rule out
        # seasonality, so don't claim confidence either way (caller should
        # treat this as "unknown", not "definitely anomalous").
        return True
    lower = envelope.mean - n_std * envelope.std
    upper = envelope.mean + n_std * envelope.std
    return lower <= observed_value <= upper


def main():
    print(__doc__)
    print("Imported by confidence/confidence_score.py rather than run standalone.")


if __name__ == "__main__":
    main()
