"""Exploratory summaries of normal training/calibration partitions only."""
from json import dumps
from statistics import StatisticsError, correlation, mean, median, stdev
from typing import Iterable

from .preprocessing import FeatureRow, checked_rows
from .synthetic import DEFAULT_SEED, FEATURE_NAMES, generate_dataset


def describe(features: Iterable[FeatureRow]) -> dict:
    rows = checked_rows(features)
    channels = {}
    for name, column in zip(FEATURE_NAMES, zip(*rows)):
        observed = [v for v in column if v is not None]
        channels[name] = {
            "observed": len(observed),
            "missing": len(rows) - len(observed),
            "mean": mean(observed) if observed else None,
            "median": median(observed) if observed else None,
            "stddev": stdev(observed) if len(observed) >= 2 else None,
            "min": min(observed) if observed else None,
            "max": max(observed) if observed else None,
        }
    pairs = {}
    for i, left in enumerate(FEATURE_NAMES):
        for j in range(i + 1, len(FEATURE_NAMES)):
            right = FEATURE_NAMES[j]
            complete = [(row[i], row[j]) for row in rows if row[i] is not None and row[j] is not None]
            try:
                coefficient = correlation([a for a, _ in complete], [b for _, b in complete])
            except StatisticsError:
                coefficient = None
            pairs[f"{left}:{right}"] = {"count": len(complete), "pearson": coefficient}
    return {"observations": len(rows), "channels": channels, "pairwise_complete_correlations": pairs}


def normal_summary(seed: int = DEFAULT_SEED) -> dict:
    dataset = generate_dataset(seed)
    return {"train": describe(r.features for r in dataset.train),
            "calibration": describe(r.features for r in dataset.calibration)}


if __name__ == "__main__":
    print(dumps(normal_summary(), indent=2, allow_nan=False))
