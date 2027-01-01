"""Feature-only preprocessing fitted exclusively on normal training rows."""
from dataclasses import dataclass
from math import isfinite
from statistics import median
from typing import Iterable

from .synthetic import FEATURE_NAMES

FeatureRow = tuple[float | None, ...]


def checked_rows(rows: Iterable[FeatureRow]) -> tuple[FeatureRow, ...]:
    result = []
    for row in rows:
        if len(row) != len(FEATURE_NAMES):
            raise ValueError("unexpected feature count")
        for value in row:
            if value is not None and (
                isinstance(value, bool) or not isinstance(value, (float, int))
                or not isfinite(value)
            ):
                raise ValueError("features must be finite real numbers or None")
        result.append(tuple(row))
    if not result:
        raise ValueError("empty feature matrix")
    return tuple(result)


@dataclass(frozen=True, slots=True)
class RobustPreprocessor:
    centers: tuple[float, ...]
    scales: tuple[float, ...]

    @classmethod
    def fit(cls, training: Iterable[FeatureRow]) -> "RobustPreprocessor":
        rows = checked_rows(training)
        centers, scales = [], []
        for column in zip(*rows):
            observed = [float(v) for v in column if v is not None]
            if not observed:
                raise ValueError("training feature has no observed values")
            center = median(observed)
            mad = median(abs(v - center) for v in observed)
            scale = 1.4826 * mad if mad > 0 else 1.0
            if not isfinite(center) or not isfinite(scale) or scale <= 0:
                raise ValueError("non-finite or invalid fitted parameter")
            centers.append(center)
            scales.append(scale)
        return cls(tuple(centers), tuple(scales))

    def transform(self, rows: Iterable[FeatureRow]) -> tuple[tuple[float, ...], ...]:
        output = []
        for row in checked_rows(rows):
            normalized = tuple(
                ((center if value is None else value) - center) / scale
                for value, center, scale in zip(row, self.centers, self.scales)
            )
            if not all(isfinite(v) for v in normalized):
                raise ValueError("non-finite transformed feature")
            output.append(normalized)
        return tuple(output)
