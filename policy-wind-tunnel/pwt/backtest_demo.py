# pwt/backtest_demo.py
"""Offline end-to-end L4 loop (no API): build population → run the sim under a
grid of hyperparameters with the synthetic reactive nudge → compute subgroup
deltas → calibrate against the Dobbs ground truth. Proves the loop; real
accuracy needs claude_nudge (spec §4).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from pwt.pipeline import build_population
from pwt.sim_engine import run_simulation, SimConfig
from pwt.social_graph import build_graph
from pwt.stance_seed import seed_stance
from pwt.llm_nudge import synthetic_reactive_nudge
from pwt.ground_truth import DOBBS
from pwt.backtest_harness import subgroup_deltas, calibrate
from pwt.backtest_schema import CalibrationResult


def run_offline_backtest(raw: pd.DataFrame, k: int = 15, n_agents: int = 2500,
                         seed: int = 1) -> CalibrationResult:
    pop = build_population(raw, n_agents=n_agents, k=k, seed=seed)
    archetypes = pop.archetypes
    pre = np.array([seed_stance(a.representative) for a in archetypes], dtype=float)
    adj = build_graph(archetypes, k_neighbors=4, weak_ties=3, seed=seed)
    nudge = synthetic_reactive_nudge(step=0.12)

    def sim_fn(params: dict) -> dict:
        cfg = SimConfig(rounds=params["rounds"], epsilon=params["epsilon"],
                        polarization_gain=params["polarization_gain"])
        traj = run_simulation(archetypes, adj, nudge, DOBBS.event, cfg)
        post = np.array([s.stance for s in traj.final_states], dtype=float)
        return subgroup_deltas(archetypes, pre, post)

    grid = [
        {"rounds": r, "epsilon": e, "polarization_gain": g}
        for r in (3, 6) for e in (0.2, 0.4) for g in (0.0, 0.1)
    ]
    return calibrate(sim_fn, DOBBS, grid, held_out="Indep")
