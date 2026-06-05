# tests/test_backtest_run.py
import pytest
from pwt.backtest_run import run_dobbs_backtest, preflight_cost, BudgetExceeded
from pwt.backtest_schema import CalibrationResult
from pwt.llm_nudge import synthetic_reactive_nudge
from pwt.cost_estimator import ModelRate
from tests.fixtures.mini_wvs import make_mini_wvs

def _fixture_loader(_path):
    return make_mini_wvs(n=900, seed=3)

def test_runs_with_injected_loader_and_nudge():
    res = run_dobbs_backtest(
        dta_path="IGNORED", nudge=synthetic_reactive_nudge(step=0.12),
        loader=_fixture_loader, k=12, n_agents=2000, n_runs=4, seed=1,
        grid=[{"rounds": 4, "epsilon": 0.3, "polarization_gain": 0.1}],
        rate=ModelRate(in_per_m=1.0, out_per_m=5.0), cost_ceiling=1e9,
    )
    assert isinstance(res, CalibrationResult)
    assert "All" in res.scorecard
    import math
    assert math.isfinite(res.scorecard["All"]["predicted"])

def test_preflight_cost_scales_with_grid_and_runs():
    rate = ModelRate(in_per_m=1.0, out_per_m=5.0)
    est = preflight_cost(k=25, rounds=6, grid_size=8, n_runs=20,
                         in_tokens=800, out_tokens=200, rate=rate)
    assert est.calls == 25 * 6 * 8 * 20
    assert est.usd > 0

def test_over_ceiling_raises_budget_exceeded():
    with pytest.raises(BudgetExceeded):
        run_dobbs_backtest(
            dta_path="IGNORED", nudge=synthetic_reactive_nudge(),
            loader=_fixture_loader, k=25, n_agents=2000, n_runs=20,
            grid=[{"rounds": 6, "epsilon": 0.3, "polarization_gain": 0.1}] * 8,
            rate=ModelRate(in_per_m=5.0, out_per_m=25.0),
            cost_ceiling=0.0001, batch=False, cached_fraction=0.0,
        )
