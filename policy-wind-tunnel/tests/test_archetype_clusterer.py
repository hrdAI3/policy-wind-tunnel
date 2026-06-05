# tests/test_archetype_clusterer.py
import numpy as np
import pandas as pd

from pwt.wvs_loader import select_and_decode
from pwt.archetype_clusterer import cluster
from pwt.schema import Archetype
from tests.fixtures.mini_wvs import make_mini_wvs

def _frame(n=600, seed=12):
    return select_and_decode(make_mini_wvs(n=n, seed=seed))

def test_returns_k_archetypes():
    arcs = cluster(_frame(), k=10, seed=3)
    assert len(arcs) == 10
    assert all(isinstance(a, Archetype) for a in arcs)

def test_membership_weights_sum_to_population_weight():
    f = _frame()
    arcs = cluster(f, k=8, seed=1)
    total = sum(a.weight for a in arcs)
    assert np.isclose(total, f["W_WEIGHT"].sum(), rtol=1e-6)

def test_each_archetype_has_a_representative_row():
    arcs = cluster(_frame(), k=5, seed=2)
    for a in arcs:
        assert a.representative["D_INTERVIEW"]
        assert a.size >= 1

def test_deterministic():
    f = _frame()
    a1 = [a.representative["D_INTERVIEW"] for a in cluster(f, k=6, seed=7)]
    a2 = [a.representative["D_INTERVIEW"] for a in cluster(f, k=6, seed=7)]
    assert a1 == a2

def test_two_obvious_blobs_separate():
    # Two value profiles differing ONLY on the ideology axis (Q240).
    # Every other seed column is held CONSTANT so the single signal axis is not
    # drowned by ~20 equal-variance noise dimensions (a 1-signal-vs-many-noise
    # fixture is unrecoverable by KMeans under uniform per-feature scaling).
    base = make_mini_wvs(n=400, seed=4)
    const_numeric = ["Q69", "Q71", "Q72", "Q73", "Q235", "Q236", "Q237",
                     "Q238", "Q239", "Q250", "Y002", "Q57", "Q18", "Q22",
                     "Q262", "Q275R", "Q288", "Q171", "Q172"]
    for col in const_numeric:
        base[col] = 2
    base["Q289"] = "None"
    base["N_REGION_ISO"] = "US-CA"
    left = base.iloc[:200].copy();  left["Q240"] = 1
    right = base.iloc[200:].copy(); right["Q240"] = 10
    f = select_and_decode(pd.concat([left, right], ignore_index=True))
    arcs = cluster(f, k=2, seed=0)
    means = sorted(a.representative["Q240"] for a in arcs)
    assert means[0] <= 3 and means[1] >= 8
