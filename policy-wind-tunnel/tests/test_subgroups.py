# tests/test_subgroups.py
import numpy as np
from pwt.subgroups import assign_subgroup, weighted_subgroup_mean

class _Arc:  # minimal stand-in with the fields the function reads
    def __init__(self, rep, weight):
        self.representative = rep
        self.weight = weight

def test_left_is_dem_right_is_rep_center_is_indep():
    assert assign_subgroup({"Q240": 2}) == "Dem"
    assert assign_subgroup({"Q240": 9}) == "Rep"
    assert assign_subgroup({"Q240": 5}) == "Indep"

def test_missing_ideology_defaults_indep():
    assert assign_subgroup({"Q240": float("nan")}) == "Indep"
    assert assign_subgroup({}) == "Indep"

def test_weighted_subgroup_mean_filters_and_weights():
    arcs = [_Arc({"Q240": 2}, 1.0), _Arc({"Q240": 3}, 3.0), _Arc({"Q240": 9}, 5.0)]
    stances = np.array([0.8, 0.4, 0.1])
    # Dem = arcs 0,1 → weighted mean of 0.8(w1),0.4(w3) = (0.8+1.2)/4 = 0.5
    assert np.isclose(weighted_subgroup_mean(arcs, stances, "Dem"), 0.5)

def test_weighted_subgroup_mean_empty_returns_nan():
    arcs = [_Arc({"Q240": 2}, 1.0)]
    stances = np.array([0.8])
    assert np.isnan(weighted_subgroup_mean(arcs, stances, "Rep"))
