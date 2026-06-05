# pwt/social_graph.py
"""Wire archetypes into a homophily social graph (spec §L3).

kNN on the archetypes' standardized numeric seed vectors → each archetype
connects to its most value-similar peers (homophily); plus a few random weak
ties for cross-cluster bridges. Returns a symmetric binary adjacency matrix with
self-loops (BCM includes self).
"""
from __future__ import annotations

import numpy as np
from sklearn.preprocessing import StandardScaler

from pwt.codebook import SEED_CODES, CODEBOOK
from pwt.schema import Archetype

_NUM = [c for c in SEED_CODES if CODEBOOK[c]["scale"] != "类别"]


def _feature_rows(archetypes: list[Archetype]) -> np.ndarray:
    rows = []
    for a in archetypes:
        rep = a.representative
        rows.append([
            (float(rep[c]) if rep.get(c) is not None
             and not (isinstance(rep.get(c), float) and np.isnan(rep[c])) else np.nan)
            for c in _NUM
        ])
    M = np.array(rows, dtype=float)
    # column-median impute then standardize
    col_med = np.nanmedian(M, axis=0)
    idx = np.where(np.isnan(M))
    M[idx] = np.take(col_med, idx[1])
    return StandardScaler().fit_transform(M)


def build_graph(
    archetypes: list[Archetype],
    k_neighbors: int = 4,
    weak_ties: int = 3,
    seed: int = 0,
) -> np.ndarray:
    n = len(archetypes)
    X = _feature_rows(archetypes)
    adj = np.eye(n)  # self loops

    # kNN homophily edges
    kk = min(k_neighbors, n - 1)
    for i in range(n):
        d = np.linalg.norm(X - X[i], axis=1)
        d[i] = np.inf
        nn = np.argsort(d)[:kk]
        for j in nn:
            adj[i, j] = 1.0
            adj[j, i] = 1.0

    # random weak ties
    rng = np.random.default_rng(seed)
    for _ in range(weak_ties):
        i, j = rng.integers(0, n, size=2)
        if i != j:
            adj[i, j] = 1.0
            adj[j, i] = 1.0
    return adj
