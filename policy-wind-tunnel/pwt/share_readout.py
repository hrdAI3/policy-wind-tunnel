"""Share-based readout (spec §L4 fix for the bounded-stance ceiling artifact).

Gallup measures the SHARE of people identifying pro-choice, which can keep
growing even for an already-pro-choice group as near-threshold members get
mobilized across the 0.5 line. A bounded MEAN saturates and inverts the
Dem-vs-Indep differential; a SHARE-above-threshold does not.
"""
from __future__ import annotations

import numpy as np


def share_above(x: np.ndarray, w: np.ndarray, thr: float = 0.5) -> float:
    """Weighted fraction of agents with latent stance strictly above `thr`."""
    x = np.asarray(x, dtype=float)
    w = np.asarray(w, dtype=float)
    tot = w.sum()
    if tot <= 0:
        return float("nan")
    return float(w[x > thr].sum() / tot)


def subgroup_share_deltas(subgroups, pre: np.ndarray, post: np.ndarray,
                          weights: np.ndarray, thr: float = 0.5) -> dict[str, float]:
    """Per-subgroup change in pro-choice SHARE (post minus pre), plus 'All'.

    `subgroups` is a per-agent list/array of subgroup labels. Mirrors the shape of
    pwt.backtest_harness.subgroup_deltas but on share, not mean.
    """
    subgroups = np.asarray(subgroups)
    pre = np.asarray(pre, dtype=float)
    post = np.asarray(post, dtype=float)
    weights = np.asarray(weights, dtype=float)
    out: dict[str, float] = {}
    for sub in set(subgroups.tolist()):
        m = subgroups == sub
        out[sub] = share_above(post[m], weights[m], thr) - share_above(pre[m], weights[m], thr)
    out["All"] = share_above(post, weights, thr) - share_above(pre, weights, thr)
    return out
