# Policy Wind Tunnel — Population & Persona Foundation (Plan 1)

L1+L2 of the Policy Wind Tunnel (see `docs/superpowers/specs/2026-06-02-policy-wind-tunnel-design.md`).

## Quick start (no real data)

    uv sync --extra dev
    uv run pytest -q
    uv run python -m pwt --demo

## Real WVS data

1. Register at worldvaluessurvey.org → Data Download → Wave 7 → United States, Stata format.
2. Place `WVS_Wave_7_United_States_Stata_v5.0.dta` in `data/`.
3. `uv run python -m pwt --dta data/WVS_Wave_7_United_States_Stata_v5.0.dta`

WVS data © WVSA — cite the World Values Survey Association when using it.

### Before trusting the real file (spec §9 open questions)
- Confirm `W_WEIGHT` vs `S017`/`S018` naming in the released variable report.
- Confirm the direction of the confidence scales (Q69–Q73): 1=a great deal vs 1=none at all.
- Check item-nonresponse rates on Q71 / Q240 / Q288.
