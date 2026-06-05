# tests/test_sim_engine.py
import numpy as np
from pwt.sim_engine import run_simulation, SimConfig
from pwt.llm_nudge import null_nudge, NudgeContext
from pwt.social_graph import build_graph
from pwt.archetype_clusterer import cluster
from pwt.wvs_loader import select_and_decode
from tests.fixtures.mini_wvs import make_mini_wvs

def _setup(k=12, seed=3):
    f = select_and_decode(make_mini_wvs(n=600, seed=seed))
    arcs = cluster(f, k=k, seed=0)
    adj = build_graph(arcs, k_neighbors=3, weak_ties=2, seed=1)
    return arcs, adj

def test_null_nudge_full_confidence_converges_to_consensus():
    arcs, _ = _setup()
    adj = np.ones((len(arcs), len(arcs)))
    cfg = SimConfig(rounds=40, epsilon=1.0, polarization_gain=0.0)
    traj = run_simulation(arcs, adj, null_nudge, "stimulus", cfg)
    stances = np.array([s.stance for s in traj.final_states])
    assert stances.std() < 1e-3  # consensus

def test_strong_pro_choice_stimulus_raises_aggregate():
    arcs, adj = _setup()
    def push_up(ctx: NudgeContext) -> float:
        return min(1.0, ctx.current + 0.3)  # stimulus pushes pro-choice
    cfg = SimConfig(rounds=5, epsilon=0.3, polarization_gain=0.0)
    traj = run_simulation(arcs, adj, push_up, "leak", cfg)
    assert traj.net_shift > 0.0

def test_polarization_gain_prevents_collapse():
    arcs = _setup()[0]
    adj = np.ones((len(arcs), len(arcs)))
    no_guard = run_simulation(arcs, adj, null_nudge, "s",
                              SimConfig(rounds=40, epsilon=1.0, polarization_gain=0.0))
    with_guard = run_simulation(arcs, adj, null_nudge, "s",
                                SimConfig(rounds=40, epsilon=1.0, polarization_gain=0.15))
    sd_no = np.array([s.stance for s in no_guard.final_states]).std()
    sd_yes = np.array([s.stance for s in with_guard.final_states]).std()
    assert sd_yes > sd_no  # guard keeps divergence

def test_deterministic_given_same_inputs():
    arcs, adj = _setup()
    cfg = SimConfig(rounds=6, epsilon=0.4, polarization_gain=0.1)
    a = run_simulation(arcs, adj, null_nudge, "s", cfg)
    b = run_simulation(arcs, adj, null_nudge, "s", cfg)
    assert [s.stance for s in a.final_states] == [s.stance for s in b.final_states]

def test_records_one_aggregate_per_round_plus_initial():
    arcs, adj = _setup()
    cfg = SimConfig(rounds=5, epsilon=0.4, polarization_gain=0.0)
    traj = run_simulation(arcs, adj, null_nudge, "s", cfg)
    assert len(traj.rounds) == 6  # round 0 (initial) + 5 updates
