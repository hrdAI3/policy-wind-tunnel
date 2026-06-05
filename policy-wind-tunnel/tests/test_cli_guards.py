# tests/test_cli_guards.py
import pytest
from pwt.cli_real import real_backtest_guard

def test_guard_requires_dta_path():
    with pytest.raises(SystemExit, match="--dta"):
        real_backtest_guard(dta=None, api_key="sk-x")

def test_guard_requires_api_key():
    with pytest.raises(SystemExit, match="ANTHROPIC_API_KEY"):
        real_backtest_guard(dta="data/wvs.dta", api_key=None)

def test_guard_passes_when_both_present():
    # returns None (no raise) when prerequisites are satisfied
    assert real_backtest_guard(dta="data/wvs.dta", api_key="sk-x") is None
