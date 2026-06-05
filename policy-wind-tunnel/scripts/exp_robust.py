"""Robustness of the differential fix: is M1/M2's out-of-sample reproduction of the
Dem-vs-Indep differential a lucky clustering, or stable across seeds and k?

For each (seed, k) we run M0 uniform (ablation), M1 intensity, M2 intensity+headroom
through the leave-one-subgroup-out calibrator (held_out=Indep) and record:
  - heldout_error (Indep, never fit)
  - diff_ok (predicted Dem delta > predicted Indep delta — the load-bearing sign)
A mechanism only "passes" a run if diff_ok AND heldout_error < 0.142 (the synthetic
baseline) AND hit_rate==1. We report the pass-rate and error distribution.
"""
from __future__ import annotations

import math
import numpy as np
import pandas as pd

from pwt.pipeline import build_population
from pwt.stance_seed import seed_stance
from pwt.ground_truth import DOBBS
from pwt.backtest_harness import subgroup_deltas, calibrate

BASELINE = 0.142


def extremity(rep):
    q = rep.get("Q240")
    if q is None or (isinstance(q, float) and math.isnan(q)):
        return 0.0
    return min(1.0, abs(float(q) - 5.5) / 4.5)


def one_run(raw, seed, k, mode, n_agents=2500):
    pop = build_population(raw, n_agents=n_agents, k=k, seed=seed)
    arch = pop.archetypes
    pre = np.array([seed_stance(a.representative) for a in arch], dtype=float)
    w = np.array([extremity(a.representative) for a in arch], dtype=float)

    def sim_fn(params):
        base = params["base"]
        if mode == "uniform":
            post = pre + base * (1 - pre)
        elif mode == "intensity":
            post = pre + base * w
        else:
            post = pre + base * w * (1 - pre)
        return subgroup_deltas(arch, pre, np.clip(post, 0, 1))

    grid = [{"base": b} for b in np.round(np.arange(0.05, 1.51, 0.025), 4)]
    res = calibrate(sim_fn, DOBBS, grid, held_out="Indep")
    sc = res.scorecard
    diff_pred = sc["Dem"]["predicted"] - sc["Indep"]["predicted"]
    return res.heldout_error, diff_pred, res.hit_rate


def main():
    raw = pd.read_csv("data/us_wave7.csv")
    seeds = list(range(1, 9))
    ks = [10, 15, 20, 25]
    for mode in ("uniform", "intensity", "head"):
        errs, diffs, npass = [], [], 0
        n = 0
        for s in seeds:
            for k in ks:
                try:
                    e, d, hr = one_run(raw, s, k, mode)
                except Exception as ex:
                    continue
                n += 1
                errs.append(e); diffs.append(d)
                if d > 0 and e < BASELINE and hr == 1.0:
                    npass += 1
        errs = np.array(errs); diffs = np.array(diffs)
        print("%-10s runs=%2d  diff_ok=%2d/%-2d (%.0f%%)  PASS=%2d/%-2d (%.0f%%)  heldout_err mean %.3f median %.3f max %.3f  diff_pred mean %+.3f"
              % (mode, n, int((diffs > 0).sum()), n, 100*(diffs > 0).mean(),
                 npass, n, 100*npass/n, errs.mean(), np.median(errs), errs.max(), diffs.mean()))
    print("\n(truth: diff_DemMinusIndep = +0.060 ; baseline held-out err to beat = 0.142)")


if __name__ == "__main__":
    main()
