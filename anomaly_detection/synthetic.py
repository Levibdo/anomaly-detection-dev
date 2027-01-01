"""Versioned, artificial dataset; no real equipment or process parameters."""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from math import sin
from random import Random

FEATURE_NAMES = ("sensor_a", "sensor_b", "sensor_c", "sensor_d")
ANOMALY_TYPES = ("high_spike", "low_spike", "correlation_break", "joint_shift")
TRAIN_SIZE, CALIBRATION_SIZE, TEST_SIZE = 1200, 400, 800
DEFAULT_SEED = 20261231
START = datetime(2025, 1, 1, tzinfo=timezone.utc)


@dataclass(frozen=True, slots=True)
class Observation:
    timestamp: datetime
    features: tuple[float | None, ...]
    anomaly_type: str | None = None

    @property
    def is_anomaly(self) -> bool:
        return self.anomaly_type is not None


@dataclass(frozen=True, slots=True)
class Dataset:
    train: tuple[Observation, ...]
    calibration: tuple[Observation, ...]
    test: tuple[Observation, ...]


def _partition(seed: int, index: int, offset: int, size: int, inject: bool) -> tuple[Observation, ...]:
    values = Random(f"{seed}:{index}:values")
    labels = Random(f"{seed}:{index}:labels")
    missing = Random(f"{seed}:{index}:missing")
    selected = labels.sample(range(size), 15 * len(ANOMALY_TYPES)) if inject else []
    injected = {
        position: ANOMALY_TYPES[i // 15]
        for i, position in enumerate(selected)
    }
    rows = []
    for i in range(size):
        t = offset + i
        latent = values.gauss(0, 1) + 0.25 * sin(t / 24)
        a = latent + values.gauss(0, 0.18)
        b = 0.9 * latent + values.gauss(0, 0.18)
        c = -0.7 * latent + values.gauss(0, 0.22)
        d = values.gauss(0, 0.8) + 0.15 * sin(t / 13)
        kind = injected.get(i)
        if kind == "high_spike":
            a += 5.5
        elif kind == "low_spike":
            d -= 5.5
        elif kind == "correlation_break":
            b = -a + 1.2
        elif kind == "joint_shift":
            a += 3.0
            b += 3.0
            c -= 2.5
        features = tuple(None if missing.random() < 0.01 else v for v in (a, b, c, d))
        rows.append(Observation(START + timedelta(minutes=t), features, kind))
    return tuple(rows)


def generate_dataset(seed: int = DEFAULT_SEED) -> Dataset:
    """Generate disjoint chronological partitions; only final test is injected."""
    if type(seed) is not int:
        raise TypeError("seed must be an integer")
    return Dataset(
        _partition(seed, 0, 0, TRAIN_SIZE, False),
        _partition(seed, 1, TRAIN_SIZE, CALIBRATION_SIZE, False),
        _partition(seed, 2, TRAIN_SIZE + CALIBRATION_SIZE, TEST_SIZE, True),
    )
