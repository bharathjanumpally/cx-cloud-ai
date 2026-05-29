from __future__ import annotations

from dataclasses import dataclass
from statistics import median
from typing import Dict, List, Optional


@dataclass(frozen=True)
class SLABreach:
    metric: str
    value: float
    threshold: float
    percentile: str
    breached: bool


class SLAMonitor:
    """Tracks latency and wait-time metrics for customer service workflows."""

    def __init__(self) -> None:
        self._samples: Dict[str, List[float]] = {}
        self._thresholds: Dict[str, tuple[float, str]] = {}

    def define_sla(self, *, metric: str, threshold: float, percentile: str = "p99") -> None:
        self._thresholds[metric] = (threshold, percentile)
        self._samples.setdefault(metric, [])

    def check(self, metric: str, value: float) -> SLABreach:
        self._samples.setdefault(metric, []).append(value)
        threshold, percentile = self._thresholds.get(metric, (value, "single"))
        comparison_value = self.percentile(metric, percentile) if percentile != "single" else value
        return SLABreach(
            metric=metric,
            value=comparison_value,
            threshold=threshold,
            percentile=percentile,
            breached=comparison_value > threshold,
        )

    def percentile(self, metric: str, percentile: str) -> Optional[float]:
        samples = sorted(self._samples.get(metric, []))
        if not samples:
            return None
        if percentile == "p50":
            return float(median(samples))
        rank = {"p90": 0.9, "p95": 0.95, "p99": 0.99}.get(percentile)
        if rank is None:
            raise ValueError(f"Unsupported percentile: {percentile}")
        index = min(len(samples) - 1, max(0, int(round(rank * len(samples) + 0.5)) - 1))
        return float(samples[index])

    def snapshot(self, metric: str) -> Dict[str, Optional[float]]:
        return {
            "p50": self.percentile(metric, "p50"),
            "p90": self.percentile(metric, "p90"),
            "p99": self.percentile(metric, "p99"),
        }
