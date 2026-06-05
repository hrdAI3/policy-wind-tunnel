# tests/test_population_seeder.py
import numpy as np
import pandas as pd

from pwt.wvs_loader import select_and_decode
from pwt.population_seeder import resample
from tests.fixtures.mini_wvs import make_mini_wvs

def _frame(n=400, seed=11):
    return select_and_decode(make_mini_wvs(n=n, seed=seed))

def test_resample_returns_requested_n():
    out = resample(_frame(), n=1000, seed=4)
    assert len(out) == 1000

def test_resample_is_deterministic():
    f = _frame()
    a = resample(f, n=300, seed=9)
    b = resample(f, n=300, seed=9)
    assert a.reset_index(drop=True).equals(b.reset_index(drop=True))

def test_high_weight_rows_appear_more_often():
    # one row with a huge weight should dominate the resample
    f = _frame(n=20, seed=1).reset_index(drop=True)
    f.loc[:, "W_WEIGHT"] = 0.01
    f.loc[0, "W_WEIGHT"] = 1000.0
    target_id = f.loc[0, "D_INTERVIEW"]
    out = resample(f, n=2000, seed=2)
    share = (out["D_INTERVIEW"] == target_id).mean()
    assert share > 0.5
