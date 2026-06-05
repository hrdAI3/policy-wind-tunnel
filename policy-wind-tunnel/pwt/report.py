# pwt/report.py
"""Render a Policy Wind Tunnel result (spec §L4 output).

Every report surfaces the engine's own hit-rate + the honest backtest framing —
the public-calibration wedge (spec §1). Sells directional/segment effects, not
point predictions.
"""
from __future__ import annotations

from pwt.backtest_schema import CalibrationResult


def build_report(net_shift: float, band: tuple[float, float], polarization: float,
                 segment_deltas: dict[str, float], quotes: list[str],
                 calib: CalibrationResult, framing: str) -> dict:
    return {
        "net_shift": net_shift,
        "band": band,
        "polarization": polarization,
        "segment_deltas": segment_deltas,
        "quotes": quotes,
        "hit_rate": calib.hit_rate,
        "fit_error": calib.fit_error,
        "heldout_error": calib.heldout_error,
        "scorecard": calib.scorecard,
        "framing": framing,
    }


def render_markdown(r: dict) -> str:
    lines = [
        "# Policy Wind Tunnel — Result",
        "",
        f"**Net shift (pro-choice):** {r['net_shift']:+.3f}  "
        f"(90% band [{r['band'][0]:.3f}, {r['band'][1]:.3f}])",
        f"**Polarization (weighted std):** {r['polarization']:.3f}",
        "",
        "## Segment shifts",
    ]
    for seg, d in r["segment_deltas"].items():
        lines.append(f"- {seg}: {d:+.3f}")
    lines += [
        "",
        "## Calibration (public hit-rate)",
        f"**Hit rate (directional):** {r['hit_rate']:.0%}  ·  "
        f"fit MAE {r['fit_error']:.3f}  ·  held-out err {r['heldout_error']:.3f}",
        "",
        f"> Framing: {r['framing']}",
    ]
    if r["quotes"]:
        lines += ["", "## 民声"] + [f"- “{q}”" for q in r["quotes"]]
    return "\n".join(lines)
