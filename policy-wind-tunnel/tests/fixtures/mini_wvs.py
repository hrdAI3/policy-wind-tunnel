# tests/fixtures/mini_wvs.py
"""Build a tiny synthetic WVS-like DataFrame for unit tests.

Mirrors the column layout of the real Wave 7 US file (seed Q-codes + W_WEIGHT +
D_INTERVIEW id) so loader/seeder/clusterer can be tested with no real file.
"""
import numpy as np
import pandas as pd

from pwt.codebook import CODEBOOK, SEED_CODES, WEIGHT_COL, SENTINELS

# rough plausible value ranges per code for synthetic draws
_RANGES = {
    "Q57": (1, 2), "Q18": (1, 2), "Q22": (1, 2), "Q260": (1, 2),
    "Y002": (0, 2), "Q240": (1, 10), "Q250": (1, 10), "Q288": (1, 10),
    "Q262": (18, 90), "Q275R": (1, 4), "Q171": (1, 7), "Q172": (1, 8),
}
_DEFAULT_4PT = (1, 4)
_CATEGORICAL = {"Q289": ["Protestant", "Catholic", "None", "Other"],
                "N_REGION_ISO": ["US-CA", "US-TX", "US-NY", "US-FL"]}


def make_mini_wvs(n: int = 200, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    cols = {}
    for code in SEED_CODES:
        if code in _CATEGORICAL:
            cols[code] = rng.choice(_CATEGORICAL[code], size=n)
        else:
            lo, hi = _RANGES.get(code, _DEFAULT_4PT)
            cols[code] = rng.integers(lo, hi + 1, size=n)
    df = pd.DataFrame(cols)
    # inject sentinels into ~3% of numeric cells
    for code in SEED_CODES:
        if code not in _CATEGORICAL:
            mask = rng.random(n) < 0.03
            df.loc[mask, code] = rng.choice(SENTINELS, size=mask.sum())
    df[WEIGHT_COL] = rng.uniform(0.3, 2.5, size=n).round(3)
    df["D_INTERVIEW"] = [f"US-{i:05d}" for i in range(n)]
    return df
