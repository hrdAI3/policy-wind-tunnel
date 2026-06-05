# pwt/backtest_run.py
"""Production Dobbs backtest orchestrator (spec §L4).

Same loop as the offline demo, but with the REAL data loader and REAL LLM nudge
injected, plus a cost preflight that refuses to launch over budget. Loader and
nudge are injected so this stays unit-testable with a fixture + synthetic nudge.
"""
from __future__ import annotations

from typing import Callable
import numpy as np
import pandas as pd

from pwt.pipeline import build_population
from pwt.sim_engine import run_simulation, SimConfig
from pwt.social_graph import build_graph
from pwt.stance_seed import seed_stance
from pwt.ground_truth import DOBBS
from pwt.backtest_harness import subgroup_deltas, calibrate
from pwt.backtest_schema import CalibrationResult
from pwt.cost_estimator import estimate_cost, ModelRate, CostEstimate
from pwt.wvs_loader import read_dta
from pwt.llm_nudge import NudgeFn


class BudgetExceeded(RuntimeError):
    pass


def preflight_cost(k: int, rounds: int, grid_size: int, n_runs: int,
                   in_tokens: int = 800, out_tokens: int = 200,
                   rate: ModelRate | None = None, batch: bool = True,
                   cached_fraction: float = 0.9, ceiling: float | None = None) -> CostEstimate:
    rate = rate or ModelRate(in_per_m=1.0, out_per_m=5.0)
    # one LLM call per archetype, per round, per grid point, per Monte Carlo run
    return estimate_cost(
        archetypes=k, rounds=rounds, interactions=grid_size * n_runs,
        in_tokens=in_tokens, out_tokens=out_tokens, rate=rate,
        batch=batch, cached_fraction=cached_fraction, ceiling_usd=ceiling,
    )


def run_dobbs_backtest(
    dta_path: str,
    nudge: NudgeFn,
    loader: Callable[[str], pd.DataFrame] = read_dta,
    persona_mode: str = "qa",
    k: int = 25,
    n_agents: int = 5000,
    n_runs: int = 20,
    seed: int = 1,
    grid: list[dict] | None = None,
    rate: ModelRate | None = None,
    batch: bool = True,
    cached_fraction: float = 0.9,
    cost_ceiling: float | None = None,
    in_tokens: int = 800,
    out_tokens: int = 200,
) -> CalibrationResult:
    grid = grid or [
        {"rounds": r, "epsilon": e, "polarization_gain": g}
        for r in (3, 6) for e in (0.2, 0.4) for g in (0.0, 0.1)
    ]
    rounds_max = max(p["rounds"] for p in grid)

    est = preflight_cost(k=k, rounds=rounds_max, grid_size=len(grid), n_runs=n_runs,
                         in_tokens=in_tokens, out_tokens=out_tokens, rate=rate,
                         batch=batch, cached_fraction=cached_fraction, ceiling=cost_ceiling)
    if cost_ceiling is not None and est.over_ceiling:
        raise BudgetExceeded(f"projected ${est.usd:.2f} over ceiling ${cost_ceiling:.2f} ({est.calls} calls)")

    raw = loader(dta_path)
    pop = build_population(raw, n_agents=n_agents, k=k, seed=seed, persona_mode=persona_mode)
    archetypes = pop.archetypes
    pre = np.array([seed_stance(a.representative) for a in archetypes], dtype=float)
    adj = build_graph(archetypes, k_neighbors=4, weak_ties=3, seed=seed)

    def sim_fn(params: dict) -> dict:
        cfg = SimConfig(rounds=params["rounds"], epsilon=params["epsilon"],
                        polarization_gain=params["polarization_gain"])
        traj = run_simulation(archetypes, adj, nudge, DOBBS.event, cfg)
        post = np.array([s.stance for s in traj.final_states], dtype=float)
        return subgroup_deltas(archetypes, pre, post)

    return calibrate(sim_fn, DOBBS, grid, held_out="Indep")
