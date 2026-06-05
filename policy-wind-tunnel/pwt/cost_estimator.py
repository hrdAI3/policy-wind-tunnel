# pwt/cost_estimator.py
"""Project the $ cost of a simulation run BEFORE launching it (spec §4).

cost ≈ (archetypes × rounds × interactions) × tokens × model_rate
        × 0.5 (batch) × cached-blend
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class ModelRate:
    in_per_m: float   # USD per 1M input tokens
    out_per_m: float  # USD per 1M output tokens


@dataclass
class CostEstimate:
    usd: float
    calls: int
    over_ceiling: bool


def estimate_cost(
    archetypes: int,
    rounds: int,
    interactions: int,
    in_tokens: int,
    out_tokens: int,
    rate: ModelRate,
    batch: bool = True,
    cached_fraction: float = 0.9,
    ceiling_usd: Optional[float] = None,
) -> CostEstimate:
    calls = archetypes * rounds * interactions
    # cached input billed at 0.1x; fresh input at 1x
    in_blend = cached_fraction * 0.1 + (1.0 - cached_fraction) * 1.0
    in_cost = calls * in_tokens * in_blend / 1e6 * rate.in_per_m
    out_cost = calls * out_tokens / 1e6 * rate.out_per_m
    usd = (in_cost + out_cost) * (0.5 if batch else 1.0)
    over = ceiling_usd is not None and usd > ceiling_usd
    return CostEstimate(usd=usd, calls=calls, over_ceiling=over)
