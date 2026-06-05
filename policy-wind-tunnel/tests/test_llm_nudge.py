# tests/test_llm_nudge.py
from pwt.llm_nudge import null_nudge, NudgeContext, clamp_stance

def test_null_nudge_returns_current_stance():
    ctx = NudgeContext(persona="...", stimulus="news", current=0.42, neighbor_summary="")
    assert null_nudge(ctx) == 0.42

def test_clamp_stance_bounds():
    assert clamp_stance(1.7) == 1.0
    assert clamp_stance(-0.3) == 0.0
    assert clamp_stance(0.5) == 0.5

def test_nudge_context_fields():
    ctx = NudgeContext(persona="p", stimulus="s", current=0.5, neighbor_summary="n")
    assert ctx.current == 0.5 and ctx.stimulus == "s"
