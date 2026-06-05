# Policy Wind Tunnel — Production Runbook

Everything in `pwt` is offline-tested. To get a REAL Dobbs backtest result you
need three things an automated agent cannot produce: the WVS data file, an API
key, and a budget to spend. This runbook covers those, plus the go/no-go gate.

## 1. Get the data (human)
1. Register at worldvaluessurvey.org → Data & Documentation → Data Download → Wave 7.
2. Download the **United States** file in **Stata** format.
3. Place it at `policy-wind-tunnel/data/WVS_Wave_7_United_States_Stata_v5.0.dta`.
4. Sanity-check it loads and the seed columns exist:
       uv run python -c "from pwt.wvs_loader import read_dta, select_and_decode; \
       from pwt.wvs_validate import validate_seed_frame; \
       import json; print(json.dumps(validate_seed_frame(select_and_decode(read_dta('data/WVS_Wave_7_United_States_Stata_v5.0.dta'))), ensure_ascii=False, indent=2))"
   - Confirm `weight_present: true`, `missing_columns: []`.
   - Note any code in `high_nonresponse` — those items are thin; decide whether to drop or impute.
   - **Verify the open questions from spec §9:** confirm `W_WEIGHT` is the right weight column name in your file version, and confirm the direction of the confidence scales (Q69–Q73: 1=a great deal vs 1=none at all). Fix `pwt/codebook.py` if the released file disagrees.

## 2. Set the key + budget (human)
    export ANTHROPIC_API_KEY=sk-...        # PowerShell: $env:ANTHROPIC_API_KEY="sk-..."
- The CLI aborts above a **$50** projected ceiling (`pwt/__main__.py`). Tune it there.
- Cost preflight prints projected `$` before launch (archetypes × rounds × grid × runs, after batch + cache discounts).

## 3. Run the real backtest (paid)
    uv run python -m pwt --dta data/WVS_Wave_7_United_States_Stata_v5.0.dta --backtest-real --k 25 --n 5000
- Add `--yes` to override the cost ceiling.
- Add `--persona-ab` to compare qa / narrative / hybrid encodings.

## 4. Read the result
The report prints: net shift, per-segment shifts (All / Dem / Indep), directional
hit-rate, fit MAE, held-out error, and the honest framing line.

## 5. Go / No-Go gate (product review decision ④)
Compare against the Dobbs ground truth (All +0.06, Dem +0.13, Indep +0.07):

**GO to v2** if, on the held-out subgroup (Indep), the model:
- gets the **direction** right (positive shift), AND
- reproduces the **Dem-vs-Indep differential** (Dem shift > Indep shift), AND
- held-out error is within the agreed band (propose **≤ 0.05** in stance space; confirm at review).

**NO-GO / iterate** otherwise — tune hyperparameters (epsilon, polarization_gain, rounds),
re-run the persona A/B, or revisit the stance-seeding map (`pwt/stance_seed.py`).

> Honesty rule (spec §1): publish the hit-rate and the misses. Never report an
> absolute point prediction. The window is "post-leak snapshot vs 2021 baseline."
