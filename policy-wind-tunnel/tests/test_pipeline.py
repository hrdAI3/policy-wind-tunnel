# tests/test_pipeline.py
import numpy as np
from pwt.pipeline import build_population
from tests.fixtures.mini_wvs import make_mini_wvs

def test_pipeline_produces_k_personas_with_qa_blocks():
    raw = make_mini_wvs(n=800, seed=3)
    result = build_population(raw, n_agents=2000, k=12, seed=1)
    assert len(result.personas) == 12
    assert all(p.qa_block for p in result.personas)
    assert result.population_size == 2000

def test_pipeline_preserves_left_right_marginal():
    # weighted mean of Q240 in the synthetic population should track the
    # weight-corrected mean of the source within tolerance (representativeness)
    raw = make_mini_wvs(n=1500, seed=8)
    result = build_population(raw, n_agents=5000, k=15, seed=2)
    src = result.source_frame
    w = src["W_WEIGHT"].to_numpy()
    src_mean = np.average(src["Q240"].fillna(src["Q240"].median()), weights=w)
    pop_mean = result.population["Q240"].mean()
    assert abs(src_mean - pop_mean) < 0.5

def test_pipeline_deterministic():
    raw = make_mini_wvs(n=400, seed=4)
    a = build_population(raw, n_agents=1000, k=6, seed=5)
    b = build_population(raw, n_agents=1000, k=6, seed=5)
    assert [p.qa_block for p in a.personas] == [p.qa_block for p in b.personas]
