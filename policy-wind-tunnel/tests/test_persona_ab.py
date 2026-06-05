# tests/test_persona_ab.py
from pwt.persona_ab import compare_persona_modes
from pwt.backtest_schema import CalibrationResult

def _result(fit):
    return CalibrationResult(best_params={}, fit_error=fit, heldout_error=fit,
                             scorecard={"All": {"predicted": 0.06, "actual": 0.06, "error": 0.0}},
                             hit_rate=1.0)

def test_ranks_modes_by_fit_error_ascending():
    # injected run_fn: qa fits best (lowest error), narrative worst
    errs = {"qa": 0.01, "hybrid": 0.03, "narrative": 0.05}
    def run_fn(mode):
        return _result(errs[mode])
    ranked = compare_persona_modes(["qa", "narrative", "hybrid"], run_fn)
    assert [m for m, _ in ranked] == ["qa", "hybrid", "narrative"]
    assert ranked[0][0] == "qa"

def test_returns_result_per_mode():
    ranked = compare_persona_modes(["qa", "narrative"], lambda m: _result(0.02))
    assert len(ranked) == 2
    assert all(isinstance(r, CalibrationResult) for _, r in ranked)
