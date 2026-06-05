# pwt/sim_schema.py
from __future__ import annotations

from typing import List
from pydantic import BaseModel, Field


class AgentState(BaseModel):
    archetype_id: int
    stance: float = Field(..., ge=0.0, le=1.0)
    weight: float


class RoundAgg(BaseModel):
    round: int
    mean_stance: float
    undecided_share: float
    polarization: float = Field(..., description="weighted std of stances")


class Trajectory(BaseModel):
    rounds: List[RoundAgg]
    final_states: List[AgentState]

    @property
    def final_mean_stance(self) -> float:
        return self.rounds[-1].mean_stance

    @property
    def net_shift(self) -> float:
        return self.rounds[-1].mean_stance - self.rounds[0].mean_stance


class MonteCarloResult(BaseModel):
    mean_final_stance: float
    band_lo: float = Field(..., description="lower percentile of final stance across runs")
    band_hi: float = Field(..., description="upper percentile of final stance across runs")
    mean_net_shift: float
    n_runs: int
