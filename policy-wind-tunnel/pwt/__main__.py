# pwt/__main__.py
"""CLI: build a synthetic persona population and (optionally) run an L3 sim.

Usage:
  uv run python -m pwt --demo                       # population only
  uv run python -m pwt --demo --simulate            # + Monte Carlo sim (null nudge)
  uv run python -m pwt --dta path.dta --simulate
"""
from __future__ import annotations

import argparse

from pwt.pipeline import build_population
from pwt.config import DEFAULT_K, DEFAULT_N_AGENTS
from pwt.sim_engine import SimConfig
from pwt.montecarlo import run_montecarlo
from pwt.llm_nudge import null_nudge


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dta", help="path to WVS .dta; omit with --demo")
    ap.add_argument("--demo", action="store_true", help="use synthetic fixture")
    ap.add_argument("--simulate", action="store_true", help="run an L3 Monte Carlo sim (null nudge)")
    ap.add_argument("--backtest-demo", action="store_true",
                    help="run the offline L4 backtest loop (synthetic nudge, no API)")
    ap.add_argument("--backtest-real", action="store_true",
                    help="run the REAL Dobbs backtest (needs --dta + ANTHROPIC_API_KEY; costs money)")
    ap.add_argument("--persona-ab", action="store_true",
                    help="A/B persona encodings (qa/narrative/hybrid) on the real backtest")
    ap.add_argument("--yes", action="store_true", help="skip the cost-ceiling abort")
    ap.add_argument("--k", type=int, default=DEFAULT_K)
    ap.add_argument("--n", type=int, default=DEFAULT_N_AGENTS)
    ap.add_argument("--rounds", type=int, default=6)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    if args.demo:
        from tests.fixtures.mini_wvs import make_mini_wvs
        raw = make_mini_wvs(n=1500, seed=args.seed)
    elif args.dta:
        from pwt.wvs_loader import read_dta
        raw = read_dta(args.dta)
    else:
        ap.error("pass --demo or --dta PATH")

    result = build_population(raw, n_agents=args.n, k=args.k, seed=args.seed)
    print(f"population={result.population_size}  archetypes={len(result.personas)}\n")
    p = result.personas[0]
    print(f"--- archetype 0 (mode={p.mode}) ---")
    print(p.qa_block)

    if args.simulate:
        res = run_montecarlo(
            result.archetypes, null_nudge, "SCOTUS draft leak (demo, null nudge)",
            SimConfig(rounds=args.rounds, epsilon=0.3, polarization_gain=0.1),
            k_neighbors=4, weak_ties=3, n_runs=20, seed=args.seed,
        )
        print("\n--- L3 simulation (null nudge — math backbone only) ---")
        print(f"mean final stance: {res.mean_final_stance:.3f}  "
              f"band [{res.band_lo:.3f}, {res.band_hi:.3f}]  "
              f"net shift: {res.mean_net_shift:+.3f}  over {res.n_runs} runs")
        print("(null nudge => shift ~0 by design; real movement needs claude_nudge — spec §4)")

    if getattr(args, "backtest_demo", False):
        from pwt.backtest_demo import run_offline_backtest
        from pwt.report import build_report, render_markdown
        from pwt.ground_truth import DOBBS
        res = run_offline_backtest(raw, k=args.k, n_agents=args.n, seed=args.seed)
        rep = build_report(
            net_shift=res.scorecard.get("All", {}).get("predicted", 0.0),
            band=(0.0, 0.0), polarization=0.0,
            segment_deltas={s: res.scorecard[s]["predicted"] for s in res.scorecard},
            quotes=[], calib=res, framing=DOBBS.framing,
        )
        print("\n" + render_markdown(rep))

    if getattr(args, "backtest_real", False):
        import os
        from pwt.cli_real import real_backtest_guard
        from pwt.backtest_run import run_dobbs_backtest, BudgetExceeded
        from pwt.llm_nudge import make_claude_nudge
        from pwt.report import build_report, render_markdown
        from pwt.ground_truth import DOBBS
        real_backtest_guard(dta=args.dta, api_key=os.environ.get("ANTHROPIC_API_KEY"))
        nudge = make_claude_nudge()
        ceiling = None if args.yes else 50.0  # USD; tune in RUNBOOK
        try:
            res = run_dobbs_backtest(dta_path=args.dta, nudge=nudge, k=args.k,
                                     n_agents=args.n, seed=args.seed, cost_ceiling=ceiling)
        except BudgetExceeded as e:
            raise SystemExit(f"aborted: {e}  (re-run with --yes to override)")
        rep = build_report(
            net_shift=res.scorecard.get("All", {}).get("predicted", 0.0),
            band=(0.0, 0.0), polarization=0.0,
            segment_deltas={s: res.scorecard[s]["predicted"] for s in res.scorecard},
            quotes=[], calib=res, framing=DOBBS.framing)
        print("\n" + render_markdown(rep))


if __name__ == "__main__":
    main()
