# tests/test_report.py
from pwt.report import build_report, render_markdown
from pwt.backtest_schema import CalibrationResult

def _calib():
    return CalibrationResult(
        best_params={"epsilon": 0.3},
        fit_error=0.01, heldout_error=0.02,
        scorecard={"All": {"predicted": 0.05, "actual": 0.06, "error": 0.01},
                   "Dem": {"predicted": 0.12, "actual": 0.13, "error": 0.01}},
        hit_rate=1.0,
    )

def test_build_report_has_required_fields():
    r = build_report(net_shift=0.05, band=(0.02, 0.08), polarization=0.21,
                     segment_deltas={"Dem": 0.12, "Indep": 0.06},
                     quotes=["我对政党毫无信心"], calib=_calib(), framing="baseline note")
    for key in ("net_shift", "band", "polarization", "segment_deltas",
                "quotes", "hit_rate", "framing"):
        assert key in r
    assert r["hit_rate"] == 1.0

def test_render_markdown_mentions_shift_and_hitrate():
    r = build_report(net_shift=0.05, band=(0.02, 0.08), polarization=0.21,
                     segment_deltas={"Dem": 0.12}, quotes=[], calib=_calib(),
                     framing="baseline note")
    md = render_markdown(r)
    assert "Net shift" in md
    assert "0.05" in md
    assert "Hit rate" in md
    assert "baseline note" in md  # honest framing surfaced
