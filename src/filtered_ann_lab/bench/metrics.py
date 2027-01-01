"""Recall, latency percentiles, and leak-rate helpers."""

from __future__ import annotations

import numpy as np


def recall_at_k(pred: np.ndarray, truth: np.ndarray, k: int = 10) -> float:
    if truth.size == 0:
        return 1.0 if pred.size == 0 else 0.0
    kk = min(k, int(truth.size))
    truth_set = set(int(x) for x in truth[:kk])
    hit = sum(1 for x in pred[:kk] if int(x) in truth_set)
    return hit / float(kk)


def percentiles_ms(latencies_s: list[float]) -> tuple[float, float]:
    if not latencies_s:
        return 0.0, 0.0
    arr = np.asarray(latencies_s, dtype=np.float64) * 1000.0
    return float(np.percentile(arr, 50)), float(np.percentile(arr, 99))


def leak_rate(returned_ids: list[np.ndarray], authorized_at_epoch: list[set[int]]) -> float:
    total = 0
    leaked = 0
    for ids, allowed in zip(returned_ids, authorized_at_epoch, strict=True):
        for i in ids:
            total += 1
            if int(i) not in allowed:
                leaked += 1
    if total == 0:
        return 0.0
    return leaked / float(total)
