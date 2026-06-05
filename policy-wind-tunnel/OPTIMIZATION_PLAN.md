# Policy Wind Tunnel — Optimization Plan (absorbed from Aaru / Artificial Societies / Stanford gen-agents)

**Date:** 2026-06-04
**Source:** `absorb-and-optimize` workflow (5 research agents + synthesis + adversarial audit).
Adversarial audit verdict was **needs-edits**; every fix it raised is applied below.

> **One-line honest status (do not bury this):**
> The load-bearing **Dem-vs-Indep differential** is reproduced **out-of-sample only by a
> deterministic, single-event, single-held-out-subgroup analytic weighting** (one frozen
> feature `|Q240-5.5|/4.5` + one fitted scalar), and that code lives in `scripts/`, **not in
> the `pwt` package**. The **real-LLM path is flat (+0.009 vs Dobbs +0.06) → NO-GO**. There is
> **no cross-event out-of-sample test yet**. Everything below is the plan to fix that.

---

## The three questions — honest, audit-corrected answers

### 1. What is it doing?
A counterfactual public-opinion simulator: given a real population (WVS Wave 7, 97,220
respondents / 66 countries; US N=2,596) and a policy shock (e.g. Dobbs), predict how the
**pro-choice share** shifts per political subgroup (Dem/Indep/Rep) and in aggregate. Same
family as Aaru / Artificial Societies, but built on a **representative probability sample**
(WVS) rather than scraped social media or opaque census synthesis, and **open + falsifiable**
— that is the intended differentiator.

### 2. How is it done?
Four stages in the `pwt` package: (1) cluster WVS US respondents into weighted archetypes
(`archetype_clusterer`); (2) seed each archetype's stance from real WVS items Q184/Q182/Q121/
Q240 (`stance_seed`, `population_seeder`); (3) apply a shock; (4) aggregate to per-subgroup
pro-choice-share deltas (`backtest_harness.subgroup_deltas`).

**Honest note on the shock + the LLM, both flagged by the audit:**
- The **deterministic** extremity-weighted shock (`weight = |Q240-5.5|/4.5`, one scalar) that
  reproduces the differential lives in `scripts/exp_differential.py` / `exp_robust.py` — it is
  **NOT in the `pwt` package** yet. Promoting it to `pwt/mechanism.py` is a prerequisite for
  every cross-event claim.
- The **shipped package LLM nudge** (`pwt/llm_nudge.py`) defaults to **`claude-haiku-4-5`**.
  The **validated real-LLM runs** (Rounds 1-2) used **MiniMax-Text-01 via `scripts/`**, not the
  package path. These are two different things; do not say "MiniMax is the backend."
- A homophily social-graph + bounded-confidence pass exists (`social_graph` + `dynamics`,
  wired into `montecarlo`/`sim_engine`) as an independent route to test.

### 3. Is it verifiable, and how?
**Yes, falsifiably**, via a pre-registered go/no-go gate vs Gallup/Pew
(`backtest_harness.calibrate`, leave-one-subgroup-out, hold out Indep). **Status today:**

| Check | Result | Honest framing |
|---|---|---|
| Shock **direction** | PASS | 100% directional hit |
| **Baseline-share** calibration vs Gallup | PASS | `seed_shift≈0.15` lands Dem/Indep/All on Gallup — **but this is exactly what exposed the differential failure**: a correctly-calibrated Indep sits at the 0.5 threshold, so any shock flips the most Indep members (Round 2 §2.4). PASS and the failure are the same coin. |
| **Differential** (Dem moves > Indep), deterministic | PASS (sign) | Reproduced out-of-sample in **32/32** seed/k configs by extremity-weighting; uniform shock **0/32**. **The evidence is the SIGN, not the magnitude** — M0 uniform gets a smaller held-out error (0.006) while inverting the sign, so "0.142→0.043" must lead with sign, not the number. Single event, single held-out subgroup, analytic weighting, scripts-only. |
| **Differential**, real LLM (MiniMax, scripts) | **FAIL / NO-GO** | Flat **+0.009** vs Dobbs +0.06, within noise, over 2 rounds. Bounded mean-stance + weak base model can't express a share mobilization differential. |
| **Cross-event** out-of-sample | **GAP — not done** | Only Dobbs. Structurally the same one-domain trap that sank Aaru's flagship. Highest-priority risk. |

**Rigor upgrades to adopt (below):** normalized-accuracy vs a documented noise floor (Park);
variance/distribution gate (Bisbee mean-masking); Brier + reliability diagram + subgroup
disparity; paraphrase/seed stability band; pinned model version+seed + logged LLM-noncompliance
rate (the retracted s10 "GO" was a silent 6/16-call rate-limit artifact); frozen pre-registered
prediction+CI+threshold so the band can never be re-widened post-hoc (Aaru's anti-pattern).

---

## What to absorb (ranked, with the audit's feasibility prerequisites)

**Tier 0 — reproducibility hygiene (do first, cheap, closes a known bug):**
1. **Log MiniMax model version + seed** on every `scripts/` LLM run; surface
   `(calls_attempted, calls_succeeded, null-fallback rate)`; FAIL any run below a compliance
   threshold. *Directly closes the s10 retraction bug.* (from Generative Agents 2023 + our own retraction)
2. **Promote the extremity mechanism into `pwt/mechanism.py`** with tests (`extremity()`, M0/M1/M2,
   the base scalar). *Prerequisite for all cross-event work — it is scripts-only today.*

**Tier 1 — make the gate honest (S/M effort, high verifiability):**
3. Add a **documented `noise_floor`/`moe`** field to `GroundTruth` (Gallup/Pew party-subsample MoE,
   **with a cited source, not a placeholder**) and report `backtest_harness` scorecard as
   **normalized accuracy**, not raw abs error. (Park)
4. Add **distribution-integrity gates** to `scoring.py`: `variance_ratio` + within-subgroup spread
   vs WVS Q184 dispersion; FAIL on variance collapse (<0.5× real). **Sequenced AFTER share-readout
   member-expansion** — with ~3 Dem archetypes at k=15 the gate is meaningless on raw archetypes. (Bisbee)
5. Add **`Rep` delta to `DOBBS`** (0.30→0.32) **only with a cited Gallup/Pew source**; until cited,
   mark provisional. Enables `subgroup_disparity` across all three parties.
6. **Brier score + reliability diagram + `subgroup_disparity` (max-min)** as first-class gates;
   require disparity to SHRINK under extremity-weighting vs uniform. (Park + validation standards)

**Tier 2 — the make-or-break test (L effort, retires the biggest risk):**
7. Add a **second event** to `ground_truth.py` (Obergefell same-sex via Q182, or immigration via
   Q121) **with published per-party pre/post** (sourced, not invented).
8. **Leave-one-EVENT-out:** freeze the Dobbs-fitted scalar, apply UNCHANGED to event B;
   `tests/test_cross_event.py` asserts differential sign holds **and** normalized error beats the
   uniform baseline out-of-sample. *This separates a transferable mechanism from a curve-fit.*

**Tier 3 — LLM-path rescue + mechanism independence (M/L):**
9. **`reflect` persona mode**: one LLM call as a "political psychologist" compressing
   Q240/Q184/Q182/Q121/age/country into a 3-5 sentence worldview; A/B vs raw Q&A dumps inside the
   harness, measure effect on the FAILED LLM differential. (Park interview-grounding, cheap proxy)
10. **Paraphrase × seed stability band** (`pwt/stability.py`). **Caveat the audit forced:** this
    only tests the **LLM path, which currently FAILS the differential** — it cannot confirm the
    deterministic result (seedless, LLM-free). It tests whether a future passing LLM result is real.
11. **Social-network A/B**: run `{uniform, extremity-weighted, network-pass}` under the SAME
    leave-one-subgroup-out gate; if the homophily/bounded-confidence pass reproduces the differential
    sign WITHOUT the extremity scalar, that is a second, mechanism-independent confirmation. (Societies)

**Tier 4 — stretch (research, not wiring):**
12. **Frozen dated media-diet trajectory** (`pwt/media.py`): ordered DATED real stimuli (Dobbs draft
    2022-05-02 → ruling 2022-06-24 → state trigger-law news), exposure weighted by a WVS-derived
    media proxy; verify the share TRAJECTORY against multiple dated Gallup readings → many more
    verification points than one endpoint. **Frozen/replayable, never a live web feed** (Aaru reads
    live internet → non-reproducible; we keep auditability). Depends on sourcing dated by-party readings.

**Pre-registration discipline (cross-cutting, from Aaru's anti-pattern):** emit a frozen,
timestamped JSON with predicted subgroup share + CI + go/no-go threshold **before** seeing held-out
truth; a test asserts the recorded threshold is the one scored against. **Audit fix:**
`montecarlo.run_montecarlo` returns only a GLOBAL aggregate — it does NOT yield per-subgroup share
CIs. Either extend MC to aggregate per subgroup via `share_readout`, or pre-register the
deterministic point + a bootstrap CI over the 32-config seed/k spread. Do not claim the existing
function already gives subgroup CIs.

---

## Differentiation (where pwt can beat the $1B incumbents)

The two axes where Aaru/Societies are weakest:
1. **Open, reproducible, falsifiable** — they are deliberately opaque (proprietary personas/graph/
   aggregation), so their accuracy claims are unauditable. pwt keeps mechanism, parameter count,
   leave-one-out tests, and pre-registered thresholds in-repo.
2. **Representative probability sample** — WVS is a stratified national survey, not LinkedIn/X
   scrapes or undisclosed census synthesis.
3. **Mechanism over anecdote** — the 32/32 ablation isolates *why* the differential appears
   (extremity beats uniform 32-0).
4. **Publishes its misses** — reports the LLM differential as NOT YET reproduced instead of
   re-widening the band post-hoc.

> **Competitor claims used above (per public reporting, NOT independently verified here):** Aaru
> ~$1B valuation, NY-16 primary "within ~371 votes", 2024 presidential forecast directionally
> wrong (predicted Harris EC win), clients Accenture/EY/IPG; Stanford ~85% GSS replication.
> Any external-facing writeup must cite primary sources or mark these unverified.

---

## Risks (carry these honestly)
- Differential is reproduced ONLY by the deterministic mechanism, not real LLM. If reflection +
  stronger base model + stability fixes don't recover it, the headline is an **analytic weighting
  choice, not an emergent LLM result** — state plainly.
- Single-event fit = curve-fitting until the cross-event test (Tier 2) passes.
- MiniMax-Text-01 is a weak instrument with its own political prior / agreeableness bias.
- Bisbee failure modes (variance collapse, wording fragility, version drift) currently untested.
- No documented noise floor yet → "error 0.043" has no denominator; risk of false precision.
- Cost/scale: reflect + media-diet loops are LLM-heavy → run at archetype level, not per-respondent.
