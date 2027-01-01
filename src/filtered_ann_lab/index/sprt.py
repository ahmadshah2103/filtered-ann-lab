"""Online Wald Sequential Probability Ratio Test for local pass-rate collapse."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class SPRTConfig:
    """Wald SPRT parameters.

    H0: local pass rate is p0 (healthy / near global selectivity).
    H1: local pass rate is p1 (collapsed desert).
    """

    p0: float
    p1: float
    alpha: float = 0.05
    beta: float = 0.05
    window: int = 48

    def __post_init__(self) -> None:
        if not (0.0 < self.p1 < self.p0 < 1.0):
            raise ValueError("require 0 < p1 < p0 < 1")
        if not (0.0 < self.alpha < 1.0 and 0.0 < self.beta < 1.0):
            raise ValueError("alpha and beta must be in (0, 1)")

    @property
    def upper(self) -> float:
        """Accept H1 (collapse) when LLR >= this bound. A = log((1-β)/α)."""
        return math.log((1.0 - self.beta) / self.alpha)

    @property
    def lower(self) -> float:
        """Accept H0 (healthy) when LLR <= this bound. B = log(β/(1-α))."""
        return math.log(self.beta / (1.0 - self.alpha))

    @property
    def ll_one(self) -> float:
        return math.log(self.p1 / self.p0)

    @property
    def ll_zero(self) -> float:
        return math.log((1.0 - self.p1) / (1.0 - self.p0))


def sprt_config_for_selectivity(selectivity: float, window: int = 48) -> SPRTConfig:
    """Condition the detector on global selectivity so deserts are relative."""
    p0 = min(max(float(selectivity), 0.08), 0.85)
    p1 = min(max(p0 * 0.25, 0.01), p0 - 1e-3)
    return SPRTConfig(p0=p0, p1=p1, window=window)


class WaldSPRT:
    """Sequential Bernoulli detector. Decision: continue / healthy / collapse."""

    def __init__(self, config: SPRTConfig) -> None:
        self.config = config
        self.llr = 0.0
        self.n = 0
        self.passes = 0
        self.decision = "continue"

    def update(self, authorized: bool) -> str:
        if self.decision != "continue":
            return self.decision
        self.n += 1
        if authorized:
            self.passes += 1
            self.llr += self.config.ll_one
        else:
            self.llr += self.config.ll_zero
        # LLR = log P(obs|H1)/P(obs|H0). Failures raise LLR toward collapse.
        if self.llr >= self.config.upper:
            self.decision = "collapse"
        elif self.llr <= self.config.lower:
            self.decision = "healthy"
        elif self.n >= self.config.window:
            rate = self.passes / float(self.n)
            # Window exhausted: collapse only if the empirical rate is at/under p1.
            self.decision = "collapse" if rate <= self.config.p1 else "healthy"
        return self.decision

    def run(self, observations: list[bool] | tuple[bool, ...]) -> str:
        for bit in observations:
            decision = self.update(bool(bit))
            if decision != "continue":
                return decision
        return self.decision
