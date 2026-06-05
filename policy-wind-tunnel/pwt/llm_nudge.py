"""LLM persuasion interface (spec §L3): the LLM supplies the *content/magnitude*
of opinion change in reaction to a stimulus; the BCM backbone (dynamics.py)
decides whether neighbor influence lands. Tests inject deterministic fakes;
the real claude_nudge is integration-only.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass
class NudgeContext:
    persona: str          # the archetype's qa_block (or narrative)
    stimulus: str         # injected news/event text for this round
    current: float        # current stance in [0,1]
    neighbor_summary: str  # short text summary of neighbor opinions


NudgeFn = Callable[[NudgeContext], float]


def clamp_stance(x: float) -> float:
    return float(min(1.0, max(0.0, x)))


def null_nudge(ctx: NudgeContext) -> float:
    """No-op nudge — returns current stance unchanged. Used to test pure dynamics."""
    return ctx.current


DEFAULT_NUDGE_MODEL = "claude-haiku-4-5-20251001"

_PERSONA_PREAMBLE = (
    "你要扮演下面这个人,根据其真实调查回答行事。读完新闻后,给出你对堕胎议题的"
    "新立场,用 0.0(强烈反对堕胎权)到 1.0(强烈支持堕胎权)之间的一个数字。\n"
    "这个人的画像:\n"
)
_ROUND_TMPL = (
    '当前立场: {current}\n邻居观点: {neighbors}\n新闻: {stimulus}\n'
    '只输出 JSON: {{"stance": <number>}}'
)


def make_claude_nudge(client=None, model: str = DEFAULT_NUDGE_MODEL, use_cache: bool = True) -> NudgeFn:
    """Production LLM nudge. The persona goes in a cache-controlled system block
    (stable across rounds → prompt-cache hit); only the round delta varies. Parse
    is tolerant (json_repair) and the stance is clamped. `client` is injectable
    for tests; defaults to a real Anthropic client.
    """
    import json
    from json_repair import repair_json
    from tenacity import retry, stop_after_attempt, wait_exponential

    if client is None:
        from anthropic import Anthropic
        client = Anthropic()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=0.5, max=8), reraise=True)
    def _call(system, user):
        return client.messages.create(
            model=model, max_tokens=64, system=system,
            messages=[{"role": "user", "content": user}],
        )

    def _fn(ctx: NudgeContext) -> float:
        sysblk = {"type": "text", "text": _PERSONA_PREAMBLE + ctx.persona}
        if use_cache:
            sysblk["cache_control"] = {"type": "ephemeral"}
        user = _ROUND_TMPL.format(current=ctx.current, neighbors=ctx.neighbor_summary, stimulus=ctx.stimulus)
        msg = _call([sysblk], user)
        data = json.loads(repair_json(msg.content[0].text))
        return clamp_stance(float(data["stance"]))

    return _fn


def claude_nudge(model: str = DEFAULT_NUDGE_MODEL) -> NudgeFn:
    """Back-compat shim (Plan 2 API). Builds a real-client nudge."""
    return make_claude_nudge(model=model)


def synthetic_reactive_nudge(step: float = 0.1) -> NudgeFn:
    """Deterministic stand-in for the offline backtest demo (no API).

    Models the Dobbs leak mobilizing pro-choice sentiment: each archetype moves
    pro-choice by `step * current`, so already-pro-choice (Dem-leaning) agents
    move MORE — producing the differential the real claude_nudge should capture.
    """
    def _fn(ctx: NudgeContext) -> float:
        return clamp_stance(ctx.current + step * ctx.current)
    return _fn
