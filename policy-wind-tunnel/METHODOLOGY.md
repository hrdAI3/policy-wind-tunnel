# Methodology — how each agent's number changes

Formal specification of the per-agent dynamics behind every reported number. Notation is kept
explicit so an independent reviewer can re-derive the share movements by hand.

## 1. Population and state

The population is a finite set of agents `A = {1, …, N}`, each one a real World Values Survey
Wave 7 respondent (US subset, N = 2,596; global N = 97,220 across 66 societies/territories).

Each agent `i` carries:
- a **stance** `s_i ∈ [0, 1]` on the active issue (0 = strongly against, 1 = strongly for; for abortion,
  1 = pro-choice). `s_i` is the only state variable that the dynamics move.
- a fixed **ideology** `x_i ∈ {1, …, 10}` (WVS Q240, left→right), missing → treated as center.
- a **party** `g(i) ∈ {Dem, Indep, Rep}` assigned from ideology:
  `g(i) = Dem if x_i ≤ 4 ; Rep if x_i ≥ 7 ; Indep otherwise (incl. missing)`.
- a real **answer vector** on the seeding items (Q184 abortion, Q182 homosexuality, Q121 immigration,
  Q70/Q71 institutional confidence, …), used to seed `s_i` and to build the LLM persona.

## 2. Seeding the initial stance `s_i^(0)`

Each contributing WVS item `q` is normalized to a `[0,1]` sub-score `σ_q(i)` that points toward the
measured stance (e.g. abortion: `σ = (Q184 − 1)/9`; higher = more pro-choice). The raw seed is the mean of
the available sub-scores:

> `raw_i = mean_{q available} σ_q(i)` ; if none, `raw_i = 0.5`.

Two calibration transforms map the raw seed onto reality **before any shock**:

- **Dequantizing jitter** (continuous distribution from a 10-level item):
  `s̃_i = clip( raw_i + ε_i , 0, 1 )`, `ε_i ~ U(−0.045, +0.045)`.
- **Per-party quantile calibration to Gallup**: for each party `g`, choose a shift `δ_g` so that the
  fraction of party `g` with `s_i^(0) > τ` equals the real Gallup baseline share (τ = 0.5). Concretely
  `δ_g = Q_{1−base_g}({s̃_i : g(i)=g}) − 0.5`, and `s_i^(0) = clip( s̃_i − δ_g , 0, 1 )`. This makes the
  pre-shock share **exactly** the published baseline (Dem 0.69 / Indep 0.44 / Rep 0.30 for Dobbs).
- For the LLM path, an optional **seed compression** `s_i^(0) ← 0.5 + (s_i^(0) − 0.5)·γ`, `γ ∈ (0,1]`,
  opens ceiling headroom so an already-pro-choice group can still move (see §6).

## 3. Readout: from agent stances to a party share

The reported quantity is a **share**, matching what Gallup measures:

> `share_g(s) = ( 1 / |g| ) · Σ_{i : g(i)=g} 𝟙[ s_i > τ ]` , τ = 0.5.

The headline per-party number is the **delta**: `Δ_g = share_g(s^{post}) − share_g(s^{pre})`.
The whole-population (All) share uses the same formula over all agents. (For the LLM path a member-expansion
readout is used: each archetype is expanded into `m` members so the share is a true population fraction, not a
mean-stance proxy.)

## 4. Mechanism A — deterministic extremity-weighted shock

A shock has a known **direction structure**. For a *uniform* (rally) shock every agent is pushed the same
way, `d_i = d ∈ {+1, −1}`; for a *polarizing* shock the direction follows the agent's own ideology,
`d_i = sign(x_i − 5.5)` (right moves toward the pro-restriction pole, left toward the opposite).

Each agent's post-shock stance:

> `s_i^{post} = clip( s_i + d_i · β · w_i · room_i , 0, 1 )`

- `w_i = |x_i − 5.5| / 4.5 ∈ [0,1]` — **ideological extremity** (committed partisans move more; centrists ≈ 0).
  This is the single data-derived differential driver; setting `w_i ≡ 1` (or `γ = 0` in the gain) gives the
  **uniform baseline**, which has population structure but no differential.
- `room_i = (1 − s_i)` if `d_i > 0`, else `s_i` — **ceiling/headroom** (saturated agents move little).
- `β` — the single fitted scalar (shock magnitude), set so the predicted **aggregate** `Δ_All` equals the
  observed aggregate (a given input), never fit to the by-party split.

So `Δ_g` for a held-out event is produced from (its real before-shares) + (the real aggregate shift) +
(a frozen `β`) — its by-party AFTER truth is used only to score.

## 5. Mechanism B — social contagion (homophily graph + DeGroot)

Agents talk only to ideologically similar neighbors (homophily) and average toward them. Let
`N(i)` be the set of agents in the same ideology bucket as `i`. After a uniform shock `s^{(0)}` (Mechanism A
with `w≡1`), run `R` rounds of bounded-confidence / DeGroot averaging:

> `s_i^{(t+1)} = clip( (1 − α)·s_i^{(t)} + α · ( 1/|N(i)| ) Σ_{j∈N(i)} s_j^{(t)} , 0, 1 )` , `t = 0 … R−1`.

`α ∈ [0,1]` is the single fitted scalar (influence strength); there is **no extremity term**. The
differential **emerges** from network structure: committed partisans sit in tight, same-direction clusters
whose mean reinforces them; centrists sit in mixed clusters whose mean cancels. Final stance `s_i^{post} = s_i^{(R)}`.

(The richer backbone in `pwt/dynamics.py` is bounded-confidence DeGroot: agent `i` only averages neighbor `j`
if `|s_i − s_j| < ε` — opinions too far apart do not influence each other — with the same convex update.)

## 6. Mechanism C — LLM-agent nudge (real model role-play, MiniMax-Text-01)

The agent is realized as a language model **role-playing the real respondent**. For agent `i` at round `t`:

> `s_i^{(t+1)} = clip( s_i^{(t)} + clip( Δ_i^{(t)} , −c , +c ) , 0, 1 )`,
> `Δ_i^{(t)} = LLM( persona_i , stimulus , neighbor_summary_i^{(t)} )`.

- `persona_i` — the respondent's WVS answers rendered as a first-person profile.
- `stimulus` — the dated event text (e.g. the Dobbs leak).
- `neighbor_summary_i` — a short text summary of `N(i)`'s current stances (the social term, in language).
- `Δ_i` — the model's returned **shift** (delta-mode: prompted for a change, capped at `±c`), which mimics
  "most people move a little, a strongly-mobilized minority moves a lot" better than asking for an absolute
  new stance (which collapses everyone toward the model's prior). The `c` cap and the seed compression `γ`
  (§2) jointly keep an already-pro-choice group from saturating, so its mobilization is expressible.

This is the path that grounds the simulation in a real model's social reasoning rather than a closed-form
rule; §4–5 are the cheap, fully reproducible, parameter-light controls that the LLM path is checked against.

## 7. Scoring (the numbers on the site)

- **by-party-delta MAE** `= ( 1 / (3·E) ) Σ_{events e} Σ_{g} | Δ̂_{g,e} − Δ_{g,e} |`, deltas in share points.
- **differential-sign** `= 𝟙[ sign( Δ̂_Dem − Δ̂_Rep ) = sign( Δ_Dem − Δ_Rep ) ]`, fraction over cross-validation folds.
- Validation protocol: leave-one-EVENT-out, no-lookahead (a held-out prediction uses only pre-event data),
  every result re-checked by an adversarial pass. Polymarket-recon uses Brier `= mean((p − y)^2)` — a different
  metric, not mixed with MAE.

## 8. Identifiability note (why two mechanisms matter)
Mechanism A (extremity weighting) and Mechanism B (social contagion) share **no parameters** and encode
different generative stories, yet both recover the same Dem-vs-Rep differential out-of-sample. Two
independent routes to the same effect is evidence the differential is a property of the population, not an
artifact of one functional form.
