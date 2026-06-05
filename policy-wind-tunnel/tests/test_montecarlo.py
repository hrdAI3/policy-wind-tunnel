# tests/test_montecarlo.py
from pwt.montecarlo import run_montecarlo
from pwt.sim_engine import SimConfig
from pwt.llm_nudge import null_nudge, NudgeContext
from pwt.archetype_clusterer import cluster
from pwt.wvs_loader import select_and_decode
from tests.fixtures.mini_wvs import make_mini_wvs

def _arcs(k=12, seed=3):
    f = select_and_decode(make_mini_wvs(n=600, seed=seed))
    return cluster(f, k=k, seed=0)

def test_returns_band_around_mean():
    arcs = _arcs()
    res = run_montecarlo(arcs, null_nudge, "stim",
                         SimConfig(rounds=5, epsilon=0.3, polarization_gain=0.1),
                         k_neighbors=3, weak_ties=4, n_runs=20, seed=1)
    assert res.n_runs == 20
    assert res.band_lo <= res.mean_final_stance <= res.band_hi

def test_deterministic_given_master_seed():
    arcs = _arcs()
    cfg = SimConfig(rounds=4, epsilon=0.3, polarization_gain=0.0)
    a = run_montecarlo(arcs, null_nudge, "s", cfg, k_neighbors=3, weak_ties=4, n_runs=10, seed=2)
    b = run_montecarlo(arcs, null_nudge, "s", cfg, k_neighbors=3, weak_ties=4, n_runs=10, seed=2)
    assert a.mean_final_stance == b.mean_final_stance
    assert a.band_lo == b.band_lo and a.band_hi == b.band_hi

def test_pro_choice_push_gives_positive_mean_shift():
    arcs = _arcs()
    def push_up(ctx: NudgeContext) -> float:
        return min(1.0, ctx.current + 0.2)
    res = run_montecarlo(arcs, push_up, "leak",
                         SimConfig(rounds=5, epsilon=0.3, polarization_gain=0.0),
                         k_neighbors=3, weak_ties=4, n_runs=15, seed=3)
    assert res.mean_net_shift > 0.0
