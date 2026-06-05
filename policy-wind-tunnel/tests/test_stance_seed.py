# tests/test_stance_seed.py
import math
from pwt.stance_seed import seed_stance

def _rep(**over):
    base = {"Q240": 5, "Q171": 4, "Q172": 4, "Q22": 1, "Q239": 2}
    base.update(over)
    return base

def test_secular_left_tolerant_is_pro_choice():
    s = seed_stance(_rep(Q240=1, Q171=7, Q172=8, Q22=2, Q239=4))
    assert s > 0.7

def test_religious_right_intolerant_is_pro_life():
    s = seed_stance(_rep(Q240=10, Q171=1, Q172=1, Q22=1, Q239=1))
    assert s < 0.3

def test_output_clamped_to_unit_interval():
    s = seed_stance(_rep())
    assert 0.0 <= s <= 1.0

def test_missing_items_are_skipped_not_crash():
    s = seed_stance({"Q240": 2, "Q171": float("nan")})  # only one usable item
    assert 0.0 <= s <= 1.0

def test_no_usable_items_defaults_to_center():
    s = seed_stance({"Q240": float("nan")})
    assert math.isclose(s, 0.5)
