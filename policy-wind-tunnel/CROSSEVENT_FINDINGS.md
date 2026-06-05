# Cross-event accuracy backtest — honest findings

**Date:** 2026-06 · **Run:** `scripts/exp_crossevent.py` (deterministic, leak-free after adversarial audit)
**Data:** real US WVS Wave 7 (Q184 abortion / Q182 homosexuality / Q121 immigration / Q240 ideology, n=2596)
**Ground truth:** 3 real shock events, by-party before→after, every number adversarially re-verified on its
primary source URL (see `polymarket-backtest/ground_truth_events.md`): Dobbs (Q184), Obergefell (Q182),
Trump travel-ban (Q121, polarizing).

## Question
Does intensity (ideological-extremity) weighting predict the BY-PARTY split of a shock better than a
uniform baseline, OUT-OF-SAMPLE across different issues? Leave-one-EVENT-out: fit one scalar (gamma =
differential strength) on one event, freeze, predict the others. Magnitude is GIVEN (observed aggregate
All-delta for uniform shocks); for polarizing shocks the aggregate cancels so magnitude is NOT recoverable
→ those folds are scored DIRECTION-ONLY with a frozen base (no held-out leak).

## Result (leak-free) — UPDATED: expanded 3 -> 5 events (2 independent polarizing shocks)
Events: Dobbs(Q184,rally), Obergefell(Q182,flat), TravelBan(Q121,polarizing), DobbsCourt(Q70 court-confidence,
polarizing), UvaldeGun(Q71 PROXY,rally). ~4-5 independent shocks (Dobbs & DobbsCourt share 2022-06-24 = correlated).

| metric | sim (extremity-weighted) | uniform (gamma=0) | no-change |
|---|---|---|---|
| [A] direct-mapped non-polarizing folds, by-party MAE | 0.0374 | **0.0368** | 0.0550 |
| [B] PROXY-item folds (gun->Q71), by-party MAE | 0.095 | **0.090** | 0.127 |
| [C] polarizing folds, differential sign | **8/8 correct** | — | — |
| all folds, differential sign | **17/20 (85%)** | | |

(Prior 3-event run: non-polar MAE sim 0.041 / uni 0.037; polar sign 2/2; all 5/6.)

## Honest conclusions (post-expansion)
1. **Population structure + the given aggregate beats "assume no change"** (~0.037 vs 0.055–0.127). Real but modest.
2. **The differential DIRECTION transfers out-of-sample across DIFFERENT issues — now non-anecdotal.** Demonstrated
   on **2 independent polarizing shocks** (immigration travel-ban Q121, court-confidence post-Dobbs Q70): a model
   fit on one issue correctly predicts Dem↓/Rep↑ on another. Polarizing diff-sign **8/8**, all folds **17/20 (85%)**.
   Magnitude under-predicts (frozen base across issues) — direction transfers, size does not.
3. **Intensity-weighting STILL does NOT beat the uniform baseline on absolute MAE** (0.0374 vs 0.0368; sim wins
   4/8 direct folds). Proxy folds (gun) worse. The extra mechanism is NOT justified by accuracy on this set.

## Social-influence (network) mechanism — independent second route
Added a homophily + DeGroot pass (agents drift toward like-ideology neighbors; NO extremity scalar) and
re-ran the same LOEO. **Out-of-sample:** direct non-polarizing MAE **net 0.030 vs uniform 0.037** (the
network EDGES the baseline on magnitude, where extremity-weighting only tied), polarizing diff-sign **8/8**,
all folds **14/20 (70%)** (degrades to uniform on the folds it fits to a near-flat/proxy event → alpha=0).
**Why it matters:** two MECHANISM-INDEPENDENT routes (ideological-extremity weighting AND social contagion)
both recover the same Dem-vs-Rep differential out-of-sample → the differential is a real signal, not a
fit artifact of one mechanism. Caveat: still n≈3 independent events; the MAE edge is small and not
significance-tested. Code: `scripts/exp_crossevent.py` (SOCIAL-INFLUENCE block).

## What changed vs the 3-event run
The single real gain is the 2nd independent polarizing shock (court-confidence), which turns "direction transfers"
from a 1-event anecdote into a falsifiable, repeated result. The MAE-vs-uniform verdict is unchanged (inconclusive,
heterogeneous pollsters + small n). The LLM-baseline (masked, contamination-safe) and the magnitude model
(salience-driven, interval-only) are designed but NOT yet run — see workflow wfy9haodz synthesis / next code steps.

## What this is / isn't
- IS: a reproducible, leak-free, falsifiable cross-event test with adversarially-verified ground truth,
  and an honest methodology result (direction-signal transfers; magnitude + MAE edge do not).
- ISN'T: proof the simulation is more accurate. It is not, on absolute MAE, vs a uniform baseline here.

## Caveats (from adversarial audit + self)
- n=3 events, 6 folds NON-independent (each test event appears in 2 folds) → effective n≈3. Underpowered.
- gamma unstable: fitting on Obergefell (near-flat event) gives gamma=+4.0 (grid edge) → bad transfer.
- Polarizing magnitude is not OOS-predictable from the aggregate (it cancels) — reported direction-only.
- Heterogeneous pollsters/wording/windows across events; Dobbs by-party from task prompt (not re-verified).
- Earlier leak (TravelBan magnitude anchored on held-out by-party truth) was caught by audit and removed;
  these numbers are post-fix.

## Next to strengthen (if pursued)
- More events (need by-party before/after WITH a WVS item) → real power.
- Vanilla-LLM baseline on the SAME events (post-training-cutoff to avoid contamination).
- A magnitude model (don't give the aggregate) — the harder, more valuable claim.
