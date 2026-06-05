# pwt/cli_real.py
"""Preconditions for the real (paid, data-dependent) backtest path."""
from __future__ import annotations


def real_backtest_guard(dta: str | None, api_key: str | None) -> None:
    if not dta:
        raise SystemExit("real backtest needs --dta PATH (download the WVS .dta first; see RUNBOOK.md)")
    if not api_key:
        raise SystemExit("real backtest needs ANTHROPIC_API_KEY in the environment")
    return None
