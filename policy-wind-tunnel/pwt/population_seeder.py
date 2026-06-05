# pwt/population_seeder.py
"""Seed a synthetic agent population by weighted resampling of WVS rows.

Default + only path for MVP: sample-with-replacement, probability proportional
to W_WEIGHT, so the synthetic society matches US population marginals rather than
the mode-skewed raw sample. (Generative copula/IPF seeder deferred — spec §L1.)
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from pwt.codebook import WEIGHT_COL


def resample(frame: pd.DataFrame, n: int, seed: int = 0) -> pd.DataFrame:
    if WEIGHT_COL not in frame.columns:
        raise ValueError(f"frame missing {WEIGHT_COL}")
    w = frame[WEIGHT_COL].to_numpy(dtype=float)
    w = np.where(np.isfinite(w) & (w > 0), w, 0.0)
    if w.sum() <= 0:
        raise ValueError("all weights are zero/invalid")
    p = w / w.sum()
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(frame), size=n, replace=True, p=p)
    return frame.iloc[idx].reset_index(drop=True)
