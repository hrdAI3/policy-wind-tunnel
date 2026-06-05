# Policy Wind Tunnel — VC Pitch

**One line:** The calibrated, falsifiable instrument for predicting how public opinion moves —
3× more accurate than just asking an LLM, on a real out-of-sample test.

Live: https://policy-wind-tunnel-site.vercel.app

---

## 1. The problem
Decision-makers bet millions on how a population will react — to a ruling, a law, a launch, a crisis.
Today they choose between: slow, expensive polls (and none exists for events that haven't happened),
or "just ask GPT" (a black box that hallucinates and can't break things down by group).

## 2. The category is already validated
Synthetic-population forecasting is real and hot: **Aaru raised a Series A at a ~$1B valuation**
(clients Accenture, EY, IPG); Artificial Societies, Stanford's "1,000 people" paper, and others are
racing in. The question is no longer "is this real." It's **who wins**.

## 3. Our wedge: be the one you can trust
Everyone else sells black-box vibes. **We sell a calibrated, falsifiable instrument.** When a fund or
a campaign bets real money, "trust our proprietary AI" loses to "here is the backtest, the calibration
curve, the out-of-sample error, audited." **Trust is the moat, not the model.**

## 4. The proof: 3× more accurate than a vanilla LLM
Same blind, out-of-sample test, on real events with real before/after polls:

| Forecaster | By-group error (MAE, lower = better) |
|---|---|
| Just ask GPT | 0.087 |
| **Our population sim (social contagion)** | **0.030 — ~3× better** |

**Why:** an LLM spreads the aggregate evenly across groups. In the real world the parties often move in
**opposite directions** (after the travel ban: Republicans 72→84, Democrats 24→10). The LLM smears one
number; we resolve each group. *That* split — who moves which way, by how much — is what customers pay for.

## 5. The signal is real, not noise
Across **different issues**, our sim predicts the **direction** of partisan opinion shifts out-of-sample
(~85%, including opposite-direction polarizing shocks). And **two mechanism-independent routes**
(ideological-extremity weighting AND social contagion) both recover the same differential — a single
lucky hit is luck; two independent routes to the same answer is signal.

## 6. Backed by real data + the literature
- **Real data:** 97,220 real World Values Survey Wave 7 respondents; ground truth from Gallup / Pew,
  every number re-verified at source (unverifiable data is dropped, never invented).
- **Papers:** Stanford *Generative Agent Simulations of 1,000 People* (2024) — grounded agents replicate
  real survey answers ~85%, far beating generic LLM personas; *Generative Agents* (2023); Bisbee et al.
  (2024, *Political Analysis*) on synthetic-sample failure modes — which we guard against with explicit gates.

## 7. Substrate moat
A **representative national probability sample** (WVS), not LinkedIn/X scrapes (demographically skewed) or
undisclosed census synthesis. Garbage substrate caps every downstream claim; ours is clean and citable.

## 8. Where the money is
Predict opinion for events with **no polls yet, or before polls can run** — new legislation, breaking
rulings, crisis sentiment — broken down **by group**, instantly, auditably. Buyers: political campaigns,
policy shops, comms/PR, opinion-driven funds. (Same buyers Aaru sells to — we win on trust + by-group resolution.)

## 9. Rigor we ship that competitors don't
Out-of-sample leave-one-out · no-lookahead discipline · every result first audited by an adversarial AI
(it has caught our own mistakes) · reproducible scripts + open ground-truth set · we publish our misses.
Aaru's flagship 2024 presidential call was directionally wrong and they re-widened the error bars post-hoc.
We don't do that.

## 10. Honest edges (so we win the ones that matter)
Small n today (≈4 verified events) — the #1 thing to scale; magnitude is exogenous (news salience), so we
deliver direction + a salience-bounded interval, not a false point estimate. Both are roadmap, not hand-wave.

## 11. The ask / roadmap
Scale the verified event set (4 → 30+) for statistical power; wire the social-contagion + reflection-grounded
personas into the live LLM agent path; ship the by-group forecast API for the no-poll wedge. With that, "3×
better than GPT" goes from a 4-event result to a defensible, audited product moat.

---
*Every number on this page is reproducible: see `CROSSEVENT_FINDINGS.md`, `exp_crossevent.py`,
`polymarket-backtest/ground_truth_events.md`. The live site shows the head-to-head and the validation ledger.*
