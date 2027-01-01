"""Review-only evaluation of the frozen synthetic protocol."""
from collections import Counter, defaultdict
from math import isfinite
from typing import Iterable

from .baseline import StatisticalBaseline, flags
from .detector import IsolationDetector
from .synthetic import ANOMALY_TYPES, DEFAULT_SEED, generate_dataset


def ratio(numerator: int | float, denominator: int | float) -> float | None:
    return numerator / denominator if denominator else None


def measure(
    labels: Iterable[bool], scores: Iterable[float], threshold: float
) -> dict:
    """Confusion counts and tie-aware average precision; undefined rates are null."""
    labels, scores = tuple(labels), tuple(scores)
    if not labels or len(labels) != len(scores) or any(type(y) is not bool for y in labels):
        raise ValueError("nonempty, aligned Boolean labels and scores required")
    if not isfinite(threshold) or any(not isfinite(s) for s in scores):
        raise ValueError("finite scores and threshold required")
    predictions = flags(scores, threshold)
    tp = sum(y and p for y, p in zip(labels, predictions))
    fp = sum(not y and p for y, p in zip(labels, predictions))
    fn = sum(y and not p for y, p in zip(labels, predictions))
    tn = sum(not y and not p for y, p in zip(labels, predictions))
    positives = tp + fn
    # Equal scores form a single threshold group. AP = sum(delta recall * precision).
    groups = defaultdict(lambda: [0, 0])
    for label, score in zip(labels, scores):
        groups[score][0] += int(label)
        groups[score][1] += 1
    found = inspected = 0
    ap = None if not positives else 0.0
    if ap is not None:
        for score in sorted(groups, reverse=True):
            group_pos, group_size = groups[score]
            found += group_pos
            inspected += group_size
            ap += (group_pos / positives) * (found / inspected)
    return {
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "observations": len(labels), "positives": positives, "alerts": tp + fp,
        "prevalence": ratio(positives, len(labels)),
        "precision": ratio(tp, tp + fp), "recall": ratio(tp, positives),
        "f1": ratio(2 * tp, 2 * tp + fp + fn),
        "false_positive_rate": ratio(fp, fp + tn),
        "average_precision": ap, "threshold": threshold,
    }


def evaluate() -> dict:
    dataset = generate_dataset(DEFAULT_SEED)
    training = tuple(r.features for r in dataset.train)
    calibration = tuple(r.features for r in dataset.calibration)
    methods = {
        "statistical_baseline": StatisticalBaseline.fit(training, calibration),
        "isolation_forest": IsolationDetector.fit(training, calibration),
    }
    # Only after both fits and thresholds are frozen do test features enter scoring.
    test = tuple(r.features for r in dataset.test)
    labels = tuple(r.is_anomaly for r in dataset.test)
    results, points = {}, {}
    for name, model in methods.items():
        scores = model.score(test)
        alerts = flags(scores, model.threshold)
        counts = Counter(r.anomaly_type for r in dataset.test)
        hits = Counter(r.anomaly_type for r, alert in zip(dataset.test, alerts) if alert)
        results[name] = {
            **measure(labels, scores, model.threshold),
            "calibration_alerts": sum(model.predict(calibration)),
            "recall_by_type": {
                kind: {"total": counts[kind], "detected": hits[kind],
                       "recall": ratio(hits[kind], counts[kind])}
                for kind in ANOMALY_TYPES
            },
        }
        points[name] = [{"score": score, "alert": alert} for score, alert in zip(scores, alerts)]
    return {
        "protocol": "v1", "dataset_seed": DEFAULT_SEED,
        "partitions": {"train": len(training), "calibration": len(calibration), "test": len(test)},
        "models": results,
        "observations": [{
            "timestamp": row.timestamp.isoformat(), "injection_type": row.anomaly_type,
            "missing_features": sum(v is None for v in row.features),
            **{name: values[i] for name, values in points.items()},
        } for i, row in enumerate(dataset.test)],
    }
