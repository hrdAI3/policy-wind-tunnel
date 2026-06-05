"""Phase-1 verification: can a PRINCIPLED, data-derived mobilization mechanism
reproduce the load-bearing Dem-vs-Indep differential OUT-OF-SAMPLE?

Hypothesis (from CALIBRATION_FINDINGS §2.4): committed partisans mobilize harder
than independents. Operationalize mobilization intensity as IDEOLOGICAL EXTREMITY,
read from the SAME WVS item that defines the subgroup (Q240 left-right), but as a
continuous magnitude |Q240-5.5|/4.5 in [0,1]. This is NOT a per-subgroup knob fit
to Dobbs — it is one structural feature computed per agent; the differential must
EMERGE from the feature distribution, not from tuning.

Shock (pro-choice, dir=+1):  post_i = pre_i + base * w_i * (1 - pre_i)
  - w_i   = mobilization intensity (extremity)        [data-derived, frozen]
  - (1-pre_i) = headroom toward the pro-choice ceiling [structural]
  - base  = the ONLY fitted scalar                     [fit on Dem+All only]

Verification: leave-one-subgroup-out via pwt.backtest_harness.calibrate, held_out
= "Indep". Indep is NEVER in the fit set, so its error is a true out-of-sample
prediction. We compare three mechanisms on the identical population:
  M0 uniform        : post = pre + base*(1-pre)        (no intensity)   <- ablation
  M1 intensity-only : post = pre + base*w              (no headroom)
  M2 intensity+head : post = pre + base*w*(1-pre)      (the hypothesis)
Baseline to beat: the synthetic-nudge demo gave held-out Indep error = 0.142.
"""
from __future__ import annotations

import math
import numpy as np
import pandas as pd

from pwt.pipeline import build_population
from pwt.stance_seed import seed_stance
from pwt.subgroups import assign_subgroup
from pwt.ground_truth import DOBBS
from pwt.backtest_harness import subgroup_deltas, calibrate


def extremity(rep: dict) -> float:
    """Mobilization intensity from ideological extremity. Q240: 1=left..10=right.
    Center (5-6) -> ~0 (independents barely mobilize); poles -> 1 (committed
    partisans mobilize hard). Missing ideology -> 0 (uncommitted)."""
    q = rep.get("Q240")
    if q is None or (isinstance(q, float) and math.isnan(q)):
        return 0.0
    return min(1.0, abs(float(q) - 5.5) / 4.5)


def run(csv="data/us_wave7.csv", k=15, n_agents=2500, seed=1):
    raw = pd.read_csv(csv)
    pop = build_population(raw, n_agents=n_agents, k=k, seed=seed)
    arch = pop.archetypes
    pre = np.array([seed_stance(a.representative) for a in arch], dtype=float)
    w = np.array([extremity(a.representative) for a in arch], dtype=float)

    # report the intensity the mechanism will use, per subgroup (sanity: Dem/Rep > Indep)
    print("--- mean mobilization intensity by subgroup (data-derived, NOT fit) ---")
    for g in ("Dem", "Indep", "Rep"):
        idx = [i for i, a in enumerate(arch) if assign_subgroup(a.representative) == g]
        if idx:
            ww = np.array([arch[i].weight for i in idx])
            print("  %-6s intensity %.3f   mean pre-stance %.3f   n_arch %d"
                  % (g, np.average(w[idx], weights=ww), np.average(pre[idx], weights=ww), len(idx)))

    def make_sim(mode):
        def sim_fn(params):
            base = params["base"]
            if mode == "uniform":      # M0 ablation: no intensity at all
                post = pre + base * (1 - pre)
            elif mode == "intensity":  # M1: intensity, no ceiling headroom
                post = pre + base * w
            else:                       # M2: intensity * headroom (the hypothesis)
                post = pre + base * w * (1 - pre)
            post = np.clip(post, 0.0, 1.0)
            return subgroup_deltas(arch, pre, post)
        return sim_fn

    grid = [{"base": b} for b in np.round(np.arange(0.05, 1.21, 0.025), 4)]

    print("\nmechanism        fit_err  HELDOUT(Indep)  hit   Dem/Indep/All predicted vs actual")
    print("-" * 92)
    results = {}
    for mode in ("uniform", "intensity", "head"):
        res = calibrate(make_sim(mode), DOBBS, grid, held_out="Indep")
        sc = res.scorecard
        diff_pred = sc["Dem"]["predicted"] - sc["Indep"]["predicted"]
        results[mode] = (res, diff_pred)
        print("%-15s  %.4f    %.4f       %.2f  Dem %+.3f/%+.3f  Indep %+.3f/%+.3f  All %+.3f/%+.3f  | diff_pred %+.3f (truth +0.060)"
              % (mode, res.fit_error, res.heldout_error, res.hit_rate,
                 sc["Dem"]["predicted"], sc["Dem"]["actual"],
                 sc["Indep"]["predicted"], sc["Indep"]["actual"],
                 sc["All"]["predicted"], sc["All"]["actual"], diff_pred))

    print("\n--- verdict ---")
    base_err = 0.142  # synthetic-nudge demo held-out Indep error
    for mode in ("uniform", "intensity", "head"):
        res, diff_pred = results[mode]
        diff_ok = diff_pred > 0
        passes = (res.heldout_error < base_err) and diff_ok and (res.hit_rate == 1.0)
        print("  %-10s held-out err %.3f (vs 0.142 baseline)  diff_ok=%s  -> %s"
              % (mode, res.heldout_error, diff_ok, "BETTER+diff" if passes else
                 ("better-mag-only" if res.heldout_error < base_err else "no improvement")))


if __name__ == "__main__":
    run()
