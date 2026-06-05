# tests/test_backtest_harness.py
import math
import numpy as np
from pwt.backtest_harness import subgroup_deltas, calibrate
from pwt.backtest_schema import CalibrationResult
from pwt.ground_truth import GroundTruth

class _Arc:
    def __init__(self, rep, weight, aid):
        self.representative = rep
        self.weight = weight
        self.archetype_id = aid

def test_subgroup_deltas_pre_post_by_subgroup():
    arcs = [_Arc({"Q240": 2}, 1.0, 0), _Arc({"Q240": 9}, 1.0, 1)]
    pre = np.array([0.6, 0.2])
    post = np.array([0.8, 0.25])
    d = subgroup_deltas(arcs, pre, post)
    assert math.isclose(d["Dem"], 0.2, abs_tol=1e-9)    # 0.8-0.6
    assert math.isclose(d["Rep"], 0.05, abs_tol=1e-9)   # 0.25-0.2

def test_calibrate_picks_best_grid_point_and_holds_out():
    gt = GroundTruth(issue="x", event="y", framing="baseline",
                     by_subgroup={"All": (0.5, 0.56), "Dem": (0.6, 0.73), "Indep": (0.4, 0.47)})
    actual = gt.deltas()  # All 0.06, Dem 0.13, Indep 0.07

    # fake sim: predicted deltas = actual * scale (perfect at scale=1.0)
    def sim_fn(params):
        s = params["scale"]
        return {k: v * s for k, v in actual.items()}

    grid = [{"scale": 0.5}, {"scale": 1.0}, {"scale": 1.5}]
    res = calibrate(sim_fn, gt, grid, held_out="Indep")
    assert isinstance(res, CalibrationResult)
    assert math.isclose(res.best_params["scale"], 1.0, abs_tol=1e-9)
    assert res.fit_error < 1e-9          # perfect fit on {All, Dem}
    assert res.heldout_error < 1e-9      # and generalizes to Indep
    assert set(res.scorecard.keys()) == {"All", "Dem", "Indep"}

def test_calibrate_heldout_excluded_from_fit():
    gt = GroundTruth(issue="x", event="y", framing="baseline",
                     by_subgroup={"All": (0.5, 0.6), "Dem": (0.6, 0.7), "Indep": (0.4, 0.9)})
    actual = gt.deltas()  # All 0.1, Dem 0.1, Indep 0.5

    # sim matches All/Dem (0.1) regardless of scale, never matches Indep
    def sim_fn(params):
        return {"All": 0.1, "Dem": 0.1, "Indep": 0.1}

    res = calibrate(sim_fn, gt, [{"scale": 1.0}], held_out="Indep")
    assert res.fit_error < 1e-9            # fit (All,Dem) is perfect
    assert res.heldout_error > 0.3         # Indep is badly missed but didn't pollute the fit
