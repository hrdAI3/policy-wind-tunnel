# tests/test_persona_builder.py
from pwt.persona_builder import render_qa, build_persona
from pwt.archetype_clusterer import cluster
from pwt.wvs_loader import select_and_decode
from tests.fixtures.mini_wvs import make_mini_wvs

def _arc(seed=1):
    f = select_and_decode(make_mini_wvs(n=300, seed=seed))
    return cluster(f, k=4, seed=0)[0]

def test_render_qa_groups_by_theme_and_shows_answers():
    rep = _arc().representative
    block = render_qa(rep)
    assert "信任" in block          # trust theme header
    assert "左右自我定位" in block   # Q240 question text present
    # an actual answer value appears
    assert str(int(rep["Q240"])) in block

def test_render_qa_omits_nan_answers():
    rep = dict(_arc().representative)
    rep["Q71"] = float("nan")
    block = render_qa(rep)
    assert "信任政府" not in block  # NaN answer dropped, not rendered as 'nan'

def test_default_mode_is_qa_and_makes_no_llm_call():
    # build_persona with default mode must NOT touch the LLM client
    arc = _arc()
    called = {"n": 0}
    def boom(*a, **k):
        called["n"] += 1
        raise AssertionError("LLM must not be called in qa mode")
    p = build_persona(arc, mode="qa", llm=boom)
    assert p.mode == "qa"
    assert p.qa_block
    assert p.narrative is None
    assert called["n"] == 0

def test_narrative_mode_calls_llm_and_keeps_qa_block():
    arc = _arc()
    def fake_llm(prompt: str) -> str:
        assert "不要编造" in prompt or "zero" in prompt.lower()  # no-interpolation guard in prompt
        return "我对政党几乎没有信心,把自己放在政治光谱偏右。"
    p = build_persona(arc, mode="narrative", llm=fake_llm)
    assert p.mode == "narrative"
    assert p.qa_block            # qa block always retained for auditability
    assert p.narrative
