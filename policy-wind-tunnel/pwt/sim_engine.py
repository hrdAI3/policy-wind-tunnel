# pwt/sim_engine.py
"""L3 simulation engine: math backbone (BCM) + LLM persuasion + guards.

Per round: (1) the injected LLM nudge moves each archetype's stance in reaction
to the stimulus, (2) bounded-confidence social influence among graph neighbors
within epsilon, (3) polarization-widening guard against consensus collapse.
Aggregates (weighted mean, undecided share, polarization) recorded each round,
plus the initial state as round 0.
"""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np

from pwt.schema import Archetype
from pwt.stance_seed import seed_stance
from pwt.dynamics import bounded_confidence_step, widen_polarization, undecided_share, weighted_mean
from pwt.llm_nudge import NudgeFn, NudgeContext
from pwt.sim_schema import AgentState, RoundAgg, Trajectory


@dataclass
class SimConfig:
    rounds: int = 6
    epsilon: float = 0.3
    convergence_rate: float = 0.5   # BCM partial-update rate (<1 so the widen guard can counteract contraction)
    polarization_gain: float = 0.1
    undecided_band: float = 0.05


def _neighbor_summary(stances: np.ndarray, adj_row: np.ndarray, i: int) -> str:
    nb = stances[(adj_row > 0)]
    return f"{len(nb)} neighbors, mean stance {nb.mean():.2f}"


def _agg(round_i: int, x: np.ndarray, w: np.ndarray, band: float) -> RoundAgg:
    return RoundAgg(
        round=round_i,
        mean_stance=weighted_mean(x, w),
        undecided_share=undecided_share(x, w, band=band),
        polarization=float(np.sqrt(np.average((x - weighted_mean(x, w)) ** 2, weights=w))),
    )


def run_simulation(
    archetypes: list[Archetype],
    adj: np.ndarray,
    nudge: NudgeFn,
    stimulus: str,
    cfg: SimConfig,
) -> Trajectory:
    w = np.array([a.weight for a in archetypes], dtype=float)
    personas = [str(a.representative.get("D_INTERVIEW", a.archetype_id)) for a in archetypes]
    x = np.array([seed_stance(a.representative) for a in archetypes], dtype=float)

    rounds = [_agg(0, x, w, cfg.undecided_band)]
    for r in range(1, cfg.rounds + 1):
        # 1. LLM persuasion in reaction to stimulus
        x = np.array([
            nudge(NudgeContext(
                persona=personas[i], stimulus=stimulus, current=float(x[i]),
                neighbor_summary=_neighbor_summary(x, adj[i], i),
            )) for i in range(len(archetypes))
        ], dtype=float)
        # 2. bounded-confidence social influence (partial rate so the guard isn't a no-op)
        x = bounded_confidence_step(x, adj, cfg.epsilon, rate=cfg.convergence_rate)
        # 3. polarization guard
        if cfg.polarization_gain > 0.0:
            x = widen_polarization(x, center=weighted_mean(x, w), gamma=cfg.polarization_gain)
        rounds.append(_agg(r, x, w, cfg.undecided_band))

    final = [AgentState(archetype_id=archetypes[i].archetype_id, stance=float(x[i]), weight=float(w[i]))
             for i in range(len(archetypes))]
    return Trajectory(rounds=rounds, final_states=final)
