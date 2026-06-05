# pwt/wvs_loader.py
"""Load WVS Wave 7 US microdata.

Split by responsibility:
- read_dta(): thin pyreadstat I/O wrapper (integration-tested with the real file).
- select_and_decode(): PURE — pick seed codes, blank sentinels to NaN. Unit-tested.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from pwt.codebook import SEED_CODES, WEIGHT_COL, SENTINELS, CODEBOOK

ID_COL = "D_INTERVIEW"
_NUMERIC_SEED = tuple(c for c in SEED_CODES if CODEBOOK[c]["numeric"] or CODEBOOK[c]["scale"] != "类别")
_CATEGORICAL_SEED = tuple(c for c in SEED_CODES if CODEBOOK[c]["scale"] == "类别")


def read_dta(path: str) -> pd.DataFrame:
    """Read a WVS .dta/.sav into a DataFrame (keeps value labels as codes)."""
    import pyreadstat  # imported lazily so unit tests need no native dep
    df, _meta = pyreadstat.read_dta(path)
    return df


def select_and_decode(raw: pd.DataFrame) -> pd.DataFrame:
    """Keep seed codes + weight + id; replace WVS sentinel codes with NaN."""
    required = list(SEED_CODES) + [WEIGHT_COL, ID_COL]
    missing = [c for c in required if c not in raw.columns]
    if missing:
        raise ValueError(f"WVS frame missing required columns: {missing}")

    out = raw[required].copy()
    for code in SEED_CODES:
        if CODEBOOK[code]["scale"] == "类别":
            continue  # categorical: sentinels are not negative ints here
        out[code] = pd.to_numeric(out[code], errors="coerce")
        out.loc[out[code].isin(SENTINELS), code] = np.nan
    return out
