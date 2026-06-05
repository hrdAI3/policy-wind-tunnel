# tests/test_social_graph.py
import numpy as np
from pwt.social_graph import build_graph
from pwt.archetype_clusterer import cluster
from pwt.wvs_loader import select_and_decode
from tests.fixtures.mini_wvs import make_mini_wvs

def _archetypes(k=12, seed=3):
    f = select_and_decode(make_mini_wvs(n=600, seed=seed))
    return cluster(f, k=k, seed=0)

def test_adjacency_is_square_symmetric_with_self_loops():
    arcs = _archetypes(k=10)
    adj = build_graph(arcs, k_neighbors=3, weak_ties=2, seed=1)
    assert adj.shape == (10, 10)
    assert np.allclose(adj, adj.T)         # undirected
    assert np.allclose(np.diag(adj), 1.0)  # self loops

def test_every_node_has_at_least_k_neighbors():
    arcs = _archetypes(k=15)
    adj = build_graph(arcs, k_neighbors=4, weak_ties=0, seed=1)
    # off-diagonal degree >= k_neighbors for each node
    deg = (adj > 0).sum(axis=1) - 1  # minus self
    assert (deg >= 4).all()

def test_deterministic_given_seed():
    arcs = _archetypes(k=10)
    a = build_graph(arcs, k_neighbors=3, weak_ties=3, seed=7)
    b = build_graph(arcs, k_neighbors=3, weak_ties=3, seed=7)
    assert np.array_equal(a, b)

def test_weak_ties_add_edges():
    arcs = _archetypes(k=20)
    base = build_graph(arcs, k_neighbors=3, weak_ties=0, seed=2)
    more = build_graph(arcs, k_neighbors=3, weak_ties=5, seed=2)
    assert (more > 0).sum() >= (base > 0).sum()
