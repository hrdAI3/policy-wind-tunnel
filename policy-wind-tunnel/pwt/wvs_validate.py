# pwt/wvs_validate.py
"""Validate a decoded WVS seed frame before a production run (spec §9 open Qs).

Confirms the real file actually carries the seed codes + weight, and reports
per-item nonresponse so a run can flag thin items (Q71/Q240/Q288) before
trusting them.
"""
from __future__ import annotations

import pandas as pd

from pwt.codebook import SEED_CODES, WEIGHT_COL


def validate_seed_frame(df: pd.DataFrame, nonresponse_threshold: float = 0.3) -> dict:
    missing = [c for c in SEED_CODES if c not in df.columns]
    if missing:
        raise ValueError(f"WVS seed frame missing required columns: {missing}")

    n = len(df)
    nonresponse = {c: float(df[c].isna().mean()) for c in SEED_CODES}
    high = [c for c, r in nonresponse.items() if r > nonresponse_threshold]
    return {
        "n": n,
        "missing_columns": missing,
        "weight_present": WEIGHT_COL in df.columns,
        "nonresponse": nonresponse,
        "high_nonresponse": high,
    }
