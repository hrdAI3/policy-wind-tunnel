# pwt/persona_ab.py
"""A/B the persona-encoding knob (spec §L2): run the backtest under each encoding
(qa / narrative / hybrid) and rank by calibration fit. The runner is injected so
this is testable with no LLM; in production it is a partial of run_dobbs_backtest
bound to a persona_mode.
"""
from __future__ import annotations

from typing import Callable
from pwt.backtest_schema import CalibrationResult

RunFn = Callable[[str], CalibrationResult]


def compare_persona_modes(modes: list[str], run_fn: RunFn) -> list[tuple[str, CalibrationResult]]:
    """Return [(mode, result), ...] sorted by fit_error ascending (best first)."""
    results = [(m, run_fn(m)) for m in modes]
    results.sort(key=lambda mr: mr[1].fit_error)
    return results
