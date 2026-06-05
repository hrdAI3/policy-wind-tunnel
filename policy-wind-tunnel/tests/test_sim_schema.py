# tests/test_sim_schema.py
from pwt.sim_schema import AgentState, RoundAgg, Trajectory

def test_agent_state_roundtrips():
    s = AgentState(archetype_id=1, stance=0.3, weight=2.0)
    assert s.stance == 0.3 and s.weight == 2.0

def test_trajectory_final_mean():
    traj = Trajectory(rounds=[
        RoundAgg(round=0, mean_stance=0.5, undecided_share=0.4, polarization=0.1),
        RoundAgg(round=1, mean_stance=0.62, undecided_share=0.2, polarization=0.25),
    ], final_states=[AgentState(archetype_id=0, stance=0.62, weight=1.0)])
    assert traj.final_mean_stance == 0.62
    assert traj.net_shift == 0.62 - 0.5
