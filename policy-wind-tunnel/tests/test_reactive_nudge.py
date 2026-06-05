# tests/test_reactive_nudge.py
from pwt.llm_nudge import synthetic_reactive_nudge, NudgeContext

def test_pushes_toward_pro_choice_proportional_to_current():
    nudge = synthetic_reactive_nudge(step=0.1)
    low = nudge(NudgeContext(persona="", stimulus="leak", current=0.2, neighbor_summary=""))
    high = nudge(NudgeContext(persona="", stimulus="leak", current=0.8, neighbor_summary=""))
    assert low > 0.2 and high > 0.8          # both move pro-choice
    assert (high - 0.8) > (low - 0.2)         # pro-choice-leaning move MORE (differential)

def test_clamped_to_unit_interval():
    nudge = synthetic_reactive_nudge(step=1.0)
    out = nudge(NudgeContext(persona="", stimulus="x", current=0.95, neighbor_summary=""))
    assert out <= 1.0
