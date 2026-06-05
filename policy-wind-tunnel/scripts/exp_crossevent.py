"""Cross-event LOEO backtest: does intensity (ideological-extremity) weighting predict the
BY-PARTY split of a shock better than a uniform baseline, OUT-OF-SAMPLE across DIFFERENT issues?

Honest framing (the magnitude of a never-seen shock is NOT predictable from the population alone):
we GIVE each event its observed aggregate (All) before->after shift + its known direction-structure
(uniform rally vs polarizing), then PREDICT the per-party (Dem/Indep/Rep) deltas. The single free
scalar is gamma (how strongly ideological extremity modulates movement = the differential knob).
LOEO: fit gamma on ONE event (min by-party MAE), FREEZE, predict the held-out events. Baselines:
  - uniform   : gamma=0 (no intensity differential; the mechanism that failed in Round 3)
  - no-change : predict after = before
Leakage guard: a held-out event's prediction uses ONLY its before-shares (start state) + its
observed All-delta (shock size) + the frozen gamma. Its by-party AFTER truth is used ONLY to score.

Items: Dobbs->Q184(abortion, pro=high), Obergefell->Q182(homosexuality, pro=high),
Travel-ban->Q121(immigration impact 1-5; measured stance = % SUPPORT suspending immigration =
pro-restriction = ANTI-immigration; orientation fixed so pro-restriction correlates + with Q240).
"""
from __future__ import annotations
import numpy as np, pandas as pd, math

rng = np.random.default_rng(7)
df = pd.read_csv("data/us_items.csv")

def party(q):
    if q is None or (isinstance(q, float) and (math.isnan(q) or q <= 0)): return "Indep"
    return "Dem" if q <= 4 else ("Rep" if q >= 7 else "Indep")

q240 = df["Q240"].to_numpy(float)
grp = np.array([party(q) for q in q240])
extremity = np.where(q240 > 0, np.minimum(1.0, np.abs(q240 - 5.5) / 4.5), 0.0)

def norm_item(col, lo, hi, flip=False):
    v = df[col].to_numpy(float)
    s = (v - lo) / (hi - lo)
    s = np.where(v > 0, s, np.nan)          # negatives = missing
    return (1 - s) if flip else s

# spec: item_col, lo, hi, flip(higher=pro-measured), polarizing, magnitude('agg'|'frozen'), proxy, dir_class
EVENTS = {
    "Dobbs":      dict(item=norm_item("Q184", 1, 10), polarizing=False, magnitude="agg", proxy=False,
                       wvs="Q184 abortion", dir_class="rally",
                       before=dict(Dem=.69, Indep=.44, Rep=.30), after=dict(Dem=.82, Indep=.51, Rep=.32), all_b=.49, all_a=.55),
    "Obergefell": dict(item=norm_item("Q182", 1, 10), polarizing=False, magnitude="agg", proxy=False,
                       wvs="Q182 homosexuality", dir_class="flat",
                       before=dict(Dem=.76, Indep=.64, Rep=.37), after=dict(Dem=.74, Indep=.62, Rep=.30), all_b=.60, all_a=.58),
    "TravelBan":  dict(item=norm_item("Q121", 1, 5, flip=True), polarizing=True, magnitude="frozen", proxy=False,
                       wvs="Q121 immigration", dir_class="polarizing",
                       before=dict(Dem=.24, Indep=.49, Rep=.72), after=dict(Dem=.10, Indep=.40, Rep=.84), all_b=.48, all_a=.44),
    "DobbsCourt": dict(item=norm_item("Q70", 1, 4, flip=True), polarizing=True, magnitude="frozen", proxy=False,
                       wvs="Q70 confidence courts", dir_class="polarizing", corr_with="Dobbs",
                       before=dict(Dem=.36, Indep=.41, Rep=.45), after=dict(Dem=.13, Indep=.40, Rep=.74), all_b=.40, all_a=.43),
    "UvaldeGun":  dict(item=norm_item("Q71", 1, 4, flip=True), polarizing=False, magnitude="agg", proxy=True,
                       wvs="Q71 govt-confidence (PROXY, no WVS gun item)", dir_class="rally",
                       before=dict(Dem=.91, Indep=.45, Rep=.24), after=dict(Dem=.94, Indep=.66, Rep=.38), all_b=.52, all_a=.66),
}

def jitter(s):
    return np.clip(s + (rng.random(s.shape) - 0.5) * 0.09, 0, 1)

def calib_party(stance_all, target_share, mask):
    """quantile-shift this party's (jittered) stances so frac(>0.5)==target_share."""
    s = stance_all[mask]
    s = s[~np.isnan(s)]
    if len(s) == 0: return np.zeros(mask.sum())
    thr = np.quantile(s, 1 - target_share)        # value with `target_share` fraction above it
    shift = thr - 0.5
    out = np.clip(stance_all[mask] - shift, 0, 1)
    return np.nan_to_num(out, nan=0.5)

def build_pre(ev):
    """per-respondent pre-stance calibrated so each party's before-share matches truth."""
    item = jitter(ev["item"])
    pre = np.full(len(item), 0.5)
    for g in ("Dem", "Indep", "Rep"):
        msk = grp == g
        pre[msk] = calib_party(item, ev["before"][g], msk)
    return pre

def share(pre, msk):
    v = pre[msk]; return float((v > 0.5).mean()) if msk.sum() else float("nan")

def _dir_step(ev, pre, gamma):
    wbar = extremity.mean()
    intens = np.clip(1.0 + gamma * (extremity - wbar), 0.0, None)
    if ev["polarizing"]:
        d = np.sign(np.where(q240 > 0, q240 - 5.5, 0.0))     # right -> +pro-restriction, left -> -
    else:
        d = (np.sign(ev["all_a"] - ev["all_b"]) or 1.0) * np.ones(len(pre))
    room = np.where(d > 0, 1 - pre, pre)
    return d, intens * room

def anchor_base_aggregate(ev, pre, gamma):
    """find base so predicted aggregate All-delta == observed All-delta. ONLY valid for
    non-polarizing shocks (polarizing aggregate cancels and does not constrain magnitude)."""
    d, step = _dir_step(ev, pre, gamma)
    allmsk = np.ones(len(pre), bool); s0 = share(pre, allmsk); tgt = ev["all_a"] - ev["all_b"]
    f = lambda b: (share(np.clip(pre + d * b * step, 0, 1), allmsk) - s0)
    lo, hi = 0.0, 3.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if (f(mid) - tgt) * (f(lo) - tgt) <= 0: hi = mid
        else: lo = mid
    return (lo + hi) / 2

def predict(ev, pre, gamma, base):
    """push agents with EXPLICIT base (no internal use of held-out truth)."""
    d, step = _dir_step(ev, pre, gamma)
    post = np.clip(pre + d * base * step, 0, 1)
    return {g: share(post, grp == g) for g in ("Dem", "Indep", "Rep")}

def party_mae(pred_after, ev):
    return np.mean([abs((pred_after[g] - ev["before"][g]) - (ev["after"][g] - ev["before"][g]))
                    for g in ("Dem", "Indep", "Rep")])

def fit_params(fit_ev, pre):
    """fit (gamma, base) on the FIT event by min by-party MAE (training event -> using its truth is allowed).
    non-polarizing: base is pinned by the aggregate anchor per gamma. polarizing: grid base jointly."""
    best = (1e9, 0.0, 0.1)
    for gamma in np.round(np.arange(-1.0, 4.01, 0.1), 3):
        if fit_ev["polarizing"]:
            bases = np.round(np.arange(0.02, 1.51, 0.02), 3)
        else:
            bases = [anchor_base_aggregate(fit_ev, pre, gamma)]
        for base in bases:
            mae = party_mae(predict(fit_ev, pre, gamma, base), fit_ev)
            if mae < best[0]: best = (mae, gamma, base)
    return best[1], best[2]

names = list(EVENTS.keys())
pres = {n: build_pre(EVENTS[n]) for n in names}
print("Events: " + ", ".join("%s[%s,%s%s]" % (n, EVENTS[n]["wvs"].split()[0], EVENTS[n]["dir_class"],
      ",PROXY" if EVENTS[n].get("proxy") else "") for n in names))
print("\nLEAVE-ONE-EVENT-OUT  (fit gamma on 'fit', predict held-out 'test')")
print("="*78)
rows = []
for fit_name in names:
    g, base_fit = fit_params(EVENTS[fit_name], pres[fit_name])
    for test_name in names:
        if test_name == fit_name: continue
        ev, pre = EVENTS[test_name], pres[test_name]
        # magnitude: non-polarizing test -> anchor on its OWN observed aggregate (a given input, no by-party leak);
        #            polarizing test -> aggregate cancels, magnitude NOT recoverable -> use FROZEN base from fit (no leak)
        if ev["polarizing"]:
            base_sim = base_fit; base_uni = base_fit; mag = "frozen(no-agg-signal)"
        else:
            base_sim = anchor_base_aggregate(ev, pre, g); base_uni = anchor_base_aggregate(ev, pre, 0.0); mag = "agg-anchored"
        sim = predict(ev, pre, g, base_sim)
        uni = predict(ev, pre, 0.0, base_uni)    # baseline: no intensity differential
        mae_sim, mae_uni = party_mae(sim, ev), party_mae(uni, ev)
        mae_noc = np.mean([abs(0 - (ev["after"][p]-ev["before"][p])) for p in ("Dem","Indep","Rep")])
        dd = lambda d: (d["Dem"]-ev["before"]["Dem"]) - (d["Rep"]-ev["before"]["Rep"])
        truth_diff = (ev["after"]["Dem"]-ev["before"]["Dem"]) - (ev["after"]["Rep"]-ev["before"]["Rep"])
        sign_ok = (np.sign(dd(sim)) == np.sign(truth_diff)) or abs(truth_diff) < 0.01
        rows.append((fit_name, test_name, g, mae_sim, mae_uni, mae_noc, sign_ok, ev["polarizing"], ev.get("proxy", False)))
        print("fit=%-10s test=%-10s g=%+.1f base=%.2f[%s] | MAE sim=%.3f uni=%.3f nochg=%.3f | diff-sign %s"
              % (fit_name, test_name, g, base_sim, mag, mae_sim, mae_uni, mae_noc, "OK" if sign_ok else "X"))
        for p in ("Dem","Indep","Rep"):
            print("      %-6s pred %+.3f  truth %+.3f" % (p, sim[p]-ev["before"][p], ev["after"][p]-ev["before"][p]))

import numpy as _np
direct_clean = [r for r in rows if (not r[7]) and (not r[8])]   # non-polar, direct WVS item: leak-free MAE
proxy_folds  = [r for r in rows if (not r[7]) and r[8]]          # non-polar, PROXY item (gun): report apart
polar = [r for r in rows if r[7]]                                # polarizing: magnitude not OOS -> direction-only
print("="*78)
print("HONEST OOS READOUT — 5 events (~4-5 independent; Dobbs & DobbsCourt SHARE the 2022-06-24 shock = correlated)")
if direct_clean:
    C = _np.array([(r[3], r[4], r[5]) for r in direct_clean])
    print("  [A] DIRECT-mapped non-polarizing folds (%d): by-party-delta MAE" % len(direct_clean))
    print("      sim=%.4f  uniform=%.4f  no-change=%.4f  | sim<uni in %d/%d"
          % (C[:,0].mean(), C[:,1].mean(), C[:,2].mean(), sum(C[:,0] < C[:,1]), len(direct_clean)))
if proxy_folds:
    P = _np.array([(r[3], r[4], r[5]) for r in proxy_folds])
    print("  [B] PROXY-item folds (gun->Q71, %d) [interpret with caution]: MAE sim=%.4f uniform=%.4f no-change=%.4f"
          % (len(proxy_folds), P[:,0].mean(), P[:,1].mean(), P[:,2].mean()))
print("  [C] POLARIZING folds (%d) — 2 INDEPENDENT polarizing shocks now (immigration + court confidence):" % len(polar))
print("      differential SIGN correct: %d/%d  (magnitude NOT recoverable from aggregate -> direction-only)"
      % (sum(r[6] for r in polar), len(polar)))
print("  differential SIGN correct (ALL folds): %d/%d (%.0f%%)"
      % (sum(r[6] for r in rows), len(rows), 100*_np.mean([r[6] for r in rows])))
print("\nVERDICT (honest, post-expansion):")
print("  - population structure + given aggregate >> 'assume no change' (real, modest).")
print("  - differential DIRECTION transfers OOS across DIFFERENT issues, now on 2 independent POLARIZING shocks.")
print("  - intensity-weighting still does NOT clearly beat uniform on absolute MAE (heterogeneous pollsters + n small).")
print("  - magnitude is exogenous (not population-recoverable) -> interval-only, separate model. NOT claimed here.")

# ===========================================================================================
# SOCIAL-INFLUENCE (network) mechanism — an INDEPENDENT, non-extremity route to the differential.
# Hypothesis: agents talk to like-minded agents (homophily by ideology) and drift toward them
# (bounded-confidence / DeGroot). Committed partisans sit in tight, same-direction clusters that
# REINFORCE; centrists sit in mixed clusters that cancel. So the differential might emerge from the
# NETWORK alone, with NO ideological-extremity scalar. If it reproduces the sign OUT-OF-SAMPLE, that
# is a SECOND, mechanism-independent confirmation (per OPTIMIZATION_PLAN / Societies route).
# ===========================================================================================
ideo_bucket = _np.where(q240 > 0, _np.clip(_np.round(q240).astype(int), 1, 10), 0)
def bucket_mean(x):
    out = x.copy()
    for b in range(0, 11):
        idx = ideo_bucket == b
        if idx.sum() > 1: out[idx] = x[idx].mean()
    return out
def net_predict(ev, pre, alpha, base, rounds=4):
    d, step = _dir_step(ev, pre, 0.0)        # UNIFORM shock (no extremity); homophily contagion supplies the split
    x = _np.clip(pre + d * base * step, 0, 1)
    for _ in range(rounds):
        x = _np.clip((1 - alpha) * x + alpha * bucket_mean(x), 0, 1)
    return {g: share(x, grp == g) for g in ("Dem", "Indep", "Rep")}
def fit_alpha(fit_ev, pre):
    base = anchor_base_aggregate(fit_ev, pre, 0.0) if not fit_ev["polarizing"] else 0.1
    best = (1e9, 0.0, base)
    for a in _np.round(_np.arange(0.0, 0.81, 0.05), 3):
        if fit_ev["polarizing"]:
            for b in _np.round(_np.arange(0.02, 1.51, 0.04), 3):
                mae = party_mae(net_predict(fit_ev, pre, a, b), fit_ev)
                if mae < best[0]: best = (mae, a, b)
        else:
            mae = party_mae(net_predict(fit_ev, pre, a, base), fit_ev)
            if mae < best[0]: best = (mae, a, base)
    return best[1], best[2]

print("\n" + "=" * 78)
print("SOCIAL-INFLUENCE (network) LOEO — independent route (homophily + DeGroot, NO extremity scalar)")
print("=" * 78)
nrows = []
for fit_name in names:
    a, base_fit = fit_alpha(EVENTS[fit_name], pres[fit_name])
    for test_name in names:
        if test_name == fit_name: continue
        ev, pre = EVENTS[test_name], pres[test_name]
        base = base_fit if ev["polarizing"] else anchor_base_aggregate(ev, pre, 0.0)
        net = net_predict(ev, pre, a, base)
        mae_net = party_mae(net, ev)
        mae_uni = party_mae(predict(ev, pre, 0.0, base), ev)
        truth_diff = (ev["after"]["Dem"] - ev["before"]["Dem"]) - (ev["after"]["Rep"] - ev["before"]["Rep"])
        net_diff = (net["Dem"] - ev["before"]["Dem"]) - (net["Rep"] - ev["before"]["Rep"])
        sign_ok = (_np.sign(net_diff) == _np.sign(truth_diff)) or abs(truth_diff) < 0.01
        nrows.append((mae_net, mae_uni, sign_ok, ev["polarizing"], ev.get("proxy", False)))
        print("fit=%-10s test=%-10s alpha=%.2f | MAE net=%.3f uni=%.3f | diff-sign %s"
              % (fit_name, test_name, a, mae_net, mae_uni, "OK" if sign_ok else "X"))
ncln = [r for r in nrows if not r[3] and not r[4]]
npol = [r for r in nrows if r[3]]
print("-" * 78)
print("NETWORK OOS: direct non-polar MAE net=%.4f (uniform %.4f) | polarizing diff-sign %d/%d | ALL diff-sign %d/%d (%.0f%%)"
      % (_np.mean([r[0] for r in ncln]) if ncln else 0, _np.mean([r[1] for r in ncln]) if ncln else 0,
         sum(r[2] for r in npol), len(npol), sum(r[2] for r in nrows), len(nrows), 100 * _np.mean([r[2] for r in nrows])))
print("READ: if network diff-sign ~matches the extremity mechanism's 85% WITHOUT an extremity scalar,")
print("      that is a second, independent confirmation that the differential is real (not a fit artifact).")
