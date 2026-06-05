# pwt/backtest_harness.py
"""Calibrate L3 hyperparameters against ground-truth subgroup deltas (spec §L4).

Honest generalization: fit on all-but-one subgroup, report the held-out
subgroup's error separately. The sim function is injected so this is testable
with no LLM. Publishes a directional hit-rate (calibration is the product).
"""
from __future__ import annotations

from typing import Any, Callable
import numpy as np

from pwt.subgroups import assign_subgroup
from pwt.scoring import mae, directional_hit, hit_rate
from pwt.ground_truth import GroundTruth
from pwt.backtest_schema import CalibrationResult

SimFn = Callable[[dict], dict[str, float]]  # params -> {subgroup: predicted_delta}


def subgroup_deltas(archetypes, pre: np.ndarray, post: np.ndarray) -> dict[str, float]:
    """Weighted post-minus-pre stance per subgroup, plus the "All" aggregate.

    "All" is the weighted aggregate over every archetype, so the prediction has a
    key matching the ground-truth aggregate (Dobbs has All/Dem/Indep); without it
    the aggregate net shift scores as NaN.
    """
    pre = np.asarray(pre, dtype=float)
    post = np.asarray(post, dtype=float)
    out: dict[str, float] = {}
    subs = {assign_subgroup(a.representative) for a in archetypes}
    for sub in subs:
        idx = [i for i, a in enumerate(archetypes) if assign_subgroup(a.representative) == sub]
        w = np.array([archetypes[i].weight for i in idx], dtype=float)
        out[sub] = float(np.average(post[idx], weights=w) - np.average(pre[idx], weights=w))
    w_all = np.array([a.weight for a in archetypes], dtype=float)
    out["All"] = float(np.average(post, weights=w_all) - np.average(pre, weights=w_all))
    return out


def calibrate(sim_fn: SimFn, gt: GroundTruth, grid: list[dict], held_out: str = "Indep") -> CalibrationResult:
    actual = gt.deltas()
    fit_keys = {k: v for k, v in actual.items() if k != held_out}

    best = None
    for params in grid:
        pred = sim_fn(params)
        fit_pred = {k: pred[k] for k in fit_keys if k in pred}
        err = mae(fit_pred, fit_keys)
        if best is None or err < best[0]:
            best = (err, params, pred)

    fit_error, best_params, best_pred = best
    heldout_error = (abs(best_pred[held_out] - actual[held_out])
                     if held_out in best_pred and held_out in actual else float("nan"))

    scorecard = {
        k: {"predicted": float(best_pred.get(k, float("nan"))),
            "actual": float(actual[k]),
            "error": float(abs(best_pred.get(k, float("nan")) - actual[k]))}
        for k in actual
    }
    hr = hit_rate([directional_hit(best_pred.get(k, 0.0), actual[k]) for k in actual])

    return CalibrationResult(
        best_params=best_params, fit_error=float(fit_error),
        heldout_error=float(heldout_error), scorecard=scorecard, hit_rate=hr,
    )
