# pwt/persona_builder.py
"""Render an archetype into a persona block.

Persona encoding is a CALIBRATION KNOB (spec §L2). DEFAULT = raw decoded Q&A,
theme-grouped, with structured answers visible (auditability is a product
requirement). Narrative mode is a thin first-person restatement that is
FORBIDDEN from interpolating any fact not in the answers.
"""
from __future__ import annotations

from typing import Callable, Optional
import math

from pwt.codebook import SEED_CODES, CODEBOOK
from pwt.schema import Archetype, Persona

_THEME_LABELS = {
    "trust": "制度信任", "regime": "政体偏好", "ideology": "意识形态",
    "postmat": "后物质主义", "morality": "道德/容忍", "demo": "人口属性",
}
_THEME_ORDER = ["demo", "ideology", "trust", "regime", "morality", "postmat"]

NARRATIVE_PROMPT = """根据下面这个人的调查回答,写一段简短的第一人称自述。
硬规则:只能复述这些回答里已有的事实,**不要编造**任何回答中没有的细节
(不要加居住地、职业、心情、人生故事)。一两句话即可。

调查回答:
{qa}
"""


def _is_missing(v) -> bool:
    return v is None or (isinstance(v, float) and math.isnan(v))


def render_qa(rep: dict) -> str:
    """Decoded, theme-grouped Q&A. Skips missing answers."""
    lines: list[str] = []
    for theme in _THEME_ORDER:
        codes = [c for c in SEED_CODES if CODEBOOK[c]["theme"] == theme]
        rows = []
        for c in codes:
            v = rep.get(c)
            if _is_missing(v):
                continue
            val = int(v) if isinstance(v, (int, float)) and float(v).is_integer() else v
            rows.append(f"  - {CODEBOOK[c]['text']}:{val}  ({CODEBOOK[c]['scale']})")
        if rows:
            lines.append(f"【{_THEME_LABELS[theme]}】")
            lines.extend(rows)
    return "\n".join(lines)


def build_persona(
    arc: Archetype,
    mode: str = "qa",
    llm: Optional[Callable[[str], str]] = None,
) -> Persona:
    qa = render_qa(arc.representative)
    if mode == "qa":
        return Persona(archetype_id=arc.archetype_id, mode="qa", qa_block=qa, narrative=None)
    if mode in ("narrative", "hybrid"):
        if llm is None:
            raise ValueError(f"mode={mode} requires an llm callable")
        narrative = llm(NARRATIVE_PROMPT.format(qa=qa)).strip()
        return Persona(archetype_id=arc.archetype_id, mode=mode, qa_block=qa, narrative=narrative)
    raise ValueError(f"unknown persona mode: {mode}")
