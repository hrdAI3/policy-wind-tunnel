# tests/test_fixture.py
from tests.fixtures.mini_wvs import make_mini_wvs
from pwt.codebook import SEED_CODES, WEIGHT_COL, SENTINELS

def test_fixture_has_all_seed_columns_plus_weight_and_id():
    df = make_mini_wvs(n=200, seed=7)
    for col in SEED_CODES:
        assert col in df.columns, f"missing {col}"
    assert WEIGHT_COL in df.columns
    assert "D_INTERVIEW" in df.columns  # respondent id

def test_fixture_is_deterministic():
    a = make_mini_wvs(n=50, seed=1)
    b = make_mini_wvs(n=50, seed=1)
    assert a.equals(b)

def test_fixture_injects_some_sentinels():
    df = make_mini_wvs(n=500, seed=3)
    # at least one sentinel somewhere in the trust block (so loader has work to do)
    assert df["Q71"].isin(SENTINELS).any()
