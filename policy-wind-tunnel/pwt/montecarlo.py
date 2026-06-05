# pwt/montecarlo.py
"""Monte Carlo over simulation runs: vary the graph weak-tie randomness by seed,
aggregate final stance into a mean + confidence band (spec §L4 preview).
"""
from __future__ import annotations

import numpy as np

from pwt.schema import Archetype
from pwt.social_graph import build_graph
from pwt.sim_engine import run_simulation, SimConfig
from pwt.llm_nudge import NudgeFn
from pwt.sim_schema import MonteCarloResult


def run_montecarlo(
    archetypes: list[Archetype],
    nudge: NudgeFn,
    stimulus: str,
    cfg: SimConfig,
    k_neighbors: int = 4,
    weak_ties: int = 3,
    n_runs: int = 20,
    seed: int = 0,
    band: tuple[float, float] = (5.0, 95.0),
) -> MonteCarloResult:
    rng = np.random.default_rng(seed)
    finals, shifts = [], []
    for _ in range(n_runs):
        run_seed = int(rng.integers(0, 2**31 - 1))
        adj = build_graph(archetypes, k_neighbors=k_neighbors, weak_ties=weak_ties, seed=run_seed)
        traj = run_simulation(archetypes, adj, nudge, stimulus, cfg)
        finals.append(traj.final_mean_stance)
        shifts.append(traj.net_shift)
    finals = np.array(finals)
    return MonteCarloResult(
        mean_final_stance=float(finals.mean()),
        band_lo=float(np.percentile(finals, band[0])),
        band_hi=float(np.percentile(finals, band[1])),
        mean_net_shift=float(np.mean(shifts)),
        n_runs=n_runs,
    )
