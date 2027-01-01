"""Mid-search trigger policies for AtlasAdaptiveHNSW+QuantCutover."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

from filtered_ann_lab.index.sprt import WaldSPRT, sprt_config_for_selectivity

TRIGGER_POLICIES: tuple[str, ...] = ("WaldSPRT", "NaiveWindow", "BudgetOnly", "UpfrontOnly")

TRIGGER_MODE_OFF = 0
TRIGGER_MODE_WALD = 1
TRIGGER_MODE_NAIVE = 2

NAIVE_WINDOW = 30
NAIVE_RATE_THRESHOLD = 0.05
NAIVE_RING_CAP = 64


def trigger_mode_for_policy(policy: str) -> int:
    if policy == "WaldSPRT":
        return TRIGGER_MODE_WALD
    if policy == "NaiveWindow":
        return TRIGGER_MODE_NAIVE
    if policy in ("BudgetOnly", "UpfrontOnly"):
        return TRIGGER_MODE_OFF
    raise ValueError(f"unknown trigger policy {policy}")


def detector_enabled(policy: str) -> bool:
    return policy in ("WaldSPRT", "NaiveWindow")


def budget_enabled(policy: str) -> bool:
    return policy != "UpfrontOnly"


def atlas_cutover_enabled(policy: str) -> bool:
    return policy != "UpfrontOnly"


@dataclass
class TriggerDecision:
    fired: bool
    observations: int
    passes: int
    reason: str


class NaiveWindow:
    """Fixed sliding-window collapse rule: fire when the last W pass rate < tau."""

    def __init__(self, window: int = NAIVE_WINDOW, threshold: float = NAIVE_RATE_THRESHOLD) -> None:
        if window <= 0:
            raise ValueError("window must be positive")
        if not (0.0 < threshold < 1.0):
            raise ValueError("threshold must be in (0, 1)")
        self.window = int(window)
        self.threshold = float(threshold)
        self._bits: deque[bool] = deque()
        self.n = 0
        self.passes = 0
        self.window_passes = 0
        self.decision = "continue"

    def update(self, authorized: bool) -> str:
        if self.decision != "continue":
            return self.decision
        bit = bool(authorized)
        self.n += 1
        if bit:
            self.passes += 1
        if len(self._bits) == self.window:
            old = self._bits.popleft()
            if old:
                self.window_passes -= 1
        self._bits.append(bit)
        if bit:
            self.window_passes += 1
        if len(self._bits) >= self.window:
            rate = self.window_passes / float(self.window)
            if rate < self.threshold:
                self.decision = "collapse"
        return self.decision

    def run(self, observations: list[bool] | tuple[bool, ...]) -> str:
        for bit in observations:
            decision = self.update(bool(bit))
            if decision != "continue":
                return decision
        return self.decision


class BudgetOnlyDetector:
    """No collapse detector: mid-search cutover is left to the hard work budget."""

    def __init__(self) -> None:
        self.n = 0
        self.passes = 0
        self.decision = "continue"

    def update(self, authorized: bool) -> str:
        self.n += 1
        if authorized:
            self.passes += 1
        return self.decision

    def run(self, observations: list[bool] | tuple[bool, ...]) -> str:
        for bit in observations:
            self.update(bool(bit))
        return self.decision


class UpfrontOnlyDetector:
    """No mid-search detector and no work-budget cutover."""

    def __init__(self) -> None:
        self.n = 0
        self.passes = 0
        self.decision = "continue"

    def update(self, authorized: bool) -> str:
        self.n += 1
        if authorized:
            self.passes += 1
        return self.decision

    def run(self, observations: list[bool] | tuple[bool, ...]) -> str:
        for bit in observations:
            self.update(bool(bit))
        return self.decision


def make_detector(policy: str, selectivity: float = 0.25, window: int | None = None):
    if policy == "WaldSPRT":
        cfg = sprt_config_for_selectivity(selectivity, window=window or 24)
        return WaldSPRT(cfg)
    if policy == "NaiveWindow":
        return NaiveWindow(window=window or NAIVE_WINDOW, threshold=NAIVE_RATE_THRESHOLD)
    if policy == "BudgetOnly":
        return BudgetOnlyDetector()
    if policy == "UpfrontOnly":
        return UpfrontOnlyDetector()
    raise ValueError(f"unknown trigger policy {policy}")


__all__ = [
    "TRIGGER_POLICIES",
    "TRIGGER_MODE_OFF",
    "TRIGGER_MODE_WALD",
    "TRIGGER_MODE_NAIVE",
    "NAIVE_WINDOW",
    "NAIVE_RATE_THRESHOLD",
    "NAIVE_RING_CAP",
    "BudgetOnlyDetector",
    "NaiveWindow",
    "TriggerDecision",
    "UpfrontOnlyDetector",
    "atlas_cutover_enabled",
    "budget_enabled",
    "detector_enabled",
    "make_detector",
    "trigger_mode_for_policy",
]
