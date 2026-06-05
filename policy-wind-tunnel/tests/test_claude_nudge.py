# tests/test_claude_nudge.py
from types import SimpleNamespace
from pwt.llm_nudge import make_claude_nudge, NudgeContext

class FakeMessages:
    def __init__(self, text):
        self.text = text
        self.calls = []
    def create(self, **kw):
        self.calls.append(kw)
        return SimpleNamespace(content=[SimpleNamespace(text=self.text)])

class FakeClient:
    def __init__(self, text):
        self.messages = FakeMessages(text)

def _ctx(cur=0.4):
    return NudgeContext(persona="【意识形态】左右:2", stimulus="leak", current=cur, neighbor_summary="3 nb")

def test_parses_clean_json_stance():
    c = FakeClient('{"stance": 0.73}')
    assert make_claude_nudge(client=c)(_ctx()) == 0.73

def test_repairs_malformed_json():
    c = FakeClient('{"stance": 0.73')  # missing closing brace
    assert abs(make_claude_nudge(client=c)(_ctx()) - 0.73) < 1e-9

def test_clamps_out_of_range():
    assert make_claude_nudge(client=FakeClient('{"stance": 1.6}'))(_ctx()) == 1.0
    assert make_claude_nudge(client=FakeClient('{"stance": -0.2}'))(_ctx()) == 0.0

def test_cache_control_on_persona_when_enabled():
    c = FakeClient('{"stance": 0.5}')
    make_claude_nudge(client=c, use_cache=True)(_ctx())
    sysblk = c.messages.calls[0]["system"][0]
    assert sysblk.get("cache_control", {}).get("type") == "ephemeral"
    assert "意识形态" in sysblk["text"]  # persona is in the cached block

def test_no_cache_control_when_disabled():
    c = FakeClient('{"stance": 0.5}')
    make_claude_nudge(client=c, use_cache=False)(_ctx())
    assert "cache_control" not in c.messages.calls[0]["system"][0]
