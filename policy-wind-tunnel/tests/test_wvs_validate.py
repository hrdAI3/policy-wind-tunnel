# tests/test_wvs_validate.py
import numpy as np
import pytest
from pwt.wvs_validate import validate_seed_frame
from pwt.wvs_loader import select_and_decode
from pwt.codebook import SEED_CODES
from tests.fixtures.mini_wvs import make_mini_wvs

def test_valid_frame_reports_n_and_no_missing():
    df = select_and_decode(make_mini_wvs(n=300, seed=2))
    rep = validate_seed_frame(df)
    assert rep["n"] == 300
    assert rep["missing_columns"] == []
    assert rep["weight_present"] is True
    # nonresponse rate is reported per seed code, between 0 and 1
    for code in SEED_CODES:
        assert 0.0 <= rep["nonresponse"][code] <= 1.0

def test_missing_required_column_raises():
    df = select_and_decode(make_mini_wvs(n=50, seed=1)).drop(columns=["Q240"])
    with pytest.raises(ValueError, match="Q240"):
        validate_seed_frame(df)

def test_high_nonresponse_flagged():
    df = select_and_decode(make_mini_wvs(n=200, seed=3))
    df["Q288"] = np.nan  # wipe income → 100% nonresponse
    rep = validate_seed_frame(df)
    assert "Q288" in rep["high_nonresponse"]   # flagged (> 0.3 default)
    assert rep["nonresponse"]["Q288"] == 1.0
