# tests/test_sim_cli.py
from pwt.pipeline import build_population
from pwt.sim_engine import SimConfig
from pwt.montecarlo import run_montecarlo
from pwt.llm_nudge import null_nudge
from tests.fixtures.mini_wvs import make_mini_wvs

def test_population_to_montecarlo_end_to_end():
    raw = make_mini_wvs(n=800, seed=3)
    pop = build_population(raw, n_agents=2000, k=12, seed=1)
    res = run_montecarlo(pop.archetypes, null_nudge, "draft leak",
                         SimConfig(rounds=5, epsilon=0.3, polarization_gain=0.1),
                         k_neighbors=3, weak_ties=4, n_runs=10, seed=1)
    assert res.n_runs == 10
    assert 0.0 <= res.mean_final_stance <= 1.0
