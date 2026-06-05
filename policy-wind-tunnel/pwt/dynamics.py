# pwt/dynamics.py
"""Pure opinion-dynamics primitives (no LLM). Spec §L3 math backbone.

bounded_confidence_step: Hegselmann-Krause update — each node moves to the mean
opinion of its graph neighbors whose opinion is within `epsilon` (self always
included). High epsilon + connected graph → consensus; epsilon=0 → frozen.
"""
from __future__ import annotations

import numpy as np


def bounded_confidence_step(x: np.ndarray, adj: np.ndarray, epsilon: float, rate: float = 1.0) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    n = x.shape[0]
    out = x.copy()
    for i in range(n):
        connected = adj[i] > 0
        within = np.abs(x - x[i]) <= epsilon
        mask = connected & within
        mask[i] = True  # self always counts
        target = x[mask].mean()
        out[i] = x[i] + rate * (target - x[i])
    return out


def widen_polarization(x: np.ndarray, center: float, gamma: float) -> np.ndarray:
    """Stretch opinions away from `center` by factor (1+gamma); clip to [0,1].

    Anti-consensus-collapse guard (spec §L3): keeps Dem/Rep divergence from
    compressing the way pure-LLM/averaging dynamics otherwise would.
    """
    x = np.asarray(x, dtype=float)
    return np.clip(center + (x - center) * (1.0 + gamma), 0.0, 1.0)


def undecided_share(x: np.ndarray, w: np.ndarray, band: float = 0.05) -> float:
    x = np.asarray(x, dtype=float)
    w = np.asarray(w, dtype=float)
    mask = np.abs(x - 0.5) <= band
    return float(w[mask].sum() / w.sum())


def weighted_mean(x: np.ndarray, w: np.ndarray) -> float:
    x = np.asarray(x, dtype=float)
    w = np.asarray(w, dtype=float)
    return float(np.average(x, weights=w))
