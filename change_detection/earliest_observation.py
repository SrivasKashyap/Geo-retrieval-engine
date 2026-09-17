"""
change_detection/earliest_observation.py
OWNER: change analysis

Walks the full time series of tiles for one AOI footprint and finds the
earliest observation date at which a detected change is supported by
usable (non-cloud-masked, valid) imagery -- SIH 2.2.2's "estimate the
earliest available observation at which the change is supported by usable
imagery." Local CPU, sequential scan over already-computed per-date index
deltas -- no model inference.
"""
import argparse
import json
from dataclasses import dataclass, asdict
from datetime import date


@dataclass
class Observation:
    acquisition_date: str
    tile_id: str
    usable: bool  # from quality_score.py's TileQuality.usable
    change_detected: bool  # from classical_change.py threshold masks (region-level)


@dataclass
class EarliestChangeResult:
    tile_footprint_id: str
    earliest_change_date: str | None
    first_usable_after_change_window_start: str | None
    supporting_tile_id: str | None
    n_usable_observations_checked: int


def find_earliest_supported_change(observations: list[Observation]) -> EarliestChangeResult:
    """observations: chronologically sorted list of Observation for ONE
    tile footprint across all acquisition dates. Returns the earliest date
    where change_detected=True AND usable=True -- i.e. we don't claim a
    change date from a cloudy/low-quality observation even if the index
    delta looks large, since that's exactly the kind of false alarm
    SIH 2.2.3 asks us to suppress."""
    observations = sorted(observations, key=lambda o: o.acquisition_date)
    usable_checked = 0
    earliest = None
    supporting_tile = None

    for obs in observations:
        if not obs.usable:
            continue
        usable_checked += 1
        if obs.change_detected and earliest is None:
            earliest = obs.acquisition_date
            supporting_tile = obs.tile_id

    footprint_id = observations[0].tile_id.rsplit("_", 2)[0] if observations else "unknown"
    return EarliestChangeResult(
        tile_footprint_id=footprint_id,
        earliest_change_date=earliest,
        first_usable_after_change_window_start=observations[0].acquisition_date if observations else None,
        supporting_tile_id=supporting_tile,
        n_usable_observations_checked=usable_checked,
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("observations_json", help="JSON list of {acquisition_date, tile_id, usable, change_detected}")
    args = p.parse_args()

    raw = json.loads(open(args.observations_json).read())
    obs = [Observation(**o) for o in raw]
    result = find_earliest_supported_change(obs)
    print(json.dumps(asdict(result), indent=2))


if __name__ == "__main__":
    main()
