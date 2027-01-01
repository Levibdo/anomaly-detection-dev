"""Frozen Isolation Forest; only feature tuples enter fitting and scoring."""
from dataclasses import dataclass
from math import isfinite
from typing import Iterable

from sklearn.ensemble import IsolationForest

from .baseline import calibrated_threshold, flags
from .preprocessing import FeatureRow, RobustPreprocessor

# Protocol v1: chosen before evaluating the holdout. No parameter optimization.
MODEL_RANDOM_STATE = 42
MODEL_ESTIMATORS = 200
MODEL_MAX_SAMPLES = 256


@dataclass(frozen=True, slots=True)
class IsolationDetector:
    preprocessing: RobustPreprocessor
    _forest: IsolationForest
    threshold: float

    @classmethod
    def fit(cls, training: Iterable[FeatureRow], calibration: Iterable[FeatureRow]) -> "IsolationDetector":
        training = tuple(training)
        preprocessor = RobustPreprocessor.fit(training)
        forest = IsolationForest(
            n_estimators=MODEL_ESTIMATORS,
            max_samples=min(MODEL_MAX_SAMPLES, len(training)),
            contamination="auto",
            max_features=1.0,
            bootstrap=False,
            n_jobs=1,
            random_state=MODEL_RANDOM_STATE,
        )
        forest.fit(preprocessor.transform(training))
        scores = tuple(float(-s) for s in forest.score_samples(preprocessor.transform(calibration)))
        threshold = calibrated_threshold(scores)
        return cls(preprocessor, forest, threshold)

    def score(self, features: Iterable[FeatureRow]) -> tuple[float, ...]:
        scores = tuple(float(-s) for s in self._forest.score_samples(self.preprocessing.transform(features)))
        if not all(isfinite(s) for s in scores):
            raise ValueError("non-finite Isolation Forest score")
        return scores

    def predict(self, features: Iterable[FeatureRow]) -> tuple[bool, ...]:
        return flags(self.score(features), self.threshold)
