# tests/test_wvs_loader.py
import numpy as np
import pandas as pd
import pytest

from pwt.wvs_loader import select_and_decode
from pwt.codebook import SEED_CODES, WEIGHT_COL
from tests.fixtures.mini_wvs import make_mini_wvs

def test_keeps_only_seed_codes_weight_and_id():
    raw = make_mini_wvs(n=100, seed=2)
    raw["JUNK_COL"] = 1
    out = select_and_decode(raw)
    assert "JUNK_COL" not in out.columns
    assert set(SEED_CODES).issubset(out.columns)
    assert WEIGHT_COL in out.columns
    assert "D_INTERVIEW" in out.columns

def test_sentinels_become_nan():
    raw = make_mini_wvs(n=300, seed=5)
    out = select_and_decode(raw)
    # no negative codes survive in numeric seed columns
    numeric = [c for c in SEED_CODES if c not in ("Q289", "N_REGION_ISO")]
    assert not (out[numeric] < 0).any().any()
    assert out["Q71"].isna().any()  # the injected sentinels are now NaN

def test_missing_required_column_raises():
    raw = make_mini_wvs(n=10, seed=1).drop(columns=["Q240"])
    with pytest.raises(ValueError, match="Q240"):
        select_and_decode(raw)
