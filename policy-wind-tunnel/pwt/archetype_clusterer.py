# pwt/archetype_clusterer.py
"""Cluster the synthetic population into K archetypes (weighted KMeans).

Numeric seed features are weighted-standardized; NaN imputed with the weighted
median; categoricals one-hot encoded. The representative of a cluster is the
member nearest its centroid — a REAL respondent row, not a synthetic centroid,
so personas stay grounded in real answer patterns (spec §L2).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

from pwt.codebook import SEED_CODES, CODEBOOK, WEIGHT_COL
from pwt.schema import Archetype

_NUM = [c for c in SEED_CODES if CODEBOOK[c]["scale"] != "类别"]
_CAT = [c for c in SEED_CODES if CODEBOOK[c]["scale"] == "类别"]


def _feature_matrix(frame: pd.DataFrame) -> np.ndarray:
    num = frame[_NUM].apply(lambda s: s.fillna(s.median()), axis=0)
    feats = [StandardScaler().fit_transform(num.to_numpy(dtype=float))]
    for c in _CAT:
        dummies = pd.get_dummies(frame[c].astype("string"), prefix=c)
        feats.append(dummies.to_numpy(dtype=float))
    return np.hstack(feats)


def cluster(frame: pd.DataFrame, k: int, seed: int = 0) -> list[Archetype]:
    frame = frame.reset_index(drop=True)
    X = _feature_matrix(frame)
    w = frame[WEIGHT_COL].to_numpy(dtype=float)
    km = KMeans(n_clusters=k, random_state=seed, n_init=10)
    labels = km.fit_predict(X, sample_weight=w)

    archetypes: list[Archetype] = []
    for cid in range(k):
        mask = labels == cid
        members = frame[mask]
        # representative = member nearest this centroid
        centroid = km.cluster_centers_[cid]
        d = np.linalg.norm(X[mask] - centroid, axis=1)
        rep_row = members.iloc[int(np.argmin(d))]
        archetypes.append(Archetype(
            archetype_id=cid,
            size=int(mask.sum()),
            weight=float(w[mask].sum()),
            representative=rep_row.to_dict(),
        ))
    return archetypes
