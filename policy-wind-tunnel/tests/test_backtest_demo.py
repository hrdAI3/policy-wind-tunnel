# tests/test_backtest_demo.py
import math
from pwt.backtest_demo import run_offline_backtest
from pwt.backtest_schema import CalibrationResult
from tests.fixtures.mini_wvs import make_mini_wvs

def test_offline_backtest_runs_end_to_end():
    raw = make_mini_wvs(n=900, seed=3)
    res = run_offline_backtest(raw, k=15, n_agents=2500, seed=1)
    assert isinstance(res, CalibrationResult)
    assert set(res.scorecard.keys()) <= {"All", "Dem", "Indep", "Rep"}
    assert 0.0 <= res.hit_rate <= 1.0

def test_offline_backtest_scores_the_aggregate_not_nan():
    # the sim must produce an "All" aggregate so the headline net shift is a real
    # number, not NaN (regression: subgroup_deltas previously omitted "All").
    raw = make_mini_wvs(n=900, seed=3)
    res = run_offline_backtest(raw, k=15, n_agents=2500, seed=1)
    assert "All" in res.scorecard
    for key, card in res.scorecard.items():
        assert math.isfinite(card["predicted"]), f"{key} predicted is not finite"
        assert math.isfinite(card["error"]), f"{key} error is not finite"
