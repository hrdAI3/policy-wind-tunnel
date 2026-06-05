# pwt/scoring.py
"""Pure scoring metrics for the backtest (spec §L4).

normalized_accuracy follows the Park framing: report accuracy relative to a
noise floor (e.g. human test-retest), never absolute. Here it is 1 - mae/noise,
clamped to [0,1].
"""
from __future__ import annotations


def mae(pred: dict[str, float], actual: dict[str, float]) -> float:
    keys = [k for k in pred if k in actual]
    if not keys:
        return float("nan")
    return sum(abs(pred[k] - actual[k]) for k in keys) / len(keys)


def directional_hit(pred_delta: float, actual_delta: float) -> bool:
    return (pred_delta > 0 and actual_delta > 0) or (pred_delta < 0 and actual_delta < 0)


def hit_rate(hits: list[bool]) -> float:
    if not hits:
        return 0.0
    return sum(1 for h in hits if h) / len(hits)


def normalized_accuracy(error: float, noise_floor: float) -> float:
    if noise_floor <= 0:
        return 0.0
    return float(min(1.0, max(0.0, 1.0 - error / noise_floor)))
