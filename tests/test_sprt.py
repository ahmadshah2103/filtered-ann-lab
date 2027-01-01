"""Wald-SPRT sequential detector math."""

from __future__ import annotations

from filtered_ann_lab.index.sprt import SPRTConfig, WaldSPRT, sprt_config_for_selectivity


def test_sprt_triggers_early_cutover_on_low_pass_rate():
    cfg = SPRTConfig(p0=0.40, p1=0.08, alpha=0.05, beta=0.05, window=48)
    det = WaldSPRT(cfg)
    # All failures: local pass rate collapsed.
    decision = det.run([False] * 48)
    assert decision == "collapse"
    assert det.n < 48  # crossed the upper boundary before the window ended
    assert det.llr >= cfg.upper


def test_sprt_does_not_falsely_abort_on_high_pass_rate():
    cfg = SPRTConfig(p0=0.40, p1=0.08, alpha=0.05, beta=0.05, window=48)
    det = WaldSPRT(cfg)
    decision = det.run([True] * 48)
    assert decision == "healthy"
    assert det.llr <= cfg.lower or det.n == 48


def test_sprt_mixed_rate_near_p0_stays_healthy_or_continues():
    cfg = sprt_config_for_selectivity(0.40, window=32)
    det = WaldSPRT(cfg)
    # Alternate to realize ~50% pass rate, above p0=0.40.
    obs = [i % 2 == 0 for i in range(32)]
    decision = det.run(obs)
    assert decision != "collapse"


def test_sprt_bounds_match_wald_formula():
    cfg = SPRTConfig(p0=0.5, p1=0.1, alpha=0.05, beta=0.05, window=16)
    assert cfg.upper > 0
    assert cfg.lower < 0
    # A = log((1-beta)/alpha) accepts H1; B = log(beta/(1-alpha)) accepts H0.
    import math

    assert abs(cfg.upper - math.log(0.95 / 0.05)) < 1e-12
    assert abs(cfg.lower - math.log(0.05 / 0.95)) < 1e-12
