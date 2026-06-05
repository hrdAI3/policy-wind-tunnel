# pwt/backtest_schema.py
from __future__ import annotations

from typing import Any
from pydantic import BaseModel, Field


class CalibrationResult(BaseModel):
    best_params: dict[str, Any]
    fit_error: float = Field(..., description="MAE on the fit subgroups (held-out excluded)")
    heldout_error: float = Field(..., description="absolute error on the held-out subgroup")
    scorecard: dict[str, dict[str, float]] = Field(
        ..., description="subgroup -> {predicted, actual, error}")
    hit_rate: float = Field(..., description="directional hit rate across all subgroups at best params")
