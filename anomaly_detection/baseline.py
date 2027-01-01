"""Robust max deviation; calibrate with normal scores only."""
from dataclasses import dataclass
from math import isfinite
from typing import Iterable

from .preprocessing import FeatureRow, RobustPreprocessor


def calibrated_threshold(normal_scores: Iterable[float]) -> float:
    scores = list(normal_scores)
    if not scores or any(
        isinstance(v, bool) or not isinstance(v, (int, float)) or not isfinite(v)
        for v in scores
    ):
        raise ValueError("calibration scores must be nonempty and finite")
    # Nearest rank, 95th percentile. Strict comparison handles ties.
    rank = (95 * len(scores) + 99) // 100
    return float(sorted(scores)[rank - 1])


def flags(scores: Iterable[float], threshold: float) -> tuple[bool, ...]:
    if not isfinite(threshold):
        raise ValueError("threshold must be finite")
    result = []
    for score in scores:
        if not isfinite(score):
            raise ValueError("score must be finite")
        result.append(score > threshold)
    return tuple(result)


@dataclass(frozen=True, slots=True)
class StatisticalBaseline:
    preprocessing: RobustPreprocessor
    threshold: float

    @classmethod
    def fit(cls, training: Iterable[FeatureRow], calibration: Iterable[FeatureRow]) -> "StatisticalBaseline":
        preprocessor = RobustPreprocessor.fit(training)
        threshold = calibrated_threshold(max(map(abs, row)) for row in preprocessor.transform(calibration))
        return cls(preprocessor, threshold)

    def score(self, features: Iterable[FeatureRow]) -> tuple[float, ...]:
        return tuple(max(map(abs, row)) for row in self.preprocessing.transform(features))

    def predict(self, features: Iterable[FeatureRow]) -> tuple[bool, ...]:
        return flags(self.score(features), self.threshold)
