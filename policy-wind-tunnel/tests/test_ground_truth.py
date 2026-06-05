# tests/test_ground_truth.py
import math
from pwt.ground_truth import DOBBS, GroundTruth

def test_dobbs_has_aggregate_and_party_pre_post():
    for sub in ("All", "Dem", "Indep"):
        pre, post = DOBBS.by_subgroup[sub]
        assert 0.0 <= pre <= 1.0 and 0.0 <= post <= 1.0

def test_dobbs_deltas_match_research():
    d = DOBBS.deltas()
    assert math.isclose(d["All"], 0.06, abs_tol=1e-9)
    assert math.isclose(d["Dem"], 0.13, abs_tol=1e-9)
    assert math.isclose(d["Indep"], 0.07, abs_tol=1e-9)

def test_dobbs_carries_honest_framing():
    assert "baseline" in DOBBS.framing.lower()
